"""Owner-approved exception for the exact bundled CBC local corpus."""

from dataclasses import dataclass
from hashlib import sha256
import json
from pathlib import Path

from .contract import OnboardingError, PackageMember, _load_json

SCHEMA = "workbench-exact-local-corpus-v1"
PLUGIN_ID = "cool-biblical-counselor"
VERSION = "0.1.2"
REVIEW_SHA256 = "59af0eef5442a3adfdf32a2834a4a15e0d95834129354639519dfa32df826bd7"
ARCHIVE_SHA256 = "af5268223759414f69f2510591fa87ba5370db8efc9a751063b4982501926049"
SIDECAR_SHA256 = "dc5abf80703599966a1d05fb3ea633c4dfbb98b75e0b768fd5cb31097c3e3577"
CONTENT_TREE_SHA256 = "f70815b0f23c59b7062e74b81c4df97476566df7ba34e41d31401693c36e998a"


def _error(code: str, status: str = "FAIL") -> OnboardingError:
    return OnboardingError(f"onboarding.local_corpus.{code}", status)


@dataclass(frozen=True)
class LocalCorpusApproval:
    corpus_members: tuple[PackageMember, ...]
    supporting_members: tuple[PackageMember, ...]

    def evidence(self) -> dict[str, object]:
        return {
            "schema": SCHEMA,
            "review_sha256": REVIEW_SHA256,
            "archive_sha256": ARCHIVE_SHA256,
            "sidecar_sha256": SIDECAR_SHA256,
            "bundled_local_paths": [member.path for member in self.corpus_members],
        }


def load_local_corpus_approval(path: Path, sidecar: Path) -> LocalCorpusApproval:
    record = _load_json(path, "onboarding.local_corpus")
    if set(record) != {"schema", "review", "approval"} or record["schema"] != SCHEMA:
        raise _error("invalid_record")
    review = record["review"]
    canonical_review = (
        json.dumps(review, ensure_ascii=True, sort_keys=True, indent=2) + "\n"
    ).encode("ascii")
    if sha256(canonical_review).hexdigest() != REVIEW_SHA256:
        raise _error("review_identity_mismatch")
    if record["approval"] != {
        "confirmed_by": "Shen-Chang Chao",
        "decision": "APPROVED",
        "review_sha256": REVIEW_SHA256,
    }:
        raise _error("approval_required", "BLOCKED")
    if sha256(sidecar.read_bytes()).hexdigest() != SIDECAR_SHA256:
        raise _error("sidecar_identity_mismatch")

    def member(item: dict) -> PackageMember:
        return PackageMember(f"{PLUGIN_ID}/{item['path']}", item["size"], item["sha256"])

    return LocalCorpusApproval(
        corpus_members=tuple(
            member(item) for item in (*review["local_sources"], review["inventory_document"])
        ),
        supporting_members=tuple(
            member(review[key]) for key in ("reader", "source_manifest", "notice")
        ),
    )
