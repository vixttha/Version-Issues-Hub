# Version-Issues-Hub Ideas and Features

## Installed catalog

This project uses Provenistem v0.0.2.23 from its [pinned upstream source](https://github.com/vixttha/Provenistem/tree/1b19e2b6f64cd93134a82fb0d599c450e9e62abf/packages/provenistem). Start with the live [idea index](ideas/INDEX.md) and [feature index](features/INDEX.md). Canonical record JSON carries the current lifecycle, evidence, and declared relationships. Catalog validation checks their structure and index freshness. Review evidence and authority separately.

The [December 2 reconciliation](reconciliation/README.md), [catalog observation](reconciliation/catalog.json), and [ledger observation](reconciliation/ledger-observed.json) describe the historical adoption snapshot. It preserves 20 ideas, 14 features, 26 capability areas, 43 assignments and 144 original criteria. Its historical counts and verification observations describe that revision. The eight paths proposed in [PR #81](https://github.com/vixttha/Version-Issues-Hub/pull/81) are already represented in the adoption snapshot. Their research status remains captured.

The catalog workflow verifies the snapshot against its pinned commit and checks the evolving library separately. Use `python tools/library.py build` after authorized record changes. The optional graph artifact includes `ideas.json`, a complete idea navigation list with declared feature links. An empty link list represents an unlinked idea. The artifact also lists features the optional mapper could not represent, with their links retained in navigation.

## Historical project navigation (retained verbatim below)

The following material is the earlier navigation, retained for provenance. Counts, moving branches, candidate statuses and release observations below are historical, not live status.

# Version-Issues-Hub Ideas and Features

Permanent project-local Provenistem workspace, package v0.0.2. This is an adopter library, not the VIB implementation, issue-version ledger, or package authority.

## Existing catalog

- [Ideas](ideas/INDEX.md): six existing historical records.
- [Features](features/INDEX.md): six existing historical records.
- [Agent guide](LIBRARY-AGENT-GUIDE.md) and [adoption instructions](docs/ADOPTION.md).
- Portable package source: [pinned upstream v0.0.2](https://github.com/vixttha/Provenistem/tree/e36fcd6d12633395e9b573228c0797ade9e775b0/packages/provenistem).
- [Prior public catalog validation](https://github.com/vixttha/Version-Issues-Hub/actions/runs/44696174996).

## Current project navigation

The existing records retain their recorded lifecycle states. They are historical planning context, not a live release or implementation verdict. Do not infer VIB completion from them.

| VIB authority | Source |
| --- | --- |
| Owner-locked independent install boundary | [Issue #9](https://github.com/vixttha/Version-Issues-Hub/issues/9) |
| Current development candidate (moving branch; verify head) | [Development branch](https://github.com/vixttha/Version-Issues-Hub/tree/plan/v0.0.0.1) |
| Latest observed candidate at audit intake (eight checkpoints; not a release) | [Exact source](https://github.com/vixttha/Version-Issues-Hub/tree/5495af4356a1509783ce16e215436645e96e3303) |
| Historical issue/version assignments and acceptance (five-checkpoint snapshot) | [Canonical ledger](https://github.com/vixttha/Version-Issues-Hub/blob/ee64cdd7019c3cd279213c490226eb3f89f5fb49/ledger/issue-versions.json) |
| Historical agent workflow (five-checkpoint snapshot) | [VIB workflow](https://github.com/vixttha/Version-Issues-Hub/blob/ee64cdd7019c3cd279213c490226eb3f89f5fb49/install/branch/WORKFLOW.md) |
| Historical candidate validation | [Public push run](https://github.com/vixttha/Version-Issues-Hub/actions/runs/45330061978) |
| Product integration status | [Draft PR #2](https://github.com/vixttha/Version-Issues-Hub/pull/2) |

## Operating boundaries

Read and maintain this library when the owner explicitly requests Provenistem work. Do not implement VIB or route VIB issue registration, feature requests, handoff state, or release decisions into this catalog. VIB owns those decisions in its own package and GitHub issues. Do not create another permanent Provenistem branch, merge this workspace into main, or republish the upstream template. Keep the six existing records and their evidence intact. Do not copy private records into this public repository.

Run `python tools/library.py check` for this populated installation. The existing public Ubuntu/Windows catalog checks and pinned Graphify catalog build are independent of VIB's product acceptance. The upstream blank starter alone uses `--expect-empty`.

## Owner-locked interoperability

**VIB remains independent of Provenistem. They are designed to work together as complementary parts of the same puzzle.** See [owner decision](https://github.com/vixttha/Version-Issues-Hub/issues/9). VIB owns issue-version assignments, workflow, revision-bound verification and integration decisions; Provenistem owns its ideas/features and progress records. Optional read-only references may connect them; either must operate independently. Never infer write authorization, install one from the other, merge template branches, or require the other as a dependency. Changes to interoperability require explicit owner approval.

## Current candidate inventory

[Source](https://github.com/vixttha/Version-Issues-Hub/tree/4fc9ac47462101b941ea2f78fc939d42a9de0032) · [19-checkpoint ledger](https://github.com/vixttha/Version-Issues-Hub/blob/4fc9ac47462101b941ea2f78fc939d42a9de0032/ledger/issue-versions.json) · [Open acceptance #37](https://github.com/vixttha/Version-Issues-Hub/issues/37). Existing six ideas and six features remain historical. Added one research idea and three implemented candidate capability records with acceptance explicitly incomplete. No release membership or owner decision inferred.

## 2026-11-25 — Owner-locked product identity and conflict reconciliation

[Canonical decision VIB-PRODUCT-IDENTITY-001](https://github.com/vixttha/Version-Issues-Hub/issues/9#issuecomment-7172184112) · [Architecture #53](https://github.com/vixttha/Version-Issues-Hub/issues/53). VIB is a permanent project-local dedicated branch, never merged into product main; explicit owner lifecycle decisions remain. Reuse qualifying evidence without transferring acceptance. Six laws unchanged. Private repository execution is research only; free public hosted runners remain this project's policy. The catalog is a non-authoritative planning view, not the VIB ledger or a release decision.

Current catalog: 11 ideas and 14 features. IDEA-000002 and FEAT-000002 preserve the historical solo contract; IDEA-000008 and FEAT-000011 prospectively supersede only global single-active restriction after qualification. IDEA-000004/FEAT-000004 are optional enforcement, not a Standard prerequisite. IDEA-000005's historical release naming is not a restriction on the owner-selected v0.0.1 release. FEAT-000006 is optional navigation. FEAT-000008 fresh same-repository CLI apply is recorded in #37; independent host and owner acceptance still pending. Older navigation and counts above are historical snapshots. New records describe identity, evidence reuse, private-profile research, isolation, parallel handoffs and contention recovery; draft implementation is not integrated, verified or released. Private profiles, advanced test selection and any new mandatory dependency are not authorized. No existing IDs, original evidence or lifecycle history deleted.

[Standard candidate](https://github.com/vixttha/Version-Issues-Hub/tree/7ae6626e44d01d29b11968da28e6debd816f8c06) · [Parallel draft](https://github.com/vixttha/Version-Issues-Hub/pull/55) · [Contention draft](https://github.com/vixttha/Version-Issues-Hub/pull/59) · [Private execution boundary](https://github.com/vixttha/Version-Issues-Hub/blob/7ae6626e44d01d29b11968da28e6debd816f8c06/install/branch/STANDARD.md). All work remains independently owned; no issue-version claim or assignment changes.
