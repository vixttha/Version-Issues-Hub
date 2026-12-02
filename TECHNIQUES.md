# VIB .43 — technique comparison

Owner-approved selection; application in draft and supporting guides, structural verification passed for the original candidate; individual semantic acceptance remains open. The comparison is based on the full pinned manifest and technique map summaries, not individual learning-record verification or proof that the techniques are implemented. Every one of the 144 stable IDs is classified once. Additional research candidates are outside the denominator.

[Manifest](https://github.com/vixttha/README-HQ/blob/88feb6971d2f49c530535f09d0defb1e9e1808bf/versions/v0.0.1.json) · [Technique map](https://github.com/vixttha/README-HQ/blob/88feb6971d2f49c530535f09d0defb1e9e1808bf/TECHNIQUE-MAP.md)

## Selection rules

Homepage: 67 techniques to combine as shared practices, not 67 headings. Supporting: 37 techniques for linked guides and ordinary verification. Conditional: 26 techniques require demonstrated applicability or authorization. Exclude: 14 techniques do not fit the present scope. The selected practices are design intent; implementation-level and publication checks are not inferred from classification. See the placement matrix and current reader evidence.

| Placement | Design area | Count | Rationale and tradeoff |
| --- | --- | ---: | --- |
| Homepage | Product identity | 10 | Explain purpose, audience, maturity, alternatives and future work; never equate merged code with release. |
| Homepage | Visual system | 7 | Use real result excerpts and accessible workflow diagrams; reuse approved artwork with provenance and text equivalents. |
| Homepage | Safe adoption | 13 | Lead with read-only inspection and route exact installation and dry-run lifecycle steps to authoritative guides. |
| Homepage | Result and recovery | 8 | Show expected state, canonical records, next action and concise recovery routes; no fabricated output. |
| Homepage | Navigation | 13 | Task routing, section anchors, plain language and concise tables; link same-tree files only where valid. |
| Homepage | Evidence | 6 | Pin proof, distinguish actual checks from requirements and link small versus complete reproduction. |
| Homepage | Maintenance and authority | 10 | Route to agent instructions, decisions, support, license, ledgers and independent version lines. |
| Supporting | Lifecycle and operations | 19 | Put command contracts, version compatibility, conflict handling, diagnostics and lifecycle mechanics in linked documentation; verify each against source. |
| Supporting | Information architecture | 9 | Use linked reference pages, provenance, source identity and independent archives; no extra required infrastructure. |
| Supporting | Documentation verification | 9 | Use ordinary documentation checks and publication review; no new advanced qualification without approval. |
| Conditional | Evidence and media | 11 | Include only when exact telemetry, badge, asset, demo, time/cost, release or attestation evidence exists; do not imply an unreleased package is stable. |
| Conditional | Optional adoption routes | 9 | Only if a supported fixture, isolated/offline environment, configured workspace, component upgrade or activation route is demonstrated. |
| Conditional | Additional governance and accessibility | 6 | Require actual translations, supported security route, deprecation/successor or event delivery contract; do not invent them. |
| Exclude | Wrong product or unauthorized scope | 14 | Notebook/game/hardware/assets/service/API/dataset/research/package-registry practices do not match this product; benchmark campaigns and personal contributor credits are out of scope. |

## Placement in the v0.0.2 draft

| Design area | Implementation location |
| --- | --- |
| Product identity and visual system | [Header, status, workflow and branch architecture](README.md) |
| Adoption and recovery | [Quickstart and lifecycle](README.md#quickstart), [reader guide](GUIDE.md) |
| Navigation and accessibility | [Reader routes and jump links](README.md#start-here), live draft render |
| Evidence and authority | [Verification](README.md#verification), [claim map](EVIDENCE.md), [terms](README.md#authority-and-terms) |
| Lifecycle, information architecture | [Guide](GUIDE.md), authoritative product references and workspace archive |
| Documentation verification | Existing README HQ workflow, exact asset/roster/reader checks, draft rendering and [durability checks](DURABILITY.md); actual publication path remains pending |

## Complete roster

Numbers follow the manifest order, not upstream IDs. Each link resolves to its stable record at the selected catalog commit. Group-level rationale above applies to each row. Read individual learning records for use conditions and evidence limits before implementing.

| No. | Technique | Decision | Design area |
| ---: | --- | --- | --- |
| 1 | [State the project’s purpose](https://github.com/vixttha/README-HQ/blob/88feb6971d2f49c530535f09d0defb1e9e1808bf/techniques/project-purpose-statement.md) | Homepage | Product identity |
| 2 | [Audience and use cases](https://github.com/vixttha/README-HQ/blob/88feb6971d2f49c530535f09d0defb1e9e1808bf/techniques/audience-and-use-cases.md) | Homepage | Product identity |
| 3 | [Value proposition](https://github.com/vixttha/README-HQ/blob/88feb6971d2f49c530535f09d0defb1e9e1808bf/techniques/value-proposition.md) | Homepage | Product identity |
| 4 | [Project status and maturity](https://github.com/vixttha/README-HQ/blob/88feb6971d2f49c530535f09d0defb1e9e1808bf/techniques/project-status-and-maturity.md) | Homepage | Product identity |
| 5 | [Explain how to choose an update channel](https://github.com/vixttha/README-HQ/blob/88feb6971d2f49c530535f09d0defb1e9e1808bf/techniques/explain-how-to-choose-an-update-channel.md) | Homepage | Product identity |
| 6 | [Distinguish source from the shipped product](https://github.com/vixttha/README-HQ/blob/88feb6971d2f49c530535f09d0defb1e9e1808bf/techniques/distinguish-source-from-the-shipped-product.md) | Homepage | Product identity |
| 7 | [Capabilities at a glance](https://github.com/vixttha/README-HQ/blob/88feb6971d2f49c530535f09d0defb1e9e1808bf/techniques/capabilities-at-a-glance.md) | Homepage | Product identity |
| 8 | [Scope boundaries](https://github.com/vixttha/README-HQ/blob/88feb6971d2f49c530535f09d0defb1e9e1808bf/techniques/scope-boundaries.md) | Homepage | Product identity |
| 9 | [List what each format can read, write, and preserve](https://github.com/vixttha/README-HQ/blob/88feb6971d2f49c530535f09d0defb1e9e1808bf/techniques/list-what-each-format-can-read-write-and-preserve.md) | Supporting | Lifecycle and operations |
| 10 | [Disclose telemetry defaults and controls](https://github.com/vixttha/README-HQ/blob/88feb6971d2f49c530535f09d0defb1e9e1808bf/techniques/disclose-telemetry-defaults-and-controls.md) | Conditional | Evidence and media |
| 11 | [Alternatives and tradeoffs](https://github.com/vixttha/README-HQ/blob/88feb6971d2f49c530535f09d0defb1e9e1808bf/techniques/alternatives-and-tradeoffs.md) | Homepage | Product identity |
| 12 | [Roadmap pointer](https://github.com/vixttha/README-HQ/blob/88feb6971d2f49c530535f09d0defb1e9e1808bf/techniques/roadmap-pointer.md) | Homepage | Product identity |
| 13 | [Status badges](https://github.com/vixttha/README-HQ/blob/88feb6971d2f49c530535f09d0defb1e9e1808bf/techniques/status-badges.md) | Conditional | Evidence and media |
| 14 | [Live demo or playground](https://github.com/vixttha/README-HQ/blob/88feb6971d2f49c530535f09d0defb1e9e1808bf/techniques/live-demo-or-playground.md) | Conditional | Evidence and media |
| 15 | [Link both a notebook preview and a runnable notebook](https://github.com/vixttha/README-HQ/blob/88feb6971d2f49c530535f09d0defb1e9e1808bf/techniques/link-both-a-notebook-preview-and-a-runnable-notebook.md) | Exclude | Wrong product or unauthorized scope |
| 16 | [Screenshot or result preview](https://github.com/vixttha/README-HQ/blob/88feb6971d2f49c530535f09d0defb1e9e1808bf/techniques/screenshot-or-result-preview.md) | Homepage | Visual system |
| 17 | [Annotated screenshot](https://github.com/vixttha/README-HQ/blob/88feb6971d2f49c530535f09d0defb1e9e1808bf/techniques/annotated-screenshot.md) | Conditional | Evidence and media |
| 18 | [Animated micro-demo](https://github.com/vixttha/README-HQ/blob/88feb6971d2f49c530535f09d0defb1e9e1808bf/techniques/animated-micro-demo.md) | Conditional | Evidence and media |
| 19 | [Captioned video walkthrough](https://github.com/vixttha/README-HQ/blob/88feb6971d2f49c530535f09d0defb1e9e1808bf/techniques/captioned-video-walkthrough.md) | Conditional | Evidence and media |
| 20 | [Minimal working example](https://github.com/vixttha/README-HQ/blob/88feb6971d2f49c530535f09d0defb1e9e1808bf/techniques/minimal-working-example.md) | Homepage | Visual system |
| 21 | [Architecture or flow diagram](https://github.com/vixttha/README-HQ/blob/88feb6971d2f49c530535f09d0defb1e9e1808bf/techniques/architecture-or-flow-diagram.md) | Homepage | Visual system |
| 22 | [Asset caption and provenance](https://github.com/vixttha/README-HQ/blob/88feb6971d2f49c530535f09d0defb1e9e1808bf/techniques/asset-caption-and-provenance.md) | Homepage | Visual system |
| 23 | [Show how asset variants map to published files](https://github.com/vixttha/README-HQ/blob/88feb6971d2f49c530535f09d0defb1e9e1808bf/techniques/show-how-asset-variants-map-to-published-files.md) | Conditional | Evidence and media |
| 24 | [Write image alternatives for their purpose](https://github.com/vixttha/README-HQ/blob/88feb6971d2f49c530535f09d0defb1e9e1808bf/techniques/purpose-specific-image-alternatives.md) | Homepage | Visual system |
| 25 | [Theme-aware images](https://github.com/vixttha/README-HQ/blob/88feb6971d2f49c530535f09d0defb1e9e1808bf/techniques/theme-aware-images.md) | Homepage | Visual system |
| 26 | [Text equivalent for a chart or diagram](https://github.com/vixttha/README-HQ/blob/88feb6971d2f49c530535f09d0defb1e9e1808bf/techniques/text-equivalent-for-a-chart-or-diagram.md) | Homepage | Visual system |
| 27 | [One prominent first action](https://github.com/vixttha/README-HQ/blob/88feb6971d2f49c530535f09d0defb1e9e1808bf/techniques/one-prominent-first-action.md) | Homepage | Safe adoption |
| 28 | [Provide a starter control map](https://github.com/vixttha/README-HQ/blob/88feb6971d2f49c530535f09d0defb1e9e1808bf/techniques/provide-a-starter-control-map.md) | Exclude | Wrong product or unauthorized scope |
| 29 | [Prerequisites next to the task](https://github.com/vixttha/README-HQ/blob/88feb6971d2f49c530535f09d0defb1e9e1808bf/techniques/prerequisites-next-to-the-task.md) | Homepage | Safe adoption |
| 30 | [Show the permissions automation needs](https://github.com/vixttha/README-HQ/blob/88feb6971d2f49c530535f09d0defb1e9e1808bf/techniques/show-the-permissions-automation-needs.md) | Homepage | Safe adoption |
| 31 | [Link a parts list for the hardware revision](https://github.com/vixttha/README-HQ/blob/88feb6971d2f49c530535f09d0defb1e9e1808bf/techniques/link-a-parts-list-for-the-hardware-revision.md) | Exclude | Wrong product or unauthorized scope |
| 32 | [Match firmware to the physical hardware revision](https://github.com/vixttha/README-HQ/blob/88feb6971d2f49c530535f09d0defb1e9e1808bf/techniques/match-firmware-to-the-physical-hardware-revision.md) | Exclude | Wrong product or unauthorized scope |
| 33 | [Set a time and cost expectation before setup](https://github.com/vixttha/README-HQ/blob/88feb6971d2f49c530535f09d0defb1e9e1808bf/techniques/set-a-time-and-cost-expectation-before-setup.md) | Conditional | Evidence and media |
| 34 | [Write a copyable Quickstart](https://github.com/vixttha/README-HQ/blob/88feb6971d2f49c530535f09d0defb1e9e1808bf/techniques/copyable-quickstart.md) | Homepage | Safe adoption |
| 35 | [Separate platform commands](https://github.com/vixttha/README-HQ/blob/88feb6971d2f49c530535f09d0defb1e9e1808bf/techniques/separate-platform-commands.md) | Supporting | Lifecycle and operations |
| 36 | [Installation methods](https://github.com/vixttha/README-HQ/blob/88feb6971d2f49c530535f09d0defb1e9e1808bf/techniques/installation-methods.md) | Supporting | Lifecycle and operations |
| 37 | [Show how to enable optional capabilities](https://github.com/vixttha/README-HQ/blob/88feb6971d2f49c530535f09d0defb1e9e1808bf/techniques/show-how-to-enable-optional-capabilities.md) | Homepage | Safe adoption |
| 38 | [Pair the install name with the name used in code](https://github.com/vixttha/README-HQ/blob/88feb6971d2f49c530535f09d0defb1e9e1808bf/techniques/pair-the-install-name-with-the-name-used-in-code.md) | Supporting | Lifecycle and operations |
| 39 | [Identify required assets distributed separately](https://github.com/vixttha/README-HQ/blob/88feb6971d2f49c530535f09d0defb1e9e1808bf/techniques/identify-required-assets-distributed-separately.md) | Exclude | Wrong product or unauthorized scope |
| 40 | [Describe what the installer changes](https://github.com/vixttha/README-HQ/blob/88feb6971d2f49c530535f09d0defb1e9e1808bf/techniques/describe-what-the-installer-changes.md) | Homepage | Safe adoption |
| 41 | [Label ownership of installation channels](https://github.com/vixttha/README-HQ/blob/88feb6971d2f49c530535f09d0defb1e9e1808bf/techniques/label-ownership-of-installation-channels.md) | Supporting | Lifecycle and operations |
| 42 | [Starting directory and checkout](https://github.com/vixttha/README-HQ/blob/88feb6971d2f49c530535f09d0defb1e9e1808bf/techniques/starting-directory-and-checkout.md) | Homepage | Safe adoption |
| 43 | [List the local service URLs by purpose](https://github.com/vixttha/README-HQ/blob/88feb6971d2f49c530535f09d0defb1e9e1808bf/techniques/list-the-local-service-urls-by-purpose.md) | Exclude | Wrong product or unauthorized scope |
| 44 | [Safe configuration example](https://github.com/vixttha/README-HQ/blob/88feb6971d2f49c530535f09d0defb1e9e1808bf/techniques/safe-configuration-example.md) | Homepage | Safe adoption |
| 45 | [Give service examples a sandbox route](https://github.com/vixttha/README-HQ/blob/88feb6971d2f49c530535f09d0defb1e9e1808bf/techniques/give-service-examples-a-sandbox-route.md) | Conditional | Optional adoption routes |
| 46 | [Offer an importable API request collection](https://github.com/vixttha/README-HQ/blob/88feb6971d2f49c530535f09d0defb1e9e1808bf/techniques/offer-an-importable-api-request-collection.md) | Exclude | Wrong product or unauthorized scope |
| 47 | [Show configuration precedence](https://github.com/vixttha/README-HQ/blob/88feb6971d2f49c530535f09d0defb1e9e1808bf/techniques/show-configuration-precedence.md) | Supporting | Lifecycle and operations |
| 48 | [Sample fixture or starter input](https://github.com/vixttha/README-HQ/blob/88feb6971d2f49c530535f09d0defb1e9e1808bf/techniques/sample-fixture-or-starter-input.md) | Supporting | Lifecycle and operations |
| 49 | [Guest or offline first run](https://github.com/vixttha/README-HQ/blob/88feb6971d2f49c530535f09d0defb1e9e1808bf/techniques/guest-or-offline-first-run.md) | Conditional | Optional adoption routes |
| 50 | [Show how to prepare an offline install](https://github.com/vixttha/README-HQ/blob/88feb6971d2f49c530535f09d0defb1e9e1808bf/techniques/show-how-to-prepare-an-offline-install.md) | Conditional | Optional adoption routes |
| 51 | [Offer an isolated trial command](https://github.com/vixttha/README-HQ/blob/88feb6971d2f49c530535f09d0defb1e9e1808bf/techniques/offer-an-isolated-trial-command.md) | Conditional | Optional adoption routes |
| 52 | [Link directly to a project-configured workspace](https://github.com/vixttha/README-HQ/blob/88feb6971d2f49c530535f09d0defb1e9e1808bf/techniques/link-directly-to-a-project-configured-workspace.md) | Conditional | Optional adoption routes |
| 53 | [Prerequisite or installation check](https://github.com/vixttha/README-HQ/blob/88feb6971d2f49c530535f09d0defb1e9e1808bf/techniques/prerequisite-or-installation-check.md) | Homepage | Safe adoption |
| 54 | [Copy-in or template adoption path](https://github.com/vixttha/README-HQ/blob/88feb6971d2f49c530535f09d0defb1e9e1808bf/techniques/copy-in-or-template-adoption-path.md) | Homepage | Safe adoption |
| 55 | [Upgrade or migration route](https://github.com/vixttha/README-HQ/blob/88feb6971d2f49c530535f09d0defb1e9e1808bf/techniques/upgrade-or-migration-route.md) | Homepage | Safe adoption |
| 56 | [Show the order for upgrading multiple components](https://github.com/vixttha/README-HQ/blob/88feb6971d2f49c530535f09d0defb1e9e1808bf/techniques/show-the-order-for-upgrading-multiple-components.md) | Conditional | Optional adoption routes |
| 57 | [Give readers an upgrade preflight](https://github.com/vixttha/README-HQ/blob/88feb6971d2f49c530535f09d0defb1e9e1808bf/techniques/give-readers-an-upgrade-preflight.md) | Homepage | Safe adoption |
| 58 | [Cleanup or reset instructions](https://github.com/vixttha/README-HQ/blob/88feb6971d2f49c530535f09d0defb1e9e1808bf/techniques/cleanup-or-reset-instructions.md) | Supporting | Lifecycle and operations |
| 59 | [Explain what uninstall removes and retains](https://github.com/vixttha/README-HQ/blob/88feb6971d2f49c530535f09d0defb1e9e1808bf/techniques/explain-what-uninstall-removes-and-retains.md) | Supporting | Lifecycle and operations |
| 60 | [Preview changes before applying them](https://github.com/vixttha/README-HQ/blob/88feb6971d2f49c530535f09d0defb1e9e1808bf/techniques/preview-changes-before-applying-them.md) | Homepage | Safe adoption |
| 61 | [Show a recognizable first result](https://github.com/vixttha/README-HQ/blob/88feb6971d2f49c530535f09d0defb1e9e1808bf/techniques/first-success-milestone.md) | Homepage | Result and recovery |
| 62 | [Expected output contract](https://github.com/vixttha/README-HQ/blob/88feb6971d2f49c530535f09d0defb1e9e1808bf/techniques/expected-output-contract.md) | Homepage | Result and recovery |
| 63 | [Give a readiness check before the first request](https://github.com/vixttha/README-HQ/blob/88feb6971d2f49c530535f09d0defb1e9e1808bf/techniques/give-a-readiness-check-before-the-first-request.md) | Conditional | Optional adoption routes |
| 64 | [Document the scripting interface](https://github.com/vixttha/README-HQ/blob/88feb6971d2f49c530535f09d0defb1e9e1808bf/techniques/document-the-scripting-interface.md) | Supporting | Lifecycle and operations |
| 65 | [Show how to retrieve every page of results](https://github.com/vixttha/README-HQ/blob/88feb6971d2f49c530535f09d0defb1e9e1808bf/techniques/show-how-to-retrieve-every-page-of-results.md) | Supporting | Lifecycle and operations |
| 66 | [Save or persistence checkpoint](https://github.com/vixttha/README-HQ/blob/88feb6971d2f49c530535f09d0defb1e9e1808bf/techniques/save-or-persistence-checkpoint.md) | Homepage | Result and recovery |
| 67 | [Map application files by purpose](https://github.com/vixttha/README-HQ/blob/88feb6971d2f49c530535f09d0defb1e9e1808bf/techniques/map-application-files-by-purpose.md) | Homepage | Result and recovery |
| 68 | [State which saved data a release can open](https://github.com/vixttha/README-HQ/blob/88feb6971d2f49c530535f09d0defb1e9e1808bf/techniques/state-which-saved-data-a-release-can-open.md) | Supporting | Lifecycle and operations |
| 69 | [Show a restore check against a separate destination](https://github.com/vixttha/README-HQ/blob/88feb6971d2f49c530535f09d0defb1e9e1808bf/techniques/show-a-restore-check-against-a-separate-destination.md) | Supporting | Lifecycle and operations |
| 70 | [First successful result link](https://github.com/vixttha/README-HQ/blob/88feb6971d2f49c530535f09d0defb1e9e1808bf/techniques/first-successful-result-link.md) | Homepage | Result and recovery |
| 71 | [Next action after success](https://github.com/vixttha/README-HQ/blob/88feb6971d2f49c530535f09d0defb1e9e1808bf/techniques/next-action-after-success.md) | Homepage | Result and recovery |
| 72 | [Put a practice task before its worked solution](https://github.com/vixttha/README-HQ/blob/88feb6971d2f49c530535f09d0defb1e9e1808bf/techniques/put-a-practice-task-before-its-worked-solution.md) | Conditional | Optional adoption routes |
| 73 | [Recovery beside the failed step](https://github.com/vixttha/README-HQ/blob/88feb6971d2f49c530535f09d0defb1e9e1808bf/techniques/recovery-beside-the-failed-step.md) | Homepage | Result and recovery |
| 74 | [Explain what happens when a step is repeated](https://github.com/vixttha/README-HQ/blob/88feb6971d2f49c530535f09d0defb1e9e1808bf/techniques/explain-what-happens-when-a-step-is-repeated.md) | Supporting | Lifecycle and operations |
| 75 | [Document what happens with concurrent writers](https://github.com/vixttha/README-HQ/blob/88feb6971d2f49c530535f09d0defb1e9e1808bf/techniques/document-what-happens-with-concurrent-writers.md) | Supporting | Lifecycle and operations |
| 76 | [Document automatic retry boundaries](https://github.com/vixttha/README-HQ/blob/88feb6971d2f49c530535f09d0defb1e9e1808bf/techniques/document-automatic-retry-boundaries.md) | Supporting | Lifecycle and operations |
| 77 | [Diagnostic decision guide](https://github.com/vixttha/README-HQ/blob/88feb6971d2f49c530535f09d0defb1e9e1808bf/techniques/diagnostic-decision-guide.md) | Supporting | Lifecycle and operations |
| 78 | [Separate diagnostic capture from sharing](https://github.com/vixttha/README-HQ/blob/88feb6971d2f49c530535f09d0defb1e9e1808bf/techniques/separate-diagnostic-capture-from-sharing.md) | Supporting | Lifecycle and operations |
| 79 | [Show how to activate an installed extension](https://github.com/vixttha/README-HQ/blob/88feb6971d2f49c530535f09d0defb1e9e1808bf/techniques/show-how-to-activate-an-installed-extension.md) | Conditional | Optional adoption routes |
| 80 | [Known limitations and workarounds](https://github.com/vixttha/README-HQ/blob/88feb6971d2f49c530535f09d0defb1e9e1808bf/techniques/known-limitations-and-workarounds.md) | Homepage | Result and recovery |
| 81 | [Explain defaults that change what readers see](https://github.com/vixttha/README-HQ/blob/88feb6971d2f49c530535f09d0defb1e9e1808bf/techniques/explain-defaults-that-change-what-readers-see.md) | Supporting | Lifecycle and operations |
| 82 | [Route by reader task](https://github.com/vixttha/README-HQ/blob/88feb6971d2f49c530535f09d0defb1e9e1808bf/techniques/role-based-entry-points.md) | Homepage | Navigation |
| 83 | [Relative navigation](https://github.com/vixttha/README-HQ/blob/88feb6971d2f49c530535f09d0defb1e9e1808bf/techniques/relative-navigation.md) | Homepage | Navigation |
| 84 | [Descriptive link labels](https://github.com/vixttha/README-HQ/blob/88feb6971d2f49c530535f09d0defb1e9e1808bf/techniques/descriptive-link-labels.md) | Homepage | Navigation |
| 85 | [Clear heading hierarchy](https://github.com/vixttha/README-HQ/blob/88feb6971d2f49c530535f09d0defb1e9e1808bf/techniques/clear-heading-hierarchy.md) | Homepage | Navigation |
| 86 | [Table of contents or jump links](https://github.com/vixttha/README-HQ/blob/88feb6971d2f49c530535f09d0defb1e9e1808bf/techniques/table-of-contents-or-jump-links.md) | Homepage | Navigation |
| 87 | [Section deep links](https://github.com/vixttha/README-HQ/blob/88feb6971d2f49c530535f09d0defb1e9e1808bf/techniques/section-deep-links.md) | Homepage | Navigation |
| 88 | [Send readers to docs for their installed version](https://github.com/vixttha/README-HQ/blob/88feb6971d2f49c530535f09d0defb1e9e1808bf/techniques/send-readers-to-docs-for-their-installed-version.md) | Homepage | Navigation |
| 89 | [Progressive disclosure](https://github.com/vixttha/README-HQ/blob/88feb6971d2f49c530535f09d0defb1e9e1808bf/techniques/progressive-disclosure.md) | Homepage | Navigation |
| 90 | [Use labeled callouts at the point of action](https://github.com/vixttha/README-HQ/blob/88feb6971d2f49c530535f09d0defb1e9e1808bf/techniques/use-labeled-callouts-at-the-point-of-action.md) | Homepage | Navigation |
| 91 | [Give color-coded information a text label](https://github.com/vixttha/README-HQ/blob/88feb6971d2f49c530535f09d0defb1e9e1808bf/techniques/give-color-coded-information-a-text-label.md) | Homepage | Navigation |
| 92 | [Separate guide types](https://github.com/vixttha/README-HQ/blob/88feb6971d2f49c530535f09d0defb1e9e1808bf/techniques/separate-guide-types.md) | Supporting | Information architecture |
| 93 | [Give each public package its own README entry point](https://github.com/vixttha/README-HQ/blob/88feb6971d2f49c530535f09d0defb1e9e1808bf/techniques/give-each-public-package-its-own-readme-entry-point.md) | Supporting | Information architecture |
| 94 | [Concise comparison table](https://github.com/vixttha/README-HQ/blob/88feb6971d2f49c530535f09d0defb1e9e1808bf/techniques/concise-comparison-table.md) | Homepage | Navigation |
| 95 | [Language routing](https://github.com/vixttha/README-HQ/blob/88feb6971d2f49c530535f09d0defb1e9e1808bf/techniques/language-routing.md) | Conditional | Additional governance and accessibility |
| 96 | [Track the source revision of translations](https://github.com/vixttha/README-HQ/blob/88feb6971d2f49c530535f09d0defb1e9e1808bf/techniques/track-the-source-revision-of-translations.md) | Conditional | Additional governance and accessibility |
| 97 | [Task-local help link](https://github.com/vixttha/README-HQ/blob/88feb6971d2f49c530535f09d0defb1e9e1808bf/techniques/task-local-help-link.md) | Homepage | Navigation |
| 98 | [Consistent terms](https://github.com/vixttha/README-HQ/blob/88feb6971d2f49c530535f09d0defb1e9e1808bf/techniques/consistent-terms.md) | Homepage | Navigation |
| 99 | [Execute the documented walkthrough](https://github.com/vixttha/README-HQ/blob/88feb6971d2f49c530535f09d0defb1e9e1808bf/techniques/exact-revision-walkthrough.md) | Supporting | Documentation verification |
| 100 | [Turn examples into regression tests](https://github.com/vixttha/README-HQ/blob/88feb6971d2f49c530535f09d0defb1e9e1808bf/techniques/turn-examples-into-regression-tests.md) | Supporting | Documentation verification |
| 101 | [Permanent proof links](https://github.com/vixttha/README-HQ/blob/88feb6971d2f49c530535f09d0defb1e9e1808bf/techniques/permanent-proof-links.md) | Homepage | Evidence |
| 102 | [Label the scope of compatibility evidence](https://github.com/vixttha/README-HQ/blob/88feb6971d2f49c530535f09d0defb1e9e1808bf/techniques/claim-scope-labels.md) | Homepage | Evidence |
| 103 | [Declared versus observed checks](https://github.com/vixttha/README-HQ/blob/88feb6971d2f49c530535f09d0defb1e9e1808bf/techniques/declared-versus-observed-evidence.md) | Homepage | Evidence |
| 104 | [Map each claim to the check that can reproduce it](https://github.com/vixttha/README-HQ/blob/88feb6971d2f49c530535f09d0defb1e9e1808bf/techniques/map-each-claim-to-the-check-that-can-reproduce-it.md) | Homepage | Evidence |
| 105 | [Published release link](https://github.com/vixttha/README-HQ/blob/88feb6971d2f49c530535f09d0defb1e9e1808bf/techniques/published-release-link.md) | Conditional | Evidence and media |
| 106 | [Artifact verification instructions](https://github.com/vixttha/README-HQ/blob/88feb6971d2f49c530535f09d0defb1e9e1808bf/techniques/artifact-verification-instructions.md) | Conditional | Evidence and media |
| 107 | [Show how to verify the artifact’s producer](https://github.com/vixttha/README-HQ/blob/88feb6971d2f49c530535f09d0defb1e9e1808bf/techniques/show-how-to-verify-the-artifact-s-producer.md) | Conditional | Evidence and media |
| 108 | [Combined-commit proof](https://github.com/vixttha/README-HQ/blob/88feb6971d2f49c530535f09d0defb1e9e1808bf/techniques/combined-commit-proof.md) | Homepage | Evidence |
| 109 | [Lightweight link verification](https://github.com/vixttha/README-HQ/blob/88feb6971d2f49c530535f09d0defb1e9e1808bf/techniques/lightweight-link-verification.md) | Supporting | Documentation verification |
| 110 | [Publication-path verification](https://github.com/vixttha/README-HQ/blob/88feb6971d2f49c530535f09d0defb1e9e1808bf/techniques/publication-path-verification.md) | Supporting | Documentation verification |
| 111 | [Verify which README appears on the repository homepage](https://github.com/vixttha/README-HQ/blob/88feb6971d2f49c530535f09d0defb1e9e1808bf/techniques/verify-which-readme-appears-on-the-repository-homepage.md) | Supporting | Documentation verification |
| 112 | [Rendered review at two widths](https://github.com/vixttha/README-HQ/blob/88feb6971d2f49c530535f09d0defb1e9e1808bf/techniques/rendered-review-at-two-widths.md) | Supporting | Documentation verification |
| 113 | [Check keyboard navigation on the rendered README](https://github.com/vixttha/README-HQ/blob/88feb6971d2f49c530535f09d0defb1e9e1808bf/techniques/check-keyboard-navigation-on-the-rendered-readme.md) | Supporting | Documentation verification |
| 114 | [Benchmark method and scope](https://github.com/vixttha/README-HQ/blob/88feb6971d2f49c530535f09d0defb1e9e1808bf/techniques/benchmark-method-and-scope.md) | Exclude | Wrong product or unauthorized scope |
| 115 | [Show a benchmark case that changes the takeaway](https://github.com/vixttha/README-HQ/blob/88feb6971d2f49c530535f09d0defb1e9e1808bf/techniques/show-a-benchmark-case-that-changes-the-takeaway.md) | Exclude | Wrong product or unauthorized scope |
| 116 | [Clean consumer adoption test](https://github.com/vixttha/README-HQ/blob/88feb6971d2f49c530535f09d0defb1e9e1808bf/techniques/clean-consumer-adoption-test.md) | Supporting | Documentation verification |
| 117 | [Offer a smoke test and a full reproduction separately](https://github.com/vixttha/README-HQ/blob/88feb6971d2f49c530535f09d0defb1e9e1808bf/techniques/offer-a-smoke-test-and-a-full-reproduction-separately.md) | Homepage | Evidence |
| 118 | [Snapshot source identity](https://github.com/vixttha/README-HQ/blob/88feb6971d2f49c530535f09d0defb1e9e1808bf/techniques/snapshot-source-identity.md) | Supporting | Documentation verification |
| 119 | [Link authoritative agent instructions](https://github.com/vixttha/README-HQ/blob/88feb6971d2f49c530535f09d0defb1e9e1808bf/techniques/agent-instruction-pointer.md) | Homepage | Maintenance and authority |
| 120 | [Developer entry point](https://github.com/vixttha/README-HQ/blob/88feb6971d2f49c530535f09d0defb1e9e1808bf/techniques/developer-entry-point.md) | Homepage | Maintenance and authority |
| 121 | [Contribution route](https://github.com/vixttha/README-HQ/blob/88feb6971d2f49c530535f09d0defb1e9e1808bf/techniques/contribution-route.md) | Supporting | Information architecture |
| 122 | [Recognize contribution types beyond code](https://github.com/vixttha/README-HQ/blob/88feb6971d2f49c530535f09d0defb1e9e1808bf/techniques/recognize-contribution-types-beyond-code.md) | Exclude | Wrong product or unauthorized scope |
| 123 | [Explain where project decisions are made](https://github.com/vixttha/README-HQ/blob/88feb6971d2f49c530535f09d0defb1e9e1808bf/techniques/explain-where-project-decisions-are-made.md) | Homepage | Maintenance and authority |
| 124 | [Support and issue route](https://github.com/vixttha/README-HQ/blob/88feb6971d2f49c530535f09d0defb1e9e1808bf/techniques/support-and-issue-route.md) | Homepage | Maintenance and authority |
| 125 | [License and reuse link](https://github.com/vixttha/README-HQ/blob/88feb6971d2f49c530535f09d0defb1e9e1808bf/techniques/license-and-reuse-link.md) | Homepage | Maintenance and authority |
| 126 | [Attribution and data provenance](https://github.com/vixttha/README-HQ/blob/88feb6971d2f49c530535f09d0defb1e9e1808bf/techniques/attribution-and-data-provenance.md) | Supporting | Information architecture |
| 127 | [Route readers to editable designs and manufacturing exports](https://github.com/vixttha/README-HQ/blob/88feb6971d2f49c530535f09d0defb1e9e1808bf/techniques/route-readers-to-editable-designs-and-manufacturing-exports.md) | Exclude | Wrong product or unauthorized scope |
| 128 | [Include a data dictionary for shared datasets](https://github.com/vixttha/README-HQ/blob/88feb6971d2f49c530535f09d0defb1e9e1808bf/techniques/include-a-data-dictionary-for-shared-datasets.md) | Exclude | Wrong product or unauthorized scope |
| 129 | [Security reporting route](https://github.com/vixttha/README-HQ/blob/88feb6971d2f49c530535f09d0defb1e9e1808bf/techniques/security-reporting-route.md) | Conditional | Additional governance and accessibility |
| 130 | [Citation instructions](https://github.com/vixttha/README-HQ/blob/88feb6971d2f49c530535f09d0defb1e9e1808bf/techniques/citation-instructions.md) | Exclude | Wrong product or unauthorized scope |
| 131 | [Changelog and version navigation](https://github.com/vixttha/README-HQ/blob/88feb6971d2f49c530535f09d0defb1e9e1808bf/techniques/changelog-and-version-navigation.md) | Homepage | Maintenance and authority |
| 132 | [Give a deprecation notice a replacement and timeline](https://github.com/vixttha/README-HQ/blob/88feb6971d2f49c530535f09d0defb1e9e1808bf/techniques/give-a-deprecation-notice-a-replacement-and-timeline.md) | Conditional | Additional governance and accessibility |
| 133 | [Identify the source of truth when repositories are mirrored](https://github.com/vixttha/README-HQ/blob/88feb6971d2f49c530535f09d0defb1e9e1808bf/techniques/identify-the-source-of-truth-when-repositories-are-mirrored.md) | Supporting | Information architecture |
| 134 | [Turn an archived README into a handoff](https://github.com/vixttha/README-HQ/blob/88feb6971d2f49c530535f09d0defb1e9e1808bf/techniques/turn-an-archived-readme-into-a-handoff.md) | Conditional | Additional governance and accessibility |
| 135 | [Human guide for a structured inventory](https://github.com/vixttha/README-HQ/blob/88feb6971d2f49c530535f09d0defb1e9e1808bf/techniques/human-guide-for-a-structured-inventory.md) | Homepage | Maintenance and authority |
| 136 | [Link the machine-readable interface contract](https://github.com/vixttha/README-HQ/blob/88feb6971d2f49c530535f09d0defb1e9e1808bf/techniques/link-the-machine-readable-interface-contract.md) | Homepage | Maintenance and authority |
| 137 | [Show how another workflow consumes an output](https://github.com/vixttha/README-HQ/blob/88feb6971d2f49c530535f09d0defb1e9e1808bf/techniques/show-how-another-workflow-consumes-an-output.md) | Supporting | Information architecture |
| 138 | [State what event consumers can assume about delivery](https://github.com/vixttha/README-HQ/blob/88feb6971d2f49c530535f09d0defb1e9e1808bf/techniques/state-what-event-consumers-can-assume-about-delivery.md) | Conditional | Additional governance and accessibility |
| 139 | [Generate repetitive README sections from their source](https://github.com/vixttha/README-HQ/blob/88feb6971d2f49c530535f09d0defb1e9e1808bf/techniques/generate-repetitive-readme-sections-from-their-source.md) | Supporting | Information architecture |
| 140 | [Reuse a README as the package listing](https://github.com/vixttha/README-HQ/blob/88feb6971d2f49c530535f09d0defb1e9e1808bf/techniques/reuse-a-readme-as-the-package-listing.md) | Exclude | Wrong product or unauthorized scope |
| 141 | [Expose discovery metadata through the README](https://github.com/vixttha/README-HQ/blob/88feb6971d2f49c530535f09d0defb1e9e1808bf/techniques/expose-discovery-metadata-through-the-readme.md) | Homepage | Maintenance and authority |
| 142 | [Independent version lines](https://github.com/vixttha/README-HQ/blob/88feb6971d2f49c530535f09d0defb1e9e1808bf/techniques/independent-version-lines.md) | Homepage | Maintenance and authority |
| 143 | [Versioned section map](https://github.com/vixttha/README-HQ/blob/88feb6971d2f49c530535f09d0defb1e9e1808bf/techniques/versioned-section-map.md) | Supporting | Information architecture |
| 144 | [Draft, archive, and publication stages](https://github.com/vixttha/README-HQ/blob/88feb6971d2f49c530535f09d0defb1e9e1808bf/techniques/draft-archive-and-publication-stages.md) | Supporting | Information architecture |
