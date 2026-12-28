# Tool evidence contract

Verify each declared application tool independently and preserve its contract hash, fixture hash, requirement bindings, skill bindings, implementation kind, execution state, and diagnostics in the W2 report.

## Command evidence

| Key | Outcome |
| --- | --- |
| DECLARED_ARGV | PRESERVE_EXACTLY |
| OBSERVED_ARGV | RECORD_ACTUAL_EXECUTION |
| ADAPTER | EXPLICIT_OR_NULL |

For `BUNDLED_LOCAL` and `FRAMEWORK_ADAPTER`, execute only an approved direct argument vector with `shell=false`, a bounded timeout, a clean environment, and network disabled unless separately authorized. Record return state plus SHA-256 digests of stdout and stderr; do not embed potentially sensitive process output.

For `RUNTIME_NATIVE` and `MCP_ADAPTER`, report `NOT VERIFIED` when the target capability, user configuration, credentials, or authorized service connection is unavailable. Never synthesize a runtime pass from static configuration.

A required tool with a blocking fallback must pass before W2 can be approved or a ZIP emitted. An approved optional tool may remain `NOT VERIFIED` when the owning requirement has other passing required evidence, but its limitation must remain visible through W2 and packaging.

## Runtime realization evidence

Separate `operation_execution` from each target's installed `runtime_realization`. A passing direct-argv or `BUILD_HOST_LOCAL_MCP` check proves only the named build-host operation. It never proves installed Skill invocation, capability discovery, result delivery, or Skill behavior. An approved behavior-preserving fallback may satisfy its preserved requirement IDs only when the alternative operation actually passes; retain the primary tool's observed state and record the activation.

For installed claims, use `runtime-result-v3` with the exact ZIP/member-manifest identity, target runtime, installation channel, tool/operation/adapter/capability IDs, and digest-addressed evidence for structural validation, installation, Skill invocation, capability discovery, operation execution, result delivery, and Skill behavior. A realization is `RUNTIME VERIFIED` only when all seven layers and the structured result are directly observed and their digests validate. `DEFERRED_ALLOWED` remains `NOT VERIFIED` in W2/package metadata until then; `REQUIRED_BEFORE_W2` blocks W2. Older v1/v2 results remain historical and cannot close this gate.

# Runtime-realization v2 review context

For a v3 installed-runtime result, supply the exact reviewed plugin ZIP, its W1-approved implementation plan, and the matching session to `package-runtime-evidence`. The bundler checks artifact/member SHA-256, plugin identity, tool-contract and Skill bindings, capability/adapter/operation route, and W1 plan/tool hashes. Local MCP evidence enters the candidate verification report only through explicit `verify --allow-loopback`; it remains `BUILD_HOST_LOCAL_MCP`, not installed-runtime proof.

The runtime-result-v3 record remains compatible: the adapter ID is resolved against the target and installation channel, and reviewed W1 context identifies the exact approved adapter version. A first registry match or newest version is not authority. For new effective inventories, the reviewed artifact manifest must agree with the W1-effective contract inventory.

A legacy v1 application-tool contract lacks the v2 operation/realization identity necessary for a new reviewed v3 runtime result. Report a structured migration-required diagnostic; do not invent adapter versions, operations, or installed evidence. Historical v1/v2 result validation remains unchanged.
