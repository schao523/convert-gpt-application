#!/usr/bin/env python3
"""Deterministic validation and status tools for Vibe Coding Designer."""

from __future__ import annotations

import argparse
from hashlib import sha256
import json
from pathlib import Path
import re
import sys
from typing import Any, Iterable


PLUGIN_ID = "vibe-coding-designer"
ROOT = Path(__file__).resolve().parents[1]
NUMBERED_TITLE = re.compile(r"([0-9]+)\.\s+\S")
HEADING = re.compile(r"^ {0,3}(#{1,6})[ \t]+(.*)$")
FENCE = re.compile(r"^ {0,3}(`{3,}|~{3,})(.*)$")
COMMENT_OR_CODE = re.compile(r"<!--|(?<!`)(`+)(?!`).*?(?<!`)\1(?!`)")
STATE_TYPES = ("start", "task", "saga", "end")
NUMERIC = r"(?:0|[1-9][0-9]*)"
PRERELEASE_ID = rf"(?:{NUMERIC}|[0-9]*[A-Za-z-][0-9A-Za-z-]*)"
VERSION_PATTERN = re.compile(
    rf"{NUMERIC}\.{NUMERIC}\.{NUMERIC}"
    rf"(?:-{PRERELEASE_ID}(?:\.{PRERELEASE_ID})*)?"
    r"(?:\+[0-9A-Za-z-]+(?:\.[0-9A-Za-z-]+)*)?"
)


def _duplicates(values: Iterable[str]) -> set[str]:
    seen: set[str] = set()
    return {value for value in values if value in seen or seen.add(value)}


def _sections(text: str) -> list[tuple[str, bool]]:
    sections = []
    title = None
    has_body = False
    fence = ""
    in_comment = False
    for line in text.splitlines():
        marker = FENCE.match(line)
        if fence:
            if marker and marker[1].startswith(fence) and not marker[2].strip():
                fence = ""
            else:
                has_body |= bool(line.strip())
            continue
        if marker and not in_comment:
            fence = marker[1]
            continue
        # Ignore comment text only outside fences. An unclosed comment hides
        # the remainder of the document, including any apparent fence markers.
        visible = []
        while line:
            if in_comment:
                _, close, line = line.partition("-->")
                in_comment = not close
            else:
                token = COMMENT_OR_CODE.search(line)
                if token is None:
                    visible.append(line)
                    break
                in_comment = token[0] == "<!--"
                visible.append(line[:token.start() if in_comment else token.end()])
                line = line[token.end():]
        line = "".join(visible)
        heading = HEADING.match(line)
        if heading:
            if len(heading[1]) <= 2:
                if title is not None:
                    sections.append((title, has_body))
                title = (
                    re.sub(r"[ \t]+#+[ \t]*$", "", heading[2]).strip()
                    if len(heading[1]) == 2 else None
                )
                has_body = False
            continue
        has_body |= bool(line.strip())
    if title is not None:
        sections.append((title, has_body))
    return sections


def _custom_contract(path: Path | None) -> tuple[dict[str, Any], dict[str, Any]]:
    if path is None:
        raise ValueError("Custom mode requires --contract with explicit section rules")
    raw = path.read_bytes()
    rules = json.loads(raw.decode("utf-8"))
    if not isinstance(rules, dict) or set(rules) - {"source", "version", "required_sections"}:
        raise ValueError("Custom contract supports source, version and required_sections")
    if not isinstance(rules.get("source"), str) or not rules["source"].strip():
        raise ValueError("Custom contract requires a non-empty source")
    if "version" in rules and (
        not isinstance(rules["version"], str) or not rules["version"].strip()
    ):
        raise ValueError("Custom contract version must be non-empty text")
    titles = rules.get("required_sections")
    if (
        not isinstance(titles, list) or not titles
        or not all(isinstance(title, str) and title.strip() and title == title.strip()
                   and len(title.splitlines()) == 1 for title in titles)
        or _duplicates(titles)
    ):
        raise ValueError("Custom contract requires unique, non-empty required_sections")
    return rules, {
        "source": rules["source"], "version": rules.get("version"), "sha256": sha256(raw).hexdigest()
    }


def design_report(path: Path, mode: str = "adaptive", contract_path: Path | None = None) -> dict[str, Any]:
    errors: list[str] = []
    contract = {"mode": mode, "status": "NOT VERIFIED"}
    document_hash = None
    text = ""
    try:
        raw = path.read_bytes()
        document_hash = sha256(raw).hexdigest()
        text = raw.decode("utf-8-sig")
        if not text.strip():
            errors.append("design spec is empty")
    except (OSError, UnicodeError) as exc:
        errors.append(f"design spec unreadable: {exc}")
    basic_status = "FAIL" if errors else "PASS"
    if mode != "custom" and contract_path is not None:
        errors.append("--contract requires explicit --mode custom")
    elif mode == "adaptive":
        contract["status"] = "NOT APPLICABLE"
    elif mode == "standard":
        contract.update({"source": "Vibe Coding Designer fourteen-section framework", "version": "1"})
        if basic_status == "PASS":
            numbered = [(match[1], filled) for title, filled in _sections(text)
                        if (match := NUMBERED_TITLE.match(title))]
            if [number for number, _ in numbered] != [str(i) for i in range(1, 15)]:
                errors.append("design spec must contain numbered sections 1 through 14 in order")
            errors.extend(f"empty design section: {number}" for number, filled in numbered if not filled)
            contract["status"] = "FAIL" if errors else "PASS"
    elif mode == "custom":
        try:
            rules, identity = _custom_contract(contract_path)
        except (OSError, UnicodeError, ValueError) as exc:
            errors.append(f"Custom contract unavailable or invalid: {exc}")
        else:
            contract.update(identity)
            if basic_status == "PASS":
                sections = _sections(text)
                for required in rules["required_sections"]:
                    matches = [filled for title, filled in sections if title == required]
                    if not matches:
                        errors.append(f"missing Custom section: {required}")
                    elif len(matches) > 1:
                        errors.append(f"ambiguous Custom section: {required}")
                    elif not matches[0]:
                        errors.append(f"empty Custom section: {required}")
                contract["status"] = "FAIL" if errors else "PASS"
    else:
        errors.append(f"unknown design validation mode: {mode}")
    return {
        "status": "FAIL" if errors else "PASS",
        "errors": sorted(errors),
        "document_sha256": document_hash,
        "basic_status": basic_status,
        "contract": contract,
        "semantic_review": "NOT VERIFIED",
        "implementation_readiness": "NOT VERIFIED",
    }


def validate_design_spec(path: Path) -> list[str]:
    return design_report(Path(path))["errors"]


def _binding_refs(value: Any, location: str) -> Iterable[tuple[str, Any]]:
    if isinstance(value, dict):
        for key, item in value.items():
            field = f"{location}.{key}"
            if key == "binding_ref":
                yield field, item
            else:
                yield from _binding_refs(item, field)
    elif isinstance(value, list):
        for index, item in enumerate(value):
            yield from _binding_refs(item, f"{location}[{index}]")


def _workflow_checks(payload: Any, require_termination: bool) -> tuple[list[str], list[dict[str, Any]]]:
    diagnostics: list[dict[str, Any]] = []
    if not isinstance(payload, dict):
        return ["workflow must be an object"], diagnostics
    errors: set[str] = set()
    required = {
        "workflow_id", "version", "description", "roles", "events", "guards",
        "states", "bindings", "schemas", "policies",
    }
    for key in sorted(required - set(payload)):
        errors.add(f"missing workflow field: {key}")
    declarations = {}
    ids = {}
    for key in ("roles", "events", "guards", "states", "bindings"):
        items = payload.get(key)
        declared = set()
        declarations[key] = items if isinstance(items, list) else []
        ids[key] = declared
        if not isinstance(items, list):
            errors.add(f"{key} must be an array of objects with unique non-empty ids")
            continue
        for index, item in enumerate(items):
            value = item.get("id") if isinstance(item, dict) else None
            location = f"{key}[{index}].id"
            if not isinstance(value, str) or not value.strip():
                errors.add(f"{location}: {key} must be an array of objects with unique non-empty ids")
            elif value in declared:
                errors.add(f"{location}: duplicate {key} id {value!r}")
            else:
                declared.add(value)
    for key in ("schemas", "policies"):
        if not isinstance(payload.get(key), dict):
            errors.add(f"{key} must be an object")
    ends = set()
    reverse = {state: set() for state in ids["states"]}
    for index, state in enumerate(declarations["states"]):
        if not isinstance(state, dict):
            continue
        location = f"states[{index}]"
        for field, reference in _binding_refs(state, location):
            if not isinstance(reference, str) or reference not in ids["bindings"]:
                errors.add(f"{field}: expected a declared binding ID, got {reference!r}")
        state_id = state.get("id")
        state_type = state.get("type")
        if not isinstance(state_type, str) or state_type not in STATE_TYPES:
            missing = "type" not in state
            path = f"{location}.type"
            actual = "<missing>" if missing else repr(state_type)
            errors.add(f"{path} (state {state_id!r}): expected one of {', '.join(STATE_TYPES)}, got {actual}")
            diagnostics.append({
                "code": "invalid_state_type",
                "path": path,
                "state_id": state_id,
                "field": "type",
                "missing": missing,
                "value": state_type,
            })
        valid_id = isinstance(state_id, str) and state_id in ids["states"]
        if valid_id and state_type == "end":
            ends.add(state_id)
        transitions = state.get("on", {})
        if transitions is None:
            continue
        if not isinstance(transitions, dict):
            errors.add(f"{location}.on: state transitions must be an object")
            continue
        for event, target in transitions.items():
            field = f"{location}.on[{event!r}]"
            if event not in ids["events"]:
                errors.add(f"{field}: unknown event ID {event!r}")
            if not isinstance(target, str) or target not in ids["states"]:
                errors.add(f"{field}: expected a declared state ID, got {target!r}")
            elif valid_id and event in ids["events"]:
                reverse[target].add(state_id)
    if require_termination and not errors:
        if not ends:
            errors.add("termination contract requires at least one state of type 'end'")
        can_terminate = ends.copy()
        pending = list(ends)
        while pending:
            current = pending.pop()
            for predecessor in reverse.get(current, ()):
                if predecessor not in can_terminate:
                    can_terminate.add(predecessor)
                    pending.append(predecessor)
        for state_id in sorted(ids["states"] - can_terminate):
            errors.add(f"state cannot reach an end: {state_id}")
    return sorted(errors), diagnostics


def validate_workflow(payload: Any, *, require_termination: bool = False) -> list[str]:
    errors, _ = _workflow_checks(payload, require_termination)
    return errors


def coverage_report(payload: Any) -> dict[str, Any]:
    if not isinstance(payload, dict) or not isinstance(payload.get("requirements"), list):
        raise ValueError("requirements must be explicit")
    requirements = payload["requirements"]
    if not all(isinstance(item, str) and item for item in requirements):
        raise ValueError("requirements must be explicit")
    unique = list(dict.fromkeys(requirements))
    tests = payload.get("tests", [])
    if not isinstance(tests, list):
        raise ValueError("tests must be a list")
    covered = {
        requirement
        for item in tests
        if isinstance(item, dict) and isinstance(item.get("requirements"), list)
        for requirement in item["requirements"]
        if requirement in unique
    }
    total = len(unique)
    percent = round((len(covered) / total * 100) if total else 100.0, 2)
    return {
        "covered": len(covered),
        "total": total,
        "percent": percent,
        "uncovered": [item for item in unique if item not in covered],
    }


def _manifest_version(path: Path, name: str) -> str:
    try:
        manifest = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, UnicodeError, ValueError) as exc:
        raise ValueError(f"{path.name}: unreadable or invalid manifest: {exc}") from exc
    if not isinstance(manifest, dict) or manifest.get("name") != name:
        raise ValueError(f"{path.name}: expected manifest identity {name!r}")
    version = manifest.get("version")
    if not isinstance(version, str) or not VERSION_PATTERN.fullmatch(version):
        raise ValueError(f"{path.name}: invalid semantic version")
    return version


def status() -> dict[str, Any]:
    skill_root = ROOT / "skills"
    errors = []
    version = None
    try:
        version = _manifest_version(ROOT / ".codex-plugin/plugin.json", PLUGIN_ID)
        package = ROOT / "package.json"
        if package.exists() or (ROOT / "CONTENT-MANIFEST.json").exists():
            if _manifest_version(package, f"@obvious-one/{PLUGIN_ID}") != version:
                raise ValueError("version mismatch between .codex-plugin/plugin.json and package.json")
    except ValueError as exc:
        errors.append(str(exc))
        version = None
    skills = sorted(path.parent.name for path in skill_root.glob("*/SKILL.md") if path.is_file())
    if len(skills) != 7:
        errors.append(f"expected 7 skills, found {len(skills)}")
    return {
        "plugin_id": PLUGIN_ID,
        "version": version,
        "skill_count": len(skills),
        "skills": skills,
        "rag": "NOT APPLICABLE",
        "errors": errors,
        "status": "PASS" if not errors else "FAIL",
    }


def _print(payload: Any, json_output: bool) -> None:
    if json_output:
        print(json.dumps(payload, ensure_ascii=True, indent=2, sort_keys=True))
    elif isinstance(payload, list):
        print("PASS" if not payload else "\n".join(payload))
    else:
        print(payload)


def main(argv: Iterable[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    subparsers = parser.add_subparsers(dest="command", required=True)
    status_parser = subparsers.add_parser("status")
    status_parser.add_argument("--json", action="store_true")
    design = subparsers.add_parser("validate-design")
    design.add_argument("path", type=Path)
    design.add_argument("--mode", choices=("adaptive", "standard", "custom"), default="adaptive")
    design.add_argument("--contract", type=Path, help="JSON section rules for Custom mode")
    design.add_argument("--json", action="store_true")
    workflow = subparsers.add_parser("validate-workflow")
    workflow.add_argument("path", type=Path)
    workflow.add_argument("--require-termination", action="store_true",
                          help="require every state to have a path to an end state")
    workflow.add_argument("--json", action="store_true")
    coverage = subparsers.add_parser("coverage")
    coverage.add_argument("path", type=Path)
    coverage.add_argument("--json", action="store_true")
    options = parser.parse_args(argv)
    try:
        if options.command == "status":
            result = status()
            _print(result, options.json)
            return 0 if result["status"] == "PASS" else 1
        if options.command == "validate-design":
            result = design_report(options.path, options.mode, options.contract)
            _print(result if options.json else result["errors"], options.json)
            return 0 if result["status"] == "PASS" else 1
        payload = json.loads(options.path.read_text(encoding="utf-8"))
        if options.command == "validate-workflow":
            errors, diagnostics = _workflow_checks(payload, options.require_termination)
            result = {"status": "PASS" if not errors else "FAIL", "errors": errors}
            if diagnostics:
                result["diagnostics"] = diagnostics
            _print(result if options.json else errors, options.json)
            return 0 if not errors else 1
        result = coverage_report(payload)
        _print(result, options.json)
        return 0
    except (OSError, UnicodeError, json.JSONDecodeError, ValueError) as exc:
        _print({"status": "FAIL", "errors": [str(exc)]}, True)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
