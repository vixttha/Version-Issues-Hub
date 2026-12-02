# VIB README v0.0.2 — claim and evidence record

[Return to README](README.md) · [Reader guide](GUIDE.md) · [Brand and plan](https://github.com/vixttha/Version-Issues-Hub/blob/1d66db5b3e89a26ad5a90d038618d0d485ae14b3/workspace/v0.0.2/README.md)

## Current status — final bounded Head acceptance (2026-11-30)

This section is the current evidence snapshot. The earlier PR #103 and pre-HCR observations below are retained as historical evidence and are not current-state claims.

| Claim | Exact evidence | Boundary |
| --- | --- | --- |
| Canonical bounded Head acceptance | [Canonical acceptance commit d15dc8d](https://github.com/vixttha/Version-Issues-Hub/commit/d15dc8df0adc4112677bf3adb36fdf7c4e90afb2); [issue #96 final comment 7285824131](https://github.com/vixttha/Version-Issues-Hub/issues/96#issuecomment-7285824131) | Accepted incident-only integration disposition with residual criteria preserved; not full checklist completion |
| Canonical disposition published | [Canonical candidate 091ced2](https://github.com/vixttha/Version-Issues-Hub/commit/091ced289f90b9784cc087f24104d337cad987ff) | Published before production synchronization; exact parent and tree retained |
| Product synchronization | [PR #107](https://github.com/vixttha/Version-Issues-Hub/pull/107), [main merge 7aeff32](https://github.com/vixttha/Version-Issues-Hub/commit/7aeff32a060e693af48fbbc385721b7b40065380) | Exact head 62ffdbb; parent c8d1416; no release |
| Canonical/product ledger equality | Blob `639050839eceb27127b53c7d72d5f6836203b6b4` on both refs | 43 assignments, 144 original acceptance criteria; 33 integrated, ten deferred, none staged or active |
| Post-merge ordinary CI | [Contract 46370204110](https://github.com/vixttha/Version-Issues-Hub/actions/runs/46370204110/attempts/1), [checkpoint 46370204168](https://github.com/vixttha/Version-Issues-Hub/actions/runs/46370204168/attempts/1), [adoption 46370204107](https://github.com/vixttha/Version-Issues-Hub/actions/runs/46370204107/attempts/1) | Six actual jobs passed on exact main merge; Ubuntu 427 tests / 423 passed / 4 skipped; Windows 427 / 422 / 5 skipped; Graphify 49 features; Core and External read-only adoption passed |
| CodeRabbit review | [Owner adjudication on PR #107](https://github.com/vixttha/Version-Issues-Hub/pull/107#issuecomment-7269578795) | Both inline findings were adjudicated and both review threads resolved |
| HCR-001 installed runtime | [PR #106 merge c8d1416](https://github.com/vixttha/Version-Issues-Hub/commit/c8d14165a832ea21085338a15aa4950b16f850c9), [installed package f159ade](https://github.com/vixttha/Version-Issues-Hub/commit/f159ade0c40350e0db88fce1216c3eb2c66e554b), [run 46354659160 attempt 2](https://github.com/vixttha/Version-Issues-Hub/actions/runs/46354659160/attempts/2) | Exact installed source read-only verified; 14 package hashes matched; duplicate installation refused; runtime compatibility only |
| Existing issue closure | [Issue #96](https://github.com/vixttha/Version-Issues-Hub/issues/96), event 37586012361, event commit `824c13ac7a8970c887a0d31a0640c694715973cf` | Already closed at 2026-11-29T01:46:17Z; closure event at 01:46:18Z predates final synchronization and is distinct from merge 7aeff32; reconciled by observation only, no reopen/reclose |

### Final acceptance limits

- Original criteria: verified [4,5,7,9,10], bounded [3,6,8], pending [1,2,11,12].
- Supplemental criteria: verified [1–18,21,26,27,31–33], prepared [19,20,22–25,28–30], pending [34–36].
- The 99 previous handoff history records remain unchanged; final Head acceptance is appended at index 99. Canonical handoff is idle.
- Ten other assignments remain deferred. Bounded automation inventory, branch ownership/dependency, historical substantive/provenance and external-session limitations remain disclosed.
- **Strict historical validation remains BLOCKED.** No normal validator success, missing PR association metadata, criterion waiver or invented evidence is claimed. HCR-001 does not replace PR #103 historical proof.
- No release, .44/.45, advanced qualification, optional activation, hold lift or external adopter write is authorized. The README remains draft-only and unpublished.


## Historical product status at the original reader snapshot (before HCR-001 and PR #107)

| Claim | Evidence | Boundary |
| --- | --- | --- |
| Product PR #103 merged | [PR #103](https://github.com/vixttha/Version-Issues-Hub/pull/103), [merge](https://github.com/vixttha/Version-Issues-Hub/commit/836db80328d52b154d71c9daa8582f80076a6486) | Actual product merge, not a release or canonical acceptance |
| GitHub issue #96 closed | [Issue #96](https://github.com/vixttha/Version-Issues-Hub/issues/96) | Does not prove canonical closure |
| Head recovery still active | [Exact installed handoff](https://github.com/vixttha/Version-Issues-Hub/blob/a131df86537e60daeb2a77c366f4377f66010a7f/ledger/handoff.json) | Recovery-only note; structured qualifying evidence list empty |
| Installed source remains earlier pin | [Manifest](https://github.com/vixttha/Version-Issues-Hub/blob/a131df86537e60daeb2a77c366f4377f66010a7f/vib-install.json) | No .43 upgrade claimed |
| One agent, five sequential phases | [Owner law](https://github.com/vixttha/Version-Issues-Hub/blob/836db80328d52b154d71c9daa8582f80076a6486/AGENTS.md) | Standard design; no independent-host trials |
| Standard does not enforce arbitrary merges | [Standard](https://github.com/vixttha/Version-Issues-Hub/blob/836db80328d52b154d71c9daa8582f80076a6486/install/branch/STANDARD.md) | Optional hard gate separately authorized and proven |
| License scope | [License](https://github.com/vixttha/Version-Issues-Hub/blob/836db80328d52b154d71c9daa8582f80076a6486/LICENSE), [notice](https://github.com/vixttha/Version-Issues-Hub/blob/836db80328d52b154d71c9daa8582f80076a6486/VIB-NOTICE.md) | No general commercial permission or brand grant |

## Historical durability review snapshot

The reviewed canonical revision is [12963de3490f9f1310244066d22666355440436d](https://github.com/vixttha/Version-Issues-Hub/tree/12963de3490f9f1310244066d22666355440436d), distinct from the immutable reader fixture above. The generated status in [DRAFT.md](README.md) is derived from its manifest, ledger and handoff; PR, issue and public-release observations are recorded separately in [source-lock.json](source-lock.json). They remain historical observations, not acceptance or current live claims. The [durability procedure](DURABILITY.md) detects drift when invoked and fails strict freshness review with stale or unavailable sources.

## Historical PR #103 product checks

Run metadata and job conclusions were read at exact product merge `836db80328d52b154d71c9daa8582f80076a6486`. These six jobs were successful; this is not a new qualification or independent claim-level acceptance. Test totals/skips are not quoted without reviewing full logs.

| Run / attempt | Job | Runner | Observed |
| --- | --- | --- | --- |
| [46212702348 / 1](https://github.com/vixttha/Version-Issues-Hub/actions/runs/46212702348/attempts/1) | [verify](https://github.com/vixttha/Version-Issues-Hub/actions/runs/46212702348/job/141189747350) | Ubuntu | Success |
| [46212702348 / 1](https://github.com/vixttha/Version-Issues-Hub/actions/runs/46212702348/attempts/1) | [verify-windows](https://github.com/vixttha/Version-Issues-Hub/actions/runs/46212702348/job/141189747105) | Windows | Success |
| [46212702348 / 1](https://github.com/vixttha/Version-Issues-Hub/actions/runs/46212702348/attempts/1) | [graphify](https://github.com/vixttha/Version-Issues-Hub/actions/runs/46212702348/job/141189747403) | Ubuntu | Success |
| [46212702253 / 1](https://github.com/vixttha/Version-Issues-Hub/actions/runs/46212702253/attempts/1) | [live (core)](https://github.com/vixttha/Version-Issues-Hub/actions/runs/46212702253/job/141189747085) | Ubuntu | Success |
| [46212702253 / 1](https://github.com/vixttha/Version-Issues-Hub/actions/runs/46212702253/attempts/1) | [live (external)](https://github.com/vixttha/Version-Issues-Hub/actions/runs/46212702253/job/141189747308) | Ubuntu | Success |
| [46212702323 / 1](https://github.com/vixttha/Version-Issues-Hub/actions/runs/46212702323/attempts/1) | [contract](https://github.com/vixttha/Version-Issues-Hub/actions/runs/46212702323/job/141189747129) | Ubuntu | Success |

The installed handoff separately records premerge attempts and tree identity, but its structured qualifying evidence list remains empty because PR metadata association is unresolved. Do not reinterpret these successful runs as accepted historical criterion mappings.

## Reader verification

The v0.0.2 quickstart intentionally uses a pinned Git object instead of an old CLI querying mutable live state. [Preparation run 46218290683](https://github.com/vixttha/Version-Issues-Hub/actions/runs/46218290683) failed the legacy reader replay: historical source `114a22196eab578b3053002f8eb7af935b26fe89` refused the current package as unsupported or missing paths. Static brand and navigation checks passed; the failure is retained as evidence, not retroactively relabeled. The old accepted README and its exact static validator remain unchanged. The current reader workflow checks the new snapshot route, rather than re-running the obsolete live assertion. It does not waive the actual installed-runtime mismatch or replace product tests.

The ordinary checks are the existing README HQ structural checker and navigation regressions, Graphify map checks, old static presentation regression, selected catalog record integrity, exact asset bytes and source links, current documented read-only commands, and live GitHub draft rendering. See [README HQ Actions](https://github.com/vixttha/Version-Issues-Hub/actions/workflows/readme-hq.yml) for actual outcomes. Passing these checks does not authorize rollout. The original v0.0.2 exact candidate passed all four jobs on [attempt 2](https://github.com/vixttha/Version-Issues-Hub/actions/runs/46219090187/attempts/2). This remains historical evidence.

Full product reproduction is separate: see the [product workflow directory](https://github.com/vixttha/Version-Issues-Hub/tree/836db80328d52b154d71c9daa8582f80076a6486/.github/workflows) and [Standard contract](https://github.com/vixttha/Version-Issues-Hub/blob/836db80328d52b154d71c9daa8582f80076a6486/install/branch/STANDARD.md). Do not start held qualification campaigns, historical independent trials, benchmarks or live mutations from README instructions. At that earlier snapshot, no .43 runtime upgrade, final bounded integration disposition, host certification, release artifact, commercial clearance or homepage publication was claimed.

## Publication boundary

This README and assets are reviewed on the permanent README HQ workspace only. The dynamic status and source pins in this refresh are current at canonical receipt d15dc8df and product main 7aeff32. Before separately authorized homepage publication, verify the default-branch root README destination, adapt relative GUIDE/EVIDENCE and asset links, compare exact final bytes, and test keyboard access, visible focus and actual wide/narrow homepage rendering. No publication-path result is claimed from the workspace draft render.
