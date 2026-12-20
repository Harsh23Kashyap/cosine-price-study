# Environment

Fresh machine, macOS or Linux with a C compiler, make and uv:

1. Clone the released code at the pinned commit into `private/upstream/cosine_models` (it has no license, so it is not redistributed here): `git clone https://github.com/cloud-demo-2021/CosineCodeBase && git -C CosineCodeBase checkout f8e48b90a62f42e75f108e4a6297fa0533e73d10`, then copy `CosineCodeBase/cosine_models` to `private/upstream/cosine_models`.
2. Make the instrumented copy `private/upstream/cosine_dump`: copy `cosine_models` and apply the three changes listed in BASELINE_FIDELITY.md (Ours): execution mode 'Q', `calloc(8, sizeof(int))` for the VM combination buffer in `getAllVMCombinations`, and print-only lines (one line per evaluated configuration to the file named by `COSINE_DUMP`, and the VM type and count of each chosen configuration).
3. Build and create the venv: `scripts/build_env.sh` (runs `make clean && make` in both copies, then `uv sync --frozen` in this directory).
4. Tests: `environment/.venv/bin/python -m pytest -q tests`.
5. Prices: `environment/.venv/bin/python src/prices.py` rebuilds `data/prices-2026.csv` from the raw price files; to refetch them, use the URLs in `data/prices-2026.manifest.json` (no account needed). Prices change over time, so a refetch will not match the recorded hashes.
6. Baseline runs: see `src/cosine_run.py`; sealed extension: `environment/.venv/bin/python scripts/run_extension.py <run-id>`.

Credentials are not needed; the runner passes only PATH, HOME and COSINE_DUMP to the binary.
