# Version-Issues-Hub

Version-Issues-Hub tracks accepted GitHub issues as numbered development checkpoints. VIB follows the issue, the exact tested revision, and the evidence back to the owner's integration decision.

Each issue version starts with its baseline project version. Issue versions `v0.0.0.1` onward build toward `v0.0.1`. Once `v0.0.1` is complete, issue versions `v0.0.1.1` onward build toward `v0.0.2`.

Start with [the issue-version ledger](ledger/issue-versions.json), [the checkpoint guide](docs/v0.0.0.1.md), and [issue #1](https://github.com/vixttha/Version-Issues-Hub/issues/1) for the first verification record.


Standalone branch installation candidate: [v0.0.0.3](docs/v0.0.0.3.md). VIB owns its package and workflow independently of other templates.

Agent package: [v0.0.0.4](docs/v0.0.0.4.md), including batched handoffs in [WORKFLOW.md](install/branch/WORKFLOW.md). Owner-enabled [merge gate candidate](install/branch/GATE.md) is not live enforcement; Standard VIB is the default; the disposable GitHub pilot gates only optional hard enforcement. See [standard validation](install/branch/STANDARD.md).

## Product status and conditional synchronization — reviewed 2026-11-29

Product checkpoint **v0.0.0.43** was integrated by [PR #103](https://github.com/vixttha/Version-Issues-Hub/pull/103) at [`836db803`](https://github.com/vixttha/Version-Issues-Hub/commit/836db80328d52b154d71c9daa8582f80076a6486); the ordinary premerge and actual post-merge checks passed. The dedicated VIB installation was upgraded to the matching source at [`ed19a425`](https://github.com/vixttha/Version-Issues-Hub/commit/ed19a4257d66464af4ef64f7a7fb8fa3bdbc3fc7). This is a pinned observation, not a live status feed or a release announcement. Check the [canonical installed branch](https://github.com/vixttha/Version-Issues-Hub/tree/Version-Issues-Hub) before acting.

At the observed pre-publication canonical revision, 32 checkpoints are integrated, 11 deferred (including temporary recovery of #96), and none active. The [paired canonical disposition](https://github.com/vixttha/Version-Issues-Hub/commit/fe26398b367566b98dc49f9d2ee03a7a1e91abe5) projects 33 integrated, ten deferred and none active. The ledger here is that conditional projection: publish this synchronization only after the exact paired canonical disposition is separately authorized, published and read back. GitHub issue #96 was already closed; this is not proof of final acceptance. Final Head acceptance remains pending until actual synchronization, post-merge CI and closure reconciliation are verified. The historical PR association metadata is missing; incident-only evidence equivalence was approved, while strict validation remains **BLOCKED**. No live VIB execution or broad host qualification is claimed. No .44/.45 claim, release, optional enforcement, experimental activation or external write is authorized by this status. See [the .43 recovery record](docs/v0.0.0.43.md) and [the projected ledger](ledger/issue-versions.json); the installed ledger and handoff remain authoritative.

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
