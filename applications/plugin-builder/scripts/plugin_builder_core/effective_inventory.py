"""W1-bound reconciliation of declared and inherited callable-tool contracts."""
from __future__ import annotations

from hashlib import sha256
import json
from pathlib import Path, PurePosixPath
from typing import Any

from .bootstrap import plugin_authoring
from .runtime_adapters import validate_realization_against_registry

_EXEC_SUFFIXES = {".py", ".pyw", ".sh", ".ps1", ".bat", ".cmd", ".js", ".mjs", ".cjs", ".exe", ".dll", ".so", ".wasm", ".rb", ".pl"}
_ROLES = {"CALLABLE_TOOL_ENTRY_POINT", "RUNTIME_HELPER", "BUNDLED_TEST_UTILITY"}


def digest(value: Any) -> str:
    return sha256((json.dumps(value, ensure_ascii=True, indent=2, sort_keys=True) + "\n").encode("ascii")).hexdigest()


def inventory_digest(plan: dict) -> str | None:
    inventory = plan.get("effective_inventory")
    return digest(inventory) if isinstance(inventory, dict) else None


def effective_tools(plan: dict) -> list[dict]:
    inventory = plan.get("effective_inventory")
    return inventory["tools"] if isinstance(inventory, dict) else plan.get("tools", [])


def effective_capabilities(plan: dict) -> list[dict]:
    inventory = plan.get("effective_inventory")
    return inventory["capabilities"] if isinstance(inventory, dict) else plan.get("capabilities", [])


def _index(items: Any, key: str, label: str) -> dict[str, dict]:
    if not isinstance(items, list):
        raise ValueError(f"effective.{label}_invalid")
    result = {}
    for item in items:
        if not isinstance(item, dict) or not isinstance(item.get(key), str) or not item[key] or item[key] in result:
            raise ValueError(f"effective.{label}_duplicate_or_invalid")
        result[item[key]] = item
    return result


def _baseline(root: Path, expected_tree: str | None) -> tuple[dict, str, dict[str, str]]:
    baseline = root / "baseline"
    if not isinstance(expected_tree, str) or plugin_authoring.tree_sha256(baseline) != expected_tree:
        raise ValueError("effective.baseline_tree_mismatch")
    path = baseline / "PLUGIN-BUILDER-MANIFEST.json"
    raw = path.read_bytes()
    manifest = json.loads(raw)
    if not isinstance(manifest, dict):
        raise ValueError("effective.baseline_manifest_invalid")
    if "effective_inventory" in manifest:
        if manifest.get("effective_inventory_sha256") != inventory_digest(manifest):
            raise ValueError("effective.baseline_inventory_mismatch")
        if manifest.get("tool_contracts") != effective_tools(manifest):
            raise ValueError("effective.baseline_contract_inventory_mismatch")
    tools = _index(manifest.get("tool_contracts", []), "id", "baseline_tools")
    bindings = _index(manifest.get("tool_bindings", []), "tool_id", "baseline_bindings")
    if set(tools) != set(bindings):
        raise ValueError("effective.baseline_binding_set_mismatch")
    for identifier, tool in tools.items():
        binding = bindings[identifier]
        checks = {"contract_sha256": digest(tool), "files": tool.get("files"), "skills": tool.get("skill_bindings"),
                  "requirements": tool.get("requirement_ids"), "permissions": tool.get("permissions"),
                  "dependencies": tool.get("dependencies"), "runtime_targets": tool.get("runtime_targets"),
                  "implementation_kind": tool.get("implementation_kind")}
        if any(binding.get(k) != v for k, v in checks.items()):
            raise ValueError(f"effective.baseline_contract_binding_mismatch:{identifier}")
    return manifest, sha256(raw).hexdigest(), {member.path: member.sha256 for member in plugin_authoring.tree_manifest(baseline)}


_CAPABILITY_SET_FIELDS = {"requirement_ids", "skill_bindings", "runtime_targets", "evidence_targets"}


def _capability_semantics(capability: dict) -> dict:
    """Capability registers declare unique membership lists, not an execution order."""
    return {key: sorted(value) if key in _CAPABILITY_SET_FIELDS and isinstance(value, list)
            and all(isinstance(item, str) for item in value) else value
            for key, value in capability.items()}


def _review_capability_change(prior: dict, proposed: dict, tool: dict, choice: Any) -> dict:
    """Authorize a capability-only amendment without rewriting the inherited tool."""
    cap_id = prior["id"]
    validated = plugin_authoring.validate_capability_contract(proposed)
    if validated.errors or validated.blockers:
        raise ValueError(f"effective.capability_invalid:{cap_id}")
    if (proposed.get("realization_need") != "TOOL_REQUIRED" or proposed.get("tool_id") != tool["id"]
        or proposed.get("id") != cap_id or cap_id not in tool.get("capability_ids", [])
        or not set(proposed.get("skill_bindings", [])).issubset(tool.get("skill_bindings", []))
        or not set(proposed.get("runtime_targets", [])).issubset(tool.get("runtime_targets", []))):
        raise ValueError(f"effective.capability_binding_mismatch:{cap_id}")
    if any(realization.get("evidence_policy") == "REQUIRED_BEFORE_W2" for realization in tool.get("realizations", [])):
        if "INSTALLED_REALIZATION" in prior.get("evidence_targets", []) and "INSTALLED_REALIZATION" not in proposed.get("evidence_targets", []):
            raise ValueError(f"effective.capability_required_evidence_removed:{cap_id}")
    changed = _capability_semantics(prior) != _capability_semantics(proposed)
    if (not isinstance(choice, dict) or set(choice) != {"decision", "baseline_capability_sha256", "evidence"}
        or choice.get("baseline_capability_sha256") != digest(prior)
        or not isinstance(choice.get("evidence"), str) or not choice["evidence"].strip()):
        raise ValueError(f"effective.capability_decision_invalid:{cap_id}")
    action = choice.get("decision")
    if action != ("MODIFY" if changed else "KEEP"):
        raise ValueError(f"effective.capability_decision_mismatch:{cap_id}")
    return {"capability_id": cap_id, "decision": action, "baseline_capability_sha256": digest(prior),
            "effective_capability_sha256": digest(proposed if changed else prior), "evidence": choice["evidence"]}


def modern_tool_inventory_errors(tools: list[dict]) -> tuple[str, ...]:
    """New runtime-aware inventories require v2 operation/permission/realization contracts.

    A legacy v1 record is not malformed, but cannot be silently projected into a v3
    reviewed runtime identity. Require explicit W1 MODIFY migration or REMOVE.
    Historical v1/v2 results remain readable; never invent missing adapter metadata.
    """
    return tuple(sorted(f"effective.legacy_tool_migration_required:{tool.get('id', '')}"
                        for tool in tools if tool.get("schema") == "plugin-builder-application-tool-v1"))


def _is_executable(path: str) -> bool:
    return PurePosixPath(path).suffix.lower() in _EXEC_SUFFIXES


def reconcile_effective_inventory(plan: dict, root: Path, expected_tree: str | None) -> dict:
    """Derive only from the verified baseline and approved proposal; require decisions for conflicts."""
    baseline, baseline_sha, baseline_files = _baseline(root, expected_tree)
    previous = _index(baseline.get("tool_contracts", []), "id", "baseline_tools")
    delta = _index(plan.get("tools", []), "id", "delta_tools")
    prior_caps = _index(effective_capabilities(baseline), "id", "baseline_capabilities")
    # Older manifests expose capabilities directly, without an effective inventory.
    caps = _index(plan.get("capabilities", []), "id", "delta_capabilities")
    expected = set(plan.get("expected_members", []))
    recipe_by_path = {r["path"]: r for r in plan.get("files", []) if isinstance(r, dict) and isinstance(r.get("path"), str)}
    decisions = plan.get("implementation_decisions", {})
    declared = decisions.get("inherited_tool_decisions", {})
    roles_declared = decisions.get("executable_roles", {})
    capability_choices = decisions.get("inherited_capability_decisions", {})
    if (not isinstance(declared, dict) or not isinstance(roles_declared, dict)
        or not isinstance(capability_choices, dict) or set(declared) - set(previous)):
        raise ValueError("effective.decisions_invalid")
    final = dict(delta)
    records = []
    kept = set()
    for identifier, old in sorted(previous.items()):
        choice = declared.get(identifier)
        old_hash = digest(old)
        new = delta.get(identifier)
        changed = new is not None and digest(new) != old_hash
        touched_files = [p for p in old.get("files", []) if p in recipe_by_path
                         and recipe_by_path[p].get("source_sha256") != baseline_files.get(p)]
        if choice is not None:
            if not isinstance(choice, dict) or set(choice) != {"decision", "baseline_contract_sha256", "evidence"} or choice.get("baseline_contract_sha256") != old_hash or not isinstance(choice.get("evidence"), str) or not choice["evidence"].strip():
                raise ValueError(f"effective.decision_invalid:{identifier}")
            action = choice["decision"]
            rationale = choice["evidence"]
        else:
            if changed or touched_files:
                raise ValueError(f"effective.decision_required:{identifier}")
            action, rationale = "KEEP", "Unchanged baseline contract, recorded for W1 approval."
        if action == "KEEP":
            if changed:
                raise ValueError(f"effective.keep_contract_changed:{identifier}")
            final[identifier] = old
            kept.add(identifier)
        elif action == "MODIFY":
            if not changed:
                raise ValueError(f"effective.modify_contract_required:{identifier}")
        elif action == "REMOVE":
            if new is not None:
                raise ValueError(f"effective.remove_conflicts_with_delta:{identifier}")
        else:
            raise ValueError(f"effective.decision_unknown:{identifier}")
        records.append({"tool_id": identifier, "decision": action, "baseline_contract_sha256": old_hash,
                        "effective_contract_sha256": digest(final[identifier]) if identifier in final else None,
                        "evidence": rationale})
    # Only inherit the tool-owned capabilities required by KEEP. Delta requirement and
    # skill-only capability records stay separate; never invent prior requirement IDs.
    capability_records = []
    processed_choices = set()
    for identifier in sorted(kept):
        old = final[identifier]
        for cap_id in old.get("capability_ids", []):
            cap = prior_caps.get(cap_id)
            if cap is None or cap.get("tool_id") != identifier:
                raise ValueError(f"effective.baseline_capability_missing:{identifier}:{cap_id}")
            proposed = caps.get(cap_id, cap)
            changed = _capability_semantics(proposed) != _capability_semantics(cap)
            if cap_id in capability_choices:
                capability_records.append(_review_capability_change(cap, proposed, old, capability_choices[cap_id]))
                processed_choices.add(cap_id)
            elif changed:
                raise ValueError(f"effective.capability_conflict:{cap_id}")
            # Preserve exact prior bytes for semantically equivalent set-order changes.
            caps[cap_id] = proposed if changed else cap
    if set(capability_choices) - processed_choices:
        raise ValueError("effective.capability_decision_unknown")
    final_tools = [final[k] for k in sorted(final)]
    migration_errors = modern_tool_inventory_errors(final_tools)
    if migration_errors:
        raise ValueError(migration_errors[0])
    tool_ops = set()
    entrypoints: dict[str, set[str]] = {}
    for tool in final_tools:
        identifier = tool["id"]
        validated = plugin_authoring.validate_application_tool_contract(tool)
        if validated.errors or validated.blockers:
            raise ValueError(f"effective.contract_invalid:{identifier}:{(*validated.errors,*validated.blockers)[0]}")
        for path in tool.get("files", []):
            if path not in expected:
                raise ValueError(f"effective.tool_file_missing:{identifier}:{path}")
        for skill in tool.get("skill_bindings", []):
            if f"skills/{skill}/SKILL.md" not in expected:
                raise ValueError(f"effective.tool_skill_missing:{identifier}:{skill}")
        operation = (tool.get("operation") or {}).get("id")
        if operation:
            if operation in tool_ops:
                raise ValueError(f"effective.operation_duplicate:{operation}")
            tool_ops.add(operation)
        for realization in tool.get("realizations", []):
            errors, blockers = validate_realization_against_registry(realization, installation_channel="OPENAI_PORTABLE_PLUGIN")
            if errors or (blockers and realization.get("feasibility_state") in {"FEASIBLE", "FEASIBLE_WITH_SETUP"}):
                raise ValueError(f"effective.realization_invalid:{identifier}:{(*errors,*blockers)[0]}")
        command = (tool.get("execution") or {}).get("argv", [])
        if isinstance(command, list):
            for arg in command:
                if isinstance(arg, str) and arg in tool.get("files", []) and _is_executable(arg):
                    entrypoints.setdefault(arg, set()).add(identifier)
    # Every unbound executable-looking member needs an explicit supporting role, not
    # automatic promotion to callable status. Carry reviewed roles only if bytes are not changed.
    prior_roles = baseline.get("effective_inventory", {}).get("executable_roles", {})
    executable_roles = {}
    for path in sorted(p for p in expected if isinstance(p, str) and _is_executable(p)):
        explicit = roles_declared.get(path)
        if path in entrypoints:
            if explicit is not None and (not isinstance(explicit, dict) or explicit.get("role") != "CALLABLE_TOOL_ENTRY_POINT"):
                raise ValueError(f"effective.executable_role_conflict:{path}")
            executable_roles[path] = {"role": "CALLABLE_TOOL_ENTRY_POINT", "tool_ids": sorted(entrypoints[path]), "evidence": "Declared effective execution argv and tool file binding."}
            continue
        if explicit is None and path in prior_roles and path in baseline_files and (path not in recipe_by_path or recipe_by_path[path].get("source_sha256") == baseline_files[path]):
            explicit = prior_roles[path]
        if not isinstance(explicit, dict) or explicit.get("role") not in _ROLES - {"CALLABLE_TOOL_ENTRY_POINT"} or not isinstance(explicit.get("evidence"), str) or not explicit["evidence"].strip():
            raise ValueError(f"effective.executable_role_review_required:{path}")
        executable_roles[path] = {"role": explicit["role"], "tool_ids": [], "evidence": explicit["evidence"]}
    if set(roles_declared) - set(executable_roles):
        raise ValueError("effective.executable_role_path_unknown")
    inventory = {"schema": "plugin-builder-effective-inventory-v1", "baseline_tree_sha256": expected_tree,
                 "baseline_manifest_sha256": baseline_sha, "delta_tool_ids": sorted(delta), "decisions": records,
                 "tools": final_tools, "capabilities": [caps[k] for k in sorted(caps)], "executable_roles": executable_roles}
    if capability_records:
        inventory["capability_decisions"] = sorted(capability_records, key=lambda row: row["capability_id"])
    return inventory


def check_effective_inventory(plan: dict, root: Path, baseline_tree: str | None) -> tuple[str, ...]:
    if plan.get("operation") != "update":
        return ()
    try:
        if "effective_inventory" not in plan:
            # Historical approved plans remain valid only if they already preserve all
            # existing contracts. A lossy old update must be replanned, not repackaged.
            manifest, _, _ = _baseline(root, baseline_tree)
            prior = _index(manifest.get("tool_contracts", []), "id", "baseline_tools")
            delta = _index(plan.get("tools", []), "id", "delta_tools")
            if any(identifier not in delta or digest(delta[identifier]) != digest(tool) for identifier, tool in prior.items()):
                return ("effective.replan_required",)
            if isinstance(plan.get("capabilities"), list):
                return modern_tool_inventory_errors(list(delta.values()))
            return ()
        actual = reconcile_effective_inventory(plan, root, baseline_tree)
        if actual != plan["effective_inventory"] or digest(actual) != plan.get("effective_inventory_sha256"):
            return ("effective.inventory_mismatch",)
        return ()
    except (ValueError, KeyError, TypeError, OSError, UnicodeError, json.JSONDecodeError, plugin_authoring.PluginAuthoringError) as error:
        return (str(error) if str(error).startswith("effective.") else "effective.inventory_invalid",)


def materialized_inventory_errors(plan: dict, tree: Path) -> tuple[str, ...]:
    inventory = plan.get("effective_inventory")
    if not isinstance(inventory, dict):
        return ()
    errors = []
    observed = {member.path for member in plugin_authoring.tree_manifest(tree) if _is_executable(member.path)}
    if observed != set(inventory["executable_roles"]):
        errors.append("effective.executable_projection_mismatch")
    for tool in effective_tools(plan):
        for path in tool.get("files", []):
            if not (tree / path).is_file():
                errors.append(f"effective.projection_file_missing:{tool['id']}:{path}")
        for skill in tool.get("skill_bindings", []):
            path = tree / "skills" / skill / "SKILL.md"
            if not path.is_file():
                errors.append(f"effective.projection_skill_missing:{tool['id']}:{skill}")
                continue
            text = path.read_text(encoding="utf8")
            if tool["id"] not in text or any(r["exposed_capability"] not in text for r in tool.get("realizations", [])):
                errors.append(f"effective.projection_skill_unrouted:{tool['id']}:{skill}")
    for path in inventory["executable_roles"]:
        if not (tree / path).is_file():
            errors.append(f"effective.executable_missing:{path}")
    return tuple(sorted(set(errors)))
