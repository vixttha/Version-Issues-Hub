# Version-Issues-Hub-Branch (VIB)

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/vixttha/Version-Issues-Hub/1d66db5b3e89a26ad5a90d038618d0d485ae14b3/workspace/v0.0.2/assets/vib-logo.svg">
  <img alt="VIB — angular lettermark joined by a three-checkpoint circuit" src="https://raw.githubusercontent.com/vixttha/Version-Issues-Hub/1d66db5b3e89a26ad5a90d038618d0d485ae14b3/workspace/v0.0.2/assets/vib-logo-light.svg" width="300">
</picture>

**Every issue. A checkpoint.**  
Build. Verify. Advance.

Issue-linked checkpoints, reproducible verification, and durable agent handoffs for GitHub projects.

VIB gives humans and compatible coding agents a structured engineering workflow: connect each accepted issue to a numbered checkpoint, recover its state after a conversation ends, verify the exact change, and return integration decisions to the owner. It is a branch-native toolkit, not an AI model or an autonomous merge service.

<!-- vib-status:start -->
**Reviewed snapshot · v0.0.0.43** — [Canonical issue #96](https://github.com/vixttha/Version-Issues-Hub/blob/d15dc8df0adc4112677bf3adb36fdf7c4e90afb2/ledger/issue-versions.json): `integrated`; [handoff](https://github.com/vixttha/Version-Issues-Hub/blob/d15dc8df0adc4112677bf3adb36fdf7c4e90afb2/ledger/handoff.json): `not active`. [Installed manifest](https://github.com/vixttha/Version-Issues-Hub/blob/d15dc8df0adc4112677bf3adb36fdf7c4e90afb2/vib-install.json): source `c8d14165a832ea21085338a15aa4950b16f850c9`, target `v0.0.1`, enforcement `disabled`. Canonical ledger: 33 integrated, 10 deferred.

At this review, [PR #107](https://github.com/vixttha/Version-Issues-Hub/pull/107) was merged into [product revision](https://github.com/vixttha/Version-Issues-Hub/commit/7aeff32a060e693af48fbbc385721b7b40065380); GitHub issue #96 was closed. No public releases were observed. Final bounded canonical Head acceptance is recorded at [the acceptance receipt](https://github.com/vixttha/Version-Issues-Hub/commit/d15dc8df0adc4112677bf3adb36fdf7c4e90afb2); closure event 37586012361 (`824c13ac7a8970c887a0d31a0640c694715973cf`) was reconciled by observation only, and issue #96 was not reopened or reclosed. Strict historical validation remains BLOCKED. HCR-001 runtime recovery was separately verified by [run 46354659160/2](https://github.com/vixttha/Version-Issues-Hub/actions/runs/46354659160/attempts/2); it does not substitute for strict historical validation. Stable v0.0.1 is not released at the reviewed snapshot. [Evidence and status](https://github.com/vixttha/Version-Issues-Hub/blob/1d66db5b3e89a26ad5a90d038618d0d485ae14b3/workspace/v0.0.2/EVIDENCE.md) · [Live installation branch](https://github.com/vixttha/Version-Issues-Hub/tree/Version-Issues-Hub) · [Releases](https://github.com/vixttha/Version-Issues-Hub/releases). Snapshot facts can age; review live state before acting.
<!-- vib-status:end -->

[Start here](#user-content-start-here) · [Workflow](#user-content-one-agent-one-thread-one-lane) · [Quickstart](#user-content-quickstart) · [Installation](#user-content-installation-and-upgrade) · [Verification](#user-content-verification) · [Terms](#user-content-authority-and-terms)

## Start here

- **Project owner:** [Review the workflow and owner decisions](https://github.com/vixttha/Version-Issues-Hub/blob/7aeff32a060e693af48fbbc385721b7b40065380/install/branch/WORKFLOW.md).
- **AI agent:** [Read the installed agent instructions](https://github.com/vixttha/Version-Issues-Hub/blob/d15dc8df0adc4112677bf3adb36fdf7c4e90afb2/AGENTS.md) and the [product instructions](https://github.com/vixttha/Version-Issues-Hub/blob/7aeff32a060e693af48fbbc385721b7b40065380/AGENTS.md).
- **First-time user:** [Inspect a real snapshot without modifying GitHub](#user-content-quickstart).
- **Maintainer:** [Installation and lifecycle reference](https://github.com/vixttha/Version-Issues-Hub/blob/1d66db5b3e89a26ad5a90d038618d0d485ae14b3/workspace/v0.0.2/GUIDE.md).
- **Developer or reviewer:** [Verify product evidence](https://github.com/vixttha/Version-Issues-Hub/blob/1d66db5b3e89a26ad5a90d038618d0d485ae14b3/workspace/v0.0.2/EVIDENCE.md), inspect the [product source](https://github.com/vixttha/Version-Issues-Hub/tree/7aeff32a060e693af48fbbc385721b7b40065380), or [report an issue](https://github.com/vixttha/Version-Issues-Hub/issues).

## What VIB provides

- Issue-linked version allocation and a durable record of acceptance criteria, fix identity and handoff.
- A repeatable sequence for planning, implementation, verification, audit and owner review.
- Read-only inspection, revision-bound evidence evaluation and owner-controlled installation and lifecycle operations.
- An explicit separation between engineering completion, product integration, issue closure and release.

Standard VIB works without another ecosystem tool, mandatory AI provider, GitHub App, branch protection, external database or paid execution service. Optional hard enforcement is a separate capability, not a claim of active protection. For lightweight task tracking alone, normal GitHub issues may be enough.

## One agent. One thread. One lane.

```mermaid
flowchart TD
    H["Head — confirm issue and scope"] --> W["Worker — implement the assigned change"]
    W --> V["Validate — run authorized checks"]
    V --> A["Internal Auditor — review exact evidence"]
    A --> R["Head — assess completion"]
    R -. "Rework when necessary" .-> W
```

These are five sequential responsibilities of the **same agent**, not five agents. The owner reserves scope, integration, release and upgrade decisions. Optional multi-agent research is not required for Standard VIB.

[Single-agent owner law](https://github.com/vixttha/Version-Issues-Hub/blob/7aeff32a060e693af48fbbc385721b7b40065380/AGENTS.md) · [Workflow contract](https://github.com/vixttha/Version-Issues-Hub/blob/7aeff32a060e693af48fbbc385721b7b40065380/install/branch/WORKFLOW.md)

## Quickstart

Inspect an immutable **historical** VIB state snapshot (the original reader fixture, not the latest installed state). Requirements: Git, Python 3 and network access to this public repository; no GitHub write credentials. Run in a directory where creating the new `vib-inspect` folder is acceptable. Use `python3` or `py -3` instead of `python` where your platform requires it.

```sh
git init vib-inspect
cd vib-inspect
git fetch --no-tags --depth=1 https://github.com/vixttha/Version-Issues-Hub.git a131df86537e60daeb2a77c366f4377f66010a7f
git rev-parse FETCH_HEAD
git show FETCH_HEAD:vib-install.json
git show FETCH_HEAD:ledger/handoff.json | python -c "import json,sys; x=json.load(sys.stdin)['active']; print(x['issue'],x['version'],x['phase'])"
```

**Expected result:** the full state revision above, the installation manifest, and `96 v0.0.0.43 Head`. The manifest records package identity, baseline, target and file digests. Head here means post-merge recovery, not acceptance. This example fetches historical Git objects and reads them locally; it cannot write remote state. Do not reuse the example directory with unrelated files.

For a current project, resolve its actual `Version-Issues-Hub` ref and inspect the manifest and handoff at that same revision. The [live installation branch](https://github.com/vixttha/Version-Issues-Hub/tree/Version-Issues-Hub) may advance. Before executing the VIB session CLI, verify the installed package and its compatible runtime; a stale runtime is not a valid recovery path. See [recovery and commands](https://github.com/vixttha/Version-Issues-Hub/blob/1d66db5b3e89a26ad5a90d038618d0d485ae14b3/workspace/v0.0.2/GUIDE.md).

## Branch architecture

```mermaid
flowchart TD
    O["Owner — scope and integration"] --> S["Dedicated VIB branch — tools and durable state"]
    S --> W["Authorized product work branch — fix and PR"]
    W --> E["Exact revision checks and evidence"]
    E --> O
    O --> P["Designated product integration branch"]
    E -. "Recorded evidence" .-> S
```

The dedicated branch keeps the adopter's installation manifest, issue-version ledger and handoffs. Product code stays on authorized product branches. The owner-designated integration branch holds delivered product code. **Never merge the dedicated VIB installation branch into product source.**

For the historical example, read the [manifest](https://github.com/vixttha/Version-Issues-Hub/blob/a131df86537e60daeb2a77c366f4377f66010a7f/vib-install.json), [issue-version ledger](https://github.com/vixttha/Version-Issues-Hub/blob/a131df86537e60daeb2a77c366f4377f66010a7f/ledger/issue-versions.json) and [handoff](https://github.com/vixttha/Version-Issues-Hub/blob/a131df86537e60daeb2a77c366f4377f66010a7f/ledger/handoff.json) together at one state revision. They survive an agent session ending; they do not prove a successful test or confer authority.

## Versions and persistent state

A project with baseline `v0.0.0` can allocate checkpoints `v0.0.0.1`, `v0.0.0.2` and so on toward `v0.0.1`. An issue keeps its assigned version; a rework is not a new issue version. Product release, installed package revision and README version are independent.

If interrupted, reload the actual state, current issue and PR before resuming. If evidence is stale, a PR changed, or a prior integration remains unresolved, stop and reconcile rather than silently advancing. See [checkpoint history and recovery](https://github.com/vixttha/Version-Issues-Hub/blob/1d66db5b3e89a26ad5a90d038618d0d485ae14b3/workspace/v0.0.2/GUIDE.md).

## Installation and upgrade

Install only into an initialized, owner-authorized repository using a reviewed full source SHA and its actual baseline. The installer plans by default; applying a plan requires the necessary permission and owner authorization. A dedicated branch already present is not overwritten.

The [installation contract](https://github.com/vixttha/Version-Issues-Hub/blob/7aeff32a060e693af48fbbc385721b7b40065380/docs/v0.0.0.3.md) explains fresh adoption. The [lifecycle contract](https://github.com/vixttha/Version-Issues-Hub/blob/7aeff32a060e693af48fbbc385721b7b40065380/install/branch/LIFECYCLE.md) covers upgrades, preservation of existing state and retirement preparation. Check compatibility and current holds before executing either. An installation or upgrade does not integrate product code. [Detailed prerequisites and safe commands](https://github.com/vixttha/Version-Issues-Hub/blob/1d66db5b3e89a26ad5a90d038618d0d485ae14b3/workspace/v0.0.2/GUIDE.md).

## Agent compatibility

VIB is provider-neutral by design, not universally qualified. A GitHub-capable agent can inspect exact refs and canonical documents. Mutation requires the appropriate owner authorization and GitHub capability; a read-only host cannot advance a handoff.

ChatGPT web/app, Codex CLI, Cursor and Antigravity are intended integration environments; no blanket compatibility result is claimed for any host. [Capability requirements and evidence limits](https://github.com/vixttha/Version-Issues-Hub/blob/1d66db5b3e89a26ad5a90d038618d0d485ae14b3/workspace/v0.0.2/GUIDE.md#agent-capability-and-host-compatibility).

## Verification

At the historical PR #103 product merge `836db80`, [checkpoint verification](https://github.com/vixttha/Version-Issues-Hub/actions/runs/46212702348/attempts/1), [read-only adoption checks](https://github.com/vixttha/Version-Issues-Hub/actions/runs/46212702253/attempts/1) and [engineering-law checks](https://github.com/vixttha/Version-Issues-Hub/actions/runs/46212702323/attempts/1) reported successful jobs on GitHub-hosted Ubuntu and Windows runners. Those earlier checks alone did not prove canonical acceptance or a runtime upgrade; see the later PR #107 and final Head receipts in [https://github.com/vixttha/Version-Issues-Hub/blob/1d66db5b3e89a26ad5a90d038618d0d485ae14b3/workspace/v0.0.2/EVIDENCE.md](https://github.com/vixttha/Version-Issues-Hub/blob/1d66db5b3e89a26ad5a90d038618d0d485ae14b3/workspace/v0.0.2/EVIDENCE.md).

Standard VIB links evidence to exact revisions, PRs, run attempts, jobs and acceptance criteria. The Internal Auditor phase reviews actual checkout and commands as well as metadata. [Evidence guide and reproduction boundaries](https://github.com/vixttha/Version-Issues-Hub/blob/1d66db5b3e89a26ad5a90d038618d0d485ae14b3/workspace/v0.0.2/EVIDENCE.md) · [Standard validation](https://github.com/vixttha/Version-Issues-Hub/blob/7aeff32a060e693af48fbbc385721b7b40065380/install/branch/STANDARD.md).

## Recovery

- **Active handoff or outstanding historical debt:** reload current records and obtain the applicable owner decision.
- **Stale revision or changed candidate:** re-read and revalidate; never force-update.
- **Merged PR with unresolved handoff:** preserve original records and reconcile exact integration evidence.
- **Package mismatch:** stop; review the upgrade path rather than bypassing package integrity.
- **Need help:** [open or review an issue](https://github.com/vixttha/Version-Issues-Hub/issues) with a public-safe revision and diagnostic summary, never credentials.

## Engineering ecosystem

VIB owns issue-version checkpoints and integration workflow. Provenistem, Veraphify, README HQ, Brand Identity and Lydite Test Vault may complement it; each remains independently usable. No automatic installation, cross-branch write, or mandatory coordinator.

## Authority and terms

[Six engineering laws](https://github.com/vixttha/Version-Issues-Hub/blob/7aeff32a060e693af48fbbc385721b7b40065380/ENGINEERING-LAWS.md) · [License](https://github.com/vixttha/Version-Issues-Hub/blob/7aeff32a060e693af48fbbc385721b7b40065380/LICENSE) · [Notice and supplemental installation permission](https://github.com/vixttha/Version-Issues-Hub/blob/7aeff32a060e693af48fbbc385721b7b40065380/VIB-NOTICE.md) · [Historical .43 corrective history](https://github.com/vixttha/Version-Issues-Hub/blob/7aeff32a060e693af48fbbc385721b7b40065380/docs/v0.0.0.43.md). · [Final Head acceptance receipt](https://github.com/vixttha/Version-Issues-Hub/commit/d15dc8df0adc4112677bf3adb36fdf7c4e90afb2)

Read the license and notice together: PolyForm Strict 1.0.0 applies to the specified original licensable package portions, with separate unchanged dedicated-branch installation permission for authorized revisions. Prior MIT grants and third-party rights remain intact. Public visibility does not grant unrestricted commercial reuse, and brand rights are separate.

Owner approval controls integration, releases and changes to the locked laws. VIB does not guarantee bug-free software, universal agent support or enforcement of arbitrary GitHub writes.
