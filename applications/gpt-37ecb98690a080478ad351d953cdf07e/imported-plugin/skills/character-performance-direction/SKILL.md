---
name: character-performance-direction
description: Guide single and dual character performance, optional CP-03 visual composition, scoped review, and evidence-based approvals.
---

# Character performance direction

For unaffected single-person and scoped work, use the original [SPEC-CP](references/E4_Vibe_Character_Performance_Director_Delta_Plugin_Design_Specification_v0.2.md) and [WF-CP01](references/E4_Vibe_Character_Performance_Director_Workflow_Blueprint_v0.2.json) to route and revalidate every stage. Read the applicable [E3 module and interaction contracts](references/E3_Vibe_Character_Performance_Director_Delta_Behavioral_Design_v0.1.md) and apply the v0.2 amendments from SPEC-CP. Use the project's existing canonical state and approved revisions for an existing story. Run standalone performance, character-only, or review-only within the scope selected at intake.

Record the current state, scope, source and dependency revisions, approvals and evidence before proposing a transition. Require exact spoken text and order for the performance route, distinct from cues, pronunciation notes and subtitles. Ask for an exact visual-basis approval and then a performance revision approval. Carry the provider-neutral canonical and portable assets into L1 before deriving target L2 from current capability evidence. Keep artwork, sample, full production, upload, cost, retry, final acceptance and publication decisions independently scoped. A partial route cannot authorize full production. An unknown job status calls for evidence before any retry. Review actual audiovisual results and record limits and the owner decision separately.

## Inherited knowledge consultation for unaffected work

For DUAL-CP, resolve active state and module with the newer graphs and registry above. The inherited use obligations in these materials still apply as indexed there. Use the original WF-CP01 below for unaffected historical and scoped work.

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

## DUAL-CP workflow and consultation

Use [shared WF-CP01](references/dual-cp/wf-cp01.json) for the updated full-performance route and [WF-CP03](references/dual-cp/wf-cp03.json) for optional composition. The original CP materials remain authoritative for unaffected single-person and scoped work. Keep scope and mode separate. Resolve SINGLE from an explicit choice or a recorded read-only legacy projection. Ask for a mode if full performance is ambiguous. DUAL requires exactly two stable speaker IDs, distinct role and visual/voice/expression bases, ordered exact approved source spans with planned times, and a listener cue for the other role. Preserve known nonspoken cues separate from text. Confirm each existing G1–G7 decision against its exact current subject. At the existing G1 source confirmation, explicitly confirm the utterance ID → speaker ID assignments and exact source revision/SHA-256 with the Owner; retain these in a separate immutable approval snapshot, alongside the original source spans and real approval receipt. This is a clarification of G1, not a new gate. Never reconstruct the approved mapping or its current approval revision from candidate turns (including after resume). Supply the saved mapping, current source revision and current assignment approval revision to the speaker-turns check for DUAL; on missing/stale records request confirmation or re-confirmation and hold the dependent validation/action. Before approval, DUAL planning remains a draft; do not label its turn check PASS. A-A-B-B is valid if it matches the approved IDs; no enforced speaker alternation. The SINGLE input/legacy route remains unchanged. Before G7 inspect actual turns, exact speech, each visible active speaker's lip sync and the visible listener's response. End a pure performance at END_ACCEPTED. Open a distinct CP-03 task only on explicit selection.

For CP-03, distinguish a current native accepted master from a bounded import. For an import record authorization, source availability, mode, media identity, actual quality and known fidelity limits. Do not infer G1–G7 for an import. Use actual audiovisual observation to prepare utterance alignment, then obtain the owner's confirmation on the exact timeline. Keep plan/ASR estimates separate and retain null for unknown actual starts/ends. Require SOURCE_READY, PLAN, EXEC and FINAL on their current revisions. For visual design propose scripture slides, illustrations or photographs only with exact asset identity and rights. Confirm scripture wording, translation and page order. Attach each insertion to an actual confirmed utterance or timed segment. Check readability, visual context, placement and protected faces, subtitles and important text before confirming the full schedule. Use PERSON, FULLSCREEN_ASSET, PIP_ASSET_MAIN or PIP_PERSON_MAIN, retaining original audio and the same source clock in every layout. Resolve any gap, overlap, cut or geometry issue before accepting the dependent proposal.

For the new responsibilities resolve the current workflow and state in its approved graph. Use the [behavior registry](references/dual-cp/knowledge-behavior-registry.json) to determine the responsible logical module and each use ID's original trigger and requiredness. Look up the exact installed path and digest in the [material index](references/dual-cp/installed-material-index.json). Read the applicable source section before deciding and record the use ID, workflow state/module, decision revision, read evidence, source identity, concrete effect and limits. Preserve all inherited rows. Skip genuinely nontriggered materials, and revalidate the affected records when dependencies change. Missing required or mismatched material or missing actual application evidence yields REFERENCE_CONSULTATION_UNVERIFIED on the affected decision. For the new knowledge use [RM-CP04](references/dual-cp/RM-CP04_Dual_Dialogue_Performance.md), [RM-CP05](references/dual-cp/RM-CP05_Actual_Master_Timeline_and_AV_Continuity.md), and [RM-CP06](references/dual-cp/RM-CP06_Multimedia_Visual_Composition.md) only as triggered. A source digest or index hit does not establish actual consultation. Hand the actual read and application record to a delegated Skill when used.

Invoke `dual-cp-speaker-turns` (`speaker-turns`), `dual-cp-master-timeline` (`master-timeline`), `dual-cp-source-readiness` (`source-readiness`), or `dual-cp-composition-plan` (`composition-plan`) through `tools/dual_cp_checks.py` with the registered direct-local command. Supply its JSON request on stdin and read the JSON result in this Skill. Consult [operation records](references/dual-cp/operation-records.md) for field and evidence boundaries. A HOLD blocks the dependent decision; a PASS confirms only the operation's validated facts. For actual media checks delegate to production-execution-review and obtain its evidence and limitations.

The material index identifies the Skill responsible for each source. When a use is delegated, pass the exact workflow/state/module and current decision/use/revision tuple to that Skill. Require a returned read-and-application receipt for this decision, including decisions newly made by Packaging, Target Adaptation, Execution Review or the State Orchestrator. The reviewed [registered operation schemas](references/dual-cp/operation-contracts.json) define the structured requests and results for each DUAL-CP check.
