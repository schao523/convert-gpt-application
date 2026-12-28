# Runtime compatibility evidence

Phase-one runtime scope is `OPENAI_ONLY_PHASE_ONE`.

| Runtime | Evidence state | Environment identity |
| --- | --- | --- |
| Codex | RUNTIME VERIFIED | Primitive feasibility only; Codex Desktop local projectless task; codex-cli 0.146.0 |
| ChatGPT Work Local/Desktop | RUNTIME VERIFIED | Primitive feasibility only; user-confirmed native local execution; returned artifact independently inspected |
| Generated standalone Plugin Builder artifact | RUNTIME VERIFIED | Local clean-process T7 create/update execution with repository paths removed from the environment |
| Codex installed Plugin Builder execution | NOT VERIFIED | No installed-plugin T1–T8 execution recorded |
| ChatGPT Work Local/Desktop Plugin Builder execution | NOT VERIFIED | No installed-plugin T1–T8 execution recorded |
| OpenClaw | NOT APPLICABLE | Explicitly excluded from phase one |
| Claude | NOT APPLICABLE | Explicitly excluded from phase one |

## Feasibility capabilities

| Capability | Codex | ChatGPT Work Local/Desktop |
| --- | --- | --- |
| Read the approved normalized package | PASS | PASS |
| Create an isolated workspace | PASS | PASS |
| Write a minimal plugin | PASS | PASS |
| Execute the bundled deterministic validator | PASS | PASS |
| Generate and return a ZIP | PASS | PASS |

Both returned ZIPs were independently checked for their reported SHA-256, exact member closure, safe paths, valid manifest, embedded PASS result, approved input identity, and absence of Workbench imports. This evidence proves required runtime primitives only; it does not prove the Plugin Builder acceptance scenarios end to end.

## Repository-local phase-two verification

The repository-local implementation directly exercises T1–T6, pause/resume/cancel, canonical v1.1 and retained recognized-legacy intake, bundled local tools, optional runtime-native and MCP evidence, portable wrapped ZIPs, digest-closed evidence packaging, and T7 from the generated artifact. Direct Design Assistant-to-Builder interoperability covers full/create and delta/update without manual sidecar repair. These results prove local application execution, not installed runtime discovery.

| Gate | Command or observation | Result |
| --- | --- | --- |
| Product contracts | `python -B -m unittest discover -s applications/plugin-builder/tests -v` | PASS: 233 tests; one native-symlink test skipped because Windows lacks the required privilege, with reparse classification covered separately |
| Repository discovery | `python -B -m unittest tests.test_application_config tests.test_agents_contract -v` | PASS: 10 tests |
| Plugin structure | framework `validate_plugin_tree` on source and extracted install artifact, plus installed Plugin Creator 0.1.22 package-format review | PASS: both executable validations returned no issues; the Plugin Creator review is a static contract review, not a separate executable validator |
| Skill structure | installed Skill Creator `quick_validate.py` for each of four source skills and each extracted-artifact skill | PASS: 8 of 8 |
| Framework | `python -B -m unittest discover -s tests/framework -v` | PASS: 321 tests; 2 platform skips |
| Workbench handoff interoperability | `python -B -m unittest tests.test_workbench_handoff_interoperability -v` | PASS: 4 tests; full/create and delta/update reach S2 without repair, preserving canonical records, UTF-8 source bytes, baseline identity, unaffected baseline content, and repeat ZIP identity |
| Configured verification | `python -B scripts/verify_extraction.py --application plugin-builder` | PASS: provenance, product commands, local Codex build, deterministic schema-v3 package builds, verification, and repository gates |
| Generated Codex artifact | two isolated `build_marketplace_release.py` builds, deterministic host-upload ZIP construction, extracted plugin/skill validation, canonical full/delta intake, T7, and extracted T8 kit preparation | PASS: both 78-member flat-root upload ZIPs were byte-identical; standalone create/update and T8 kit preparation passed |
| Returnable T1–T8 owner kit | Two independent `build-runtime-kit.py` builds from the reviewed ZIP and release manifests | PASS: both kits were byte-identical, with raw/canonical handoffs, v2/v3 schemas, prepared plans, reviewed ZIP, and identity inventory |
| Generated create/update plugins | extracted T7-style create and update ZIPs validated with framework `validate_plugin_tree` and installed Skill Creator `quick_validate.py` | PASS: both plugin trees returned no issues and both generated skills passed |

The configured verifier's schema-v3 bundle construction is package-contract evidence only. It is not OpenClaw discovery or execution evidence and does not change OpenClaw from `NOT APPLICABLE` in the approved phase-one scope.

The CLI commands are `status`, `validate-session`, `inspect`, `plan`, `approve-w1`, `resolve-update`, `build`, `verify`, `approve-w2`, `package`, `package-runtime-evidence`, `pause`, `resume`, and `cancel`; each operational command emits one machine-readable result document. Installed-plugin discovery, installed representative execution, and application conversation behavior remain `NOT VERIFIED`.

Plugin Builder 1.0.1 was published to the Obvious One GitHub Codex marketplace through marketplace PR #5 at commit `5deedc580acb9afa276f81abeca15e91ce20a56c`. Marketplace publication does not establish installation, discovery, installed execution, or application behavior. No OpenAI universal-directory submission, Git tag, or GitHub Release was performed.

## Installed-runtime completion boundary

The retained T1–T7 v2 replay contract and separate T8 contract are tracked under `tests/runtime/`. The standalone artifact carries the T8 MCP plan/loopback fixture, v3 result schema/template, and preparer; `build-runtime-kit.py` creates a separate deterministic owner kit with both sample handoffs, exact install ZIP, release inventory, and generated scenario inputs. T8's explicitly approved `verify --allow-loopback` operation can pass on the build host with `BUILD_HOST_LOCAL_MCP` evidence in the W2 report while every installed Skill-invocation, capability-discovery, result-delivery, and behavior layer remains `NOT VERIFIED`. The remote HTTPS realization still requires separate setup and direct observation. A v3 evidence bundle requires matching reviewed ZIP, W1-approved plan/session, tool routes, and digest-backed observations. A local copy cannot prove installed discovery or execution in Codex or ChatGPT Work.

Current compatibility classification: `CONDITIONALLY PORTABLE`. Current completion state: `CONVERSION COMPLETE — RUNTIME VALIDATION PENDING`. Codex installed-plugin and ChatGPT Work Local/Desktop application rows stay `NOT VERIFIED`; runtime-native and MCP tool execution also stays `NOT VERIFIED` unless the named capability or service is actually authorized and observed. Version 1.0.1 is published to the Obvious One GitHub marketplace; this 1.0.2 candidate is `NOT_PUBLISHED`. OpenAI universal-directory submission remains `NOT_PERFORMED`.

## Version 1.0.2 conditional local Python path

The `direct-local` adapter v2 may be selected explicitly for an `OPENAI_PORTABLE_PLUGIN` targeting Codex or ChatGPT Work Local/Desktop. It requires `FEASIBLE_WITH_SETUP`, a named setup owner, nonempty setup steps, and an explicit `DEFERRED_ALLOWED` or `REQUIRED_BEFORE_W2` evidence policy. Version 1 remains local-test-only. The declared Python executable dependency, filesystem permissions, stable tool ID, exposed capability, and result-to-Skill route belong in W1; missing setup or unavailable execution invokes the approved blocking fallback.

This is conditional package compatibility, not installed-Python capability evidence. A build-host operation PASS leaves installed Skill invocation, capability discovery, and result delivery `NOT VERIFIED`. `REQUIRED_BEFORE_W2` still blocks without installed evidence; `DEFERRED_ALLOWED` records the limitation without promoting it. Plugin-root `tools/` and `skills/` paths in `SKILL.md` now receive containment and existence validation; that path check does not authorize direct tool invocation or change reference ownership. No installed v2 execution has been observed in either phase-one runtime.

## v1.0.3 corrective behavior

For a runtime-result-v3 installed realization, resolve the installed-compatible adapter using its ID, runtime and installation channel; the exact W1-approved realization supplies its adapter version. Reject unsupported or ambiguous routes unless the reviewed W1 binding uniquely resolves the approved version. This is validation only, not evidence of native client installation.

An update maintains its approved delta contracts and a separately digest-bound effective inventory containing inherited callable contracts. Reconcile before W1, recheck against the baseline at approval, build, verification and packaging, and do not accept an old lossy update for a new build without replanning. Existing historical runtime-result-v3 review records remain usable for their own reviewed artifact.

For an inherited tool with unchanged v2 contract, capability-only amendments require `implementation_decisions.inherited_capability_decisions`; W1 binds both exact baseline and effective capability hashes. Equivalent ordering of unique membership lists is not a semantic change. A v1 application-tool contract is a valid historical contract but lacks the v2 operation and realization identity needed by a new runtime-aware update. Block before W1 with `effective.legacy_tool_migration_required:<tool-id>` until an explicit owner-reviewed MODIFY supplies a complete v2 replacement or REMOVE is authorized. Existing historical evidence is never promoted or fabricated.

## v1.0.4 source-integrity and release reconciliation

Self-maintenance must reconcile the intended published release against the supplied local baseline before W1: record the published immutable tree and every member digest, the input archive and candidate tree identities, and resolve every missing or unexpected file, authority or attribution difference explicitly. A matching version label is not identity evidence. Approved existing behavior must be preserved from the verified published baseline. Source Handoff preflight and source-contract validation precede canonical normalization; inconsistent declared source hashes, sizes, specification authority and approval records must not be converted into a valid artifact. The read-only source preflight API is retained. The marketplace release script and distribution allowlist share the explicit required vendor list. A pinned current Workbench source build, member closure and extracted-tree parity are mandatory release checks before W2; a local desktop artifact or static audit alone cannot establish marketplace build compatibility. Maintain the prior v1.0.3 runtime and migration protections. Installed runtime and publication are separate evidence and authorization gates.
