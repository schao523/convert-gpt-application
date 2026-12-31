---
name: production-spec-packaging
description: Convert an approved Director Project into a provider-neutral canonical Production Specification, plan assets/dependencies, and generate or validate a portable L1 production package. Use for production readiness, /export_package, canonical specs, asset planning, or package completeness.
---

# Production Specification & Packaging

Only create a canonical Production Specification from an identifiable approved Director Project. The specification is provider-neutral and records scene intent, continuity, assets, visual/camera/performance/audio requirements, constraints, acceptance intent, and provenance without choosing a provider.

## Required consultation
- Canonical Production Specification and asset planning: read RM-P01 and RM-P05.
- L1 portable production package: read RM-P02 and RM-P05.
- Consult RM-C08 or other creative references only when preserving an approved creative parameter requires it.

## L1 behavior
`/export_package` defaults to L1: produce a human-readable package plus machine-readable structured artifacts when file creation is available. L1 must not require provider APIs, credentials, or target selection. Validate completeness against RM-P02. Preserve canonical source/version identifiers in every derived package.

## Deterministic helper
When executable runtime is available, use the bundled engine for asset, package-completeness, staleness, and provenance checks. Otherwise report those runtime checks as NOT VERIFIED; do not invent a pass.

## Requirement ownership
REQ-005, REQ-006, REQ-007, REQ-011, REQ-014, REQ-015, REQ-018, REQ-021, REQ-022, REQ-023, REQ-024, REQ-025, REQ-027


## Runtime-resolvable professional reference bindings
- `RM-P01` → `references/RM-P01_canonical_production_specification_standard.md`
- `RM-P02` → `references/RM-P02_portable_production_package_standard.md`
- `RM-P05` → `references/RM-P05_project_state_asset_provenance_standard.md`

Before making a claim governed by any required professional reference above, consult the exact bound file. If a required file cannot be accessed or its operational semantics cannot be consulted, surface `REFERENCE_CONSULTATION_UNVERIFIED`, identify the affected reference ID, preserve safe non-reference-dependent work, and do not claim reference-grounded conformance.

## Exact local reference paths
- [RM-C08](references/RM-C08_visual_style_options_reference.md): read for visual style recommendation, change or approved-style preservation. Record actual access and task-specific application; if a required read fails, report `REFERENCE_CONSULTATION_UNVERIFIED` and block only its dependent claim.
- [RM-P01](references/RM-P01_canonical_production_specification_standard.md): read for canonical scene/production semantics, including professional P8 bridge; consult without forcing L1 export. Record actual access and task-specific application; if a required read fails, report `REFERENCE_CONSULTATION_UNVERIFIED` and block only its dependent claim.
- [RM-P02](references/RM-P02_portable_production_package_standard.md): read for L1 portable production package creation or completeness judgment. Record actual access and task-specific application; if a required read fails, report `REFERENCE_CONSULTATION_UNVERIFIED` and block only its dependent claim.
- [RM-P05](references/RM-P05_project_state_asset_provenance_standard.md): read for approval, provenance, canonical revision, dependency staleness or professional P7/P8. Record actual access and task-specific application; if a required read fails, report `REFERENCE_CONSULTATION_UNVERIFIED` and block only its dependent claim.

## CP-03 portable package

On an exact approved CP-03 PLAN, export an L1 package linked to the current EditHandoff, master digest/revision, common presentation clock, actual timeline, asset IDs/rights/evidence, approved schedule and required or unknown facts. Include one continuous source audio mapping, PERSON fill, and the exact end of master. Keep provider-specific derivations out of the canonical schedule. Use `dual-cp-target-handoff` (`target-handoff`) with `tools/dual_cp_checks.py`, send the current canonical schedule as JSON and consume the result here. Record only a handoff when L3 is unavailable. Obtain applicable consultation and limitations from the originating Skill.

## Receipts for DUAL-CP decisions

Consult the plugin-root DUAL-CP behavior registry at `skills/character-performance-direction/references/dual-cp/knowledge-behavior-registry.json` and installed material owners and paths at `skills/character-performance-direction/references/dual-cp/installed-material-index.json` before a triggered DUAL-CP decision. When building the package, resolve the actual CP-IM04 or CP3-handoff/execute state. Check the applicable K-L1, K-DUAL-ADAPT or K-AV-PLAN triggers, including a new timing or cue decision made here. Filter the registry by the actual workflow, state, logical module and decision. For each applicable use, read its exact installed material at the listed path, or obtain the listed material owner’s actual read-and-application record. Check the source digest, section, trigger, use ID, concrete effect and limits. If an earlier receipt concerns another decision, a different use, or stale dependencies, consult again for the newly affected decision. Return a same-decision receipt to character-performance-direction. If a required read or its application evidence is unavailable, record REFERENCE_CONSULTATION_UNVERIFIED and hold only the dependent decision or claim. Do not require files whose conditions are not triggered.

## Structured production-state route

When using registered local execution, select `production-state-state-check` (`state-check`), `production-state-asset-check` (`asset-check`), `production-state-compatibility` (`compatibility`), `production-state-package-check` (`package-check`), `production-state-provenance` (`provenance`), `production-state-execution-state` (`execution-state`). Invoke `tools/production_state_json.py` with the selected operation, provide one JSON request, and consume the original production engine result here. Keep the existing direct CLI path for older callers. The bridge validates data and performs no production action.
