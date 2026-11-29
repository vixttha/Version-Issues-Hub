# VIB README v0.0.2 — .43 preparation

Status: owner-approved creation of independent README v0.0.2 and 104-technique direction; exact draft acceptance and homepage publication remain pending. Product checkpoint v0.0.0.43 is distinct from the README version and README HQ v0.0.6. No product acceptance, release, rollout or publication claimed.

[Full 144-technique comparison](TECHNIQUES.md) · [README draft](DRAFT.md) · [Reader guide](GUIDE.md) · [Claim and evidence record](EVIDENCE.md) · [Asset lock](asset-lock.json) · [Source lock](source-lock.json) · [Durability procedure](DURABILITY.md)

## Source pins

- [Product main at 836db80328d52b154d71c9daa8582f80076a6486](https://github.com/vixttha/Version-Issues-Hub/tree/836db80328d52b154d71c9daa8582f80076a6486); [PR #103](https://github.com/vixttha/Version-Issues-Hub/pull/103) merged. Product docs still contain historical candidate labels; recheck against live evidence before final copy.
- [Installed branch recovery at a131df86537e60daeb2a77c366f4377f66010a7f](https://github.com/vixttha/Version-Issues-Hub/tree/a131df86537e60daeb2a77c366f4377f66010a7f); installed manifest still pins c7a4995c99fed8d1e87970a744c4cde378ebed1e. Do not represent .43 runtime upgrade or canonical acceptance as finished.
- [Prior owner-accepted README](../v0.0.1/accepted/README.md) stays immutable.
- [Current upstream standalone HQ](https://github.com/vixttha/README-HQ/tree/b1bbc9a72a5193afcaeaf823f097753070bfa43f) v0.0.6 already installed; [newer repair candidate](https://github.com/vixttha/README-HQ/tree/5adfd75f7a3a5864626bdbebff5d2249c381a975) is held, not adopted.
- [Catalog](https://github.com/vixttha/README-HQ/tree/88feb6971d2f49c530535f09d0defb1e9e1808bf) pinned separately.

## Brand authority

[Brand lock VIB-BRAND-LOCK-001](https://github.com/vixttha/Version-Issues-Hub/blob/8ada6942a36ba1e830890dcc3f6cf2e557d94b45/brand-identity/08-review/BRAND-LOCK.md) at exact current Brand-Identity revision. Product name Version-Issues-Hub-Branch, VIB, Circuit Industrial v2. Cobalt Precision: Midnight #111827, Cobalt #315BCD, Steel Blue #879BC4, Ice White #F3F6FC. Primary: Every issue. A checkpoint. Secondary: Build. Verify. Advance. Use system sans and monospace; flat colors, no gradients, glow or decorative circuitry. Approved static dark/light variants only; preserve exact bytes. V1 motion experimental only; V1.1 not accepted. Main rollout, commercial clearance and reduced-motion/GitHub playback remain separate. Four approved static SVGs are reused by exact Git blob, without modifying the Brand-Identity branch.

| Locked asset | Git blob | SHA-256 |
| --- | --- | --- |
| [vib-avatar.svg](https://github.com/vixttha/Version-Issues-Hub/blob/8ada6942a36ba1e830890dcc3f6cf2e557d94b45/brand-identity/08-review/circuit-industrial-v2/vib-avatar.svg) | `3cd50863903a8bdb40a4bd716577c7938c396c03` | `36dca0404145214df9af08d33b0c167a8b86ff8f9eccea444b6b1dbbb499d333` |
| [vib-lockup-dark.svg](https://github.com/vixttha/Version-Issues-Hub/blob/8ada6942a36ba1e830890dcc3f6cf2e557d94b45/brand-identity/08-review/circuit-industrial-v2/vib-lockup-dark.svg) | `f846b5f3f690a6050e4a890255e16e4aa6374f17` | `3b44274abac2c59bd26a80d25a8658432269a6c19e1503e523e43180aafc34a4` |
| [vib-lockup-light.svg](https://github.com/vixttha/Version-Issues-Hub/blob/8ada6942a36ba1e830890dcc3f6cf2e557d94b45/brand-identity/08-review/circuit-industrial-v2/vib-lockup-light.svg) | `8d4da610027352b4c860995885df10fcd26aa556` | `66dc40f4e5ba5efb0a7f266d84730b23ea57b6909bfe3225bb32ebd539d7fc81` |
| [vib-lockup.svg](https://github.com/vixttha/Version-Issues-Hub/blob/8ada6942a36ba1e830890dcc3f6cf2e557d94b45/brand-identity/08-review/circuit-industrial-v2/vib-lockup.svg) | `c4fa03eeee79ac50345f2bf33c917ccde2616808` | `a176629d8b0dc27345884f2af433b1f58f7825df2a70bda5d42eab70bc7ec449` |
| [vib-logo-light.svg](https://github.com/vixttha/Version-Issues-Hub/blob/8ada6942a36ba1e830890dcc3f6cf2e557d94b45/brand-identity/08-review/circuit-industrial-v2/vib-logo-light.svg) | `df709a42fee10fcfada6747298dcda18f1465731` | `f4fe275b687f59723a5bc7b853a8033b9c3128410f9608e27ba59d58436d9e7e` |
| [vib-logo.svg](https://github.com/vixttha/Version-Issues-Hub/blob/8ada6942a36ba1e830890dcc3f6cf2e557d94b45/brand-identity/08-review/circuit-industrial-v2/vib-logo.svg) | `3bf0564bc56d57159a6d1baf4d5baa9b4b5b3893` | `1668c63798633d3e3b6dca1b5719e8cfac0424eb4f6293f406297510f3ded5b6` |
| [vib-monochrome-white.svg](https://github.com/vixttha/Version-Issues-Hub/blob/8ada6942a36ba1e830890dcc3f6cf2e557d94b45/brand-identity/08-review/circuit-industrial-v2/vib-monochrome-white.svg) | `228540083eb4b9243e516dd5656882a45bd3c5b0` | `a7e6b45a5924fe7ff192cbde90beb8ef8235e24025cffadb56638e2682e2e928` |
| [vib-monochrome.svg](https://github.com/vixttha/Version-Issues-Hub/blob/8ada6942a36ba1e830890dcc3f6cf2e557d94b45/brand-identity/08-review/circuit-industrial-v2/vib-monochrome.svg) | `eee740b5d8c4928d7208619a50166ff7525e81e6` | `9dea89caebc454503b5a2020adb8390f00bf03be97e16b135f504e7827fbfaf6` |

## Combination architecture

67 homepage practices, 37 supporting practices, 26 conditional, 14 excluded. Compact front door with progressive disclosure: brand/status, role routes, single-agent loop, safe read-only first action, state map, installation/upgrade, evidence, compatibility, recovery, authority and terms. No mandatory additional tools, agents, providers or paid runners. No unsupported capabilities, invented outputs or universal harness compatibility.

## Bounded durability pass

The approved design and 144-row selection remain unchanged. The generated status has a separate reviewed canonical pin; the original quickstart remains an explicitly historical fixture. Source and claim checks, conservative live-ref freshness reporting, CLI flag checks and simulated homepage root layout are added to existing documentation CI. See [DURABILITY.md](DURABILITY.md). No upstream README HQ changes or new VIB workflow authority.

## Ordinary acceptance checklist (results recorded by exact-head CI)

- Reconcile actual .43 product and installed-runtime status, owner decisions and holds.
- Check selected technique learning-record metadata and review placement against source; individual semantic acceptance remains a review task.
- Confirm locked asset bytes, accessible light/dark presentation and approval scope.
- Verify actual commands, prerequisites, expected results, license and exact links.
- Review existing public Ubuntu/Windows job metadata and mark unchecked claims honestly; replay only the current documented read-only snapshot route.
- Check homepage precedence, destination-relative links, narrow/desktop rendering and keyboard navigation. No advanced qualification without owner approval.
- Freeze the exact README and assets for owner acceptance; publish only via separately authorized change. Never merge this branch wholesale into product.
