"""Intake for the exact Church Ministry Desktop archive."""

from dataclasses import asdict
from hashlib import sha256
from pathlib import Path
from types import MappingProxyType
import tempfile

from .. import plugin_authoring
from .contract import OnboardingError, PackageMember, _load_json, _members
from .inspection import (
    OnboardingInspection, _EVIDENCE_LAYERS, _canonical_bytes,
    _legacy_manifest_identity, _member_tuple, _scan_public_content,
)

SCHEMA = "workbench-canonical-desktop-adoption-v1"
PLUGIN_ID = "gpt-0564fa930f0f456ee4f9de0156eb9f07"
VERSION = "1.0.0"
AUTHOR = "Shen-Chang Chao"
ARCHIVE_SHA256 = "eab58a24d62f12140416ad32f7d6c815a23ff7ca976354a9e114f1a794eaa36d"
PDFS = {
    "skills/instructions/references/AI 工具套餐體系.pdf":
        "0af0e096925e1dc72f2e4bb44b44acc65512579e0c557295c9d9d83fb656745a",
    "skills/instructions/references/AI 工具套餐體系總覽清單.pdf":
        "df22693b74311346ef6e99c96c1a2143105c32dcfd83a6dd189f089606e075a8",
}


def rights_record() -> dict[str, object]:
    return {
        "owner": AUTHOR, "scope": "OBVIOUS_ONE_CODEX_RELEASE_ONLY",
        "mit_applies": False, "pdf_sha256": dict(PDFS),
    }


def notice_bytes() -> bytes:
    lines = [
        "# Third-Party Notices", "",
        "Shen-Chang Chao permits redistribution of these two PDFs with Church",
        "Ministry Prompt Designer 1.0.0 on the Obvious One Codex marketplace.",
        "The accompanying MIT license applies to covered plugin material and",
        "does not apply to these PDFs.", "",
    ]
    lines.extend(f"- {path} (SHA-256 {digest})" for path, digest in sorted(PDFS.items()))
    return ("\n".join(lines) + "\n").encode("utf-8")


def _error(code: str, detail: str = "", *, blocked: bool = False) -> OnboardingError:
    return OnboardingError(
        f"onboarding.desktop_adoption.{code}", "BLOCKED" if blocked else "FAIL", detail
    )


def inspect_desktop_adoption(archive: Path, adoption_path: Path) -> OnboardingInspection:
    record = dict(_load_json(adoption_path, "onboarding.desktop_adoption"))
    approval = record.pop("approval", None)
    expected = {
        "schema": SCHEMA, "plugin_id": PLUGIN_ID, "version": VERSION, "author": AUTHOR,
        "archive_sha256": ARCHIVE_SHA256, "executable_files": [], "dependency_files": [],
        "rights": rights_record(),
    }
    if set(record) != set(expected) | {"members"} or any(
        record[key] != value for key, value in expected.items()
    ):
        raise _error("record_invalid")
    identity_digest = sha256(_canonical_bytes(record)).hexdigest()
    if approval != {"confirmed_by": AUTHOR, "record_sha256": identity_digest, "decision": "APPROVED"}:
        raise _error("approval_required", blocked=True)
    members = _members(record["members"], "onboarding.desktop_adoption", "members", PackageMember)
    paths = {member.path: member.sha256 for member in members}
    if len(members) != 15 or len(paths) != 15 or any(
        paths.get(path) != digest for path, digest in PDFS.items()
    ):
        raise _error("inventory_invalid")
    if paths.keys() & {
        "LICENSE", "THIRD_PARTY_NOTICES.md", "CONTENT-MANIFEST.json",
        "content-manifest.json", "PLUGIN-BUILDER-MANIFEST.json", "package-metadata.json",
        "WORKBENCH-REPAIR-MANIFEST.json", "docs/candidate-content-manifest.json",
        "docs/verification-report.json",
    }:
        raise _error("competing_authority_or_overlay")

    expected_members = tuple(map(_member_tuple, members))
    try:
        inventory = plugin_authoring.inventory_archive(archive)
        if inventory.archive_sha256 != ARCHIVE_SHA256:
            raise _error("archive_sha256_mismatch")
        if tuple(map(_member_tuple, inventory.members)) != expected_members:
            raise _error("inventory_mismatch")
        with tempfile.TemporaryDirectory(prefix="church-desktop-adoption-") as temporary:
            root = Path(temporary) / "source"
            plugin_authoring.extract_archive(archive, root)
            if plugin_authoring.locate_plugin_archive_root(root).profile != "LEGACY_FLAT":
                raise _error("envelope_invalid")
            candidate_members = plugin_authoring.tree_manifest(root)
            if tuple(map(_member_tuple, candidate_members)) != expected_members:
                raise _error("extracted_inventory_mismatch")
            if any(_scan_public_content(root)):
                raise _error("undeclared_runtime_content")
            issues = plugin_authoring.validate_plugin_tree(root)
            if issues:
                raise _error(
                    "structural_findings",
                    " | ".join(f"{issue.code}:{issue.path}:{issue.detail}" for issue in issues),
                    blocked=True,
                )
            identity = _legacy_manifest_identity(root)
            if (identity["plugin_id"], identity["version"], identity["author"],
                    identity["developer_name"]) != (PLUGIN_ID, VERSION, AUTHOR, AUTHOR):
                raise _error("manifest_identity_mismatch")
            tree_digest = plugin_authoring.tree_sha256(root)
    except plugin_authoring.PluginAuthoringError as exc:
        raise _error("unsafe_archive_or_tree", exc.code) from exc

    empty = MappingProxyType({})
    return OnboardingInspection(
        schema="plugin-onboarding-inspection-v1", plugin_id=PLUGIN_ID, version=VERSION,
        package_state="STATICALLY VERIFIED", archive_sha256=ARCHIVE_SHA256,
        candidate_sha256=None, verification_sha256=None, content_tree_sha256=tree_digest,
        member_manifest_sha256=sha256(_canonical_bytes([asdict(m) for m in members])).hexdigest(),
        members=members, candidate_members=candidate_members,
        manifest_profile="PORTABLE_WITH_OPENAI_COMPATIBILITY", manifest_identity=MappingProxyType(identity),
        preflight_evidence=empty, preflight_evidence_sha256=sha256(_canonical_bytes({})).hexdigest(),
        command_evidence=(), fallback_activations=(), producer_evidence_states=empty,
        tool_bindings=(), tool_contracts_sha256=sha256(_canonical_bytes([])).hexdigest(),
        tool_contracts=(), offline_validator_files=(), mcp_files=(), dependency_files=(),
        executable_files=(), executed_files=(), runtime_realization_state="NOT VERIFIED",
        capabilities_sha256=None, realizations_sha256=None, adapter_registry_sha256=None,
        generated_runtime_configuration_sha256=None, runtime_realizations=(),
        evidence_states=MappingProxyType(dict.fromkeys(_EVIDENCE_LAYERS, "NOT VERIFIED")),
        evidence_bundle_state="NOT VERIFIED", input_profile=SCHEMA, producer_claims=empty,
        adoption_identity_sha256=identity_digest,
    )
