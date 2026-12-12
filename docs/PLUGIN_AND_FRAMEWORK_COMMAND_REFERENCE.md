# Plugin and Framework Command Reference

This guide lists the command-line entry points used while converting a GPT application into a plugin of skills, testing an individual plugin, producing public artifacts, and publishing those artifacts through the Obvious One GitHub marketplace.

Commands are shown for PowerShell. Run them from the repository named in each section. Replace values inside angle brackets with the paths, plugin IDs, and versions for the application being converted.

## 1. Interface boundary

There are three command surfaces:

1. **Product launcher commands** operate one converted plugin. They are intended for plugin users and product-level tests.
2. **Framework commands** build, verify, and prepare reusable distribution artifacts. They are intended for plugin developers and release automation.
3. **Marketplace commands** register, install, refresh, and publish the resulting plugin.

A product may provide a local browser interface for review or administration, but PowerShell remains the stable entry point that starts it.

### Canonical Windows test environment

Before implementation or verification on Windows, probe and establish the
repository test environment once for that command invocation:

```powershell
& .\scripts\invoke_windows_test_environment.ps1 -ProbeOnly
```

Run a test command through the same direct-argument runner:

```powershell
& .\scripts\invoke_windows_test_environment.ps1 `
  -Executable python `
  -CommandArgument @("-B", "-m", "unittest", "tests.test_application_config", "-v")
```

The runner ignores caller-supplied `TEMP` and `TMP` when selecting its base. It
creates one unique owned root below the genuine Windows user system temp
directory, points child-process `TEMP` and `TMP` there, and forces
`PYTHONUTF8=1` plus `PYTHONIOENCODING=utf-8`. It probes UTF-8 filesystem I/O,
hard links, atomic replacement, ZIP packaging, and a disposable Git repository
with `git clone --no-hardlinks --no-checkout`. The root is removed after the
probe or command unless `-KeepRoot` is explicitly supplied for diagnostics.
Never relocate `TEMP` or `TMP` below this repository unless a test explicitly
requires repository containment; doing so changes whether nominally non-Git
fixtures inherit the repository's Git identity.

The final JSON document uses `windows-test-environment-v1`. A failed capability
probe is `BLOCKED` and classified as `ENVIRONMENT`. A nonzero test command is
`REQUIRES_TRIAGE`; classify it before changing production code:

| Classification | Meaning and next action |
| --- | --- |
| `IMPLEMENTATION` | The failure repeats in the canonical environment and demonstrates incorrect product or framework behavior. Add or retain a focused regression before changing production code. |
| `TEST_FIXTURE` | The test setup violates its own isolation or identity assumption, such as placing a non-Git fixture inside the repository. Correct the fixture without weakening the asserted behavior. |
| `ENVIRONMENT` | A required OS, Git, hard-link, permission, encoding, temp-root, or packaging capability is absent or blocked. Correct the environment without changing product behavior. |
| `TRANSIENT` | The identical focused command passes without code or fixture changes after a one-off filesystem or process race. Record the incident and establish recurrence before modifying code. |

After correcting an environment-only, fixture-only, or transient cause, run the
smallest affected regression set first. Run the complete applicable suite only
after that focused set passes. A passing environment probe is prerequisite
evidence, not evidence that a product test or runtime behavior passed.

## 2. Product launcher commands

The launcher lives at `plugins/<plugin-id>/scripts/<launcher>.py` in the public marketplace repository. Cool Bible Tutor currently provides the reference implementation.

From `D:\GitHub\obvious-one-plugins`:

```powershell
python .\plugins\cool-bible-tutor\scripts\cool_bible_tutor.py doctor
python .\plugins\cool-bible-tutor\scripts\cool_bible_tutor.py status
python .\plugins\cool-bible-tutor\scripts\cool_bible_tutor.py verify
```

Exact retrieval:

```powershell
python .\plugins\cool-bible-tutor\scripts\cool_bible_tutor.py passage "約 3:16"
```

Explicit semantic-RAG setup and discovery:

```powershell
python .\plugins\cool-bible-tutor\scripts\cool_bible_tutor.py setup-rag --accept-downloads
python .\plugins\cool-bible-tutor\scripts\cool_bible_tutor.py rag-discover "神的愛與救恩" --top-k 5
```

Local browser review interface:

```powershell
python .\plugins\cool-bible-tutor\scripts\cool_bible_tutor.py review
```

The product launcher pattern is reusable, but every plugin implements only the commands its domain requires. A future plugin must not inherit Bible-specific commands or assets merely because Cool Bible Tutor is its reference implementation.

## 3. Generic distribution-framework commands

Run these with Python 3.11 or newer from `D:\GitHub\convert-gpt-application`
after the controlled repository extraction is complete. The package has no
mandatory third-party runtime dependency.

The framework is non-interactive. A **conversion caller** supplies explicit
inputs and may be an agent, script, CI job, client, or human. A **decision
owner** approves product scope, rights, licensing, target runtimes, and
publication. Caller identity is not evidence of owner approval.

Validate a contract without building:

```powershell
python -B -m obvious_one_plugin_framework.cli validate-contract `
  --contract .\applications\<plugin-id>\openclaw\distribution.json `
  --json
```

For schema-v3 inputs, validation includes a build preflight: every selected
file must resolve to exactly one content rule, text must be valid UTF-8 under
the declared canonicalization, links and paths must remain confined, and every
included rule must cite an approved, non-secret redistribution decision. No
output directory is created. Missing classification returns `BLOCKED` with the
relative path and safe candidate classifications; missing or non-approved
rights evidence returns `BLOCKED` with `rights_unresolved`.
Overlay files receive the same component-by-component link confinement, and
application files may not collide with generated metadata or any path in the
framework-owned `vendor/obvious-one-runtime` namespace.

Schema-v3 contracts may declare `framework_packages` as an allowlisted array of
`plugin_authoring` and/or `workbench_handoff`. The builder copies those Python
packages into the generated `vendor/obvious-one-framework` namespace, records
their canonical bytes in `CONTENT-MANIFEST.json`, and verifies them on replay.
This is for products whose deterministic commands need the shared framework
without a RAG profile; an absent field adds no framework code.

### Validate an adopted knowledge-reference policy

Synopsis:

```text
validate-knowledge --plugin-root <path> [--coverage-matrix <path>] [--require-coverage]
```

Run the non-interactive validator against a plugin source root or an unpacked
generated artifact:

```powershell
python -B -m obvious_one_plugin_framework.cli validate-knowledge `
  --plugin-root .\applications\<plugin-id> `
  --coverage-matrix .\applications\<plugin-id>\tests\coverage-matrix.md `
  --require-coverage `
  --json
```

`--coverage-matrix` must resolve inside the plugin root. `--require-coverage`
turns an absent or incomplete knowledge-file trace into
`knowledge_behavior_evidence_missing`; without it, incomplete traceability is
reported as `NOT VERIFIED`. A valid structure returns
`knowledge_policy_validated`.

The command checks professional-reference links, the optional general topic
guide, path confinement, packaged file closure, and coverage-path traceability.
Successful package structure and deterministic discovery may be
`STATICALLY VERIFIED`. That state is not proof of consultation or behavioral application.
The result keeps behavior, installed Codex execution, and
installed OpenClaw execution `NOT VERIFIED` until product-owned runtime
scenarios provide that evidence.

Do not add this gate automatically to a historical application. Its decision
owner first approves the reference classification and behavioral scenarios;
then the application adds the command to its own verification profile.

Create a non-destructive schema-v3 migration proposal for a legacy contract:

```powershell
python -B -m obvious_one_plugin_framework.cli migrate-contract `
  --contract .\applications\<plugin-id>\openclaw\distribution.json `
  --output .\.tmp\<plugin-id>-schema-v3-proposal.json `
  --json
```

New builds require distribution-contract `"schema_version": 3`. Its
`content_rules` classify every selected file as text or binary and link an
approved redistribution decision to a provenance file. Its `publication`
object declares GitHub marketplace and ClawHub separately. Schema v1 and schema
v2 are readable legacy formats only; build attempts return
`legacy_contract_read_only`. An incomplete proposal remains `BLOCKED` until the
decision owner resolves classifications and rights.

Distribution-contract schema v3 and application-configuration schema v2 are
different contracts. The former controls packaged bytes, content policy, and
publication targets; the latter controls source provenance and repository
verification. Do not migrate one merely because the other has a different
schema number.

When native ClawHub publication is enabled, `family` must be `native-plugin`
and `native_manifest` must be the application-root `openclaw.plugin.json`.
That manifest must have the contract plugin ID and an object `configSchema`.
The application-root `package.json` must match the contract package name and
version and declare a non-empty `openclaw.extensions` list whose files exist
inside the application root. The native manifest and every extension must also
be explicitly selected and covered by approved schema-v3 content rules. The
builder then includes those native files and writes the matching extensions
into the generated package metadata, so the staged artifact is the artifact
that validation checks. A bundle-only README or another arbitrary file is not
a native manifest.

Build deterministic remote asset archives and their immutable manifest:

```powershell
python -B -m obvious_one_plugin_framework.cli build-assets `
  --contract .\applications\<plugin-id>\openclaw\distribution.json `
  --output .\dist\openclaw-assets\<plugin-id> `
  --manifest .\applications\<plugin-id>\assets\openclaw\remote-assets.json
```

Build a lightweight OpenClaw-compatible package:

```powershell
python -B -m obvious_one_plugin_framework.cli build-package `
  --contract .\applications\<plugin-id>\openclaw\distribution.json `
  --output .\dist\openclaw\<plugin-id>
```

Verify a generated package without rebuilding it:

```powershell
python -B -m obvious_one_plugin_framework.cli verify `
  --contract .\applications\<plugin-id>\openclaw\distribution.json `
  --output .\dist\openclaw\<plugin-id>
```

Check whether an existing vector index can be reused:

```powershell
python -B -m obvious_one_plugin_framework.cli check-index-reuse `
  --source-manifest .\path\source-index-manifest.json `
  --target-manifest .\path\target-index-manifest.json `
  --source-index .\path\source-index.sqlite3
```

Create an independent target index from compatible vectors:

```powershell
python -B -m obvious_one_plugin_framework.cli derive-index `
  --source-manifest .\path\source-index-manifest.json `
  --target-manifest .\path\target-index-manifest.json `
  --source-index .\path\source-index.sqlite3 `
  --destination .\applications\<plugin-id>\assets\rag\target-index.sqlite3
```

`derive-index` preserves compatible vector blobs but rewrites application and namespace identity. It does not create a runtime-shared content index.

### OpenAI-hosted complete-archive deployment

The hosted workflow creates a complete upload ZIP from the canonical converted
application and an application-owned target adapter. It never merges a prior
hosted ZIP and makes no claim about undocumented retention or deletion during
installation. All selected canonical files reuse the schema-v3 classification,
canonicalization, provenance, and redistribution decisions.

Start with a non-destructive proposal. Choose `OPENAI_HOSTED_CREATE` for a new
hosted plugin or `OPENAI_HOSTED_UPDATE` for a new version of an existing one:

```powershell
python -B -m obvious_one_plugin_framework.cli plan-hosted-deployment `
  --application .\applications\<plugin-id>\conversion.json `
  --operation OPENAI_HOSTED_CREATE `
  --output .\.tmp\<plugin-id>-hosted-proposal.json `
  --json
```

Create mode requires no previous archive or identity record. Update mode
requires an owner-approved `hosted-identity.json`. When identity must be learned
from a downloaded hosted ZIP, inventory it once into an unapproved proposal:

```powershell
python -B -m obvious_one_plugin_framework.cli import-hosted-identity `
  --application .\applications\<plugin-id>\conversion.json `
  --archive <downloaded-hosted-plugin.zip> `
  --output .\.tmp\<plugin-id>-identity-proposal.json `
  --json
```

`hosted_identity_approval_required` is intentionally `BLOCKED`. The decision
owner reviews the package identity, version, hashes, presentation assets, and
lineage before a separate approved identity record is tracked. The exported ZIP
is not a recurring build input.

After decisions are recorded, validate, build, and independently verify:

```powershell
python -B -m obvious_one_plugin_framework.cli validate-hosted-deployment --contract .\applications\<plugin-id>\hosted-openai\deployment.json --json
python -B -m obvious_one_plugin_framework.cli build-hosted-deployment --contract .\applications\<plugin-id>\hosted-openai\deployment.json --output .\dist\hosted\<plugin-id> --json
python -B -m obvious_one_plugin_framework.cli verify-hosted-deployment --contract .\applications\<plugin-id>\hosted-openai\deployment.json --artifact .\dist\hosted\<plugin-id> --json
```

The artifact directory contains exactly the upload ZIP,
`deployment-manifest.json`, `validation-report.json`, and
`deployment-report.json`. Verification checks the complete member set,
manifests, skills, references, JSON assets, deterministic hashes, and declared
local capability tests. Package-static, local-execution, and hosted-execution
evidence remain separate. Local success leaves hosted execution and installation
as `NOT VERIFIED`; upload, marketplace mutation, and public submission remain
`NOT_PERFORMED`.

The caller manually uploads the ZIP through the hosted product UI. Update
output instructs uploading a new version to the existing plugin. It does not
authorize creating a duplicate, publishing to a marketplace, or submitting to
the public directory. `hosted_deployment_verified` proves the local artifact,
not hosted execution and not repository-wide `READY` status.

### Inspect and repair an approved legacy Plugin Builder ZIP

Inspection is read-only and does not make a legacy package publishable:

```powershell
python -B -m obvious_one_plugin_framework.cli inspect-plugin-zip `
  --archive .\path\legacy-plugin.zip `
  --output .\.tmp\plugin-inspection.json `
  --json
```

The inspection records legacy producer statements under `producer_claims`,
but does not relabel them as Plugin Builder v2/v3 evidence. Workbench-derived
archive and member hashes remain separate, and all unobserved installed-
runtime layers remain `NOT VERIFIED`. Unknown, mixed, or unsafe envelopes fail
closed before extraction.

A repair requires a tracked, decision-owner-approved
`plugin-delegated-reference-repair-v1` contract bound to the exact source ZIP,
plugin identity, versions, reference bytes, owner skill, and non-owner skills.
Schema v1 never invents a rights notice. When approved public-domain reference
files must be redistributed, use the backward-compatible
`plugin-delegated-reference-repair-v2` contract. Its exact
`third_party_notice` record requires classification `PUBLIC_DOMAIN`, explicit
redistribution approval, the confirmer, and the decision date. The repair then
generates a root `THIRD_PARTY_NOTICES.md` that records every affected reference
ID, owner path, filename, and SHA-256 digest. Existing notices are not
overwritten, and other classifications require a later contract revision.
The product launcher takes explicit paths and writes only below its output
root. For the approved Growing with Children repair:

```powershell
python -B .\applications\growing-with-children\scripts\build_repaired_release.py `
  --source <exact-1.0.1-zip> `
  --output .\dist\growing-with-children-1.0.2 `
  --json
```

Run archive, Git, hard-link, filesystem, and packaging operations in genuine
system temporary storage with `PYTHONUTF8=1`. The original ZIP is immutable;
the derivative ZIP and `package-metadata.json` are Workbench-owned evidence,
not fabricated Plugin Builder v2/v3 evidence. A repair `PASS` is
`STATICALLY VERIFIED` only and does not establish installation, skill
invocation, reference use, conversation behavior, or publication authority.

### Prepare a Plugin Builder ZIP onboarding proposal

Use this command only for a new plugin produced by Plugin Builder and only
after the decision owner has supplied the strict publication-decision record:

```powershell
python -B -m obvious_one_plugin_framework.cli prepare-plugin-zip-marketplace `
  --archive .\path\<plugin-id>.zip `
  --package-metadata .\path\package-metadata.json `
  --publication-decisions .\path\publication-decisions.json `
  --repository D:\GitHub\convert-gpt-application `
  --output .\.tmp\plugin-onboarding\<plugin-id> `
  --json
```

`--evidence <runtime-evidence.zip>` is optional. The archive must use the
Plugin Builder portable single-directory envelope. Metadata may use
`plugin-builder-package-v2`, `plugin-builder-package-v3`, or the bounded
`workbench-repaired-plugin-v1` emitted by an approved repair. A legacy
inspection report by itself is never sufficient. The decision file
must use `plugin-publication-decisions-v1` and explicitly approve MIT
licensing, redistribution, third-party-content disposition, Codex as the
target runtime, the `obvious-one` marketplace, and
`plugins/<plugin-id>` as the destination. Unknown fields, missing authority,
identity mismatches, unsafe archives, undeclared executable or dependency
content, and stale evidence fail closed.

For an owner-approved, exact v3 archive whose only structural findings are
known `path_binding_missing` references to shared plugin-root files, add
`--compatibility-profile <record.json>` alongside `--package-metadata`.
The `workbench-exact-structural-compatibility-v1` record requires the exact
archive SHA-256, sidecar SHA-256, plugin ID and version, SHA-256 and count of
the complete sorted finding records, an explicit approval, owner identity,
and timezone-aware decision time. Any changed bytes or finding, or any other
finding code, fails closed. The proposal and imported inventory retain all
observed findings. This exception does not change imported bytes, waive
content/security checks, or promote installed-runtime evidence.

For an exact historical Plugin Builder ZIP, use a narrowly matched adoption
record as explicit owner authority instead of package metadata. Supported
profiles are:

- `workbench-legacy-plugin-builder-adoption-v1` for a flat
  `deterministic-content-manifest-v2` package; and
- `workbench-portable-content-manifest-adoption-v1` for a wrapped package with
  lowercase `content-manifest.json`, exact path/size/SHA-256 closure, and input
  profile `PLUGIN_BUILDER_PORTABLE_CONTENT_MANIFEST_V1`.

```powershell
python -B -m obvious_one_plugin_framework.cli prepare-plugin-zip-marketplace `
  --archive .\path\<plugin-id>.zip `
  --compatibility-adoption .\path\compatibility-adoption.json `
  --publication-decisions .\path\publication-decisions.json `
  --repository D:\GitHub\convert-gpt-application `
  --output .\.tmp\plugin-onboarding\<plugin-id> `
  --json
```

`--legacy-adoption` remains an alias for `--compatibility-adoption`. The
`--package-metadata` and adoption options are mutually exclusive and exactly
one is required. The adoption record must close the
archive inventory, internal manifests, plugin identity, approved executable
and dependency paths, and immutable imported bytes. It is not Plugin Builder v2/v3 evidence,
does not authenticate the historical producer, and cannot be
inferred from an inspection report. Legacy runtime evidence is unsupported:
do not combine an adoption option with `--evidence`. Successful adoption is
only `STATICALLY VERIFIED`; installed-runtime layers remain `NOT VERIFIED`.
Arbitrary legacy ZIPs, mixed authorities, changed bytes, stale approvals, and
undeclared content fail closed.

The separate `plugin-publication-decisions-v1` publication decisions remain
mandatory. They supply licensing, redistribution, third-party-content,
destination, and public-marketplace authority that the adoption record does
not grant. This command prepares a reviewable proposal; it does not publish,
adopt the application, mutate the marketplace, push Git, or create a release.

On success the command creates an owned proposal directory containing
`onboarding-result.json`, `onboarding-proposal.json`, `catalog-entry.json`, and
an `application/` tree. The application tree contains exact imported plugin
bytes below `imported-plugin/`, schema-v2 `conversion.json`, schema-v3
`openclaw/distribution.json`, product-neutral policy documents, a deterministic
Codex builder, and self-contained Workbench tests. Repeating the command may
replace only an output carrying its `.obvious-one-plugin-onboarding` marker;
an unmarked nonempty destination is never overwritten.

A `PASS` result and `plugin-onboarding-proposal-v1` mean only that a static,
deterministic registration proposal was prepared. They do not mean that the
application was adopted, the marketplace was changed, the plugin was
published, or installed-runtime behavior was verified. Runtime observations
remain exactly `NOT VERIFIED`, `STATICALLY VERIFIED`, or `RUNTIME VERIFIED` at
the layer actually evidenced; onboarding never promotes them merely because a
ZIP was accepted.

The decision owner next reviews the complete proposal and, under a separate
approval, applies exactly these two pieces to a Workbench branch:

1. copy `application/` to `applications/<plugin-id>/`; and
2. append the exact `catalog-entry.json` object to
   `marketplaces/obvious-one.json`.

After adoption, run the generated application tests and the normal
`prepare-marketplace` and `verify-marketplace` sequence below. Existing plugin
IDs or overlapping destinations are blocked with
`onboarding.existing_plugin_requires_update_design`; updates require their own
approved update design and do not use this new-plugin onboarding path.
OpenClaw and ClawHub are `NOT APPLICABLE` for this bounded ZIP-onboarding flow.
No command in this flow pushes Git, mutates the baseline marketplace, creates a
tag or release, publishes to ClawHub, or submits to the OpenAI directory.

Exit codes follow the framework contract: 0 for `PASS`, 2 for `BLOCKED` owner
decisions or invocation errors, 3 for invalid/tampered inputs and verification
failure, and 4 for local I/O or environment failure. Always inspect the single
`result-schema-v1` document; an exit code alone is not evidence.

### Exact CBC bundled local corpus approval

For the reviewed Cool Biblical Counselor 0.1.2 release, supply
`--local-corpus-approval <record.json>` with the v3 package sidecar. The
`workbench-exact-local-corpus-v1` record binds the owner-approved review,
archive and sidecar digests. It covers 17 bundled reader inputs and their
inventory document. Workbench requires their exact paths, byte sizes, and
SHA-256 hashes alongside the approved reader, source manifest and notice.

This record permits only those reviewed `tools/corpus/` members. All other
corpus or remote asset paths remain subject to the default rejection rules.
The normal v3 sidecar, executable, safety, and publication notice checks
still apply. The generated proposal and application inventory record the
approval without changing the imported plugin bytes or its runtime evidence.

### Exact Church Ministry Desktop archive adoption

The compatibility adoption option also accepts
`workbench-canonical-desktop-adoption-v1` for the specifically reviewed
Church Ministry Prompt Designer 1.0.0 Desktop ZIP. Supply a complete sorted
member inventory, the pinned plugin identity and archive digest, empty executable
and dependency inventories, and the two exact PDF redistribution exceptions.
The approval must bind the canonical record SHA-256 (the record without its
`approval` field, serialized as sorted, indented ASCII JSON with a final LF).
Supply separate publication decisions declaring `INCLUDED_WITH_PLUGIN_NOTICES`.
The usual adoption and publication approvals still apply.

The profile preserves every source file and keeps the existing structural,
archive and content checks. If any structural finding is present, intake
reports `onboarding.desktop_adoption.structural_findings` and stops before
materializing an application. Successful intake binds the generated root
`LICENSE` and `THIRD_PARTY_NOTICES.md` to the proposal by digest. Only the
Codex release build adds those two files, and it verifies their bytes before
staging them. The notice limits the two owner-authored PDFs to the recorded
release permission and excludes them from MIT. The profile supplies Workbench
static evidence and leaves installed-runtime layers `NOT VERIFIED`.

### Local marketplace preparation and verification

Preparation copies a read-only marketplace baseline to a separate staging
root, rebuilds only schema-v3 `build` entries, and preserves legacy
`verify_existing` entries:

```powershell
python -B -m obvious_one_plugin_framework.cli prepare-marketplace `
  --catalog .\marketplaces\obvious-one.json `
  --marketplace D:\GitHub\obvious-one-plugins `
  --output .\dist\marketplace-delta\obvious-one `
  --json
```

`prepare-marketplace` does not apply or publish the delta. It writes scoped
rules such as `/plugins/<plugin-id>/** -text -whitespace` so committed artifact
bytes survive Windows, Linux, and macOS checkouts without asking Git to rewrite
or whitespace-lint immutable, hash-bound imported content.

Preparation-catalog schema v2 declares `targets.codex` and
`targets.openclaw` independently. Each target uses `build`, `verify_existing`,
or `not_applicable`; Codex additionally supports `metadata_patch`. Applicable modes require a safe `destination`, while
`not_applicable` forbids one. Schema-v1 catalogs remain readable and retain
their original dual-runtime shared-mode meaning, but new or modified catalogs
use schema v2. Runtime catalogs may therefore contain different exact plugin
sets. A `not_applicable` target produces no artifact, runtime-catalog entry,
Git evidence scope, or exact-byte rule, and its validation-registry state is
`NOT APPLICABLE`. If that target is already present in the baseline runtime
catalog, preparation blocks instead of silently deleting it.
`metadata_patch` is a bounded Codex patch-release mode. Its `patch` record
must specify the exact published source-tree SHA-256, source and target
versions, author name, and developer name. Preparation verifies the committed
source tree, changes only the two plugin manifests when present, and refreshes
a root `CONTENT-MANIFEST.json` only when it already records those manifests.
The generated registry retains the target version and names for independent
verification. Other plugin files and the OpenClaw target remain byte-identical.
For a Codex artifact that is already present in a verified marketplace baseline,
schema-v2 `verify_existing` may set a nonempty `version` different from the
application's source version. This checks the Codex manifest and records the
target version in the generated registry while the OpenClaw target remains
bound to its own distribution contract. The target still requires exact
artifact verification; this field does not import an archive or grant release
authority.
When the output is inside the conversion repository it must be below `dist` or
`.tmp`; application source, catalog inputs, and overlapping marketplace
destinations are rejected before staging. Links and Windows reparse points are
rejected in both copied baseline content and generated artifacts.
Do not create a nested Git worktree anywhere below the conversion repository,
including under `dist` or `.tmp`. Initialize disposable Git evidence in a
separate external temporary directory or use a platform-managed worktree.

Build-mode entries are added to or updated in the staged Codex and OpenClaw
catalogs while unrelated metadata and every `verify_existing` entry are
preserved. A legacy artifact with stale paths, sizes, hashes, byte totals, or
aggregate identity blocks preparation before the previous staged output is
replaced.

Verify the staged filesystem first. For Git modes, copy that staged tree into
an external disposable Git repository, stage or commit it as required, and use
that external path for the remaining commands:

```powershell
python -B -m obvious_one_plugin_framework.cli verify-marketplace --catalog .\marketplaces\obvious-one.json --marketplace .\dist\marketplace-delta\obvious-one --json
python -B -m obvious_one_plugin_framework.cli verify-marketplace --catalog .\marketplaces\obvious-one.json --marketplace <external-git-stage> --index --json
python -B -m obvious_one_plugin_framework.cli verify-marketplace --catalog .\marketplaces\obvious-one.json --marketplace <external-git-stage> --fresh-checkout --json
```

To retain compact, identity-bound evidence for a passing filesystem
verification, request a receipt at a path outside the marketplace tree:

```powershell
python -B -m obvious_one_plugin_framework.cli verify-marketplace `
  --catalog .\marketplaces\obvious-one.json `
  --marketplace .\dist\marketplace-delta\obvious-one `
  --receipt-output .\.tmp\marketplace-evidence\filesystem-receipt.json `
  --json

python -B -m obvious_one_plugin_framework.cli verify-marketplace-receipt `
  --catalog .\marketplaces\obvious-one.json `
  --marketplace .\dist\marketplace-delta\obvious-one `
  --receipt .\.tmp\marketplace-evidence\filesystem-receipt.json `
  --json
```

The `marketplace-filesystem-verification-receipt-v1` document binds the exact
SHA-256 identities of the preparation catalog, validation registry,
marketplace verifier, marketplace selector, complete marketplace tree, and
each registered plugin target. The receipt is written only after every gate
requested by that `verify-marketplace` invocation passes. It is staged,
revalidated, and replaced transactionally; a failed marketplace gate or
receipt revalidation preserves any pre-existing receipt. The output path must
be disjoint from the marketplace root: it cannot equal, sit inside, or contain
the marketplace tree.

Independent `verify-marketplace-receipt` validation recalculates all bound
identities. A mismatch returns `FAIL`; it never becomes permission to reuse
stale evidence or skip filesystem, index, commit, fresh-checkout, or runtime
verification required for the current operation. Store the receipt beside the
complete result documents under ignored `.tmp` or `dist` evidence storage.

After the index gate passes, create the local commit before running the final
command. The fresh-checkout mode resolves `HEAD`, verifies working-tree, index, and
commit evidence, and then reproduces and compares checkout bytes. A successful
final result therefore reports:

```text
filesystem: PASS
index: PASS
commit: PASS
fresh_checkout: PASS
```

`--index`, `--commit`, and `--fresh-checkout` are mutually exclusive per
invocation. `--commit` remains available for standalone diagnostics, but a
separate `--commit HEAD` run is not part of the required publication sequence
because `--fresh-checkout` already supplies that commit gate. Keep
already-published versions in `verify_existing` mode and use `build` only for
the explicitly authorized active release targets. This prevents an unrelated
publication from replacing existing artifact bytes without a versioned release
decision. Plugin Builder and other Codex-only products keep their OpenClaw
target `not_applicable` under their approved scope. Disabled ClawHub
publication is `NOT APPLICABLE`, not a package failure.

Successful preparation and verification authorize no marketplace mutation.
Applying the staged delta, committing or pushing the marketplace repository,
creating tags or releases, publishing to ClawHub, and submitting to the OpenAI
universal directory each remain separate owner-approved actions.

`verify_existing` means byte preservation, not trust in an old manifest. The
generated marketplace verifier recalculates every legacy manifest path, size,
and SHA-256 value and fails on stale or line-ending-altered bytes. Commit
verification also compares the complete scoped tree, so staged deletions and a
missing commit cannot pass through an empty path set. Per-plugin verifier
timeouts are reported independently and do not prevent the remaining catalog
entries from being checked.

Local verification first reconstructs the registry from the trusted
preparation catalog and staged runtime catalogs, verifies artifact identities,
and confirms that the staged verifier is canonically identical to the packaged
framework template. It then parses exactly one result-schema-v1 document per
plugin; exit code zero alone is never accepted as proof. Git attributes are
evaluated independently from the working tree, index, and selected commit so
an unstaged rule cannot mask missing committed policy.
Artifact identity traversal also rejects links and reparse points before
reading bytes, both in local orchestration and in the generated verifier.
The generated validation registry and workflow provide catalog-driven CI: each
registered plugin selected for the current change receives an independent
matrix result on three operating systems, while an aggregate job fails when
selection fails, a selected validation fails, or validation is skipped
unexpectedly. The generated selector reports one of three modes:

- `AFFECTED` means every plugin owning a changed destination is selected;
- `ALL` means every registered plugin is selected, including the conservative
  fallback for unavailable revisions, shallow history, unmapped paths, Git
  execution failure, or any shared control change; and
- `NONE` means the compared revisions have no changed paths, so validation is
  intentionally skipped and the aggregate gate verifies that exact state.

Shared controls include both runtime catalogs, the validation registry,
verifier, selector, workflow, and exact-byte attributes. Ownership comes only
from the validated registry; it is not duplicated in workflow YAML. Rename,
copy, and delete endpoints are all evaluated. Manual dispatch selects `ALL`.
Affected selection reduces redundant jobs, not assurance: each selected plugin
still runs the standalone verifier across Windows, Linux, and macOS, and all
complete verification evidence required for publication remains mandatory.
Live GitHub Actions execution is `NOT VERIFIED` until observed directly, and
marketplace adoption is `NOT PERFORMED` until separately authorized. A receipt
does not authorize marketplace mutation, and neither does an affected-plugin CI
result.

Every CLI command emits one result-schema-v1 JSON document. Status precedence
is `FAIL`, `BLOCKED`, then `PASS`; exit codes are 0 for pass, 2 for blocked or
invocation errors, 3 for verification/build failure, and 4 for local I/O or
environment failure. Save the complete result document below ignored `.tmp` or
`dist` storage, and retain its path and SHA-256 with the publication evidence.
Before continuing, inspect `operation`, `status`, `code`, gate states, artifact
identities, and diagnostics; exit code alone is not evidence. Routine agent
commentary should report only those decision-relevant fields and link the saved
document when detailed review is needed. Do not truncate, rewrite, or discard
the authoritative result document merely to reduce commentary size.

Consolidate saved result documents with:

```powershell
python -B -m obvious_one_plugin_framework.cli report `
  --inputs .\.tmp\contract.json .\.tmp\marketplace.json `
  --output .\.tmp\readiness.json `
  --json
```

### Application-aware provenance

Each `applications/<plugin-id>/conversion.json` declares its source-repository
label, historical branch labels, inventory rules, and shared marketplace
identity. Generate or refresh that application's redacted source inventory with:

```powershell
python -B .\scripts\write_extraction_provenance.py `
  --application <plugin-id> `
  --source <path-to-source-repository> `
  --marketplace D:\GitHub\obvious-one-plugins
```

The generator writes to the configured `source_inventory` path. An optional
`--output` override must remain inside this development repository. Generated
records contain relative paths and SHA-256 hashes, never private absolute
source paths.

## 4. Framework and product tests

### Multi-application verification

The top-level verifier discovers `applications/*/conversion.json` and validates
the generic framework once before running the selected application-owned test,
audit, smoke, Codex-build, and deterministic OpenClaw-build gates. Every
converted plugin targets both Codex and OpenClaw by default.

Shared gates do not require a reference application. Provenance validation,
product tests, declared commands, builds, and marketplace comparison belong to
the selected application, so one application's failure does not redefine the
generic framework or another application's evidence.

Verify every discovered application (also the default when no selector is
given):

```powershell
python -B .\scripts\verify_extraction.py --all
```

Verify one application:

```powershell
python -B .\scripts\verify_extraction.py `
  --application <plugin-id>
```

Compare generated Codex and OpenClaw artifacts with a clean, read-only local
marketplace checkout:

```powershell
python -B .\scripts\verify_extraction.py `
  --all `
  --marketplace D:\GitHub\obvious-one-plugins
```

The configured marketplace-comparison profiles for some published applications
are bound to historical baseline commits. A newer marketplace `HEAD` may fail
their `marketplace commit differs from provenance` gate even when the product
build and byte checks pass. Do not rewrite a historical provenance commit to
silence that failure. The separate `verify_existing` Codex profile checks a
pinned published tree at the supplied clean marketplace checkout.

The migration-compatible single-application form remains accepted:

```powershell
python -B .\scripts\verify_extraction.py `
  --marketplace D:\GitHub\obvious-one-plugins `
  --provenance .\docs\provenance\source-extraction.json
```

`--all` and `--application` are mutually exclusive. `--provenance` may override
the configured source inventory only when exactly one application is selected.
Verification never installs dependencies, downloads models or corpora, writes
to a marketplace, publishes, or pushes.

Reports are written below `.tmp/verification/` and use four states:

- `PASS`: a required gate succeeded;
- `FAIL`: a required gate failed;
- `NOT VERIFIED`: an evidence source was configured but not evaluated, or a
  prerequisite failed;
- `NOT APPLICABLE`: the application does not declare that evidence source.

A local run may return success when marketplace evidence is `NOT VERIFIED`.
That result is not release-readiness evidence. A release-readiness claim needs
the explicitly supplied marketplace comparison and all declared application
invariants.

Application-configuration schema v2 uses `"schema_version": 2`. Its required
`provenance` object declares `source_repository`, `incorporated_branches`, and
ordered `inventory_rules`; each rule has a safe source-relative `root`, a
`classification`, and one or more `include` glob patterns. The
`source_repository` remains the recorded source identity. An external,
content-addressed archive may additionally declare
`provenance.source_kind: external_content_addressed`; only that explicit
classification permits a schema-v3 source inventory to record
`marketplace_commit: null` when no marketplace baseline was observed. Git-source
records still require a 40-character commit. The required `verification` object
declares `test_directory`, ordered command objects with
unique `id` and direct `argv` arrays, and a `codex_build` profile. The default
profile runs a build command (`argv`) and checks its `artifact_path`. For a
published artifact whose approved source archive is intentionally external,
`codex_build` may instead declare `mode: verify_existing`, a marketplace-relative
`artifact_path`, and a pinned `expected_content_sha256`. This mode runs no build:
without `--marketplace` its gate is `NOT VERIFIED`; with a clean marketplace
checkout it checks the published plugin's actual file bytes against that digest.
A separately configured marketplace comparison also declares `marketplace.codex_path`,
`marketplace.openclaw_path`, and `marketplace.approved_delta`. Supported command
placeholders are `{python}`, `{repository_root}`, `{application_root}`,
`{diagnostics}`, `{plugin_id}`, `{application_id}`, and `{version}`. The version
is always taken from the validated OpenClaw distribution contract.

### Individual suites

Run the generic, network-free framework suite:

```powershell
python -B -m unittest discover -s .\tests\framework -v
```

Run one product suite:

```powershell
python -B -m unittest discover -s .\applications\<plugin-id>\tests -v
```

Validate every skill and the plugin manifest with the installed `skill-creator` and `plugin-creator` helpers. Resolve their installed paths through Codex instead of embedding a developer-specific absolute path in automation.

## 5. Local marketplace installation

From any PowerShell directory:

```powershell
codex plugin marketplace add D:\GitHub\obvious-one-plugins
codex plugin marketplace list
codex plugin add <plugin-id>@obvious-one
```

After changing a published marketplace artifact:

```powershell
codex plugin marketplace upgrade obvious-one
codex plugin add <plugin-id>@obvious-one
```

Always test the installed marketplace copy in a new Codex task. Testing only the development source does not verify the released artifact.

## 6. GitHub marketplace installation

After the marketplace repository has been pushed:

```powershell
codex plugin marketplace add schao523/obvious-one-plugins --ref main
codex plugin marketplace list
codex plugin add <plugin-id>@obvious-one
```

The GitHub repository is a Git-backed Codex marketplace source. Publishing it does not automatically submit a plugin to a universal OpenAI directory.

## 7. GitHub release and workflow commands

Inspect validation runs:

```powershell
gh run list --repo schao523/obvious-one-plugins
gh run view <run-id> --repo schao523/obvious-one-plugins --log-failed
```

Start a configured release workflow:

```powershell
gh workflow run release-openclaw.yml `
  --repo schao523/obvious-one-plugins `
  -f run_managed_rag_gate=true `
  -f publish=false
```

Use `publish=true` only after reviewing the exact release version, generated artifacts, license notices, and Git diff.

## 8. ClawHub retry command

After an immutable GitHub Release already exists, the ClawHub-only workflow may retry publication without rebuilding or replacing that release:

```powershell
gh workflow run retry-clawhub.yml `
  --repo schao523/obvious-one-plugins `
  -f version=<version>
```

The repository secret `CLAWHUB_TOKEN` must be configured. ClawHub admission is a separate distribution channel and may remain unavailable even while direct GitHub marketplace installation works.

## 9. Commands that require explicit approval

Automation should pause before:

- installing large model or PyTorch dependencies;
- downloading external corpora or release assets;
- modifying an existing marketplace entry;
- creating a GitHub Release or immutable tag;
- pushing commits;
- publishing to ClawHub or another external registry;
- deleting the original GPT source or an earlier generated artifact.

Read-only validation, deterministic local builds, and tests may run without publication approval.
# Cool Plugin Design Assistant source handoff preflight

Version 1.0.3 of Cool Plugin Design Assistant adds a product launcher command
for a Source Handoff ZIP transferred from Chat to Work:

```powershell
python -B applications/cool-plugin-design-assistant/scripts/cool_plugin_design_assistant.py `
  preflight-source-handoff SOURCE.zip --json
```

It reads the ZIP, uses the Workbench handoff profile recognizer and shared
source-contract checks, and reports `PASS` (exit 0), `BLOCKED` (exit 2), or
`INCOMPLETE` (exit 3). The full and delta Design Assistant source profiles are
eligible for v1.1 normalization. The report includes PF01–PF10 checks, source
SHA-256, input profile, target profile and structured diagnostics. It creates
no canonical output. A preflight PASS means the source contract passed; it
does not replace official normalization or final canonical validation.

To continue after PASS, run `normalize-handoff-package` through the same
product launcher with the received source ZIP, a new output path, and the
recorded owner confirmation. The operation reopens and validates its final
Canonical Handoff ZIP before reporting success.
