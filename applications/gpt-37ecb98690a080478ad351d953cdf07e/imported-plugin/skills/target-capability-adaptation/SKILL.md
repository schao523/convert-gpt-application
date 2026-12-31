---
name: target-capability-adaptation
description: Resolve current production-target capabilities and derive target-aware L2 exports without modifying the canonical Vibe StorySpirit project. Use for Runway, Pika, Veo, Kaiber, or other target-specific export, compatibility, degradation, or provider comparison requests.
---

# Target Capability & Adaptation

Operate only after the canonical Director Project / Production Specification exists. Target adaptation creates a **derived** artifact; it never becomes canonical merely because it is provider-ready.

## Capability-oriented adapter
Resolve requirements by capability class (image/video input, reference conditioning, camera controls, duration, audio, seed/consistency, edit/extend, resolution/aspect ratio, etc.) before applying provider-specific syntax. Avoid hard-coded provider assumptions.

## Required consultation and current evidence
Read RM-P03 for every target capability/adaptation/compatibility decision. Use RM-P01 when mapping canonical production intent and RM-P05 for provenance/state. Static packaged references are **not** current provider capability evidence. When target-specific facts matter, use an available current authoritative/provider/runtime source. If current evidence cannot be established, return `TARGET_CAPABILITY_UNVERIFIED` and avoid fabricated transformations.

Classify each material requirement as `FULLY_SUPPORTED`, `PARTIALLY_SUPPORTED`, or `UNSUPPORTED`. If degradation materially changes approved intent, explain the consequence and wait for user choice. Preserve target-export provenance.

When executable runtime is available, use the bundled compatibility/provenance helpers for deterministic classification plumbing after capability evidence has been established.

## Requirement ownership
REQ-008, REQ-011, REQ-012, REQ-013, REQ-018, REQ-021, REQ-022, REQ-023, REQ-024, REQ-025, REQ-026, REQ-027, REQ-028


## Runtime-resolvable professional reference bindings
- `RM-P01` → `references/RM-P01_canonical_production_specification_standard.md`
- `RM-P03` → `references/RM-P03_target_capability_adaptation_standard.md`
- `RM-P05` → `references/RM-P05_project_state_asset_provenance_standard.md`

Before making a claim governed by any required professional reference above, consult the exact bound file. If a required file cannot be accessed or its operational semantics cannot be consulted, surface `REFERENCE_CONSULTATION_UNVERIFIED`, identify the affected reference ID, preserve safe non-reference-dependent work, and do not claim reference-grounded conformance.

## Exact local reference paths
- [RM-P01](references/RM-P01_canonical_production_specification_standard.md): read for canonical scene/production semantics, including professional P8 bridge; consult without forcing L1 export. Record actual access and task-specific application; if a required read fails, report `REFERENCE_CONSULTATION_UNVERIFIED` and block only its dependent claim.
- [RM-P03](references/RM-P03_target_capability_adaptation_standard.md): read for L2/L3 target capability, adaptation or degradation judgment; verify current provider evidence separately. Record actual access and task-specific application; if a required read fails, report `REFERENCE_CONSULTATION_UNVERIFIED` and block only its dependent claim.
- [RM-P05](references/RM-P05_project_state_asset_provenance_standard.md): read for approval, provenance, canonical revision, dependency staleness or professional P7/P8. Record actual access and task-specific application; if a required read fails, report `REFERENCE_CONSULTATION_UNVERIFIED` and block only its dependent claim.

## CP-03 target adaptation

For the requested target derive an L2 schedule from the approved L1 only with current capability evidence. Record requested/effective boundaries, source clock, supported layouts and loss or unknowns. For CFR use the first allowed output frame boundary at or after the requested visual point; for VFR use observed presentation points. Schedule conflicts or unsupported layouts require a new PLAN decision or an unchanged L1 handoff. Keep original audio and person insertions on the same master clock. Honor an explicit CapCut Desktop request without switching to a browser. Use `dual-cp-target-handoff` (`target-handoff`) via `tools/dual_cp_checks.py`, send JSON and consume the returned evidence and limitations here. Target validation does not authorize external action.

## Receipts for DUAL-CP decisions

Consult the plugin-root DUAL-CP behavior registry at `skills/character-performance-direction/references/dual-cp/knowledge-behavior-registry.json` and installed material owners and paths at `skills/character-performance-direction/references/dual-cp/installed-material-index.json` before a triggered DUAL-CP decision. When deriving a target export, resolve the actual CP-IM05 or CP3-handoff/execute state. Evaluate K-TARGET, K-DUAL-ADAPT, K-AV-PLAN, K-CP3-DUAL-LAYOUT and K-MM-TARGET only as placed for that state. Use observed target capabilities separately from the professional reference. Filter the registry by the actual workflow, state, logical module and decision. For each applicable use, read its exact installed material at the listed path, or obtain the listed material owner’s actual read-and-application record. Check the source digest, section, trigger, use ID, concrete effect and limits. If an earlier receipt concerns another decision, a different use, or stale dependencies, consult again for the newly affected decision. Return a same-decision receipt to character-performance-direction. If a required read or its application evidence is unavailable, record REFERENCE_CONSULTATION_UNVERIFIED and hold only the dependent decision or claim. Do not require files whose conditions are not triggered.

## Structured production-state route

When using registered local execution, select `production-state-state-check` (`state-check`), `production-state-asset-check` (`asset-check`), `production-state-compatibility` (`compatibility`), `production-state-package-check` (`package-check`), `production-state-provenance` (`provenance`), `production-state-execution-state` (`execution-state`). Invoke `tools/production_state_json.py` with the selected operation, provide one JSON request, and consume the original production engine result here. Keep the existing direct CLI path for older callers. The bridge validates data and performs no production action.
