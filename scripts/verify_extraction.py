"""Verify every configured GPT-application conversion without publishing it."""

from __future__ import annotations

import argparse
from dataclasses import dataclass, field
from datetime import datetime, timezone
from hashlib import sha256
import json
import os
from pathlib import Path
import re
import subprocess
import sys
from typing import Callable, Iterable, Mapping, Sequence
from uuid import uuid4


ROOT = Path(__file__).resolve().parents[1]
SOURCE_ROOT = ROOT / "src"
if str(SOURCE_ROOT) not in sys.path:
    sys.path.insert(0, str(SOURCE_ROOT))

from obvious_one_plugin_framework.verification import (  # noqa: E402
    ApplicationConfig,
    ExpansionContext,
    GateResult,
    RESULT_STATES,
    VerificationConfigError,
    aggregate_state,
    discover_applications,
    expand_argv,
    resolve_within,
    select_applications,
)
from obvious_one_plugin_framework.provenance import (  # noqa: E402
    ProvenanceError,
    validate_provenance,
)
from obvious_one_plugin_framework import plugin_authoring  # noqa: E402
from obvious_one_plugin_framework.hosted_deployment_builder import (  # noqa: E402
    build_hosted_deployment,
)
from obvious_one_plugin_framework.hosted_deployment_contract import (  # noqa: E402
    HostedDeploymentError,
    load_hosted_deployment_contract,
)
from obvious_one_plugin_framework.hosted_deployment_verifier import (  # noqa: E402
    verify_hosted_deployment,
)


CommandRunner = Callable[..., subprocess.CompletedProcess[str]]
_DIFFERENCE_KEYS = ("missing", "unexpected", "digest_mismatch")
_HANDOFF_INTERFACE_APPLICATIONS = {
    "cool-plugin-design-assistant",
    "plugin-builder",
}


@dataclass(frozen=True)
class RunContext:
    repository_root: Path
    diagnostics: Path
    python: str
    marketplace: Path | None = None
    provenance_override: Path | None = None
    command_runner: CommandRunner = subprocess.run


@dataclass(frozen=True)
class ApplicationResult:
    application_id: str
    state: str
    gates: tuple[GateResult, ...]
    artifacts: Mapping[str, str] = field(default_factory=dict)

    def __post_init__(self) -> None:
        if self.state not in RESULT_STATES:
            raise ValueError(f"invalid result state: {self.state}")

    def to_dict(self) -> dict[str, object]:
        return {
            "application_id": self.application_id,
            "state": self.state,
            "gates": [_gate_dict(gate) for gate in self.gates],
            "artifacts": dict(sorted(self.artifacts.items())),
        }


@dataclass(frozen=True)
class VerificationReport:
    state: str
    diagnostics: Path
    report_path: Path
    shared_gates: tuple[GateResult, ...]
    applications: tuple[ApplicationResult, ...]

    def __post_init__(self) -> None:
        if self.state not in RESULT_STATES:
            raise ValueError(f"invalid result state: {self.state}")

    def to_dict(self, repository_root: Path | None = None) -> dict[str, object]:
        root = (repository_root or ROOT).resolve()
        return {
            "state": self.state,
            "diagnostics": _display_path(self.diagnostics, root),
            "shared_gates": [_gate_dict(gate) for gate in self.shared_gates],
            "applications": [result.to_dict() for result in self.applications],
        }


def _gate_dict(gate: GateResult) -> dict[str, object]:
    payload: dict[str, object] = {
        "id": gate.gate_id,
        "state": gate.state,
        "detail": gate.detail,
    }
    if gate.log_path is not None:
        payload["log"] = gate.log_path
    if gate.data:
        payload["data"] = dict(gate.data)
    return payload


def _display_path(path: Path, repository_root: Path) -> str:
    resolved = Path(path).resolve()
    resolved_repository = Path(repository_root).resolve()
    if resolved.is_relative_to(resolved_repository):
        return resolved.relative_to(resolved_repository).as_posix()
    return resolved.name


def _digest(path: Path) -> str:
    value = sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            value.update(block)
    return value.hexdigest()


def _inventory(root: Path, excluded: set[str]) -> dict[str, str]:
    if not root.is_dir():
        return {}
    result: dict[str, str] = {}
    for candidate in root.rglob("*"):
        if not candidate.is_file():
            continue
        relative = candidate.relative_to(root).as_posix()
        if relative in excluded:
            continue
        result[relative] = _digest(candidate)
    return result


def compare_trees(
    expected: Path,
    actual: Path,
    excluded: set[str] | None = None,
) -> dict[str, list[str]]:
    """Return stable, machine-readable path and digest differences."""

    omitted = excluded or set()
    expected_files = _inventory(Path(expected), omitted)
    actual_files = _inventory(Path(actual), omitted)
    expected_paths = set(expected_files)
    actual_paths = set(actual_files)
    return {
        "missing": sorted(expected_paths - actual_paths),
        "unexpected": sorted(actual_paths - expected_paths),
        "digest_mismatch": sorted(
            path
            for path in expected_paths & actual_paths
            if expected_files[path] != actual_files[path]
        ),
    }


def _tree_identity(root: Path, excluded: set[str] | None = None) -> str:
    inventory = _inventory(root, excluded or set())
    digest = sha256()
    for path, value in sorted(inventory.items()):
        digest.update(path.encode("utf-8"))
        digest.update(b"\0")
        digest.update(value.encode("ascii"))
        digest.update(b"\n")
    return digest.hexdigest()


def _run_id() -> str:
    timestamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    return f"run-{timestamp}-{os.getpid()}-{uuid4().hex[:8]}"


def _base_environment(repository_root: Path) -> dict[str, str]:
    environment = dict(os.environ)
    source = str(repository_root / "src")
    current = environment.get("PYTHONPATH")
    environment["PYTHONPATH"] = source if not current else os.pathsep.join((source, current))
    environment["PYTHONUTF8"] = "1"
    return environment


def _safe_log_name(value: str) -> str:
    return re.sub(r"[^A-Za-z0-9_.-]+", "-", value).strip("-") or "gate"


def _run_gate(
    context: RunContext,
    gate_id: str,
    command: Sequence[str],
    *,
    environment: Mapping[str, str] | None = None,
    log_directory: Path | None = None,
) -> GateResult:
    log_root = log_directory or context.diagnostics / "logs"
    log_root.mkdir(parents=True, exist_ok=True)
    log = log_root / f"{_safe_log_name(gate_id)}.log"
    completed = context.command_runner(
        list(command),
        cwd=context.repository_root,
        env=dict(environment or _base_environment(context.repository_root)),
        text=True,
        encoding="utf-8",
        errors="replace",
        capture_output=True,
        shell=False,
        check=False,
    )
    output = (completed.stdout or "") + (completed.stderr or "")
    log.write_text(output, encoding="utf-8")
    if completed.returncode:
        return GateResult(
            gate_id,
            "FAIL",
            f"command exited {completed.returncode}",
            _display_path(log, context.repository_root),
        )
    return GateResult(
        gate_id,
        "PASS",
        "command passed",
        _display_path(log, context.repository_root),
    )


def run_shared_gates(context: RunContext) -> list[GateResult]:
    """Run repository and framework gates once per invocation."""

    python = context.python
    commands = (
        ("repository-layout", [python, "-B", "-m", "unittest", "tests.test_repository_layout", "-v"]),
        ("extraction-boundary", [python, "-B", "-m", "unittest", "tests.test_extraction_boundary", "-v"]),
        ("framework-tests", [python, "-B", "-m", "unittest", "discover", "-s", "tests/framework", "-v"]),
        ("application-config", [python, "-B", "-m", "unittest", "tests.test_application_config", "-v"]),
    )
    return [_run_gate(context, gate_id, command) for gate_id, command in commands]


def run_handoff_interoperability_gate(context: RunContext) -> GateResult:
    """Verify the shared producer-to-consumer handoff without merging product suites."""

    return _run_gate(
        context,
        "workbench-handoff-interoperability",
        [
            context.python,
            "-B",
            "-m",
            "unittest",
            "tests.test_workbench_handoff_interoperability",
            "-v",
        ],
    )


def _expansion_context(
    config: ApplicationConfig,
    context: RunContext,
    application_diagnostics: Path,
) -> ExpansionContext:
    return ExpansionContext(
        python=context.python,
        repository_root=context.repository_root,
        application_root=config.root,
        diagnostics=application_diagnostics,
        plugin_id=config.plugin_id,
        application_id=config.application_id,
        version=config.version,
    )


def _skipped(gate_id: str, reason: str) -> GateResult:
    return GateResult(gate_id, "NOT VERIFIED", reason)


def _not_applicable(gate_id: str, reason: str) -> GateResult:
    return GateResult(gate_id, "NOT APPLICABLE", reason)


def _load_json(path: Path) -> dict[str, object]:
    try:
        value = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, UnicodeError, json.JSONDecodeError) as exc:
        raise VerificationConfigError(f"{path}: invalid JSON") from exc
    if not isinstance(value, dict):
        raise VerificationConfigError(f"{path}: must contain an object")
    return value


def _provenance_gate(config: ApplicationConfig, context: RunContext) -> GateResult:
    path = context.provenance_override or config.source_inventory
    try:
        payload = _load_json(path)
        if payload.get("schema") == "plugin-onboarding-imported-inventory-v1":
            _validate_onboarding_inventory(payload, config)
        else:
            validate_provenance(payload, config)
    except (ProvenanceError, VerificationConfigError) as exc:
        return GateResult("provenance", "FAIL", str(exc))
    return GateResult("provenance", "PASS", "application provenance is valid")


def _validate_onboarding_inventory(
    payload: Mapping[str, object], config: ApplicationConfig
) -> None:
    allowed = {
        "schema",
        "plugin_id",
        "archive_sha256",
        "candidate_sha256",
        "content_tree_sha256",
        "members",
        "structural_compatibility",
        "local_corpus_compatibility",
    }
    if set(payload) - allowed or payload.get("plugin_id") != config.plugin_id:
        raise ProvenanceError("onboarding_inventory_identity_mismatch")
    for field in ("archive_sha256", "content_tree_sha256"):
        value = payload.get(field)
        if not isinstance(value, str) or re.fullmatch(r"[0-9a-f]{64}", value) is None:
            raise ProvenanceError("invalid_onboarding_inventory_digest")
    candidate_sha256 = payload.get("candidate_sha256")
    if candidate_sha256 is not None and (
        not isinstance(candidate_sha256, str)
        or re.fullmatch(r"[0-9a-f]{64}", candidate_sha256) is None
    ):
        raise ProvenanceError("invalid_onboarding_inventory_digest")
    raw_members = payload.get("members")
    if not isinstance(raw_members, list):
        raise ProvenanceError("invalid_onboarding_inventory_members")
    expected: list[dict[str, object]] = []
    for member in raw_members:
        if not isinstance(member, dict) or set(member) != {"path", "size", "sha256"}:
            raise ProvenanceError("invalid_onboarding_inventory_member")
        path_value = member.get("path")
        size = member.get("size")
        digest = member.get("sha256")
        if (
            not isinstance(path_value, str)
            or not path_value
            or not isinstance(size, int)
            or isinstance(size, bool)
            or size < 0
            or not isinstance(digest, str)
            or re.fullmatch(r"[0-9a-f]{64}", digest) is None
        ):
            raise ProvenanceError("invalid_onboarding_inventory_member")
        expected.append({"path": path_value, "size": size, "sha256": digest})
    imported = config.root / "imported-plugin"
    compatibility = payload.get("structural_compatibility")
    if compatibility is not None:
        required = {
            "schema", "archive_sha256", "metadata_sha256", "findings_sha256",
            "findings_count", "findings", "confirmed_by", "decision_recorded_at",
        }
        if not isinstance(compatibility, dict) or set(compatibility) != required:
            raise ProvenanceError("onboarding_structural_compatibility_invalid")
        if (compatibility["schema"] != "workbench-exact-structural-compatibility-v1"
            or compatibility["archive_sha256"] != payload["archive_sha256"]
            or not isinstance(compatibility["findings_count"], int)
            or isinstance(compatibility["findings_count"], bool)
            or compatibility["findings_count"] < 1
            or not isinstance(compatibility["confirmed_by"], str)
            or not compatibility["confirmed_by"]
            or not isinstance(compatibility["decision_recorded_at"], str)):
            raise ProvenanceError("onboarding_structural_compatibility_invalid")
        for field in ("metadata_sha256", "findings_sha256"):
            if not isinstance(compatibility[field], str) or re.fullmatch(r"[0-9a-f]{64}", compatibility[field]) is None:
                raise ProvenanceError("onboarding_structural_compatibility_invalid")
        findings = compatibility["findings"]
        observed_findings = [
            {"code": issue.code, "path": issue.path, "detail": issue.detail}
            for issue in plugin_authoring.validate_plugin_tree(imported)
        ]
        # Hardened path resolution can clear historical approved findings.
        # Preserve their digest-bound record and reject any new finding.
        if (not isinstance(findings, list)
            or len(findings) != compatibility["findings_count"]
            or any(item not in findings for item in observed_findings)
            or any(item["code"] != "path_binding_missing" for item in observed_findings)
            or sha256((json.dumps(findings, ensure_ascii=True, indent=2, sort_keys=True) + "\n").encode("ascii")).hexdigest() != compatibility["findings_sha256"]):
            raise ProvenanceError("onboarding_structural_compatibility_mismatch")
    observed = [
        {"path": item.path, "size": item.size, "sha256": item.sha256}
        for item in plugin_authoring.tree_manifest(imported)
    ]
    if expected != observed:
        raise ProvenanceError("onboarding_inventory_member_mismatch")
    if plugin_authoring.tree_sha256(imported) != payload["content_tree_sha256"]:
        raise ProvenanceError("onboarding_inventory_tree_mismatch")
    if "local_corpus_compatibility" in payload:
        from obvious_one_plugin_framework.plugin_onboarding import local_corpus

        corpus_paths = {
            f"{config.plugin_id}/{member['path']}" for member in observed
            if str(member["path"]).startswith("tools/corpus/")
        }
        record = payload["local_corpus_compatibility"]
        paths = record.get("bundled_local_paths") if isinstance(record, dict) else None
        if (
            config.plugin_id != local_corpus.PLUGIN_ID
            or payload["archive_sha256"] != local_corpus.ARCHIVE_SHA256
            or payload["content_tree_sha256"] != local_corpus.CONTENT_TREE_SHA256
            or not isinstance(paths, list)
            or len(paths) != 18
            or any(not isinstance(path, str) for path in paths)
            or set(paths) != corpus_paths
            or record != {
                "schema": local_corpus.SCHEMA,
                "review_sha256": local_corpus.REVIEW_SHA256,
                "archive_sha256": local_corpus.ARCHIVE_SHA256,
                "sidecar_sha256": local_corpus.SIDECAR_SHA256,
                "bundled_local_paths": paths,
            }
        ):
            raise ProvenanceError("onboarding_local_corpus_compatibility_mismatch")



def _openclaw_applicable(config: ApplicationConfig, repository: Path) -> bool:
    catalog_path = Path(repository) / "marketplaces" / "obvious-one.json"
    if not catalog_path.is_file():
        return True
    try:
        payload = _load_json(catalog_path)
    except VerificationConfigError:
        return True
    applications = payload.get("applications")
    if not isinstance(applications, list):
        return True
    expected = config.root.relative_to(Path(repository).resolve()).as_posix() + "/conversion.json"
    for entry in applications:
        if not isinstance(entry, dict) or entry.get("application_config") != expected:
            continue
        targets = entry.get("targets")
        openclaw = targets.get("openclaw") if isinstance(targets, dict) else None
        return not (
            isinstance(openclaw, dict)
            and openclaw.get("mode") == "not_applicable"
        )
    return True


def _hosted_deployment_gate(config: ApplicationConfig, context: RunContext) -> GateResult:
    contract_path = config.root / "hosted-openai" / "deployment.json"
    output = context.diagnostics / "applications" / config.application_id / "hosted-deployment"
    try:
        contract = load_hosted_deployment_contract(contract_path)
        build_hosted_deployment(contract, output)
        result = verify_hosted_deployment(contract, output)
    except HostedDeploymentError as exc:
        if exc.code in {
            "hosted_identity_required",
            "hosted_lineage_unresolved",
            "referenced_file_missing",
        }:
            return GateResult(
                "hosted-deployment",
                "NOT VERIFIED",
                f"required hosted input is not configured: {exc.code}",
            )
        return GateResult("hosted-deployment", "FAIL", exc.code)
    except OSError:
        return GateResult("hosted-deployment", "FAIL", "hosted artifact I/O failed")
    return GateResult(
        "hosted-deployment",
        "PASS",
        "complete hosted archive verified locally",
        data={
            "archive_sha256": result.archive_sha256,
            "artifact_sha256": result.artifact_sha256,
            "installation": result.installation_status,
            "marketplace": result.marketplace_status,
            "public_submission": result.publication_status,
            "upload": result.upload_status,
        },
    )


def _git_output(repository: Path, *arguments: str) -> str:
    completed = subprocess.run(
        ["git", "-C", str(repository), *arguments],
        text=True,
        encoding="utf-8",
        errors="replace",
        capture_output=True,
        shell=False,
        check=False,
    )
    if completed.returncode:
        raise VerificationConfigError(completed.stderr.strip() or "git command failed")
    return completed.stdout.strip()


def _approved_delta(
    name: str,
    report: dict[str, list[str]],
    approved: Mapping[str, object],
) -> bool:
    expected = approved.get(name)
    if not isinstance(expected, dict):
        return False
    normalized = {
        key: sorted(str(item) for item in expected.get(key, []))
        for key in _DIFFERENCE_KEYS
    }
    return report == normalized


def _marketplace_gate(
    config: ApplicationConfig,
    context: RunContext,
    expansion: ExpansionContext,
    codex_artifact: Path,
    openclaw_artifact: Path,
) -> GateResult:
    profile = config.verification.marketplace
    if profile is None:
        return GateResult("marketplace", "NOT APPLICABLE", "marketplace comparison is not configured")
    if context.marketplace is None:
        return GateResult("marketplace", "NOT VERIFIED", "marketplace was not supplied")
    marketplace = context.marketplace.resolve()
    if not marketplace.is_dir():
        return GateResult("marketplace", "FAIL", "marketplace directory does not exist")
    try:
        status = _git_output(marketplace, "status", "--short")
        if status:
            return GateResult("marketplace", "FAIL", "marketplace working tree is not clean")
        commit = _git_output(marketplace, "rev-parse", "HEAD")
        provenance = _load_json(context.provenance_override or config.source_inventory)
        recorded_commit = provenance.get("marketplace_commit")
        if recorded_commit is not None and recorded_commit != commit:
            return GateResult("marketplace", "FAIL", "marketplace commit differs from provenance")
        codex_path = expand_argv((profile.codex_path,), expansion)[0]
        openclaw_path = expand_argv((profile.openclaw_path,), expansion)[0]
        published_codex = resolve_within(marketplace, codex_path, field="marketplace.codex_path")
        published_openclaw = resolve_within(
            marketplace, openclaw_path, field="marketplace.openclaw_path"
        )
        codex_delta = compare_trees(codex_artifact, published_codex)
        openclaw_delta = compare_trees(
            openclaw_artifact, published_openclaw, {"CONTENT-MANIFEST.json"}
        )
        approved = _load_json(profile.approved_delta)
        if approved.get("marketplace_commit") != commit:
            return GateResult("marketplace", "FAIL", "approved delta belongs to another commit")
        data = {"commit": commit, "codex": codex_delta, "openclaw": openclaw_delta}
        if not _approved_delta("codex", codex_delta, approved):
            return GateResult("marketplace", "FAIL", "Codex marketplace delta is not approved", data=data)
        if not _approved_delta("openclaw", openclaw_delta, approved):
            return GateResult("marketplace", "FAIL", "OpenClaw marketplace delta is not approved", data=data)
        return GateResult(
            "marketplace",
            "PASS",
            "published artifacts match the approved boundary",
            data=data,
        )
    except VerificationConfigError as exc:
        return GateResult("marketplace", "FAIL", str(exc))


def _verify_existing_codex(
    config: ApplicationConfig,
    context: RunContext,
    artifact_relative: str,
) -> tuple[GateResult, Path]:
    marketplace = context.marketplace
    if marketplace is None:
        return _skipped("codex-build", "published marketplace was not supplied"), context.diagnostics
    if not marketplace.is_dir():
        return GateResult("codex-build", "FAIL", "marketplace directory does not exist"), marketplace
    try:
        if _git_output(marketplace, "status", "--short"):
            return GateResult("codex-build", "FAIL", "marketplace working tree is not clean"), marketplace
        artifact = resolve_within(marketplace, artifact_relative, field="codex artifact")
        if not artifact.is_dir():
            return GateResult("codex-build", "FAIL", "published Codex artifact is missing"), artifact
        plugin_authoring.tree_manifest(artifact)
        observed = _tree_identity(artifact)
        expected = config.verification.codex_build.expected_content_sha256
        if observed != expected:
            return GateResult("codex-build", "FAIL", "published Codex artifact digest differs"), artifact
        return GateResult("codex-build", "PASS", "published Codex artifact matches pinned bytes"), artifact
    except (VerificationConfigError, plugin_authoring.PluginAuthoringError, OSError) as exc:
        return GateResult("codex-build", "FAIL", str(exc)), marketplace


def run_application(config: ApplicationConfig, context: RunContext) -> ApplicationResult:
    """Run independent and dependency-ordered gates for one application."""

    application_diagnostics = context.diagnostics / "applications" / config.application_id
    application_diagnostics.mkdir(parents=True, exist_ok=True)
    logs = application_diagnostics / "logs"
    expansion = _expansion_context(config, context, application_diagnostics)
    gates: list[GateResult] = [_provenance_gate(config, context)]

    gates.append(
        _run_gate(
            context,
            "product-tests",
            [context.python, "-B", "-m", "unittest", "discover", "-s", str(config.verification.test_directory), "-v"],
            log_directory=logs,
        )
    )
    for command in config.verification.commands:
        environment = _base_environment(context.repository_root)
        for name in tuple(environment):
            if any(name.startswith(prefix) for prefix in command.clean_environment_prefixes):
                del environment[name]
        gates.append(
            _run_gate(
                context,
                command.command_id,
                expand_argv(command.argv, expansion),
                environment=environment,
                log_directory=logs,
            )
        )

    if (config.root / "hosted-openai" / "deployment.json").is_file():
        gates.append(_hosted_deployment_gate(config, context))

    codex_root = application_diagnostics / "codex-marketplace"
    artifact_relative = expand_argv((config.verification.codex_build.artifact_path,), expansion)[0]
    if config.verification.codex_build.mode == "verify_existing":
        codex_gate, codex_artifact = _verify_existing_codex(config, context, artifact_relative)
    else:
        codex_gate = _run_gate(
            context,
            "codex-build",
            expand_argv(config.verification.codex_build.argv, expansion),
            log_directory=logs,
        )
        codex_artifact = resolve_within(codex_root, artifact_relative, field="codex artifact")
    gates.append(codex_gate)

    openclaw_a = application_diagnostics / "openclaw-a" / config.plugin_id
    openclaw_b = application_diagnostics / "openclaw-b" / config.plugin_id
    openclaw_applicable = _openclaw_applicable(config, context.repository_root)
    build_gates: list[GateResult] = []
    if openclaw_applicable:
        for gate_id, output in (("openclaw-build-a", openclaw_a), ("openclaw-build-b", openclaw_b)):
            result = _run_gate(
                context,
                gate_id,
                [context.python, "-B", "-m", "obvious_one_plugin_framework.cli", "build-package", "--contract", str(config.distribution_contract), "--output", str(output), "--json"],
                log_directory=logs,
            )
            build_gates.append(result)
            gates.append(result)
        if build_gates[0].state == "PASS":
            verify_gate = _run_gate(
                context,
                "openclaw-verify",
                [context.python, "-B", "-m", "obvious_one_plugin_framework.cli", "verify", "--contract", str(config.distribution_contract), "--output", str(openclaw_a), "--json"],
                log_directory=logs,
            )
        else:
            verify_gate = _skipped("openclaw-verify", "openclaw-build-a failed")
    else:
        build_gates = [
            _not_applicable("openclaw-build-a", "catalog target is not applicable"),
            _not_applicable("openclaw-build-b", "catalog target is not applicable"),
        ]
        gates.extend(build_gates)
        verify_gate = _not_applicable(
            "openclaw-verify", "catalog target is not applicable"
        )
    gates.append(verify_gate)

    if openclaw_applicable and all(gate.state == "PASS" for gate in build_gates):
        differences = compare_trees(openclaw_a, openclaw_b)
        deterministic_gate = GateResult(
            "openclaw-determinism",
            "PASS" if not any(differences.values()) else "FAIL",
            "builds are byte-identical" if not any(differences.values()) else "builds differ",
            data={"differences": differences},
        )
    elif openclaw_applicable:
        deterministic_gate = _skipped("openclaw-determinism", "both OpenClaw builds must pass")
    else:
        deterministic_gate = _not_applicable(
            "openclaw-determinism", "catalog target is not applicable"
        )
    gates.append(deterministic_gate)

    prerequisites_pass = codex_gate.state == "PASS" and (
        not openclaw_applicable
        or (build_gates[0].state == "PASS" and verify_gate.state == "PASS")
    )
    if prerequisites_pass:
        gates.append(_marketplace_gate(config, context, expansion, codex_artifact, openclaw_a))
    elif config.verification.marketplace is None:
        gates.append(GateResult("marketplace", "NOT APPLICABLE", "marketplace comparison is not configured"))
    else:
        gates.append(_skipped("marketplace", "artifact prerequisites failed"))

    artifacts: dict[str, str] = {}
    if codex_gate.state == "PASS" and codex_artifact.is_dir():
        artifacts["codex"] = _display_path(codex_artifact, context.repository_root)
        artifacts["codex_content_sha256"] = _tree_identity(codex_artifact)
    if openclaw_applicable and build_gates[0].state == "PASS" and openclaw_a.is_dir():
        artifacts["openclaw"] = _display_path(openclaw_a, context.repository_root)
        artifacts["openclaw_content_sha256"] = _tree_identity(openclaw_a)

    return ApplicationResult(
        application_id=config.application_id,
        state=aggregate_state(gates),
        gates=tuple(gates),
        artifacts=artifacts,
    )


def write_report(
    context: RunContext,
    shared: Sequence[GateResult],
    applications: Sequence[ApplicationResult],
) -> VerificationReport:
    state = "FAIL" if aggregate_state(shared) == "FAIL" or any(
        application.state == "FAIL" for application in applications
    ) else "PASS"
    report_path = context.diagnostics / "report.json"
    report = VerificationReport(
        state=state,
        diagnostics=context.diagnostics,
        report_path=report_path,
        shared_gates=tuple(shared),
        applications=tuple(applications),
    )
    report_path.parent.mkdir(parents=True, exist_ok=True)
    report_path.write_text(
        json.dumps(report.to_dict(context.repository_root), ensure_ascii=False, indent=2, sort_keys=True) + "\n",
        encoding="utf-8",
    )
    return report


def verify(
    *,
    repository_root: Path,
    application_id: str | None = None,
    select_all: bool = False,
    marketplace: Path | None = None,
    provenance_override: Path | None = None,
    command_runner: CommandRunner = subprocess.run,
) -> VerificationReport:
    """Verify selected applications and return a combined local report."""

    repository = Path(repository_root).resolve()
    configs = discover_applications(repository)
    selected = select_applications(configs, application_id=application_id, select_all=select_all)
    if provenance_override is not None:
        if len(selected) != 1:
            raise VerificationConfigError("--provenance requires exactly one application")
        resolved_provenance = Path(provenance_override).resolve()
        if not resolved_provenance.is_relative_to(repository):
            raise VerificationConfigError("provenance: path escapes repository")
        provenance_override = resolved_provenance
    diagnostics = repository / ".tmp" / "verification" / _run_id()
    diagnostics.mkdir(parents=True, exist_ok=False)
    context = RunContext(
        repository_root=repository,
        diagnostics=diagnostics,
        python=sys.executable,
        marketplace=Path(marketplace).resolve() if marketplace is not None else None,
        provenance_override=provenance_override,
        command_runner=command_runner,
    )
    shared = run_shared_gates(context)
    if any(config.application_id in _HANDOFF_INTERFACE_APPLICATIONS for config in selected):
        shared.append(run_handoff_interoperability_gate(context))
    applications: list[ApplicationResult] = []
    if aggregate_state(shared) == "FAIL":
        for config in selected:
            applications.append(
                ApplicationResult(
                    application_id=config.application_id,
                    state="NOT VERIFIED",
                    gates=(_skipped("application-verification", "a shared verification gate failed"),),
                )
            )
    else:
        for config in selected:
            applications.append(run_application(config, context))
    return write_report(context, shared, applications)


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description=__doc__)
    selection = parser.add_mutually_exclusive_group()
    selection.add_argument("--all", action="store_true", help="verify all applications")
    selection.add_argument("--application", help="verify one application ID")
    parser.add_argument("--marketplace", type=Path)
    parser.add_argument("--provenance", type=Path)
    parser.add_argument("--list", action="store_true", help="list configured verification gates")
    return parser


def _list_gates(repository_root: Path) -> str:
    lines = [
        "shared: repository-layout extraction-boundary framework-tests application-config"
    ]
    for config in discover_applications(repository_root):
        gates = [
            "provenance",
            "product-tests",
            *(command.command_id for command in config.verification.commands),
            "codex-build",
            "openclaw-build-a",
            "openclaw-build-b",
            "openclaw-verify",
            "openclaw-determinism",
            "marketplace",
        ]
        if (config.root / "hosted-openai" / "deployment.json").is_file():
            gates.append("hosted-deployment")
        if config.application_id in _HANDOFF_INTERFACE_APPLICATIONS:
            gates.append("workbench-handoff-interoperability")
        lines.append(f"{config.application_id}: {' '.join(gates)}")
    return "\n".join(lines)


def main(arguments: Iterable[str] | None = None) -> int:
    options = build_parser().parse_args(arguments)
    if options.list:
        try:
            print(_list_gates(ROOT))
        except (OSError, VerificationConfigError) as exc:
            print(f"FAIL {exc}", file=sys.stderr)
            return 1
        return 0
    try:
        report = verify(
            repository_root=ROOT,
            application_id=options.application,
            select_all=options.all,
            marketplace=options.marketplace.resolve() if options.marketplace else None,
            provenance_override=options.provenance.resolve() if options.provenance else None,
        )
    except (OSError, VerificationConfigError) as exc:
        print(f"FAIL {exc}", file=sys.stderr)
        return 1
    print(f"{report.state} verification report: {report.report_path}")
    return 0 if report.state == "PASS" else 1


if __name__ == "__main__":
    raise SystemExit(main())
