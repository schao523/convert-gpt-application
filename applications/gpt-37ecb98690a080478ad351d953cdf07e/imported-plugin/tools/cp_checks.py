"""Read-only checks for the character-performance workflow."""
import argparse
from fractions import Fraction
from hashlib import file_digest, sha256
import json
from pathlib import Path
import sys

WORKFLOW = Path(__file__).resolve().parents[1] / "skills/character-performance-direction/references/E4_Vibe_Character_Performance_Director_Workflow_Blueprint_v0.2.json"
ROOT = Path(__file__).resolve().parents[1]


def check_source(data):
    original = data["original"]
    spoken = []
    issues = []
    cursor = 0
    for segment in data["segments"]:
        start, end = segment["start"], segment["end"]
        if type(start) is not int or type(end) is not int or start != cursor or not start < end <= len(original):
            return {}, ["INVALID_SEGMENT_COVERAGE"]
        if original[start:end] != segment["text"]:
            issues.append("SOURCE_TEXT_MISMATCH")
        if segment["kind"] == "spoken":
            spoken.append(original[start:end])
        elif segment["kind"] != "nonspoken":
            issues.append("INVALID_SEGMENT_KIND")
        cursor = end
    if cursor != len(original) or not spoken:
        issues.append("INCOMPLETE_OR_EMPTY_SPEECH")
    if data["cue_texts"] != spoken:
        issues.append("CUE_TEXT_OR_ORDER_MISMATCH")
    return {"source_sha256": sha256(original.encode()).hexdigest(), "spoken_spans": len(spoken)}, issues


def check_character(data):
    issues = []
    source, basis = data["source"], data["basis"]
    if source not in {"fictional", "authorized_photo", "existing_approved"}:
        issues.append("INVALID_CHARACTER_SOURCE")
    if not data["profile_id"] or not data["revision"] or not basis:
        issues.append("MISSING_PROFILE_OR_BASIS")
    if source != "fictional" and not data["source_evidence"]:
        issues.append("MISSING_SOURCE_EVIDENCE")
    if basis == "image":
        if not data["asset_id"] or not data["asset_available"]:
            issues.append("IMAGE_BASIS_UNAVAILABLE")
    elif basis != "text":
        issues.append("INVALID_VISUAL_BASIS")
    if data["approval"] != {key: data[key] for key in ("profile_id", "revision", "basis", "asset_id")}:
        issues.append("BASIS_APPROVAL_MISMATCH")
    if data["purpose"] not in data["allowed_purposes"]:
        issues.append("RIGHTS_SCOPE_UNVERIFIED")
    return {"profile_id": data["profile_id"], "basis": basis}, issues


def check_transition(data):
    workflow = json.loads(WORKFLOW.read_text(encoding="utf-8"))
    states = {row["id"]: row["transitions"] for row in workflow["states"]}
    scope, current, event, destination = (data[key] for key in ("scope", "state", "event", "destination"))
    issues = []
    if states.get(current, {}).get(event) != destination:
        issues.append("TRANSITION_OUTSIDE_BLUEPRINT")
    if scope not in {"full", "character-only", "review-only", "design-only"}:
        issues.append("UNKNOWN_SCOPE")
    local_entries = {"LOCAL_CHAR_INPUT": "character-only", "REVIEW_ONLY_INPUT": "review-only"}
    if scope in {"character-only", "review-only"}:
        pending = [entry for entry, entry_scope in local_entries.items() if entry_scope == scope]
        locally_reachable = {"START", "INTENT"}
        while pending:
            state = pending.pop()
            if state not in locally_reachable:
                locally_reachable.add(state)
                pending.extend(states[state].values())
        if current not in locally_reachable or destination not in locally_reachable:
            issues.append("LOCAL_SCOPE_TRANSITION_FORBIDDEN")
    if current == "INTENT" and destination in local_entries and scope != local_entries[destination]:
        issues.append("ENTRY_SCOPE_MISMATCH")
    if scope != "full" and destination in {"SAMPLE_ACTION", "FULL_ACTION", "END_ACCEPTED"}:
        issues.append("FULL_SCOPE_REQUIRED")
    gates = list(workflow["hitl_checkpoints"])
    approval_exits = {
        ("SOURCE_REVIEW", "exact_source_confirmed"): "SOURCE_REVIEW",
        ("CHAR_APPROVAL", "owner_approved_profile_and_visual_basis"): "CHAR_APPROVAL",
        ("LOCAL_CHAR_APPROVAL", "scope_character_only_done"): "LOCAL_CHAR_APPROVAL",
        ("PERF_APPROVAL", "owner_approved_intent"): "PERF_APPROVAL",
        ("TARGET_APPROVAL", "owner_accepts_target_compatible_or_explicit_revised_intent"): "TARGET_APPROVAL",
        ("SAMPLE_CHOICE", "sample_requested"): "SAMPLE_CHOICE",
        ("SAMPLE_CHOICE", "owner_explicitly_waives_sample"): "SAMPLE_CHOICE",
        ("SAMPLE_REVIEW", "owner_accepts_sample"): "SAMPLE_REVIEW",
        ("CHAR_ASSET_AUTH", "approved_exact_action"): "CHAR_ASSET_AUTH",
        ("LOCAL_CHAR_ASSET_AUTH", "approved_exact_action"): "LOCAL_CHAR_ASSET_AUTH",
    }
    gate_for_exit = approval_exits.get((current, event))
    required = [gate_for_exit] if gate_for_exit else []
    if destination == "SAMPLE_ACTION":
        required = [*gates[:5], "SAMPLE_AUTH"]
    elif destination == "FULL_ACTION":
        required = gates[:6]
    elif destination == "END_ACCEPTED":
        required = gates
    evidence = data["approvals"]
    for gate in required:
        expected_scope = data["bindings"].get(gate)
        if not expected_scope or evidence.get(gate) != expected_scope:
            issues.append(f"MISSING_OR_STALE_APPROVAL:{gate}")
    if destination in {"CHAR_ASSET_ACTION", "LOCAL_CHAR_ASSET_ACTION", "SAMPLE_ACTION", "FULL_ACTION"} and data["action_verified"] is not True:
        issues.append("ACTION_AUTHORIZATION_UNVERIFIED")
    if destination == "END_ACCEPTED" and data["full_result_verified"] is not True:
        issues.append("FULL_RESULT_UNVERIFIED")
    return {"destination": destination, "required_approvals": required}, issues


def check_dependencies(data):
    current = dict(data["current"])
    artifacts = data["derived"]
    states = {}
    for key, record in artifacts.items():
        if any(dep not in current and dep not in artifacts for dep in record["dependencies"]):
            states[key] = "STALE"
    pending = set(artifacts) - states.keys()
    while pending:
        ready = {key for key in pending if not (artifacts[key]["dependencies"].keys() & pending)}
        if not ready:
            return {"states": dict(sorted(states.items()))}, ["CYCLIC_OR_BLOCKED_DEPENDENCIES"]
        for key in sorted(ready):
            record = artifacts[key]
            valid = all(states.get(dep, "CURRENT") == "CURRENT" and current.get(dep) == revision
                        for dep, revision in record["dependencies"].items())
            states[key] = "CURRENT" if valid else "STALE"
            current[key] = record["revision"]
        pending -= ready
    return {"states": dict(sorted(states.items()))}, []


def check_package(data):
    required = data["required"]
    observed = data["observed"]
    missing = sorted(required.keys() - observed.keys())
    mismatched = sorted(key for key in required.keys() & observed.keys() if required[key] != observed[key])
    issues = (["MISSING_MEMBERS"] if missing else []) + (["MEMBER_DIGEST_MISMATCH"] if mismatched else [])
    if any(not isinstance(value, str) or len(value) != 64 or any(c not in "0123456789abcdef" for c in value)
           for manifest in (required, observed) for value in manifest.values()):
        issues.append("INVALID_MEMBER_DIGEST")
    if not data["canonical_revision"] or data["canonical_revision"] != data["package_revision"]:
        issues.append("CANONICAL_REVISION_MISMATCH")
    return {"missing": missing, "mismatched": mismatched}, issues


def check_target(data):
    from datetime import date

    as_of = date.fromisoformat(data["as_of"])
    classifications = {}
    issues = []
    for key, core in sorted(data["controls"].items()):
        row = data["evidence"].get(key)
        state = "UNKNOWN"
        if row and row["source"] and row["target"] == data["target"]:
            if date.fromisoformat(row["observed_on"]) <= as_of <= date.fromisoformat(row["valid_through"]):
                state = row["status"]
        if state not in {"SUPPORTED", "PARTIAL", "UNSUPPORTED", "UNKNOWN"}:
            state = "UNKNOWN"
        classifications[key] = state
        if state == "UNKNOWN":
            issues.append(f"TARGET_CAPABILITY_UNVERIFIED:{key}")
        elif core and state != "SUPPORTED":
            issues.append(f"CORE_CONTROL_UNSATISFIED:{key}")
    return {"classifications": classifications}, issues


def check_action(data):
    action, approval = data["action"], data["approval"]
    issues = []
    if not action["id"] or not action["revision"] or not action["target"] or action != approval:
        issues.append("EXACT_ACTION_APPROVAL_REQUIRED")
    if (action["quoted_minor"] < 0 or action["ceiling_minor"] < action["quoted_minor"]
            or not action["currency"] or action["count"] < 1):
        issues.append("BUDGET_OR_COUNT_OUTSIDE_APPROVAL")
    if data["blocked_assets"] or len(action["upload_ids"]) != len(set(action["upload_ids"])):
        issues.append("UPLOAD_SCOPE_UNVERIFIED")
    if action["retry"] and (data["prior_job_state"] not in {"FAILED", "CANCELLED"} or not data["prior_job_id"]):
        issues.append("PRIOR_JOB_UNRESOLVED")
    if not action["retry"] and data["prior_job_state"] not in {"NONE", "FAILED", "CANCELLED"}:
        issues.append("DUPLICATE_OR_UNKNOWN_JOB")
    return {"action_id": action["id"], "actual_spend_minor": data["actual_spend_minor"]}, issues


def check_media(data):
    import av

    relative = Path(data["path"])
    source = (Path.cwd() / relative).resolve()
    if relative.is_absolute() or not source.is_relative_to(Path.cwd().resolve()) or not source.is_file():
        return {}, ["LOCAL_MEDIA_UNAVAILABLE"]
    if source.stat().st_size > 2_000_000_000:
        return {}, ["MEDIA_TOO_LARGE_FOR_LOCAL_CHECK"]
    with source.open("rb") as file:
        identity = file_digest(file, "sha256").hexdigest()
        file.seek(0)
        with av.open(file, mode="r") as container:
            if not container.streams.video:
                return {}, ["NO_VIDEO_STREAM"]
            stream = container.streams.video[0]
            if stream.width * stream.height > 7680 * 4320:
                return {}, ["MEDIA_DIMENSIONS_EXCEED_LOCAL_CHECK"]
            count = sum(1 for _ in container.decode(video=0))
            width, height = stream.width, stream.height
            seconds = round(float(stream.duration * stream.time_base), 6) if stream.duration is not None else None
            sample_aspect = stream.sample_aspect_ratio or Fraction(1, 1)
            details = {"sha256": identity, "codec": stream.codec_context.name, "width": width, "height": height,
                       "aspect_ratio": str(Fraction(width, height) * sample_aspect) if width and height else None,
                       "duration_seconds": seconds, "decoded_frames": count, "audio_present": bool(container.streams.audio)}
    issues = []
    if not count or not seconds or not width or not height:
        issues.append("PLAYBACK_OR_METADATA_UNVERIFIED")
    if (data["expected_sha256"] != identity or not data["expected_result_revision"]
            or data["observed_result_revision"] != data["expected_result_revision"]):
        issues.append("RESULT_LINKAGE_UNVERIFIED")
    return details, issues


OPERATIONS = {
    "exact-source": check_source, "character-basis": check_character, "stage-transition": check_transition,
    "dependency-staleness": check_dependencies, "portable-package": check_package, "target-adaptation": check_target,
    "action-authorization": check_action, "media-evidence": check_media,
}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("operation", choices=sorted(OPERATIONS))
    operation = parser.parse_args().operation
    try:
        data = json.loads(sys.stdin.read(4_000_001))
        details, issues = OPERATIONS[operation](data)
    except (ValueError, TypeError, KeyError, AttributeError, ArithmeticError):
        details, issues = {}, ["INVALID_INPUT_OR_MEDIA"]
    except (ImportError, OSError):
        details, issues = {}, ["LOCAL_DEPENDENCY_OR_READ_UNAVAILABLE"]
    print(json.dumps({"operation": operation, "status": "HOLD" if issues else "PASS",
                      "issues": sorted(set(issues)), "details": details}, ensure_ascii=True, sort_keys=True))


if __name__ == "__main__":
    main()
