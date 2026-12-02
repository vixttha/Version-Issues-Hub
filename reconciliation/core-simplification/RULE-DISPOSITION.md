# VIB-CSDF-RULES-001 — Rule disposition matrix

Revision 1 · 2026-12-02 · Owner-directed planning baseline for Codex review. Not an execution receipt, native claim, product merge, package upgrade or release authorization. The four records are complementary navigation/requirements, not another governance layer. Original records remain authoritative historical evidence; current proposed rule dispositions supersede only after legitimate product correction and integration.

## Interpretation
KEEP protects the current operation; REMOVE removes an active prerequisite, not evidence; SIMPLIFY consolidates or narrows only after proof; ADVISORY reports; REPLACE/CORRECT fixes compatibility; OPTIONAL/HELD preserves disabled or research functionality. These 35 families consolidate runtime and active document restrictions, not a new permission engine. Historical law changes must be explicitly recognized. The matrix is not an exhaustive formal reachability proof; see source locator appendix for code-level review coverage and remaining dynamic checks.

| ID | Rule | Disposition | Source consumer(s) | Requirement | Boundary |
|---|---|---|---|---|---|
| R01 | Stable issue/version identity, unique assignments and ordered criteria | KEEP | checkpoint.py bindings/check_history/register; session.py check_issue_delta | C03,C04 | No remapping, duplicate, deletion or silent criteria edit. |
| R02 | Fixed version arity and prefix allocation | REPLACE | checkpoint.py LINE/VERSION/register/receipt; install.py BASELINE/install; session.py load/claim; gate.py and standard.py | C03 | Shared bounded numeric parser; exact immediate parent; preserve old IDs. |
| R03 | Empty ledger always allocates .1 | CORRECT | checkpoint.py register; install.py install; lifecycle.py upgrade | C04 | Owner-reviewed per-line historical high-water mark; no fake issue mappings or proof. |
| R04 | One active lane and legal transitions | KEEP | session.py validate_handoff/claim/advance/finish/verify_active_transition/verify_initial_claim | C01,C05 | One agent; return to Head; no arbitrary phase skip. |
| R05 | Ordinary unrelated historical debt clearance | REMOVE | session.py recovery_plan/claim/save (revalidate_claim_and_deferrals); installed equivalents; active docs | C01 | Remove prerequisite everywhere, not historical obligations. |
| R06 | Historical debt inventory, recovery suggestions | ADVISORY | session.py unresolved_integration_debt/outstanding_integration_records/debt_first_plan/recovery_plan | C01,C06 | Report without gate; no unrelated remote checks required for eligible claim. |
| R07 | Expiring named-next-issue deferral authorization | REMOVE | session.py require_integration_debt_clear/check_deferral; WORKFLOW.md | C01,C06 | Retire as ordinary prerequisite; validate explicit legacy policy when actually used; preserve old receipt. |
| R08 | Recovery-only claim special permission | SIMPLIFY | session.py recovery_claim_binding/check_recovery_claim/claim/save | C01,C05,C06 | Normal eligible same-issue recovery; retain legacy receipt/explicit policy validation until compatible retirement. |
| R09 | Pending/executing closure blocks all state writes | SIMPLIFY | session.py pending_closure/claim/reconcile/save/closure_plan/complete_closure; lifecycle.py idle_state | C05 | Keep fence where a pending/unknown external mutation conflicts; prove safe disjoint operation or retain guard; no global weakening on assumption. |
| R10 | Owner-held issues and experimental activation | KEEP | session.py require_unheld_scope/require_experimental_parallel; AGENTS.md | C01,C08 | Hold on affected issue only; #37/#40/#53 remain held, historical readers do not activate experiments. |
| R11 | Explicit claim scope, actual open issue and reserved decisions | KEEP | session.py get_issue/claim; self_use_preflight.py verify_scope; AGENTS.md | C05,C08 | No fabricated claim, no PR as issue; owner-reserved changes remain approved. |
| R12 | Routine repeated owner prompts and duplicated scope checks | SIMPLIFY | AGENTS.md; self_use_preflight.py validate_scope/assert_scope_paths/verify_scope; session.py publication | C05,C08 | Reuse actual authorization; revalidate exact state, not owner approval again; do not remove scope safety. |
| R13 | Product identity, provenance and lineage | KEEP | install.py product_target/source_files; session.py load/require_product_lineage; lifecycle.py current | C05,C07 | Refuse wrong target or lost reviewed lineage; optimize redundant reads only with proof. |
| R14 | Stale candidate/base/run attempt and exact evidence mapping | KEEP | session.py integration_snapshot/require_fresh_snapshot/verify_candidate_runs; standard.py check_pr_run/check_test; gate.py | C02,C05 | No unrelated green check or stale attempt; revalidation limited to affected proof. |
| R15 | Standard v1 complete success semantics | KEEP | standard.py _validate_policy/evaluate/_verify_merged_destination; gate.py evaluate_scope | C02 | No fallback from failed v1; preserve exact original behavior for strict success. |
| R16 | Cannot represent partial bounded acceptance | CORRECT | standard.py _validate_policy/_verify_integration; session.py finish/reconcile/inspect; approved ACDS r1 | C02 | Typed separate disposition and evidence; only approved deferrable residuals; durable successor. |
| R17 | Per-fix unresolved integration and historical archive selection | KEEP | session.py require_all_fixes_resolved/reconcile_historical_integration/reconcile_historical_batch | C02,C06 | Do not confuse removing unrelated claim gate with discharging a different fix on the same issue. |
| R18 | Historical proof and distinct merge/closure/release outcomes | KEEP | session.py engineering_receipt/finish_engineering/closure_receipt/verify_closure_basis; standard.py | C02,C06 | No closure or engineering merge implies production acceptance. |
| R19 | Exact legacy policy windows for actual reserved writes | KEEP | session.py check_deferral/check_recovery_claim/check_replacement_approval/save; standard.py incident_approval | C02,C05,C06 | Expiry still applies to explicit policy it binds; never used to gate unrelated ordinary claims. |
| R20 | Incident-specific Code Stack / malformed .43 authority | SIMPLIFY | standard.py incident_* / verify_incident_recovery; lifecycle.py code_stack_head_*; self_use_preflight.py verify_043_scope_genesis/verify_forward_recovery_authority | C05,C08 | Isolate legacy compatibility, never general fallback or self-authorization; preserve proof and tests. |
| R21 | Publication issue delta, lease, exact commit/tree readback | KEEP | session.py check_issue_delta/save/verify_operation_commit/confirm_handoff; install.py read_ref/wait_ref | C05 | No force; no blind retry ambiguous PATCH; no claim of cross-ref atomicity. |
| R22 | Recovery journal, stale transport and contention | SIMPLIFY | session.py persist_recovery_ticket/inspect_pending/inspect_operation/retry_scope/validate_retry_history/recover_save; install.py API | C05 | Keep bounded GET retry, proof and idempotent recovery; no mandatory local journal or parallel campaign. |
| R23 | Installation, target collision and exact package provenance | KEEP | install.py install/pinned_package/require_publishable_package; lifecycle.py upgrade | C04,C07 | No silent overwrite, license migration or unreviewed upgrade. |
| R24 | Upgrade globally blocked by unrelated debt | SIMPLIFY | lifecycle.py upgrade/deferred_package_binding/check_deferred_package_policy | C07 | Allow qualified byte-preserving compatible upgrade with outstanding obligations; keep active/conflicting/unsupported state and exact package owner approval fences. |
| R25 | Retirement with unresolved obligations | KEEP | lifecycle.py prepare_retirement | C07 | Destructive lifecycle differs from ordinary claim; do not lose recoverability. No automatic retirement. |
| R26 | Optional hard enforcement | OPTIONAL | gate.py publish/revoke; GATE.md | C08 | Disabled by default; no required App/ruleset; preserve historic code and controls. |
| R27 | Parallel handoff and multi-host qualification | HELD | session.py PARALLEL_HANDOFF_SCHEMA / require_experimental_parallel; docs qualification; #37/#53 | C08 | Historical compatible readers only; no activation or advanced campaigns. |
| R28 | Ordinary CI exact checkout, receipts, public runners | KEEP | checkpoint.py receipt/receipts; acceptance_snapshot.py; .github/workflows/verify-checkpoint.yml | C09 | Use current ordinary matrix; no paid/new infrastructure; record skipped tests accurately. |
| R29 | Graph/evidence metadata anchors and label validation | CORRECT | tools/graphify_evidence.py; docs/receipt-evidence.json; tests/test_graphify_evidence.py | C09 | Existing optional graph support: exact anchors and mapper constraints; no runtime dependency. |
| R30 | Companion independence and current catalog navigation | KEEP | AGENTS.md; ENGINEERING-LAWS.md; installed README; Provenistem PROJECT.md | C10 | Read-only links; no mandatory peer or automatic cross-branch changes. |
| R31 | Fixed catalog inventory, hashes and verification=false | REPLACE | Provenistem reconciliation/verify.py; tools/catalog_graph.py | C10 | Historical snapshot checks remain at immutable pin; validate evolving records separately; include unlinked ideas as actual nodes. |
| R32 | Historical release/branding/private profiles/repo-wide administration | HELD | issues #40/#45/#108; IDEA-000011/020; FEAT-000014 | C08,C10 | No unrelated scope; preserve proposals; no automatic issue closure. |
| R33 | Strict schema, malformed inputs and bounded diagnostics | KEEP | checkpoint.py parse_json/require; install.py response_object/response_rows/API; all validators | C05 | Reject duplicate keys, nonfinite inputs, invalid IDs/types/partial collections; no sensitive logs. |
| R34 | Historical pilot and read-only adopter checks | OPTIONAL | tools/live_acceptance.py/live_lifecycle.py/pilot_refs.py; workflows/live-acceptance.yml | C08,C09 | Retain existing ordinary read-only checks where applicable; no external write or new independent trial. |
| R35 | Separate exact product integration and package adoption authority | KEEP | AGENTS.md; installed WORKFLOW/LIFECYCLE; lifecycle.py upgrade; standard.py | C07,C08 | No automatic merge/upgrade, no synthetic native checkpoint; current installed package unchanged until reviewed transition. |

## Required supersession
R05/R07 replace the .43 cross-issue gate in ordinary Standard only. The current installed and source implementations both have it; source [claim](https://github.com/vixttha/Version-Issues-Hub/blob/8d9a6e0e173906ef47429991b7dd0aa10c230678/tools/session.py#L1678), [guard](https://github.com/vixttha/Version-Issues-Hub/blob/8d9a6e0e173906ef47429991b7dd0aa10c230678/tools/session.py#L1597), [publication](https://github.com/vixttha/Version-Issues-Hub/blob/8d9a6e0e173906ef47429991b7dd0aa10c230678/tools/session.py#L2607), [installed guard](https://github.com/vixttha/Version-Issues-Hub/blob/d15dc8df0adc4112677bf3adb36fdf7c4e90afb2/tools/session.py#L1528). PR122 changes these paths but is not merged. Do not make a permanent debt waiver mechanism, add a new gate, or treat a retired prerequisite as a retired obligation. A live pending external mutation remains a distinct safety issue. Ordinary Standard v1 and optional enforcement cannot be weakened to implement ACDS. Existing owner-held scope and source-level limitations remain visible.


## Source locator appendix — review coverage, not formal proof

Inspected all twelve tracked Python modules under tools/ at exact product main 8d9a6e0e173906ef47429991b7dd0aa10c230678. This mechanical inventory indexes lines containing explicit raise/assert/CLI argument/error markers by enclosing top-level definition; it is deliberately an aid to the semantic rule matrix, not a count of distinct rules. It may include rethrows, CLI options and string matches and does not discover all implicit branches, callbacks, dynamic behavior or external GitHub settings. Mixed functions have multiple dispositions; apply the specific rule rows above and review the actual condition, not just the enclosing module. Codex must inspect all relevant control paths and resolve remaining ambiguity under the existing scope, not add another gate.

| Module | Explicit locator occurrences | Relevant rule families |
|---|---:|---|
| [tools/checkpoint.py](https://github.com/vixttha/Version-Issues-Hub/blob/8d9a6e0e173906ef47429991b7dd0aa10c230678/tools/checkpoint.py) | 40 | R01,R02,R03,R28,R33 |
| [tools/install.py](https://github.com/vixttha/Version-Issues-Hub/blob/8d9a6e0e173906ef47429991b7dd0aa10c230678/tools/install.py) | 55 | R02,R03,R13,R21,R22,R23,R33,R35 |
| [tools/lifecycle.py](https://github.com/vixttha/Version-Issues-Hub/blob/8d9a6e0e173906ef47429991b7dd0aa10c230678/tools/lifecycle.py) | 71 | R09,R13,R20,R23,R24,R25,R35 |
| [tools/standard.py](https://github.com/vixttha/Version-Issues-Hub/blob/8d9a6e0e173906ef47429991b7dd0aa10c230678/tools/standard.py) | 79 | R14,R15,R16,R18,R19,R20,R26 |
| [tools/gate.py](https://github.com/vixttha/Version-Issues-Hub/blob/8d9a6e0e173906ef47429991b7dd0aa10c230678/tools/gate.py) | 54 | R14,R15,R16,R26,R33 |
| [tools/self_use_preflight.py](https://github.com/vixttha/Version-Issues-Hub/blob/8d9a6e0e173906ef47429991b7dd0aa10c230678/tools/self_use_preflight.py) | 47 | R11,R12,R13,R20,R28 |
| [tools/session.py](https://github.com/vixttha/Version-Issues-Hub/blob/8d9a6e0e173906ef47429991b7dd0aa10c230678/tools/session.py) | 421 | R01,R04–R22,R33,R35 |
| [tools/acceptance_snapshot.py](https://github.com/vixttha/Version-Issues-Hub/blob/8d9a6e0e173906ef47429991b7dd0aa10c230678/tools/acceptance_snapshot.py) | 6 | R22,R28 |
| [tools/live_acceptance.py](https://github.com/vixttha/Version-Issues-Hub/blob/8d9a6e0e173906ef47429991b7dd0aa10c230678/tools/live_acceptance.py) | 60 | R28,R34 |
| [tools/live_lifecycle.py](https://github.com/vixttha/Version-Issues-Hub/blob/8d9a6e0e173906ef47429991b7dd0aa10c230678/tools/live_lifecycle.py) | 38 | R23,R34,R35 |
| [tools/pilot_refs.py](https://github.com/vixttha/Version-Issues-Hub/blob/8d9a6e0e173906ef47429991b7dd0aa10c230678/tools/pilot_refs.py) | 11 | R21,R23,R34 |
| [tools/graphify_evidence.py](https://github.com/vixttha/Version-Issues-Hub/blob/8d9a6e0e173906ef47429991b7dd0aa10c230678/tools/graphify_evidence.py) | 5 | R29 |

### tools/checkpoint.py

- `unique_keys`: [line 26](https://github.com/vixttha/Version-Issues-Hub/blob/8d9a6e0e173906ef47429991b7dd0aa10c230678/tools/checkpoint.py#L26).
- `reject_constant`: [line 32](https://github.com/vixttha/Version-Issues-Hub/blob/8d9a6e0e173906ef47429991b7dd0aa10c230678/tools/checkpoint.py#L32).
- `finite_float`: [line 38](https://github.com/vixttha/Version-Issues-Hub/blob/8d9a6e0e173906ef47429991b7dd0aa10c230678/tools/checkpoint.py#L38).
- `require`: [line 49](https://github.com/vixttha/Version-Issues-Hub/blob/8d9a6e0e173906ef47429991b7dd0aa10c230678/tools/checkpoint.py#L49).
- `bindings`: [line 61](https://github.com/vixttha/Version-Issues-Hub/blob/8d9a6e0e173906ef47429991b7dd0aa10c230678/tools/checkpoint.py#L61); additional locators 67, 70, 73, 78, 80, 82.
- `check_history`: [line 94](https://github.com/vixttha/Version-Issues-Hub/blob/8d9a6e0e173906ef47429991b7dd0aa10c230678/tools/checkpoint.py#L94); additional locators 99, 101.
- `register`: [line 107](https://github.com/vixttha/Version-Issues-Hub/blob/8d9a6e0e173906ef47429991b7dd0aa10c230678/tools/checkpoint.py#L107); additional locators 112.
- `check_receipt_scope`: [line 144](https://github.com/vixttha/Version-Issues-Hub/blob/8d9a6e0e173906ef47429991b7dd0aa10c230678/tools/checkpoint.py#L144); additional locators 149, 155, 157, 161.
- `verify_fix_ancestry`: [line 166](https://github.com/vixttha/Version-Issues-Hub/blob/8d9a6e0e173906ef47429991b7dd0aa10c230678/tools/checkpoint.py#L166); additional locators 169.
- `receipt`: [line 177](https://github.com/vixttha/Version-Issues-Hub/blob/8d9a6e0e173906ef47429991b7dd0aa10c230678/tools/checkpoint.py#L177); additional locators 179, 183, 194, 196, 200, 202.
- `receipts`: [line 243](https://github.com/vixttha/Version-Issues-Hub/blob/8d9a6e0e173906ef47429991b7dd0aa10c230678/tools/checkpoint.py#L243); additional locators 247, 249.
- `main`: [line 263](https://github.com/vixttha/Version-Issues-Hub/blob/8d9a6e0e173906ef47429991b7dd0aa10c230678/tools/checkpoint.py#L263); additional locators 265, 266, 267, 269, 270, 272.

### tools/install.py

- `raise_cli_delay`: [line 81](https://github.com/vixttha/Version-Issues-Hub/blob/8d9a6e0e173906ef47429991b7dd0aa10c230678/tools/install.py#L81).
- `GitHub`: [line 164](https://github.com/vixttha/Version-Issues-Hub/blob/8d9a6e0e173906ef47429991b7dd0aa10c230678/tools/install.py#L164); additional locators 170, 174, 180.
- `require`: [line 185](https://github.com/vixttha/Version-Issues-Hub/blob/8d9a6e0e173906ef47429991b7dd0aa10c230678/tools/install.py#L185).
- `repo_path`: [line 191](https://github.com/vixttha/Version-Issues-Hub/blob/8d9a6e0e173906ef47429991b7dd0aa10c230678/tools/install.py#L191).
- `response_object`: [line 204](https://github.com/vixttha/Version-Issues-Hub/blob/8d9a6e0e173906ef47429991b7dd0aa10c230678/tools/install.py#L204).
- `response_rows`: [line 210](https://github.com/vixttha/Version-Issues-Hub/blob/8d9a6e0e173906ef47429991b7dd0aa10c230678/tools/install.py#L210).
- `read_ref`: [line 224](https://github.com/vixttha/Version-Issues-Hub/blob/8d9a6e0e173906ef47429991b7dd0aa10c230678/tools/install.py#L224); additional locators 228, 232.
- `wait_ref`: [line 246](https://github.com/vixttha/Version-Issues-Hub/blob/8d9a6e0e173906ef47429991b7dd0aa10c230678/tools/install.py#L246); additional locators 247.
- `read_text`: [line 254](https://github.com/vixttha/Version-Issues-Hub/blob/8d9a6e0e173906ef47429991b7dd0aa10c230678/tools/install.py#L254); additional locators 256, 260.
- `pinned_package`: [line 270](https://github.com/vixttha/Version-Issues-Hub/blob/8d9a6e0e173906ef47429991b7dd0aa10c230678/tools/install.py#L270); additional locators 273, 276, 278, 283.
- `source_files`: [line 291](https://github.com/vixttha/Version-Issues-Hub/blob/8d9a6e0e173906ef47429991b7dd0aa10c230678/tools/install.py#L291).
- `require_publishable_package`: [line 306](https://github.com/vixttha/Version-Issues-Hub/blob/8d9a6e0e173906ef47429991b7dd0aa10c230678/tools/install.py#L306); additional locators 316.
- `product_target`: [line 339](https://github.com/vixttha/Version-Issues-Hub/blob/8d9a6e0e173906ef47429991b7dd0aa10c230678/tools/install.py#L339); additional locators 343, 355.
- `install`: [line 367](https://github.com/vixttha/Version-Issues-Hub/blob/8d9a6e0e173906ef47429991b7dd0aa10c230678/tools/install.py#L367); additional locators 369, 371, 374, 377, 382, 385, 387, 390, 392, 395, 427, 429, 442, 447, 449, 454, 456.
- `main`: [line 462](https://github.com/vixttha/Version-Issues-Hub/blob/8d9a6e0e173906ef47429991b7dd0aa10c230678/tools/install.py#L462); additional locators 463, 464, 465, 466, 467, 468, 469, 473.

### tools/lifecycle.py

- `tree_entries`: [line 15](https://github.com/vixttha/Version-Issues-Hub/blob/8d9a6e0e173906ef47429991b7dd0aa10c230678/tools/lifecycle.py#L15); additional locators 19, 26, 29.
- `idle_state`: [line 44](https://github.com/vixttha/Version-Issues-Hub/blob/8d9a6e0e173906ef47429991b7dd0aa10c230678/tools/lifecycle.py#L44); additional locators 46, 50.
- `current`: [line 60](https://github.com/vixttha/Version-Issues-Hub/blob/8d9a6e0e173906ef47429991b7dd0aa10c230678/tools/lifecycle.py#L60); additional locators 63.
- `staged_upgrade_scope`: [line 73](https://github.com/vixttha/Version-Issues-Hub/blob/8d9a6e0e173906ef47429991b7dd0aa10c230678/tools/lifecycle.py#L73); additional locators 76, 87, 99.
- `deferred_package_binding`: [line 117](https://github.com/vixttha/Version-Issues-Hub/blob/8d9a6e0e173906ef47429991b7dd0aa10c230678/tools/lifecycle.py#L117); additional locators 121, 142.
- `check_deferred_package_policy`: [line 162](https://github.com/vixttha/Version-Issues-Hub/blob/8d9a6e0e173906ef47429991b7dd0aa10c230678/tools/lifecycle.py#L162); additional locators 166, 171, 177.
- `code_stack_head_state`: [line 188](https://github.com/vixttha/Version-Issues-Hub/blob/8d9a6e0e173906ef47429991b7dd0aa10c230678/tools/lifecycle.py#L188).
- `code_stack_head_binding`: [line 200](https://github.com/vixttha/Version-Issues-Hub/blob/8d9a6e0e173906ef47429991b7dd0aa10c230678/tools/lifecycle.py#L200); additional locators 203.
- `check_code_stack_head_policy`: [line 215](https://github.com/vixttha/Version-Issues-Hub/blob/8d9a6e0e173906ef47429991b7dd0aa10c230678/tools/lifecycle.py#L215).
- `upgrade`: [line 224](https://github.com/vixttha/Version-Issues-Hub/blob/8d9a6e0e173906ef47429991b7dd0aa10c230678/tools/lifecycle.py#L224); additional locators 227, 229, 232, 238, 241, 246, 250, 254, 256, 258, 262, 266, 269, 272, 277, 305, 308, 316, 319, 322, 340, 358, 361, 369, 385, 387.
- `prepare_retirement`: [line 393](https://github.com/vixttha/Version-Issues-Hub/blob/8d9a6e0e173906ef47429991b7dd0aa10c230678/tools/lifecycle.py#L393); additional locators 397, 400, 407.
- `main`: [line 417](https://github.com/vixttha/Version-Issues-Hub/blob/8d9a6e0e173906ef47429991b7dd0aa10c230678/tools/lifecycle.py#L417); additional locators 418, 421, 422, 423, 424, 425, 426, 427, 428, 431, 432, 436, 443, 446, 451.

### tools/standard.py

- `_validate_policy`: [line 15](https://github.com/vixttha/Version-Issues-Hub/blob/8d9a6e0e173906ef47429991b7dd0aa10c230678/tools/standard.py#L15); additional locators 25, 28, 34, 38, 41, 47.
- `check_pr_run`: [line 57](https://github.com/vixttha/Version-Issues-Hub/blob/8d9a6e0e173906ef47429991b7dd0aa10c230678/tools/standard.py#L57); additional locators 63, 66, 75, 79.
- `check_test`: [line 85](https://github.com/vixttha/Version-Issues-Hub/blob/8d9a6e0e173906ef47429991b7dd0aa10c230678/tools/standard.py#L85); additional locators 99, 105, 109, 113, 117.
- `verify_active_head_recovery`: [line 130](https://github.com/vixttha/Version-Issues-Hub/blob/8d9a6e0e173906ef47429991b7dd0aa10c230678/tools/standard.py#L130); additional locators 137, 144, 147, 151, 159, 172, 178, 185, 191, 194, 204.
- `incident_state`: [line 266](https://github.com/vixttha/Version-Issues-Hub/blob/8d9a6e0e173906ef47429991b7dd0aa10c230678/tools/standard.py#L266); additional locators 273, 283, 286, 290, 295.
- `incident_approval`: [line 304](https://github.com/vixttha/Version-Issues-Hub/blob/8d9a6e0e173906ef47429991b7dd0aa10c230678/tools/standard.py#L304); additional locators 308.
- `incident_matrix`: [line 319](https://github.com/vixttha/Version-Issues-Hub/blob/8d9a6e0e173906ef47429991b7dd0aa10c230678/tools/standard.py#L319); additional locators 322, 325, 330, 333.
- `incident_premerge`: [line 350](https://github.com/vixttha/Version-Issues-Hub/blob/8d9a6e0e173906ef47429991b7dd0aa10c230678/tools/standard.py#L350); additional locators 357, 360, 364, 366, 379, 391, 396, 400.
- `incident_upgrade_identity`: [line 408](https://github.com/vixttha/Version-Issues-Hub/blob/8d9a6e0e173906ef47429991b7dd0aa10c230678/tools/standard.py#L408); additional locators 414, 417, 426.
- `verify_incident_recovery`: [line 431](https://github.com/vixttha/Version-Issues-Hub/blob/8d9a6e0e173906ef47429991b7dd0aa10c230678/tools/standard.py#L431); additional locators 435, 442, 447.
- `_verify_integration`: [line 465](https://github.com/vixttha/Version-Issues-Hub/blob/8d9a6e0e173906ef47429991b7dd0aa10c230678/tools/standard.py#L465); additional locators 470, 479, 495, 499, 504.
- `_verify_merged_destination`: [line 514](https://github.com/vixttha/Version-Issues-Hub/blob/8d9a6e0e173906ef47429991b7dd0aa10c230678/tools/standard.py#L514); additional locators 526, 531, 538, 542, 547, 576, 579.
- `evaluate`: [line 586](https://github.com/vixttha/Version-Issues-Hub/blob/8d9a6e0e173906ef47429991b7dd0aa10c230678/tools/standard.py#L586); additional locators 598, 600.
- `main`: [line 609](https://github.com/vixttha/Version-Issues-Hub/blob/8d9a6e0e173906ef47429991b7dd0aa10c230678/tools/standard.py#L609); additional locators 610.

### tools/gate.py

- `positive`: [line 18](https://github.com/vixttha/Version-Issues-Hub/blob/8d9a6e0e173906ef47429991b7dd0aa10c230678/tools/gate.py#L18).
- `nonempty_list`: [line 23](https://github.com/vixttha/Version-Issues-Hub/blob/8d9a6e0e173906ef47429991b7dd0aa10c230678/tools/gate.py#L23).
- `validate_policy`: [line 28](https://github.com/vixttha/Version-Issues-Hub/blob/8d9a6e0e173906ef47429991b7dd0aa10c230678/tools/gate.py#L28); additional locators 38, 41, 47, 51, 53, 60.
- `exact_collection`: [line 65](https://github.com/vixttha/Version-Issues-Hub/blob/8d9a6e0e173906ef47429991b7dd0aa10c230678/tools/gate.py#L65); additional locators 69.
- `assert_current_pr`: [line 80](https://github.com/vixttha/Version-Issues-Hub/blob/8d9a6e0e173906ef47429991b7dd0aa10c230678/tools/gate.py#L80); additional locators 82, 85.
- `check_ancestry`: [line 91](https://github.com/vixttha/Version-Issues-Hub/blob/8d9a6e0e173906ef47429991b7dd0aa10c230678/tools/gate.py#L91).
- `check_test`: [line 98](https://github.com/vixttha/Version-Issues-Hub/blob/8d9a6e0e173906ef47429991b7dd0aa10c230678/tools/gate.py#L98); additional locators 102, 104, 107, 112, 124, 128, 133.
- `evaluate_scope`: [line 143](https://github.com/vixttha/Version-Issues-Hub/blob/8d9a6e0e173906ef47429991b7dd0aa10c230678/tools/gate.py#L143); additional locators 151, 154, 160, 168, 175, 177, 181, 188, 190, 200.
- `assert_gate_identity`: [line 217](https://github.com/vixttha/Version-Issues-Hub/blob/8d9a6e0e173906ef47429991b7dd0aa10c230678/tools/gate.py#L217); additional locators 220.
- `publish`: [line 233](https://github.com/vixttha/Version-Issues-Hub/blob/8d9a6e0e173906ef47429991b7dd0aa10c230678/tools/gate.py#L233); additional locators 244, 247, 264, 267, 270, 273, 280, 284.
- `revoke`: [line 292](https://github.com/vixttha/Version-Issues-Hub/blob/8d9a6e0e173906ef47429991b7dd0aa10c230678/tools/gate.py#L292); additional locators 296, 306, 309.
- `main`: [line 315](https://github.com/vixttha/Version-Issues-Hub/blob/8d9a6e0e173906ef47429991b7dd0aa10c230678/tools/gate.py#L315); additional locators 316, 318, 319, 327.

### tools/self_use_preflight.py

- `validate_projection`: [line 18](https://github.com/vixttha/Version-Issues-Hub/blob/8d9a6e0e173906ef47429991b7dd0aa10c230678/tools/self_use_preflight.py#L18); additional locators 21, 24, 26, 30, 32.
- `worker_record`: [line 44](https://github.com/vixttha/Version-Issues-Hub/blob/8d9a6e0e173906ef47429991b7dd0aa10c230678/tools/self_use_preflight.py#L44); additional locators 49.
- `validate_scope`: [line 74](https://github.com/vixttha/Version-Issues-Hub/blob/8d9a6e0e173906ef47429991b7dd0aa10c230678/tools/self_use_preflight.py#L74); additional locators 77, 83, 92, 94.
- `assert_scope_paths`: [line 102](https://github.com/vixttha/Version-Issues-Hub/blob/8d9a6e0e173906ef47429991b7dd0aa10c230678/tools/self_use_preflight.py#L102).
- `scope_paths`: [line 119](https://github.com/vixttha/Version-Issues-Hub/blob/8d9a6e0e173906ef47429991b7dd0aa10c230678/tools/self_use_preflight.py#L119); additional locators 124.
- `ancestor`: [line 146](https://github.com/vixttha/Version-Issues-Hub/blob/8d9a6e0e173906ef47429991b7dd0aa10c230678/tools/self_use_preflight.py#L146).
- `approval_parent`: [line 157](https://github.com/vixttha/Version-Issues-Hub/blob/8d9a6e0e173906ef47429991b7dd0aa10c230678/tools/self_use_preflight.py#L157).
- `verify_043_scope_genesis`: [line 175](https://github.com/vixttha/Version-Issues-Hub/blob/8d9a6e0e173906ef47429991b7dd0aa10c230678/tools/self_use_preflight.py#L175); additional locators 181, 183, 186, 202.
- `verify_forward_recovery_authority`: [line 219](https://github.com/vixttha/Version-Issues-Hub/blob/8d9a6e0e173906ef47429991b7dd0aa10c230678/tools/self_use_preflight.py#L219); additional locators 245.
- `verify_scope`: [line 258](https://github.com/vixttha/Version-Issues-Hub/blob/8d9a6e0e173906ef47429991b7dd0aa10c230678/tools/self_use_preflight.py#L258); additional locators 262, 272, 277, 281, 286, 292, 303, 310, 314.
- `verify_checkpoint_branch`: [line 332](https://github.com/vixttha/Version-Issues-Hub/blob/8d9a6e0e173906ef47429991b7dd0aa10c230678/tools/self_use_preflight.py#L332); additional locators 339, 345, 348, 358.
- `main`: [line 370](https://github.com/vixttha/Version-Issues-Hub/blob/8d9a6e0e173906ef47429991b7dd0aa10c230678/tools/self_use_preflight.py#L370); additional locators 371, 372, 373, 379, 384, 389.

### tools/session.py

- `text`: [line 28](https://github.com/vixttha/Version-Issues-Hub/blob/8d9a6e0e173906ef47429991b7dd0aa10c230678/tools/session.py#L28).
- `issue_number`: [line 33](https://github.com/vixttha/Version-Issues-Hub/blob/8d9a6e0e173906ef47429991b7dd0aa10c230678/tools/session.py#L33).
- `evidence_run`: [line 41](https://github.com/vixttha/Version-Issues-Hub/blob/8d9a6e0e173906ef47429991b7dd0aa10c230678/tools/session.py#L41).
- `evidence_links`: [line 47](https://github.com/vixttha/Version-Issues-Hub/blob/8d9a6e0e173906ef47429991b7dd0aa10c230678/tools/session.py#L47); additional locators 50.
- `validate_active`: [line 55](https://github.com/vixttha/Version-Issues-Hub/blob/8d9a6e0e173906ef47429991b7dd0aa10c230678/tools/session.py#L55); additional locators 58, 60, 68, 71, 76, 78, 80.
- `require_experimental_parallel`: [line 98](https://github.com/vixttha/Version-Issues-Hub/blob/8d9a6e0e173906ef47429991b7dd0aa10c230678/tools/session.py#L98).
- `require_unheld_scope`: [line 104](https://github.com/vixttha/Version-Issues-Hub/blob/8d9a6e0e173906ef47429991b7dd0aa10c230678/tools/session.py#L104).
- `require_parallel_package`: [line 109](https://github.com/vixttha/Version-Issues-Hub/blob/8d9a6e0e173906ef47429991b7dd0aa10c230678/tools/session.py#L109); additional locators 111.
- `active_rows`: [line 117](https://github.com/vixttha/Version-Issues-Hub/blob/8d9a6e0e173906ef47429991b7dd0aa10c230678/tools/session.py#L117); additional locators 121, 125.
- `select_active`: [line 132](https://github.com/vixttha/Version-Issues-Hub/blob/8d9a6e0e173906ef47429991b7dd0aa10c230678/tools/session.py#L132); additional locators 134, 139.
- `_final_head_evidence_kind`: [line 183](https://github.com/vixttha/Version-Issues-Hub/blob/8d9a6e0e173906ef47429991b7dd0aa10c230678/tools/session.py#L183); additional locators 199.
- `_final_head_archive_projection`: [line 210](https://github.com/vixttha/Version-Issues-Hub/blob/8d9a6e0e173906ef47429991b7dd0aa10c230678/tools/session.py#L210); additional locators 212, 217, 221.
- `_archive_operational_handoff`: [line 252](https://github.com/vixttha/Version-Issues-Hub/blob/8d9a6e0e173906ef47429991b7dd0aa10c230678/tools/session.py#L252).
- `validate_handoff`: [line 263](https://github.com/vixttha/Version-Issues-Hub/blob/8d9a6e0e173906ef47429991b7dd0aa10c230678/tools/session.py#L263); additional locators 265, 273, 275, 278, 279, 282, 285, 290, 294.
- `engineering_policy`: [line 309](https://github.com/vixttha/Version-Issues-Hub/blob/8d9a6e0e173906ef47429991b7dd0aa10c230678/tools/session.py#L309); additional locators 313, 322.
- `engineering_receipt`: [line 334](https://github.com/vixttha/Version-Issues-Hub/blob/8d9a6e0e173906ef47429991b7dd0aa10c230678/tools/session.py#L334); additional locators 339.
- `finish_engineering`: [line 348](https://github.com/vixttha/Version-Issues-Hub/blob/8d9a6e0e173906ef47429991b7dd0aa10c230678/tools/session.py#L348); additional locators 356, 359, 361, 372, 377.
- `closure_receipt`: [line 407](https://github.com/vixttha/Version-Issues-Hub/blob/8d9a6e0e173906ef47429991b7dd0aa10c230678/tools/session.py#L407); additional locators 410, 415, 420, 426, 429.
- `validate_execution_id`: [line 435](https://github.com/vixttha/Version-Issues-Hub/blob/8d9a6e0e173906ef47429991b7dd0aa10c230678/tools/session.py#L435).
- `require_closure_compatible_history`: [line 457](https://github.com/vixttha/Version-Issues-Hub/blob/8d9a6e0e173906ef47429991b7dd0aa10c230678/tools/session.py#L457); additional locators 460, 464.
- `closure_policy`: [line 519](https://github.com/vixttha/Version-Issues-Hub/blob/8d9a6e0e173906ef47429991b7dd0aa10c230678/tools/session.py#L519); additional locators 522, 524, 529.
- `validate_closure_approval`: [line 538](https://github.com/vixttha/Version-Issues-Hub/blob/8d9a6e0e173906ef47429991b7dd0aa10c230678/tools/session.py#L538); additional locators 543, 549, 551.
- `validate_closure_history`: [line 568](https://github.com/vixttha/Version-Issues-Hub/blob/8d9a6e0e173906ef47429991b7dd0aa10c230678/tools/session.py#L568); additional locators 581, 586, 588, 596, 604, 608, 610, 614.
- `closure_status`: [line 646](https://github.com/vixttha/Version-Issues-Hub/blob/8d9a6e0e173906ef47429991b7dd0aa10c230678/tools/session.py#L646).
- `verify_closure_basis`: [line 704](https://github.com/vixttha/Version-Issues-Hub/blob/8d9a6e0e173906ef47429991b7dd0aa10c230678/tools/session.py#L704); additional locators 706, 709, 715, 718, 732, 738, 743, 759.
- `closure_plan`: [line 768](https://github.com/vixttha/Version-Issues-Hub/blob/8d9a6e0e173906ef47429991b7dd0aa10c230678/tools/session.py#L768); additional locators 770, 773, 780, 782, 796.
- `cancel_closure_plan`: [line 810](https://github.com/vixttha/Version-Issues-Hub/blob/8d9a6e0e173906ef47429991b7dd0aa10c230678/tools/session.py#L810); additional locators 816, 818, 822, 826, 830, 832, 837, 845, 847.
- `save_closure`: [line 866](https://github.com/vixttha/Version-Issues-Hub/blob/8d9a6e0e173906ef47429991b7dd0aa10c230678/tools/session.py#L866).
- `complete_closure`: [line 872](https://github.com/vixttha/Version-Issues-Hub/blob/8d9a6e0e173906ef47429991b7dd0aa10c230678/tools/session.py#L872); additional locators 877, 879, 883, 885, 889, 904, 909, 914, 919.
- `load`: [line 927](https://github.com/vixttha/Version-Issues-Hub/blob/8d9a6e0e173906ef47429991b7dd0aa10c230678/tools/session.py#L927); additional locators 930, 932, 941, 946, 958, 961, 965, 972, 975.
- `get_issue`: [line 985](https://github.com/vixttha/Version-Issues-Hub/blob/8d9a6e0e173906ef47429991b7dd0aa10c230678/tools/session.py#L985).
- `get_pr`: [line 1004](https://github.com/vixttha/Version-Issues-Hub/blob/8d9a6e0e173906ef47429991b7dd0aa10c230678/tools/session.py#L1004).
- `require_open_pr`: [line 1010](https://github.com/vixttha/Version-Issues-Hub/blob/8d9a6e0e173906ef47429991b7dd0aa10c230678/tools/session.py#L1010); additional locators 1012.
- `integration_snapshot`: [line 1021](https://github.com/vixttha/Version-Issues-Hub/blob/8d9a6e0e173906ef47429991b7dd0aa10c230678/tools/session.py#L1021); additional locators 1025, 1029, 1034.
- `require_fresh_snapshot`: [line 1040](https://github.com/vixttha/Version-Issues-Hub/blob/8d9a6e0e173906ef47429991b7dd0aa10c230678/tools/session.py#L1040).
- `refresh_candidate`: [line 1047](https://github.com/vixttha/Version-Issues-Hub/blob/8d9a6e0e173906ef47429991b7dd0aa10c230678/tools/session.py#L1047).
- `verify_candidate_runs`: [line 1067](https://github.com/vixttha/Version-Issues-Hub/blob/8d9a6e0e173906ef47429991b7dd0aa10c230678/tools/session.py#L1067).
- `inspect`: [line 1111](https://github.com/vixttha/Version-Issues-Hub/blob/8d9a6e0e173906ef47429991b7dd0aa10c230678/tools/session.py#L1111); additional locators 1129, 1131.
- `debt_first_plan`: [line 1215](https://github.com/vixttha/Version-Issues-Hub/blob/8d9a6e0e173906ef47429991b7dd0aa10c230678/tools/session.py#L1215).
- `recovery_plan`: [line 1231](https://github.com/vixttha/Version-Issues-Hub/blob/8d9a6e0e173906ef47429991b7dd0aa10c230678/tools/session.py#L1231); additional locators 1284, 1293, 1326, 1338, 1342, 1369.
- `verify_closed_staged_pr`: [line 1386](https://github.com/vixttha/Version-Issues-Hub/blob/8d9a6e0e173906ef47429991b7dd0aa10c230678/tools/session.py#L1386).
- `deferral_record`: [line 1408](https://github.com/vixttha/Version-Issues-Hub/blob/8d9a6e0e173906ef47429991b7dd0aa10c230678/tools/session.py#L1408); additional locators 1415.
- `check_deferral`: [line 1422](https://github.com/vixttha/Version-Issues-Hub/blob/8d9a6e0e173906ef47429991b7dd0aa10c230678/tools/session.py#L1422); additional locators 1428, 1436, 1443, 1446, 1452, 1456, 1464, 1466.
- `require_all_fixes_resolved`: [line 1545](https://github.com/vixttha/Version-Issues-Hub/blob/8d9a6e0e173906ef47429991b7dd0aa10c230678/tools/session.py#L1545).
- `require_product_lineage`: [line 1560](https://github.com/vixttha/Version-Issues-Hub/blob/8d9a6e0e173906ef47429991b7dd0aa10c230678/tools/session.py#L1560); additional locators 1570, 1572, 1585, 1593.
- `require_integration_debt_clear`: [line 1614](https://github.com/vixttha/Version-Issues-Hub/blob/8d9a6e0e173906ef47429991b7dd0aa10c230678/tools/session.py#L1614).
- `recovery_claim_binding`: [line 1632](https://github.com/vixttha/Version-Issues-Hub/blob/8d9a6e0e173906ef47429991b7dd0aa10c230678/tools/session.py#L1632); additional locators 1637, 1640.
- `check_recovery_claim`: [line 1653](https://github.com/vixttha/Version-Issues-Hub/blob/8d9a6e0e173906ef47429991b7dd0aa10c230678/tools/session.py#L1653); additional locators 1657, 1663, 1672, 1674.
- `claim`: [line 1682](https://github.com/vixttha/Version-Issues-Hub/blob/8d9a6e0e173906ef47429991b7dd0aa10c230678/tools/session.py#L1682); additional locators 1685, 1687, 1698, 1705, 1708, 1715, 1727, 1729, 1732, 1734, 1737, 1753, 1755, 1759, 1763.
- `advance`: [line 1780](https://github.com/vixttha/Version-Issues-Hub/blob/8d9a6e0e173906ef47429991b7dd0aa10c230678/tools/session.py#L1780); additional locators 1783, 1785, 1792, 1794, 1803, 1812, 1815, 1828.
- `finish`: [line 1838](https://github.com/vixttha/Version-Issues-Hub/blob/8d9a6e0e173906ef47429991b7dd0aa10c230678/tools/session.py#L1838); additional locators 1840, 1842, 1845, 1848, 1852, 1856, 1860, 1868.
- `check_replacement_approval`: [line 1894](https://github.com/vixttha/Version-Issues-Hub/blob/8d9a6e0e173906ef47429991b7dd0aa10c230678/tools/session.py#L1894); additional locators 1899, 1903, 1908, 1913.
- `reconcile_historical_integration`: [line 1924](https://github.com/vixttha/Version-Issues-Hub/blob/8d9a6e0e173906ef47429991b7dd0aa10c230678/tools/session.py#L1924); additional locators 1928, 1931, 1939, 1946, 1955, 1963, 1970, 1976, 1979, 1989, 1995, 2010, 2019, 2024, 2029, 2038, 2043, 2049, 2054, 2063.
- `recheck_historical_batch_runs`: [line 2099](https://github.com/vixttha/Version-Issues-Hub/blob/8d9a6e0e173906ef47429991b7dd0aa10c230678/tools/session.py#L2099); additional locators 2104, 2107, 2122, 2125.
- `reconcile_historical_batch`: [line 2136](https://github.com/vixttha/Version-Issues-Hub/blob/8d9a6e0e173906ef47429991b7dd0aa10c230678/tools/session.py#L2136); additional locators 2142, 2150, 2158.
- `reconcile`: [line 2171](https://github.com/vixttha/Version-Issues-Hub/blob/8d9a6e0e173906ef47429991b7dd0aa10c230678/tools/session.py#L2171); additional locators 2182, 2185, 2189, 2191.
- `verify_operation_commit`: [line 2206](https://github.com/vixttha/Version-Issues-Hub/blob/8d9a6e0e173906ef47429991b7dd0aa10c230678/tools/session.py#L2206).
- `confirm_handoff`: [line 2222](https://github.com/vixttha/Version-Issues-Hub/blob/8d9a6e0e173906ef47429991b7dd0aa10c230678/tools/session.py#L2222); additional locators 2228, 2235, 2239, 2243.
- `persist_recovery_ticket`: [line 2250](https://github.com/vixttha/Version-Issues-Hub/blob/8d9a6e0e173906ef47429991b7dd0aa10c230678/tools/session.py#L2250); additional locators 2254.
- `validate_pending_intent`: [line 2286](https://github.com/vixttha/Version-Issues-Hub/blob/8d9a6e0e173906ef47429991b7dd0aa10c230678/tools/session.py#L2286); additional locators 2291.
- `persist_pending_intent`: [line 2299](https://github.com/vixttha/Version-Issues-Hub/blob/8d9a6e0e173906ef47429991b7dd0aa10c230678/tools/session.py#L2299).
- `inspect_pending`: [line 2311](https://github.com/vixttha/Version-Issues-Hub/blob/8d9a6e0e173906ef47429991b7dd0aa10c230678/tools/session.py#L2311); additional locators 2328, 2338, 2339, 2347, 2352, 2353.
- `inspect_operation`: [line 2382](https://github.com/vixttha/Version-Issues-Hub/blob/8d9a6e0e173906ef47429991b7dd0aa10c230678/tools/session.py#L2382); additional locators 2388, 2390, 2402, 2407, 2415, 2419, 2421.
- `check_issue_delta`: [line 2449](https://github.com/vixttha/Version-Issues-Hub/blob/8d9a6e0e173906ef47429991b7dd0aa10c230678/tools/session.py#L2449); additional locators 2452, 2459, 2468, 2476, 2479, 2482, 2484, 2486, 2489, 2495, 2497, 2499.
- `verify_initial_claim`: [line 2515](https://github.com/vixttha/Version-Issues-Hub/blob/8d9a6e0e173906ef47429991b7dd0aa10c230678/tools/session.py#L2515); additional locators 2519, 2525.
- `verify_active_transition`: [line 2536](https://github.com/vixttha/Version-Issues-Hub/blob/8d9a6e0e173906ef47429991b7dd0aa10c230678/tools/session.py#L2536); additional locators 2540, 2551, 2554.
- `save`: [line 2574](https://github.com/vixttha/Version-Issues-Hub/blob/8d9a6e0e173906ef47429991b7dd0aa10c230678/tools/session.py#L2574); additional locators 2581, 2586, 2588, 2597, 2606, 2629, 2631, 2640, 2650, 2658, 2663, 2669, 2674, 2677, 2684, 2688, 2695, 2704, 2710, 2722, 2731, 2740, 2752, 2755, 2766, 2783, 2804, 2809, 2823, 2830, 2835, 2838, 2851, 2864, 2866, 2887, 2891, 2892, 2903, 2907, 2910, 2916, 2921.
- `retry_scope`: [line 2945](https://github.com/vixttha/Version-Issues-Hub/blob/8d9a6e0e173906ef47429991b7dd0aa10c230678/tools/session.py#L2945); additional locators 2948, 2957, 2960, 2964, 2970, 2975, 2984, 2985.
- `validate_retry_history`: [line 3006](https://github.com/vixttha/Version-Issues-Hub/blob/8d9a6e0e173906ef47429991b7dd0aa10c230678/tools/session.py#L3006); additional locators 3011, 3013, 3018, 3023, 3026, 3033, 3035, 3037, 3040, 3052, 3054, 3063.
- `recover_save`: [line 3109](https://github.com/vixttha/Version-Issues-Hub/blob/8d9a6e0e173906ef47429991b7dd0aa10c230678/tools/session.py#L3109); additional locators 3111, 3148, 3149, 3154, 3155, 3159, 3164, 3169.
- `main`: [line 3175](https://github.com/vixttha/Version-Issues-Hub/blob/8d9a6e0e173906ef47429991b7dd0aa10c230678/tools/session.py#L3175); additional locators 3176, 3177, 3180, 3181, 3184, 3185, 3187, 3189, 3190, 3191, 3192, 3193, 3194, 3195, 3196, 3198, 3199, 3200, 3201, 3202, 3203, 3204, 3205, 3206, 3208, 3209, 3210, 3211, 3213, 3214, 3215, 3216, 3218, 3219, 3220, 3222, 3224, 3225, 3226, 3227, 3228, 3229, 3231, 3244, 3247, 3254, 3259, 3270, 3272, 3282, 3285.

### tools/acceptance_snapshot.py

- `retry_snapshot`: [line 14](https://github.com/vixttha/Version-Issues-Hub/blob/8d9a6e0e173906ef47429991b7dd0aa10c230678/tools/acceptance_snapshot.py#L14); additional locators 20.
- `recover_stable`: [line 25](https://github.com/vixttha/Version-Issues-Hub/blob/8d9a6e0e173906ef47429991b7dd0aa10c230678/tools/acceptance_snapshot.py#L25); additional locators 40, 47, 51.

### tools/live_acceptance.py

- `ReadOnlyGitHub`: [line 17](https://github.com/vixttha/Version-Issues-Hub/blob/8d9a6e0e173906ef47429991b7dd0aa10c230678/tools/live_acceptance.py#L17); additional locators 27.
- `verify_aldervale_install`: [line 36](https://github.com/vixttha/Version-Issues-Hub/blob/8d9a6e0e173906ef47429991b7dd0aa10c230678/tools/live_acceptance.py#L36); additional locators 38, 39, 41, 42, 43, 44, 46, 47, 49, 50, 54, 55, 57, 58, 62, 64.
- `verify_live_cli_plan`: [line 75](https://github.com/vixttha/Version-Issues-Hub/blob/8d9a6e0e173906ef47429991b7dd0aa10c230678/tools/live_acceptance.py#L75); additional locators 77, 83, 84, 85, 86, 90, 102, 103, 104, 105, 106, 107, 108, 109.
- `verify_occupied`: [line 120](https://github.com/vixttha/Version-Issues-Hub/blob/8d9a6e0e173906ef47429991b7dd0aa10c230678/tools/live_acceptance.py#L120); additional locators 122.
- `verify_bart`: [line 129](https://github.com/vixttha/Version-Issues-Hub/blob/8d9a6e0e173906ef47429991b7dd0aa10c230678/tools/live_acceptance.py#L129); additional locators 137, 138, 139, 140, 141, 143, 144, 145, 146, 148, 149.
- `verify_templates`: [line 172](https://github.com/vixttha/Version-Issues-Hub/blob/8d9a6e0e173906ef47429991b7dd0aa10c230678/tools/live_acceptance.py#L172); additional locators 174, 175, 176, 177, 178, 179, 180, 181, 182.
- `main`: [line 228](https://github.com/vixttha/Version-Issues-Hub/blob/8d9a6e0e173906ef47429991b7dd0aa10c230678/tools/live_acceptance.py#L228); additional locators 230.

### tools/live_lifecycle.py

- `main`: [line 19](https://github.com/vixttha/Version-Issues-Hub/blob/8d9a6e0e173906ef47429991b7dd0aa10c230678/tools/live_lifecycle.py#L19); additional locators 22, 26, 27, 28, 33, 36, 38, 43, 46, 52, 55, 58, 59, 61, 66, 67, 68, 70, 78, 81, 82, 86, 92, 93, 95, 96, 101, 102, 103, 105, 107, 108, 109, 110, 111, 114, 116.

### tools/pilot_refs.py

- `ensure_recovery_ref`: [line 15](https://github.com/vixttha/Version-Issues-Hub/blob/8d9a6e0e173906ef47429991b7dd0aa10c230678/tools/pilot_refs.py#L15); additional locators 17.
- `verify_self_install`: [line 26](https://github.com/vixttha/Version-Issues-Hub/blob/8d9a6e0e173906ef47429991b7dd0aa10c230678/tools/pilot_refs.py#L26); additional locators 34, 43, 44, 46, 48, 53, 55, 60.

### tools/graphify_evidence.py

- `partition`: [line 17](https://github.com/vixttha/Version-Issues-Hub/blob/8d9a6e0e173906ef47429991b7dd0aa10c230678/tools/graphify_evidence.py#L17); additional locators 20.
- `verify_shard`: [line 32](https://github.com/vixttha/Version-Issues-Hub/blob/8d9a6e0e173906ef47429991b7dd0aa10c230678/tools/graphify_evidence.py#L32).
- `main`: [line 37](https://github.com/vixttha/Version-Issues-Hub/blob/8d9a6e0e173906ef47429991b7dd0aa10c230678/tools/graphify_evidence.py#L37); additional locators 38.

Active documentary consumers: [AGENTS.md](https://github.com/vixttha/Version-Issues-Hub/blob/8d9a6e0e173906ef47429991b7dd0aa10c230678/AGENTS.md), [ENGINEERING-LAWS.md](https://github.com/vixttha/Version-Issues-Hub/blob/8d9a6e0e173906ef47429991b7dd0aa10c230678/ENGINEERING-LAWS.md), [portable AGENTS](https://github.com/vixttha/Version-Issues-Hub/blob/8d9a6e0e173906ef47429991b7dd0aa10c230678/install/branch/AGENTS.md), [WORKFLOW](https://github.com/vixttha/Version-Issues-Hub/blob/8d9a6e0e173906ef47429991b7dd0aa10c230678/install/branch/WORKFLOW.md), [STANDARD](https://github.com/vixttha/Version-Issues-Hub/blob/8d9a6e0e173906ef47429991b7dd0aa10c230678/install/branch/STANDARD.md), [LIFECYCLE](https://github.com/vixttha/Version-Issues-Hub/blob/8d9a6e0e173906ef47429991b7dd0aa10c230678/install/branch/LIFECYCLE.md), [GATE](https://github.com/vixttha/Version-Issues-Hub/blob/8d9a6e0e173906ef47429991b7dd0aa10c230678/install/branch/GATE.md), and [installed AGENTS](https://github.com/vixttha/Version-Issues-Hub/blob/d15dc8df0adc4112677bf3adb36fdf7c4e90afb2/AGENTS.md). Historical docs remain evidence, not independent current authority. GitHub repo settings, other harness instructions, unreviewed branch-local rules and all runtime paths were not exhaustively executed in this planning pass.
