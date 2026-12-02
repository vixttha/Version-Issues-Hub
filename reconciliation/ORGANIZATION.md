# VIB purpose and catalog organization — proposed working baseline

**Mission:** Help an AI agent follow a reliable, persistent version workflow while developing software inside GitHub.

**Scope:** This is an adopter-owned navigation and classification proposal. It neither changes the VIB workflow law nor authorizes a feature, implementation, migration, release or new qualification gate. It preserves the existing catalog's exact 20 ideas, 14 features, 26 observed coverage areas and historical decisions. Group membership is descriptive; historical lifecycle and acceptance evidence remain authoritative in their original context. A new owner decision is needed to change any frozen requirement.

## Original purpose and current operating contract

The [first checkpoint](https://github.com/vixttha/Version-Issues-Hub/blob/a7e4528740b6a72d16a58b53eefa53f521051950/docs/v0.0.0.1.md) records issue-to-version assignment, exact test evidence, repeatable handoffs and owner-controlled integration. The [current installed entry point](https://github.com/vixttha/Version-Issues-Hub/blob/d15dc8df0adc4112677bf3adb36fdf7c4e90afb2/AGENTS.md) establishes one agent, one thread, one lane, five sequential phases. Head → Worker → Validate → Internal Auditor → Head. The same agent performs each phase; the human retains reserved authority. Record actual integration separately after owner approval, and verify it against the actual product revision. A blocked or deferred checkpoint keeps its original version, obligations and evidence.

VIB owns native issue-version assignments and workflow. Provenistem owns ideas/features and progress tracking only. GitHub issues, commits, pull requests and Actions receipts carry engineering evidence; no companion tool is required. Preserve the six ecosystem laws. Standard mode is advisory, cloud-only ordinary free public hosted runners under the existing policy. No mandatory GitHub App, private/paid runner, other agent or extra provider.

## Primary ownership (each record belongs to one category)

### 1 — Version identity and issue ledger

Assign one stable checkpoint to each accepted GitHub issue, preserve immutable criteria and historical identity, and allocate the next legitimate number.

- Ideas: [IDEA-000001](../ideas/records/IDEA-000001.json)
- Features: [FEAT-000001](../features/records/FEAT-000001.json)
- Capability coverage: Immutable acceptance criteria; Historical checkpoint recovery; Established-project adoption; Flexible version hierarchy
- Boundary: Issues #104 and #119 are gaps, not authority to change version grammar or import history. Keep historical identities.

### 2 — Agent workflow and continuity

Make the same five-phase workflow recoverable from GitHub by the same agent in one lane, regardless of compatible host.

- Ideas: [IDEA-000002](../ideas/records/IDEA-000002.json), [IDEA-000018](../ideas/records/IDEA-000018.json)
- Features: [FEAT-000002](../features/records/FEAT-000002.json)
- Capability coverage: Same-agent five-phase operation; Provider-independent onboarding; Cross-harness session continuity; Owner-controlled scope amendments
- Boundary: Onboarding research remains unapproved. No mandatory other agent, thread, provider or orchestrator. #99 is a proposal.

### 3 — Revision-bound verification

Verify the authorized issue against its exact candidate, preserve each run and attempt, and reuse evidence only when applicability is demonstrated.

- Ideas: [IDEA-000003](../ideas/records/IDEA-000003.json), [IDEA-000010](../ideas/records/IDEA-000010.json), [IDEA-000015](../ideas/records/IDEA-000015.json), [IDEA-000019](../ideas/records/IDEA-000019.json)
- Features: [FEAT-000003](../features/records/FEAT-000003.json), [FEAT-000007](../features/records/FEAT-000007.json), [FEAT-000013](../features/records/FEAT-000013.json)
- Capability coverage: Owner-controlled qualification; Receipt selection validation
- Boundary: Standard is advisory. Ordinary bounded regression is allowed. Recovered ideas 15 and 19 remain research; no advanced campaign.

### 4 — Completion, integration and history

Distinguish engineering completion, issue closure, integration and release; retain every deferred obligation and exact owner decision.

- Ideas: [IDEA-000005](../ideas/records/IDEA-000005.json)
- Features: [FEAT-000005](../features/records/FEAT-000005.json)
- Capability coverage: Bounded acceptance disposition; Product integration integrity; Integration debt management; Reliable issue closure; Archived handoff validation
- Boundary: #120 requires correction, not an exception or automatic acceptance. Preserve all ten deferred checkpoints and strict historical validation BLOCKED.

### 5 — Safe persistence, installation and recovery

Protect issue-local state, prevent stale or ambiguous writes, preserve install and upgrade provenance, and recover interruptions without duplicating mutations.

- Ideas: [IDEA-000009](../ideas/records/IDEA-000009.json), [IDEA-000013](../ideas/records/IDEA-000013.json), [IDEA-000014](../ideas/records/IDEA-000014.json), [IDEA-000016](../ideas/records/IDEA-000016.json), [IDEA-000017](../ideas/records/IDEA-000017.json)
- Features: [FEAT-000008](../features/records/FEAT-000008.json), [FEAT-000009](../features/records/FEAT-000009.json), [FEAT-000010](../features/records/FEAT-000010.json), [FEAT-000012](../features/records/FEAT-000012.json)
- Capability coverage: Read-only recovery planning; Installation package provenance; Prepared upgrades; Interrupted operation recovery; GitHub transport retry handling; Rate-limit handling; Safe diagnostic reporting; Strict JSON decoding; Atomic publication integrity; Branch lifecycle interoperability
- Boundary: Core recovery semantics do not establish acceptance of historical parallel experiments. Repository-wide branch management #108 is a proposal, not native VIB scope; coordinate with independently owned tools. Research ideas remain research.

### 6 — Optional knowledge and evidence navigation

Link independent Provenistem records and optional graph evidence to GitHub checkpoints without transferring authority or introducing a runtime dependency.

- Ideas: [IDEA-000006](../ideas/records/IDEA-000006.json)
- Features: [FEAT-000006](../features/records/FEAT-000006.json)
- Capability coverage: Exact-version visualization and evidence navigation
- Boundary: Optional discovery and navigation only. Graph edges are not tests or implementation proof.

### R — Held or research-only extensions

Preserve original ideas without making them required components of the core workflow.

- Ideas: [IDEA-000004](../ideas/records/IDEA-000004.json), [IDEA-000007](../ideas/records/IDEA-000007.json), [IDEA-000008](../ideas/records/IDEA-000008.json), [IDEA-000011](../ideas/records/IDEA-000011.json), [IDEA-000012](../ideas/records/IDEA-000012.json), [IDEA-000020](../ideas/records/IDEA-000020.json)
- Features: [FEAT-000004](../features/records/FEAT-000004.json), [FEAT-000011](../features/records/FEAT-000011.json), [FEAT-000014](../features/records/FEAT-000014.json)
- Capability coverage: No mandatory capability area.
- Boundary: Optional enforcement, independent-host trials, parallel scalability, alternative execution, provenance research and future branding retain their original owner holds and approval requirements. None may block Standard.

## Conflict prevention rules

| Conflict | Interpretation to preserve |
| --- | --- |
| IDEA-000002 / IDEA-000008 / FEAT-000011 | Current same-agent workflow governs Standard. Parallel research and its historic evidence are retained but held; optional capability cannot gate solo use. |
| IDEA-000007 / 000017 / 000019 | Distinguish ordinary bounded regression from suspended advanced qualification. Do not activate independent hosts or scale campaigns. |
| IDEA-000001 / FEAT-000001 | Preserve stable identity; #104 and #119 are explicit unimplemented compatibility gaps. No automatic renumbering or fabricated historical receipts. |
| IDEA-000003 / 000010 / FEAT-000013 | Exact execution provenance and current applicability are mandatory. Revalidate affected or uncertain scope. Reuse is not transfer of acceptance. |
| IDEA-000004 / FEAT-000004 / 000007 | Optional hard enforcement is separate from ordinary Standard and remains held. |
| IDEA-000013 / 000016 / FEAT-000009 / 000012 | Treat safe recovery as one capability family; use existing semantics and extend only confirmed gaps. No blind replay. |
| IDEA-000014 / FEAT-000010 / 000012 | Fresh mutable state is essential; efficiency never weakens identity or authority checks. |
| IDEA-000018 / FEAT-000002 / 000008 | Provider-neutral onboarding is a single research topic across workflow and installation, not another runtime. |
| IDEA-000011 / FEAT-000014 | Alternative execution profiles remain unapproved research. |
| IDEA-000005 / 000020 / FEAT-000005 | Integration is separate from product publication and branding. Holds remain explicit. |
| IDEA-000009 / FEAT-000008 / #108 | Dedicated VIB lifecycle remains native; repository-wide inventory/retirement needs separate scope and interoperability review. |
| IDEA-000006 / FEAT-000006 | Optional navigation is not independent evidence certification or another authority. |

## How to maintain this library

Before creating a new idea or feature, first search the primary groups and existing records. If it extends an existing feature, link the proposal to that feature instead of inventing a duplicate capability. If it conflicts with prior decisions, retain both historical records, identify the exact governing owner decision and mark the conflict in the current interpretation. Do not silently overwrite approved requirements. If it is unrelated to the original mission, keep it as optional research or route it to the appropriate independent product, without moving or deleting existing records.

Each actual feature's status and evidence must be evaluated independently; this organization does not convert historical proposals or test definitions into verified features. Preserve all 43 checkpoint assignments and 144 criteria in the [historical reconciliation](README.md). All 17 issue observations are recorded there; live state requires fresh reads. Keep #101 historical root causes open for reassessment. No new product backlog is approved by this view.

**Maintenance defect to correct separately:** reconciliation/verify.py currently protects a fixed 34-record snapshot with exact counts and hashes. That is appropriate for the archived recovery but cannot serve as the perpetual current-library validation gate without blocking legitimate new records or evidence revisions. Preserve exact historical verification at the accepted snapshot; ordinary current catalog validation should permit owner-authorized evolution. Do not change the portable Provenistem package to solve this adopter-specific problem. Existing graph generation also omits unlinked research; do not invent feature links merely to make a graph appear complete.

## Exact source basis

- Original catalog plus v0.0.2.23 integration: [PR #121](https://github.com/vixttha/Version-Issues-Hub/pull/121), [0a484a07bfb72c1b33aee77011b0932463114971](https://github.com/vixttha/Version-Issues-Hub/commit/0a484a07bfb72c1b33aee77011b0932463114971).
- Product main: [8d9a6e0e173906ef47429991b7dd0aa10c230678](https://github.com/vixttha/Version-Issues-Hub/commit/8d9a6e0e173906ef47429991b7dd0aa10c230678); installed VIB: [d15dc8df0adc4112677bf3adb36fdf7c4e90afb2](https://github.com/vixttha/Version-Issues-Hub/commit/d15dc8df0adc4112677bf3adb36fdf7c4e90afb2).
- Current qualification: [post-merge run 46949184309](https://github.com/vixttha/Version-Issues-Hub/actions/runs/46949184309); three jobs passed. This is catalog/package validation, not proof of all VIB product acceptance criteria.
- [Canonical idea index](../ideas/INDEX.md) · [Canonical feature index](../features/INDEX.md) · [Upgrade receipt](../VIB-ADOPTION.md).

## Core simplification handoff package

[Core scope](core-simplification/CORE-SCOPE.md) · [Rule dispositions](core-simplification/RULE-DISPOSITION.md) · [Corrective requirements](core-simplification/CORRECTIVE-REQUIREMENTS.md) · [Regression contract](core-simplification/REGRESSION-CONTRACT.md). This package organizes the owner-directed corrective objective; it is not runtime authority, native claim or merge approval.
