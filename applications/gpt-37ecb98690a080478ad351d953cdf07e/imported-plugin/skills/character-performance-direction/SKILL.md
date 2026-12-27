---
name: character-performance-direction
description: Guide single-character performance, standalone character design, and scoped audiovisual review with exact script, approvals, portable handoff, and evidence.
---

# Character performance direction

Use the current [SPEC-CP](references/E4_Vibe_Character_Performance_Director_Delta_Plugin_Design_Specification_v0.2.md) and [WF-CP01](references/E4_Vibe_Character_Performance_Director_Workflow_Blueprint_v0.2.json) to route and revalidate every stage. Read the applicable [E3 module and interaction contracts](references/E3_Vibe_Character_Performance_Director_Delta_Behavioral_Design_v0.1.md) and apply the v0.2 amendments from SPEC-CP. Use the project's existing canonical state and approved revisions for an existing story. Run standalone performance, character-only, or review-only within the scope selected at intake.

Record the current state, scope, source and dependency revisions, approvals and evidence before proposing a transition. Require exact spoken text and order for the performance route, distinct from cues, pronunciation notes and subtitles. Ask for an exact visual-basis approval and then a performance revision approval. Carry the provider-neutral canonical and portable assets into L1 before deriving target L2 from current capability evidence. Keep artwork, sample, full production, upload, cost, retry, final acceptance and publication decisions independently scoped. A partial route cannot authorize full production. An unknown job status calls for evidence before any retry. Review actual audiovisual results and record limits and the owner decision separately.

## Required knowledge consultation

1. Read the relevant [Usage Map](references/E4_Vibe_Character_Performance_Director_Reference_Material_Evaluation_Usage_Map_v0.2.md) rows before the decision. From WF-CP01 take the current state's knowledge groups. In the [consultation bindings](references/consultation-bindings.json), evaluate each row's trigger against the current task, including K-STATE for actual state or provenance decisions. Read each triggered source; skip sources whose conditions do not apply.
2. Resolve the stable material ID to its exact installed plugin-root path in the bindings. Use that source's actual bytes and the indicated section before making the decision. If another Skill performs the read, require its access and application record for the same material, revision and decision. A filename, index entry, legacy alias or hash alone cannot establish consultation.
3. Record the workflow state and decision, group and material ID, source version or digest, actual file access and section or point used, concrete effect on this work, limits or conflicts, and what change would require a reread. Reuse a record only for the same applicable material version, decision and current dependencies. Revalidate on relevant scope, asset, canonical, reference or target changes and on resume.
4. Apply the exact P-series constraints and use the triggered C/CP guidance to inform concrete creative and review choices. Keep spoken text, captions and nonspoken cues separate; C07 examples and legacy aliases do not become source text. For C01/C06 Level 5 conflict, follow the approved visual rhythm and preserve approved silence and intelligible exact speech. Keep provider capability evidence and actual media review independent of reference guidance.
5. If a required source is missing, mismatched or unreadable, or there is no evidence of applying it, record REFERENCE_CONSULTATION_UNVERIFIED for that material and hold the dependent claim, action or completion. Continue safe independent work. Keep RM-S and RM-W references with their existing story and professional-screenwriting owners; use their original triggers for those routes.

## Approved runtime references

- [RM-CP01](references/E4.1_Knowledge_A_Character_Design_Visual_Continuity_v0.1.md)
- [RM-CP02](references/E4.1_Knowledge_B_Semantic_Speech_Expressive_Performance_v0.1.md)
- [RM-CP03](references/E4.1_Knowledge_C_Audiovisual_Performance_Quality_Review_v0.1.md)
- [WF-CP01](references/E4_Vibe_Character_Performance_Director_Workflow_Blueprint_v0.2.json)
- [Usage Map](references/E4_Vibe_Character_Performance_Director_Reference_Material_Evaluation_Usage_Map_v0.2.md)
- [SPEC-CP](references/E4_Vibe_Character_Performance_Director_Delta_Plugin_Design_Specification_v0.2.md)
- [E3 module and interaction contracts](references/E3_Vibe_Character_Performance_Director_Delta_Behavioral_Design_v0.1.md)

## Local deterministic checks

When the installed runtime can run local Python, select the registered tool ID below and
invoke its command through `tools/cp_checks.py` with direct argv and one JSON object on
stdin. Use only current task records and authorized files.

| Registered tool ID | Command argument |
| --- | --- |
| `cp-exact-source` | `exact-source` |
| `cp-character-basis` | `character-basis` |
| `cp-stage-transition` | `stage-transition` |
| `cp-dependency-staleness` | `dependency-staleness` |
| `cp-portable-package` | `portable-package` |
| `cp-target-adaptation` | `target-adaptation` |
| `cp-action-authorization` | `action-authorization` |
| `cp-media-evidence` | `media-evidence` |

Validate the structured result and inspect the operation, status, issues and details.
Record a HOLD against the affected action or claim while continuing independent safe
work. For a transition use the exact current scope, workflow event, and owner-approved
revision and action bindings revalidated from the conversation and saved project state.
A command result does not create an approval. Use local relative paths for objective
media checks and match an independently recorded result digest and revision. Decode
evidence supports the technical review. Human review owns the audiovisual judgment.
