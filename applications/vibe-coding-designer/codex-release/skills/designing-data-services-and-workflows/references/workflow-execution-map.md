# Workflow execution map

The canonical JSON object contains exactly these shapes:

- `workflow_id`, `version`, and `description`;
- `roles`, `events`, and `guards` arrays of objects, each with a unique,
  non-empty string `id`;
- `states` with unique `id`, a `type` of `start`, `task`, `saga`, or `end`, actions, and `on` transitions;
- `bindings` with unique service identifiers and kinds;
- `schemas` as an object keyed by schema identifier;
- `policies` as an object keyed by privacy, rate, security, or reliability
  policy identifier.

Each state's `on` value is an object mapping event IDs to target state IDs.
Model alternatives as separate transitions. In particular, never describe a
recoverable path inside a terminal state: route lenient recovery back to a task
state and strict failure to an end state.

Declare every `on` key in `events` and every `on` value in `states`. Every `binding_ref` in a state, including compensation and saga steps, must name a declared binding. Identifiers are matched as written, including Unicode and slashes. Use the architecture the application requires, including multiple entry points, loops, and long-running processes.

Represent retries with explicit maximum attempts and backoff. Represent compensating actions in reverse dependency order. Include a manual-intervention terminal outcome when automated compensation can fail.

Before returning a workflow, run `python -B scripts/vibe_designer.py
validate-workflow <workflow.json> --json` when the packaged script is
available. This checks declarations, event keys, state targets, and binding
references. If the workflow explicitly requires every state to have a path
to an end state, add `--require-termination`. This proves a path exists and
does not prove every execution will stop. Assess any additional entry,
reachability, or termination requirements in semantic review. If the tool is
unavailable, distinguish manual reference checks from unperformed checks.
