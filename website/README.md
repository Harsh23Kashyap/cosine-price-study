# Cosine price study website

The static Vite and TypeScript explorer compares saved configurations under the code's 2021 rates and saved 2026 regional price ratios. It does not make live provider calls or run Cosine in the visitor's browser.

From this website directory:

```sh
npm ci
SITE_URL=https://harsh-cosine-price-study.dhruv249983.chatgpt.site npm run build
npm run check
npm run preview
```

`build/project_data.py` reads the saved dumps, reconstructs choices for 40 regional scenarios, checks them against the saved rates and writes public/data.json. Vite builds dist/. The projection checker compares the built data with the claims, saved rates, counts and source hashes. The checks do not independently reconstruct every historical analysis interval.

The public builder uses ../RELEASE_COPY_PROVENANCE.json for exact path-redacted input mappings and explicitly lists the withheld execution receipts. It rejects other missing or changed inputs. A passing build verifies this distributed projection; it does not verify the original execution seal or reproduce withheld executions. From the repository root, `python3 website/tools/test_release_inputs.py` checks this boundary without running the study.

After downloading a comparison, run `python3 website/tools/check_export.py /path/to/comparison.json` from the repository root. It recomputes the exported case using the bundled configurations.

SITE_URL sets the canonical and share-card address. Supply the live URL above: the retained configuration defaults to a proposed pages.dev address. SITE_BASE defaults to `/`; set an absolute prefix for a subpath deployment. The page remains noindex by design even when published, and this study's hosting configuration intentionally has no sitemap. An external check that requires a sitemap will therefore report it missing.

The page kit is in public/kit/. Fonts are self-hosted; required licences are listed in THIRD_PARTY_NOTICES.md. Source downloads are packaged after the release copy so the archive never includes itself.
