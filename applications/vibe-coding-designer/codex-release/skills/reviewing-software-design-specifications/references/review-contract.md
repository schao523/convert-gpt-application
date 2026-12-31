# Review contract

Evaluate:

- goal and scope coverage;
- actor, permission, and trust-boundary clarity;
- selected software form and interface completeness;
- architecture boundaries and dependency direction;
- data lifecycle, validation, privacy, and persistence decisions;
- operation schemas, errors, authorization, and integration ownership;
- workflow reachability, references, retries, compensation, and terminal outcomes;
- performance, reliability, accessibility, compatibility, observability, and deployment as applicable;
- security and secrets handling;
- requirement-to-acceptance-to-test traceability;
- assumptions, contradictions, obsolete examples, and unresolved owner decisions.

Report each finding with severity, artifact location, evidence, impact, and the smallest corrective action. Keep separate results for:

- **Deterministic checks**. Record the artifact version or digest, the selected contract and version, rules actually checked, diagnostics, and any rules `NOT VERIFIED`. If no structure contract applies, record `NOT APPLICABLE` for that check.
- **Semantic review**. Check completeness, correctness, feasibility, internal consistency, and acceptance traceability. For example, a CLI exit code required by the interface must agree with the acceptance criteria. Give an evidence-backed verdict and state remaining questions.
- **Implementation readiness**. Report `Ready for handoff`, `Blocked`, or `Not assessed` with reasons. A structure pass never establishes semantic quality, owner approval, or executed test results. Record actual test execution separately and tie all findings to the reviewed revision.
