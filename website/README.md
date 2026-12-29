# Cosine price study website

A static site for the reproduction and price study of the Cosine cost models. Vite and TypeScript, the tasteskill page kit in `public/kit/`, fonts self-hosted through @fontsource.

- `npm ci && npm run build` writes `dist/` (index.html, 404.html, data.json, robots.txt, share.png; no sitemap). `build/project_data.py` writes `public/data.json` from the validated results only and stops if a validation failed or an input changed.
- `npm run check` compares `dist/data.json` back to claims.json and the sealed run.
- `python3 website/tools/check_export.py <file>` (from the package folder) accepts an exported comparison only if the bundled data reproduces every field.
- `SITE_URL` sets the address used for the share card and the canonical link (default: the proposed https://cosine-price-study.pages.dev/). The page stays `noindex` until it is published.
- `SITE_BASE` sets the path the host serves the site under (default `/`).
- No sitemap, by the hosting rule for this study. `verify.mjs` from the /ui skill requires `/sitemap.xml`, so on this build it reports exactly one failure, "/sitemap.xml returns HTTP 404"; every other verify check passes. That failure is the rule being followed, not a defect.

The default base is the domain root, so not-found assets also load at nested missing addresses. Set SITE_BASE to an absolute path prefix for a subpath deployment.

Public release builds use `../RELEASE_COPY_PROVENANCE.json` to verify the exact path-redacted workload records. The file also lists withheld original execution receipts by hash. The build reports those receipts as unverified executions; it does not treat them as a matching original protocol seal. Unlisted missing inputs and changed release bytes still stop the build. Run `python3 website/tools/test_release_inputs.py` from the repository root to check this boundary without running the study.
