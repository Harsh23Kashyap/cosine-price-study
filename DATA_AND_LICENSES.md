# Data and licenses

## Data used

| Item | Source | License or terms | In the public release |
|---|---|---|---|
| Cosine paper | https://www.vldb.org/pvldb/vol15/p112-chatterjee.pdf | CC BY-NC-ND 4.0 | No; quoted only |
| Cosine technical report | http://daslab.seas.harvard.edu/cosine/appendix.pdf | none stated | No; quoted only |
| Cosine code, commit f8e48b90a62f42e75f108e4a6297fa0533e73d10 | https://github.com/cloud-demo-2021/CosineCodeBase | no LICENSE file | No; run privately, never copied |
| VM hourly rates for 2021 | hard-coded in the Cosine code (VM_library.c) | as above | Only as the per-configuration costs inside our dumps |
| AWS 2026 on-demand prices, r5d family, 4 US regions | public AWS price list files, fetched 2026-12-09 (data/prices-2026.manifest.json) | public price data, used as facts | Yes, as data/prices-2026.csv (derived rows, not the raw files) |
| Azure 2026 on-demand prices, E v3 family, 10 US regions | Azure Retail Prices API, no account, fetched 2026-12-09 | public price data, used as facts | Yes, as data/prices-2026.csv |
| AWS 2026 1-year standard reserved and on-demand rates, r5d family, us-east-1 | AWS bulk price list CSV for EC2 us-east-1 (publication 2026-12-14), public, no account, streamed on 2026-12-15; only the r5d rows kept | public price data, used as facts | No raw rows (kept in private/prices-raw/ and the shared cache); the comparison is in results/price-basis-2026.json |
| Azure 2026 Ev3 rates of every price type, eastus | Azure Retail Prices API, no account, fetched 2026-12-15 | public price data, used as facts | No raw files (private/prices-raw/); the comparison is in results/price-basis-2026.json |
| Build check outputs (results/build-equivalence/) | produced here by running pristine and instrumented private builds of the released code | MIT, as our outputs | Yes |
| Configuration dumps (results/extension/*/continua/*/configs.tsv) | produced here by running the released code | MIT, as our outputs | Yes |

## Our files

- Code (src/, scripts/, tests/, validate/, website/src/, website/build/, website/tools/): MIT (LICENSE).
- Text and results (README.md, FINDINGS.md, CLAIMS.md, claims.json, PROTOCOL.md, results/): MIT (LICENSE).

## Python dependencies (environment/uv.lock)

numpy 2.3.5 (BSD-3-Clause), pytest 8.4.2 (MIT), pluggy 1.7.0 (MIT), iniconfig 2.3.1 (MIT), packaging 26.4 (Apache-2.0 or BSD-2-Clause), pygments 2.21.0 (BSD-2-Clause), colorama 0.4.6 (BSD-3-Clause, Windows only). None is copied into the package; uv installs them.

## Website dependencies

Fonts, the page kit, icons and build tools are listed with their licenses in THIRD_PARTY_NOTICES.md.

No data in this package is personal data, and no account, key or credential was used to collect any of it.
