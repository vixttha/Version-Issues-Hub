# Acceptance and evidence

Source inspection, structural checks, real browser execution, fresh host invocation and public-runner qualification are separate. Verify exact template/target refs, empty template, all data sources, snapshot/HTML equality, safe untrusted rendering, no credentials or source mutation, portable offline viewing, complete catalog enumeration and graph coverage. Missing sources remain explicit. Do not claim BNAI conformance, full 44-scenario acceptance, release or independent reviewer without evidence. Use ordinary free public Ubuntu/Windows runners only if authorized; no advanced qualification. See tests/ACCEPTANCE.md.

Corrective regression: node --test tests/regression.test.cjs and node tools/build.cjs --check. Synthetic DOM is not browser proof. Preserve exact canonical criteria and grouped run associations; do not certify unavailable gates.

Ordinary browser qualification uses free GitHub-hosted Ubuntu 24.04 and Windows runners; pinned Playwright is a development-only dependency. Do not infer a browser pass from a successful Node regression or a skipped step.
