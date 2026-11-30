# Version-Issues-Hub

Version-Issues-Hub tracks accepted GitHub issues as numbered development checkpoints. VIB follows the issue, the exact tested revision, and the evidence back to the owner's integration decision.

Each issue version starts with its baseline project version. Issue versions `v0.0.0.1` onward build toward `v0.0.1`. Once `v0.0.1` is complete, issue versions `v0.0.1.1` onward build toward `v0.0.2`.

Start with [the issue-version ledger](ledger/issue-versions.json), [the checkpoint guide](docs/v0.0.0.1.md), and [issue #1](https://github.com/vixttha/Version-Issues-Hub/issues/1) for the first verification record.


Standalone branch installation candidate: [v0.0.0.3](docs/v0.0.0.3.md). VIB owns its package and workflow independently of other templates.

Agent package: [v0.0.0.4](docs/v0.0.0.4.md), including batched handoffs in [WORKFLOW.md](install/branch/WORKFLOW.md). Owner-enabled [merge gate candidate](install/branch/GATE.md) is not live enforcement; Standard VIB is the default; the disposable GitHub pilot gates only optional hard enforcement. See [standard validation](install/branch/STANDARD.md).

## Product status and conditional synchronization — HCR-001 recovery

The original PR #103 merge `836db80328d52b154d71c9daa8582f80076a6486` remains the historical integration proof. HCR-001 was separately merged by [PR #106](https://github.com/vixttha/Version-Issues-Hub/pull/106) at [`c8d14165a832ea21085338a15aa4950b16f850c9`](https://github.com/vixttha/Version-Issues-Hub/commit/c8d14165a832ea21085338a15aa4950b16f850c9); all six ordinary actual post-merge jobs passed. The corrected package is installed at [`f159ade0c40350e0db88fce1216c3eb2c66e554b`](https://github.com/vixttha/Version-Issues-Hub/commit/f159ade0c40350e0db88fce1216c3eb2c66e554b); all 14 package hashes match, and [46354659160/2](https://github.com/vixttha/Version-Issues-Hub/actions/runs/46354659160/attempts/2) verified that exact installed revision and refused duplicate installation. HCR-001 is runtime compatibility evidence only, not a substitute for historical PR103 proof. Strict historical validation remains BLOCKED.

At this observed canonical snapshot, 32 assignments are integrated, 11 deferred, none active or staged. The [rebound canonical candidate](https://github.com/vixttha/Version-Issues-Hub/commit/091ced289f90b9784cc087f24104d337cad987ff) projects 33 integrated, ten deferred, and 99 archives, preserving all 98 earlier records, 43 assignments and 144 criteria. The original prepared pair `fe26398b367566b98dc49f9d2ee03a7a1e91abe5` / `d3aa8b62663391c0704b5671aab64d3b50136a1b` remains historical, superseded preparation, not current authority. The product ledger is conditional until exact canonical publication and readback. GitHub #96 was already closed; final acceptance remains pending. Separate ordinary paired qualification, Internal Auditor review and exact owner publication approval are required, canonical first, then production synchronization, actual post-merge CI and existing closure readback. No new claim, hold lift, optional activation, release, .44/.45 or external writes.

These are pinned observations, not a live status feed or release announcement. Read the [canonical installed branch](https://github.com/vixttha/Version-Issues-Hub/tree/Version-Issues-Hub), [corrective record](docs/v0.0.0.43.md) and [projected ledger](ledger/issue-versions.json) before acting.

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
