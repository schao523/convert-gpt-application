# Vibe Coding Designer

Vibe Coding Designer turns product ideas into implementation-ready software designs. It supports Web, desktop, mobile, CLI, TUI, services and APIs, workers and automations, libraries, packages, and developer tools. A Web GUI is used only when requested or required.

The plugin provides seven portable skills for guided discovery, specifications, data/services/workflows, implementation prompts, review, testing, and repository development packages. It contains no MCP server, corpus, model, vector index, semantic RAG, telemetry, or credential requirement.

## Deterministic tools

Run from this plugin root:

```powershell
python -B scripts/vibe_designer.py status --json
python -B scripts/vibe_designer.py validate-design path/to/spec.md --json
python -B scripts/vibe_designer.py validate-workflow path/to/workflow.json --json
python -B scripts/vibe_designer.py coverage path/to/coverage-map.json --json
```

By default, `validate-design` checks that the file is readable and nonempty.
Add `--mode standard` to check the fourteen numbered sections, or
`--mode custom --contract path/to/contract.json` for an explicitly adopted
Custom contract. The Custom contract takes a `source`, optional `version`,
and `required_sections` with exact, unordered level-two heading titles that
must have nonempty content.

Declare every event key, state target, and binding used in workflow
references. Use `--require-termination` only when the workflow contract
requires every state to have a path to an end state.

The tools report the results of their own checks. Semantic review, readiness
assessment, and application execution require separate evidence.

## Runtime support

The same `skills/` tree is packaged for Codex and OpenClaw. See [DISTRIBUTION.md](DISTRIBUTION.md) and [docs/runtime-compatibility.md](docs/runtime-compatibility.md).
