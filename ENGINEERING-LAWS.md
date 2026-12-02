# Six architectural laws

## Owner law — VIB-LAW-SINGLE-AGENT-001

**One agent. One thread. One lane. Five sequential phases.**

Standard VIB must support the complete workflow in one conversation: the same agent acts as Head when planning, Worker when implementing, Validate when testing, Internal Auditor when reviewing, and Head again when assessing completion. These are sequential responsibilities, not separate identities. No standard phase, recovery, installation, upgrade, review or acceptance gate may require another agent, thread, conversation or harness. Critically review actual revision-bound evidence rather than trusting implementation claims; the same agent performs this review. Owner-reserved scope, integration, release and upgrade decisions must originate from the owner; the agent may verify, record and execute them, never invent them. Optional multi-agent capabilities cannot gate solo operation. Conflicting historical instructions, including the .41 separate-reviewer language and .43 E02 separate-Head context, are superseded; preserve historical evidence. No mandatory cross-agent requirement without a new explicit owner law. This does not alter the six ecosystem laws, activate experiments or authorize additional work. Owner decision: https://github.com/vixttha/Version-Issues-Hub/issues/96#issuecomment-7248804064.

**Decision ID: ENGINEERING-ECOSYSTEM-LAWS-001 — owner approved 2026-11-24.**

Mission: Build a toolkit that gives compatible LLM agents a structured engineering environment, rather than building another AI model.

<!-- engineering-laws:start -->
1. **Independence:** Every tool must remain independently installable, usable, versioned and maintained.
2. **Composability:** Installing additional tools expands the agent's capabilities without creating mandatory dependencies.
3. **Portability:** No mandatory AI provider, model, agent harness or paid execution service.
4. **Persistence:** Project knowledge, decisions, progress and evidence survive the termination of an AI session.
5. **Verification:** Development claims must be supported by reproducible, revision-bound evidence.
6. **Owner authority:** The human retains control over scope, architectural decisions, integration and releases.
<!-- engineering-laws:end -->

Each product keeps its existing responsibility, canonical records, release history and standalone installation. Optional references may cross product boundaries; references confer no write or release authority. No seventh mandatory coordination tool, shared backend, registration service or runtime dependency is permitted. A compatible agent may discover installed tools through repository navigation or an owner-supplied branch reference; missing tools must not prevent standalone operation. No automatic installation, synchronization or merge of template branches. Existing adopter data and immutable evidence must be preserved. No paid execution is required; use standard GitHub public runners for this project's hosted validation. This contract does not enable branch protection or hard enforcement.

For each candidate, check standalone usage with other ecosystem tools absent, optional coexistence without authority transfer, provider-neutral instructions, exact-revision recovery, reproducible evidence and explicit owner decisions. A documentation check establishes wording parity only; product behavior requires its own tests. Report unsupported capabilities and unverified claims. Change these laws only by explicit owner approval. No release or cross-repository installation is authorized by this decision alone.

## Owner-controlled qualification — VIB-LAW-OWNER-QUALIFICATION-001

Advanced qualification is suspended until explicit scoped owner approval. Normal relevant regression and revision-bound review remain permitted. See [qualification boundary](docs/v0.0.0.38.md). The six architectural laws above are unchanged.

## Product integration integrity — VIB-LAW-PRODUCT-INTEGRATION-001

Owner-directed corrective scope #96: the designated product branch, not the installation or engineering branch, is authoritative for integrated software. Engineering completion, production integration, issue closure and release remain separate. The Core Simplification corrective candidate supersedes the earlier unrelated-claim debt restriction: retain all outstanding obligations as advisory observations, without requiring a deferral or reconciliation before unrelated work. Preserve exact affected-issue integration proof and historical evidence. No automatic merge, branch deletion, release, or advanced qualification. Implementation and qualification are in progress; this document does not certify compliance or authorize a product merge.
