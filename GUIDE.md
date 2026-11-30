# VIB README v0.0.2 — reader guide

[Return to README](README.md) · [Evidence](EVIDENCE.md) · [Technique selection](TECHNIQUES.md)

This is supporting reader documentation for the reviewed product snapshot, not a replacement for the authoritative agent instructions or installed workflow.

## Installation and upgrade

Start with the [exact source](https://github.com/vixttha/Version-Issues-Hub/tree/7aeff32a060e693af48fbbc385721b7b40065380) and [installation contract](https://github.com/vixttha/Version-Issues-Hub/blob/7aeff32a060e693af48fbbc385721b7b40065380/docs/v0.0.0.3.md). Fresh installation needs an initialized target repository, Python, network access and a permitted GitHub credential. Read access suffices for inspection; apply needs authorized repository write access. Do not put secrets in commands, public logs or issues. Check the target repository identity, actual product baseline, selected product branch, reviewed package pin and absence of a dedicated-branch collision.

From the reviewed product checkout, the source documents this plan-only command (placeholders are deliberately not runnable):

```sh
python tools/install.py --target OWNER/REPO --source-sha REVIEWED_SOURCE_SHA --baseline v0.0.0
```

Replace the example baseline with the actual version. Review the plan's target, branch, package and proposed effects before any application. No install was performed by the README review. See [installer source](https://github.com/vixttha/Version-Issues-Hub/blob/7aeff32a060e693af48fbbc385721b7b40065380/tools/install.py) for actual flags; do not choose an arbitrary revision just because it is on main. The installed package and source are not interchangeable.

For an existing installation, consult [lifecycle](https://github.com/vixttha/Version-Issues-Hub/blob/7aeff32a060e693af48fbbc385721b7b40065380/install/branch/LIFECYCLE.md) instead of reinstalling. The source documents this dry-run-first shape:

```sh
python -m tools.lifecycle --target OWNER/REPO --expected-sha STATE_SHA upgrade --source-sha NEW_SOURCE_SHA
```

Run from a reviewed compatible checkout, substitute real exact pins, inspect the plan and follow the owner-approved transition. The canonical handoff is now idle; ten deferred assignments and the strict historical-validation hold remain. Do not bypass guards or infer authority from an idle handoff. Staged/deferred exceptions have precise prerequisites and separate owner decisions; the default refusal remains. Retirement preparation archives state and never deletes the installed branch. No automatic deletion, reset or rollback promise. See the lifecycle contract for explicit preservation, collision checks, expected-SHA behavior and retirement boundaries.

## Agent capability and host compatibility

| Capability | Required for | Evidence boundary |
| --- | --- | --- |
| Read exact GitHub commits, files, issue and PR metadata | Inspect and navigate | Read-only route demonstrated by pinned Git objects; current host permissions vary |
| Python and GitHub-capable execution | CLI commands | Source documents CLI; prior runtime and current installed package can differ |
| Authorized GitHub mutation | Claim, advance, finish or install | Only approved scope and revision-bound writes; no automatic authorization |
| Public GitHub-hosted verification and receipt review | Product checks | Actual run, attempt, checkout, steps and criterion mapping must agree |

ChatGPT web/app may use GitHub read tools where available; Codex CLI, Cursor and Antigravity may use their authorized shell or connector capabilities. These are intended routes, not a verified per-host support matrix. Read [agent instructions](https://github.com/vixttha/Version-Issues-Hub/blob/7aeff32a060e693af48fbbc385721b7b40065380/install/branch/AGENTS.md) and [connector-only guidance](https://github.com/vixttha/Version-Issues-Hub/blob/7aeff32a060e693af48fbbc385721b7b40065380/install/branch/WORKFLOW.md). Never require a second conversation or another agent. No advanced host trial is authorized by this README.

## State and recovery

The pinned state links below illustrate the immutable historical reader fixture; use the [live branch](https://github.com/vixttha/Version-Issues-Hub/tree/Version-Issues-Hub) and resolve it once for current decisions. See [durability and freshness](DURABILITY.md) before publication.

| Record | Purpose |
| --- | --- |
| [vib-install.json](https://github.com/vixttha/Version-Issues-Hub/blob/a131df86537e60daeb2a77c366f4377f66010a7f/vib-install.json) | Package source, target identity, product baseline and package digests |
| [issue-versions.json](https://github.com/vixttha/Version-Issues-Hub/blob/a131df86537e60daeb2a77c366f4377f66010a7f/ledger/issue-versions.json) | Canonical adopter issue/version mapping |
| [handoff.json](https://github.com/vixttha/Version-Issues-Hub/blob/a131df86537e60daeb2a77c366f4377f66010a7f/ledger/handoff.json) | Active handoff and historical decisions |
| [Product projection](https://github.com/vixttha/Version-Issues-Hub/blob/7aeff32a060e693af48fbbc385721b7b40065380/ledger/issue-versions.json) | Product engineering ledger; not a substitute for canonical adopter records |
| [Standard validation](https://github.com/vixttha/Version-Issues-Hub/blob/7aeff32a060e693af48fbbc385721b7b40065380/install/branch/STANDARD.md) | Evidence rules, reviewed policies and result boundaries |

These are JSON records; refer to the actual files and source, not an invented schema. Preserve historical rows and archives. A same-issue claim does not allocate another version. Concurrent/stale writers must reload and refuse an unsafe retry. Do not infer atomicity across separate API operations. See [workflow](https://github.com/vixttha/Version-Issues-Hub/blob/7aeff32a060e693af48fbbc385721b7b40065380/install/branch/WORKFLOW.md) for statuses, expected-revision semantics, structured output and supported recovery. Report a mismatched package, unsupported transport, missing evidence or unexpected refusal with the exact revision and public-safe diagnostics. Inspect diagnostic data before sharing it.

The source documents `python -m tools.session --target OWNER/REPO inspect` for a compatible authorized host. It is not the frozen-snapshot quickstart; the historical v0.0.1 route failed after live package changes. Do not run it as a workaround to canonical recovery without matching the runtime.

## Version and maintenance navigation

- [Historical .43 corrective record](https://github.com/vixttha/Version-Issues-Hub/blob/723ea657a6b3f279bdb04ad509a1a513ae905787/docs/v0.0.0.43.md) (its earlier status language is preserved).
- [Final bounded Head acceptance receipt](https://github.com/vixttha/Version-Issues-Hub/commit/d15dc8df0adc4112677bf3adb36fdf7c4e90afb2).
- [Earlier checkpoints](https://github.com/vixttha/Version-Issues-Hub/tree/7aeff32a060e693af48fbbc385721b7b40065380/docs).
- [Prior accepted README v0.0.1](https://github.com/vixttha/Version-Issues-Hub/blob/1d66db5b3e89a26ad5a90d038618d0d485ae14b3/workspace/v0.0.1/accepted/README.md) (historical, not current commands).
- [README workspace index](https://github.com/vixttha/Version-Issues-Hub/blob/1d66db5b3e89a26ad5a90d038618d0d485ae14b3/workspace/README.md).
- [Engineering laws](https://github.com/vixttha/Version-Issues-Hub/blob/7aeff32a060e693af48fbbc385721b7b40065380/ENGINEERING-LAWS.md), [issues and proposals](https://github.com/vixttha/Version-Issues-Hub/issues), [product agent instructions](https://github.com/vixttha/Version-Issues-Hub/blob/723ea657a6b3f279bdb04ad509a1a513ae905787/AGENTS.md), [license notice](https://github.com/vixttha/Version-Issues-Hub/blob/7aeff32a060e693af48fbbc385721b7b40065380/VIB-NOTICE.md).

Other ecosystem tools can provide independent documentation, research or evidence. None is required. No new public security disclosure channel, package registry, translation, event delivery or benchmark contract is asserted.
