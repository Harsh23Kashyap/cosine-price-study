# FEASIBILITY

Checked 2026-12-09 on an Apple M4 Pro (14 cores, 48 GB), macOS 26 (Darwin 25.6.0).

## Tools and versions

- Apple clang 21.0.0 (clang-2100.3.34.2), GNU Make 3.81 (system).
- uv 0.11.31; CPython 3.13.14; numpy 2.3.5; pytest 8.4.2 (pinned in `environment/pyproject.toml`, resolved in `environment/uv.lock`, sha256 b73325d5a4c72f802ce4e95e3b962fc3d2b0194cb2ba1a0d5951ea21328f197b).
- No model, no GPU, no paid API, no account.

## Install commands actually used

- `cd environment && uv lock` (resolution only), then `uv sync --frozen` inside the heavy queue.
- `make clean && make` in two private copies of `cosine_models` (pristine, and instrumented with the private patch), inside the heavy queue: `scripts/build_env.sh` run as `python3 -m prt heavy -- scripts/build_env.sh` with `PRT_HEAVY_GB=1`. Both builds and the sync exited 0. The released Makefile builds with clang as `cc`; `-fcommon` was not needed.

## Pinned inputs

- CosineCodeBase, https://github.com/cloud-demo-2021/CosineCodeBase at f8e48b90a62f42e75f108e4a6297fa0533e73d10 (no license; used only under `private/`).
- Binaries: pristine `a.out` sha256 fe8f407683b4ee2e0b0931dee947f36b18f8a6098faf6a48bec6e70c94b983e7; instrumented `a.out` sha256 9adc98a1d79529b6b4515c0a94c9674e9ccdcad981fee39f6f09fd67c4d3bf32 (each run also records the binary hash in its `workload.json` and receipt). The private patch has sha256 d15e706e8449f17cdd39ce1767cbe15ed8d96feee7c15dfb1cd34d705befc28f.
- 2026 prices: `data/prices-2026.csv` (94 rows: 6 AWS r5d types in 4 US regions, 7 Azure E v3 types in 10 US regions), built by `src/prices.py` from files fetched on 2026-12-09 without an account; raw-file and CSV hashes in `data/prices-2026.manifest.json`. Sources: the AWS EC2 pricing page JSON (`b0.p.awsstatic.com`, on-demand Linux) and the Azure Retail Prices API (`prices.azure.com`, Consumption). GCP: no public price source without an API key was found (two documented JSON URLs returned HTTP 404), so GCP stays at the code rates.

## Preflight results

- Build: both binaries built; the pristine continuum ran in 7.0 s of CPU on the default workload (paper: 40 to 50 s on a Core i5).
- One continuum at 10^12 entries takes 13 to 25 s wall time; nine cohort workloads take about 4 minutes.
- Re-pricing: 2,000 Monte Carlo draws over 20 budgets of one workload took 0.64 s in numpy (measured on workload D). The sealed run (9 workloads, each with 5 seeds x 10,000 draws, 8 x 10,000 dose-response draws and 40 regional scenarios) is estimated at about 7 minutes of re-pricing plus about 4 minutes of continuum runs, under 1 GB of memory and under 50 MB of disk. The full runner on workload D alone at 200 draws and 2 seeds took 46 s, most of it the continuum run.
- Tests: `environment/.venv/bin/python -m pytest -q tests` passed 13 of 13.
- Not feasible here: the 15% budget figure and every cloud-measured number (they need paid Azure runs).
