---
name: designing-data-services-and-workflows
description: Use when software design requires precise data models, persistence decisions, API or tool contracts, external-service bindings, state transitions, retries, or compensation behavior.
---

# Design Data, Services, and Workflows

Define contracts that an implementation agent can follow without guessing. Start from confirmed requirements and select only the necessary layers; explicitly state when persistence, a backend, or an integration is not needed.

Before defining data models or service operations, read [references/data-and-service-contracts.md](references/data-and-service-contracts.md). For a multi-step or failure-sensitive process, read [references/workflow-execution-map.md](references/workflow-execution-map.md) before producing the canonical JSON. YAML may accompany it for presentation. Consult both when both parts apply.

If a required reference is missing or unreadable, name the file and mark only the affected work `NOT VERIFIED`. Do not reconstruct its rules from memory.

Validate the final workflow with the packaged deterministic tool when it is
available. Apply topology checks only when the workflow contract requires them.
If the tool is unavailable, record manual checks and any case left `NOT VERIFIED`.

Separate internal components from external services. Define validation, authorization expectations, errors, timeouts, idempotency, retries, and compensation in the contract rather than relying on an example stack. Never include credentials; identify secrets by logical environment-variable name only.

All output is non-executable design material. Do not call live services or create a production database.
