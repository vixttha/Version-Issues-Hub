# Documentation durability and future compatibility

[README](README.md) · [Source and claim lock](source-lock.json) · [Evidence](EVIDENCE.md) · [Technique matrix](TECHNIQUES.md)

This bounded pass is local to the VIB README v0.0.2 workspace. It is not a new VIB capability, an upstream README HQ release, a new governance layer or authorization to publish.

## Sources and separation

Stable authored prose, artwork, slogans and approved technique selection are independent of changing status. The status block is reproducibly rendered from a reviewed exact manifest, canonical ledger and handoff, with separately recorded historical PR/issue/release observations. It never equates GitHub closure, a merge, runtime identity or an active handoff with canonical acceptance. The original read-only quickstart remains a deliberately frozen example so future state transitions cannot silently invalidate its expected result. Live state must be resolved independently before use.

The source lock binds reviewed product, installed and brand refs, the historical reader fixture, catalog selection and seven high-impact claims to exact product source/test blobs. These checks establish source identity and claim presence, not semantic proof of every capability or every selected technique. Product/brand/ref changes require human review; the lock is not a signature or owner authorization.

## Maintenance commands

From a reviewed checkout of this branch:

```sh
python tools/check_vib_readme_durability.py --fetch-reviewed
python tools/check_vib_readme_durability.py --render-status
python tools/check_vib_readme_durability.py --check
python tools/check_vib_readme_durability.py --freshness
```

Fetch-reviewed retrieves the exact named Git objects locally. Render-status prints a proposed status block, never writes it. Check verifies the committed block, claims, documented plan-only CLI syntax, unchanged selection and simulated homepage root layout. Freshness reads current remote ref identities and selected public metadata without modifying GitHub. It reports FRESH, STALE or UNAVAILABLE; nonzero on the last two. FRESH is point-in-time only and not a product verdict. The draft CI runs freshness in advisory mode: a changing live branch must not make a frozen historical example invalid, but strict review must fail on drift or unavailable sources. Read the output; advisory success is not publication readiness.

## Bounded update procedure

1. Resolve product, installed and brand refs again. Check actual issue/PR/release metadata and compare with the reviewed lock. Missing data or unsupported schema is a blocker, not a default success.
2. Review source diffs, manifest identity, ledger/handoff consistency, affected claims, command contracts, licensing and brand scope. Preserve the historical fixture and evidence. Optional ecosystem tools may be consulted read-only, never required.
3. Update the lock only for verified changes; update claim blob identities only after review. Print the proposed generated status and replace only the delimited block. Update authored text when a capability or legal boundary genuinely changes. Re-review the pinned catalog before changing the approved selection. Never silently update locked artwork.
4. Run the existing structural, exact-asset, catalog, snapshot, Graphify and GitHub rendering checks plus focused documentation regressions. Review freshness output. No new advanced product qualification, paid runners or automatic external writes.
5. Before separately authorized publication, run strict freshness against the exact proposed README; recheck refs and public metadata immediately before applying the owner-approved destination change. Adapt destination links, confirm README precedence and render the actual proposed homepage. A local simulation is not a live homepage test. Preserve previous exact versions; if an update is unsafe, retain the explicitly reviewed snapshot and link live authoritative state rather than inventing current facts.

No scheduled jobs, automatic updates, cross-branch writes or product changes are installed. This detects drift when invoked, not continuously. Public metadata, external links and browser rendering remain dependent on GitHub. CLI checks are static syntax guards; actual product semantics and host compatibility require separate product evidence. Supporting-page relocation, external links beyond pinned source paths, individual technique semantics and actual homepage publication still require review.
