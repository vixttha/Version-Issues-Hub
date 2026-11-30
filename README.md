# Version-Issues-Hub

Version-Issues-Hub tracks accepted GitHub issues as numbered development checkpoints. VIB follows the issue, the exact tested revision, and the evidence back to the owner's integration decision.

Each issue version starts with its baseline project version. Issue versions `v0.0.0.1` onward build toward `v0.0.1`. Once `v0.0.1` is complete, issue versions `v0.0.1.1` onward build toward `v0.0.2`.

Start with [the issue-version ledger](ledger/issue-versions.json), [the checkpoint guide](docs/v0.0.0.1.md), and [issue #1](https://github.com/vixttha/Version-Issues-Hub/issues/1) for the first verification record.


Standalone branch installation candidate: [v0.0.0.3](docs/v0.0.0.3.md). VIB owns its package and workflow independently of other templates.

Agent package: [v0.0.0.4](docs/v0.0.0.4.md), including batched handoffs in [WORKFLOW.md](install/branch/WORKFLOW.md). Owner-enabled [merge gate candidate](install/branch/GATE.md) is not live enforcement; Standard VIB is the default; the disposable GitHub pilot gates only optional hard enforcement. See [standard validation](install/branch/STANDARD.md).

## Current .43 status — bounded incident disposition accepted

The original PR #103 merge `836db80328d52b154d71c9daa8582f80076a6486` remains the historical product integration proof. HCR-001 was separately merged by [PR #106](https://github.com/vixttha/Version-Issues-Hub/pull/106) at [`c8d14165a832ea21085338a15aa4950b16f850c9`](https://github.com/vixttha/Version-Issues-Hub/commit/c8d14165a832ea21085338a15aa4950b16f850c9); all six ordinary actual post-merge jobs passed. The corrected package was installed at [`f159ade0c40350e0db88fce1216c3eb2c66e554b`](https://github.com/vixttha/Version-Issues-Hub/commit/f159ade0c40350e0db88fce1216c3eb2c66e554b); all 14 package hashes match, and [46354659160/2](https://github.com/vixttha/Version-Issues-Hub/actions/runs/46354659160/attempts/2) verified that exact installed revision and refused duplicate installation. HCR-001 is runtime compatibility evidence only; it does not replace PR #103 historical proof.

The owner-authorized incident-only disposition was published on canonical branch `Version-Issues-Hub` as [`091ced289f90b9784cc087f24104d337cad987ff`](https://github.com/vixttha/Version-Issues-Hub/commit/091ced289f90b9784cc087f24104d337cad987ff), from parent `f159ade0c40350e0db88fce1216c3eb2c66e554b`, tree `fc884551208c7c4274c41c02ca91210e2fade50d`. The current canonical branch head is [`d15dc8df0adc4112677bf3adb36fdf7c4e90afb2`](https://github.com/vixttha/Version-Issues-Hub/commit/d15dc8df0adc4112677bf3adb36fdf7c4e90afb2), tree `9446bde86371e6de2e70180623f38aace2cd1a29`, and contains the appended final Head acceptance receipt. The five-file production synchronization was merged by [PR #107](https://github.com/vixttha/Version-Issues-Hub/pull/107) as [`7aeff32a060e693af48fbbc385721b7b40065380`](https://github.com/vixttha/Version-Issues-Hub/commit/7aeff32a060e693af48fbbc385721b7b40065380) (candidate `62ffdbb7f2eca48097f95a544f6488819735c52a`, base `c8d14165a832ea21085338a15aa4950b16f850c9`, tree `33bcf59673c33bcd66be6e45600a66bfc22ae76b`). The canonical and production `ledger/issue-versions.json` blobs are identical: `639050839eceb27127b53c7d72d5f6836203b6b4`.

The canonical ledger contains 43 assignments and 144 original acceptance criteria: 33 integrated, ten deferred, none staged or in progress. The canonical handoff preserves 99 prior history records and appends final Head acceptance as the 100th history entry; the active handoff is null. The receipt map retains all 49 feature identities. Final Head acceptance is limited to the bounded incident-only integration and synchronization; it does not claim every historical criterion is complete.

All six ordinary post-merge jobs passed on the exact main merge: [contract](https://github.com/vixttha/Version-Issues-Hub/actions/runs/46370204110/attempts/1), [checkpoint](https://github.com/vixttha/Version-Issues-Hub/actions/runs/46370204168/attempts/1), and [adoption](https://github.com/vixttha/Version-Issues-Hub/actions/runs/46370204107/attempts/1). Ubuntu ran 427 tests (423 passed, four skipped); Windows ran 427 tests (422 passed, five skipped); Graphify verified 49/49 features; six-law parity and Core/External read-only adoption passed. Advanced qualification remained suspended under `VIB-LAW-OWNER-QUALIFICATION-001`; skipped tests are not passes. PR #107's CodeRabbit check succeeded; both findings were adjudicated in [owner comment 7269578795](https://github.com/vixttha/Version-Issues-Hub/pull/107#issuecomment-7269578795), and both inline review threads are resolved.

After the canonical branch advanced to final Head receipt `d15dc8df0adc4112677bf3adb36fdf7c4e90afb2`, the first subsequent read-only Core self-install check failed: [PR #110 job 142035865596](https://github.com/vixttha/Version-Issues-Hub/actions/runs/46471950270/job/142035865596) returned `ValueError` while loading the current canonical handoff. The installed package remains pinned to source `c8d14165a832ea21085338a15aa4950b16f850c9`; its [`validate_active` schema guard](https://github.com/vixttha/Version-Issues-Hub/blob/c8d14165a832ea21085338a15aa4950b16f850c9/tools/session.py#L53-L55) accepts only the operational handoff keys, optionally plus the two integration pins. The appended final Head history record carries seven additional metadata keys inside its `handoff` object (`archive_index`, canonical candidate/parent/tree pins, closure event ID/commit and `strict_validation`), so the installed reader rejects that record.

The same record also contains nine evidence URLs: four GitHub Actions run-attempt URLs and five commit/PR/review-comment/issue URLs. The installed reader's [`evidence_links` validator](https://github.com/vixttha/Version-Issues-Hub/blob/c8d14165a832ea21085338a15aa4950b16f850c9/tools/session.py#L36-L50) accepts only exact Actions run-attempt URLs. Its [historical projection table](https://github.com/vixttha/Version-Issues-Hub/blob/c8d14165a832ea21085338a15aa4950b16f850c9/tools/session.py#L155-L173) covers archive indices 76, 77, 78 and 80, not entry 99. Therefore projecting away the seven metadata keys alone would expose a second validation failure. Any separately authorized compatibility correction must preserve all nine original evidence URLs and support their typed forms or use an exact reviewed projection; none may be dropped or rewritten.

PR #110 changes documentation files only; the failing Core test reads the already-published canonical branch and does not indicate a source-code change in this PR. The PR #107 six-job post-merge pass at `7aeff32` predates the `d15dc8df` append and does not cover this later state. Treat the current installed-reader/canonical-handoff combination as **not adoption-ready** until a separately authorized compatibility correction and exact read-only Core re-verification. No code or canonical-history correction is included in this documentation-only scope.

Issue #96 remains closed/completed from `2026-11-29T01:46:17Z`; its sole closure event `37586012361` at `2026-11-29T01:46:18Z` references `824c13ac7a8970c887a0d31a0640c694715973cf`, not the original PR #103 merge or PR #107 synchronization merge. The final Head receipt reconciles this by observation only; the issue was not reopened or reclosed, and no closure event was fabricated.

**Strict historical validation remains BLOCKED.** No normal validator success, missing PR association metadata, criterion waiver or invented evidence is claimed. HCR-001 does not replace historical PR #103 proof. Ten deferred assignments and existing holds remain. No release, .44/.45, advanced qualification, optional activation, hold lift or external adopter writes are authorized.

These are pinned observations, not a live status feed or release announcement. Read the [current canonical head](https://github.com/vixttha/Version-Issues-Hub/commit/d15dc8df0adc4112677bf3adb36fdf7c4e90afb2), [corrective record](docs/v0.0.0.43.md) and [projected ledger](ledger/issue-versions.json) before acting.
## Engineering ecosystem

[Owner-approved six architectural laws](ENGINEERING-LAWS.md) apply to this product. Standalone operation and owner authority remain unchanged. The product has no mandatory coordination-tool dependency.

## Agent capability discovery — v1

<!-- agent-capability:v1
{"schema_version":1,"id":"vib","branch":"Version-Issues-Hub","entrypoint":"AGENTS.md","scope":"Issue-version checkpoints, handoffs and owner decisions","required_ecosystem_tools":[],"authority":"owner","discovery":"read-only","versioning":"independent"}
-->

A compatible agent may enumerate the target repository's branch refs, resolve this branch to a commit, and read its entry point at that exact commit. Read-only discovery confers no execution, write, integration or release authority. If this branch or marker is absent, the tool is absent or legacy/unverified; continue independently. Check the target's own instructions and owner scope before any action. The marker describes a capability, not a required registry or package version.

Installation convention: human or agent selects a reviewed exact source SHA, checks the dedicated target branch and collisions, follows this product's own installation guide, and records source/target SHA and preserved product state. Never merge a template workspace wholesale into product source. Existing installations require explicit reviewed upgrades; preserve local records and prior receipts. Optional evidence links do not authorize writes. No mandatory coordinator or other ecosystem tool.


## Licensing

See [LICENSE](LICENSE) and [VIB-NOTICE.md](VIB-NOTICE.md) together for PolyForm Strict 1.0.0 scope, exclusions and supplemental unchanged-installation permission. These terms cover only the specified original licensable VIB package portions to the extent rights are held by the licensor. Prior MIT grants and third-party rights are preserved. This is a licensing candidate; v0.0.1 remains unreleased. No stable release, brand permission or owner integration decision is implied.
