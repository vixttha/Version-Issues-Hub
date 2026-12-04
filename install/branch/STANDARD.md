# Standard VIB — default validation mode

## Owner law — VIB-LAW-SINGLE-AGENT-001

**One agent. One thread. One lane. Five sequential phases.**

Standard VIB must support the complete workflow in one conversation: the same agent acts as Head when planning, Worker when implementing, Validate when testing, Internal Auditor when reviewing, and Head again when assessing completion. These are sequential responsibilities, not separate identities. No standard phase, recovery, installation, upgrade, review or acceptance gate may require another agent, thread, conversation or harness. Critically review actual revision-bound evidence rather than trusting implementation claims; the same agent performs this review. Owner-reserved scope, integration, release and upgrade decisions must originate from the owner; the agent may verify, record and execute them, never invent them. Optional multi-agent capabilities cannot gate solo operation. Conflicting historical instructions, including the .41 separate-reviewer language and .43 E02 separate-Head context, are superseded; preserve historical evidence. No mandatory cross-agent requirement without a new explicit owner law. This does not alter the six ecosystem laws, activate experiments or authorize additional work. Owner decision: https://github.com/vixttha/Version-Issues-Hub/issues/96#issuecomment-7248804064.

## Standard validation contract

Install the dedicated Version-Issues-Hub branch into an initialized repository. No GitHub App, branch protection, separate test repository, database or extra service is required. For this public-runner profile use only authorized public repositories and standard GitHub-hosted runners. Private repository installs are supported by the installer but private execution is outside this profile.

Follow Head → Worker → Validate → Internal Auditor → Head. Before proposing integration, stage the complete issue scope, pin the installed state, PR head/base/proposed merge and each fix SHA, and map every acceptance criterion to its actual GitHub run attempt, workflow, job and steps. Use the same policy shape as GATE.md except omit publisher_app_id; replace each checks entry with {"run":123,"attempt":1,"workflow_id":52,"job_name":"product-test","steps":["Run acceptance"]}. No App fields are used.

Run `python -m tools.standard --target OWNER/REPO --policy /approved/standard-policy.json` in an authorized cloud host. It is read-only. It checks live repository and state identity, current PR and merge parents, complete staged scope, fix ancestry, run attempt, workflow and successful jobs/steps. A successful metadata check returns **review_required**, not a merge authorization. Missing, stale, mismatched or skipped evidence is rejected.

The same operating agent, in its Internal Auditor phase, must review the actual checkout SHA in logs or receipts, actual test commands and outputs, runner type (standard hosted public), and criterion-specific results. Metadata alone cannot prove the workflow tested the intended code. If anything is absent or invalid, stop, return to Worker, and rerun verification. Record the reviewed exact revision, run attempt and result in the owner handoff. The owner alone approves integration. No standard verdict is published as a trusted check or claimed to block GitHub merges.

## Phase 3 completion and Phase 4

Standard Phase 3: read-only metadata validation, positive/negative tests on public runners, clear owner-review and no-enforcement behavior. Phase 4: live isolated installation, repository-specific mapping, real public-runner evidence, repository-backed resume by the same agent if interrupted (historical fresh-host campaigns remain suspended), and upgrade/removal preservation. Optional hard enforcement remains a separate unproven capability until its own live pilot succeeds; it is not a standard release or adoption prerequisite. Do not change existing protection settings or install another template.

## Post-merge use of Standard mappings

`session finish integrated` and `session reconcile` reuse this policy format with one issue and the actual two-parent merge SHA/base, not the PR's synthetic merge. See WORKFLOW.md. The run must be a successful push or workflow_dispatch on the product branch at that exact SHA, with matching current attempt, job identity and successful mapped steps. The owner-reviewed decision must still establish actual checkout, commands, public hosted runner and criterion outcomes. Other merge methods/events are not yet qualified. Existing pre-merge Standard evaluation is unchanged.

Standard evaluation also requires the staged handoff's proposed-merge/base pins to match the live policy. Legacy unpinned staged rows must be refreshed through the existing claim workflow. Head-only Actions metadata without the exact PR base/head association cannot establish integration freshness. Previous run receipts remain historical; review the actual checkout on the new candidate.

In owner-enabled parallel schema v2, unrelated active issues do not block Standard advisory evaluation of the complete staged scope for a different PR. Active work associated with that PR must first be staged or reconciled. Optional hard enforcement remains unqualified for v2; do not enable it.

Integration integrity (corrective candidate): separate engineering completion, production integration, and issue closure; do not report integration from issue closure, staging or an engineering-branch merge. Retain outstanding obligations as advisory observations for unrelated claims. Reconcile exact target evidence and all outstanding fixes before recording integration of the affected issue. Existing installations require a separately reviewed upgrade; this text is not a production-integration or release authorization.

Ordinary pre-merge Standard accepts head-only run metadata for advisory review only when the exact commit objects establish identical head and preview trees and the PR association matches. Divergent or missing trees are refused; actual checkout and mapped steps still require actual Internal Auditor review by the same agent. An unchanged PR rerun reporting only the branch head cannot qualify a different preview tree. Obtain exact-preview run metadata or review an updated head/base against actual evidence and its identical-tree proof.

For multiple distinct historical fixes of one staged/deferred issue, use one owner-reviewed reconciliation policy with `schema_version: 1`, `outcome: historical_product_integration_batch`, and an ordered `proofs` array of separate `historical_product_integration` policies (each with exact archive index/digest, premerge evidence and full post-merge review). The proofs must cover every outstanding distinct fix and include the latest occurrence. No unrelated issue or partial integrated state is published; missing, conflicting, held or ambiguous authority fails closed. Do not infer proof from later ancestry alone. This is not permission to apply a live migration or integrate without separate owner approval.

A bounded same-fix deferral renewal does not destroy an eligible original staged or exactly pinned product-deferred proof basis. Use its exact archive occurrence and digest, fresh preview and post-merge evidence; distinct obligations remain until independently proved. Do not retire an issue with outstanding integration debt. Closed deferred issues require owner disposition reconciliation before a claim. Batch run attempts are checked again after all proofs; remote reads and publication are not an atomic cross-ref transaction.


## Issue #116 — exact Code Stack #1 recovery (review candidate)

Ordinary Standard v1 and idle lifecycle guards are unchanged. The incident profile `code_stack_1_mixed_evidence_v1` is limited to the already merged singleton Code Stack #1 at its frozen product and original Head. It cannot qualify another repository, checkpoint, PR, changed tree or missing automated assertion. The original 24 ordered criteria are preserved. The exact existing criterion matrix is an owner-reviewed receipt, not runtime proof: manual records reproduce its rows and explicit limitations; automated criteria retain actual-main checks on both original jobs. Separate native-tool evidence remains bound to its own run and checkout review. The missing historical PR association is tolerated only for the exact originally recorded run and identical reviewed preview/head trees, with exact job identities and explicit owner-reviewed checkout log digests. Metadata cannot prove log contents; the owner must review the actual logs and approve the complete policy digest. Contradictory associations, stale attempts, missing or failed checks, unknown state and expired approvals fail closed.

Package-only recovery: from the reviewed compatible upstream main source, preview `lifecycle upgrade --preserve-active-head --source-sha SOURCE` with exact target/expected SHA. Review returned active_head_binding (full original state, old/new package digests, installed tree, product and source). Supply JSON {binding, approval}, where approval contains policy_sha256 (canonical session.closure_digest of {binding}), owner_decision, approved_at and expires_at (UTC epoch seconds, <=24 hours). Explicit --owner-approved and --apply required; use --prepare-only to review exact objects. Ordinary idle/staged/deferred upgrades remain unchanged. No live upgrade until separately authorized. The new source must be published on upstream main, and only the six incident package paths may differ. Preserve ledger, handoff, archives and unrelated files byte-for-byte. After actual readback, prepare the separate mixed evidence integration policy containing exact Head digest, matrix digest, all 24 typed receipt rows, original premerge run/attempt/preview and both reviewed log digests, and full Standard-style review with original ordered criteria and exact automated mappings. Bind the entire policy except approval with the same digest/expiry mechanism and exact owner decision. Use native session finish integrated with exact installed lease and separate owner approval. Preserve all historical receipts; verify GitHub issue closure separately. No new work or generic exception is authorized by this profile.

### Exact review receipt and publication guard

The pinned evidence matrix digest is `95bf4cbdb2934d00e0c08ad14dcd8bfb41dc4ac4d510cba8ba63e6f7ddf446cf` (canonical JSON string digest). Reviewed pre-merge checkout log-text SHA-256: job 142346746349 `370b396599bf46ce31cc2a60c22b46a353823050bb46b0b6b1f2072fdc74eb91`; job 142346746752 `6a7844a25d8e8ba818dc952e9b2f4e7d8368f10178c6d7362cb16fc461c1272c`. Both are UTF-8 connector-returned job-log text including line endings; they are owner-reviewed evidence, not machine verification of raw provider logs. The actual integration envelope also requires `upgrade_policy_sha256`, matching the preserved package commit's `VIB-Active-Head-Policy` trailer. Independently verify the six changed package paths plus manifest, exact original parent and current upstream main pin. Use `incident_required_checks(n)` for the actual relevant test/checkout steps; do not map unrelated passing steps to manual claims. Native session publication requires the explicit owner-approved incident flag as well as exact policy digest and decision. No new general evidence-policy model or authority to close any other issue is created. After native integration, separately verify and obtain authorization for the GitHub issue close with completed reason, then read back the unchanged integrated ledger; ordinary integrated finish does not close issues automatically. Do not use the deferred-engineering issue-closure command for this integrated disposition.

## Bounded acceptance advisory profile

Select `bounded_acceptance_v1` explicitly for one staged issue and a two-parent
merge in a public repository with optional hard enforcement disabled. Ordinary
Standard v1 still requires successful evidence for every criterion. A blocked
Standard v1 evaluation does not switch profiles.

For `premerge`, set `schema_version` to 1, `outcome` to the profile name and
`phase` to `premerge`. Bind the repository name and numeric ID, product branch,
package source and installed revisions, issue, version, fix, candidate
(`head_sha`), base, preview (`merge_sha`) and preview tree (`preview_tree`),
PR number, exact zero-based staged archive occurrence (`archive_index` and
`archive_sha256`) and `acceptance_sha256` for the original ordered text list.
Supply a nonempty `required_checks` list and a complete ordered `matrix`.

For each matrix entry supply `ordinal` starting at 1, exact `text`,
`criterion_sha256` (digest of the object containing ordinal and text),
`evidence_status`, `disposition`, boolean `deferrable`, `supported_scope`,
`evidence` and `residuals`. `SATISFIED` requires `PASSED`, reviewed supported
scope and exact applicable checks with no residuals. `PARTIAL` describes only
the evidenced supported portion. `FAILED`, `BLOCKED` and `NOT_RUN` remain
unchanged and cannot claim a successful supported portion. `UNRESOLVED` blocks
bounded acceptance. Required in-scope checks and safe-exclusion checks remain
mandatory. Every check binds a run, attempt, workflow ID, job name, named steps
and owner-reviewed `checkout_sha`. Review actual checkout and assertions in the
logs. GitHub job metadata alone cannot prove what a project's workflow ran.

Each deferred residual binds its `id` (digest of its `criterion_sha256` and
`scope`), `scope`, `reason`, `review_trigger`, its successful
`exclusion_checks`, `adverse_evidence`, and a `successor` object with `issue`, `owner`, and
`body_sha256`. The successor must be a separate open eligible issue with one
matching assignee and an exact body line
`VIB residual #ORIGINAL_ISSUE ORIGINAL_VERSION RESIDUAL_ID`. Use an empty `adverse_evidence` list when no source record applies. For failed
evidence supply at least one immutable `repository_record` with `kind`,
`revision`, `path` and the canonical text digest `content_sha256`. It documents
an adverse outcome and cannot stand in for a successful check. Owner review
establishes criterion correspondence, deferrability and safe exclusion. A
roadmap pointer or an unrelated green test does not establish either.

Use VIB's canonical JSON rendering for SHA-256. The `approval` object must
contain `policy_sha256` (digest of the exact policy excluding `approval`),
`approved_at` and `expires_at` (UTC epoch seconds, at most 24 hours apart), the
exact `owner_decision`, and `approval_sha256` (digest of those four fields).
These digests bind an owner decision; they do not authenticate a signature.
The premerge verdict is `BOUNDED_REVIEW_REQUIRED` or `BLOCKED`. Approving a
bounded review does not prove that the PR was merged.

For `postmerge` use a separate policy with the same version and outcome,
`phase: postmerge`, exact `premerge` policy and `premerge_sha256`,
`actual_merge_sha`, `merged_at` in UTC epoch seconds, the current
`installed_sha` publication lease, a fresh separate `approval`, mandatory actual-main
`required_checks`, and `exclusion_checks` keyed by every exact residual ID.
The checkout for these checks must be the actual merge. Reconcile through the
native session command; publication rechecks the archived scope, both
approvals, preview and production tree, parents, ancestry, current refs,
successors and applicable job steps. The actual merge must occur inside the original premerge approval window.
Premerge review still requires the latest attempt. During postmerge
reconciliation, the exact approved attempt can survive a later rerun when
GitHub still returns its successful run and jobs with completion evidence
dated no later than approval. If superseded, the first subsequent attempt's
creation and start must both be strictly after the actual merge. Missing
attempts, unverified chronology and premerge reruns block reconciliation.
The subsequent attempt supplies chronology only. It cannot supply original
qualification or replace exact actual-main checks.
Renew authority explicitly before the affected operation. If unrelated native
state advanced after premerge review, the postmerge lease may use the new
canonical revision. VIB verifies descent from the original review revision,
the same package provenance, and preservation of the exact staged basis.
The original premerge approval remains part of the receipt.
