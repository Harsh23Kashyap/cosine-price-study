# src

- `reprice.py`: re-prices a dumped continuum and re-selects the fastest configuration that fits each budget. Cost is storage plus count x 720 x hourly rate; latency does not depend on price in the released code.
- `prices.py`: builds `data/prices-2026.csv` from the raw public price files (kept under private/prices-raw, not redistributed).
- `cosine_run.py`: runs the released Cosine continuum binary on one workload and keeps its stdout, the configuration dump and a receipt with the binary hash.

All three are sealed in results/freeze.json; editing them breaks the seal.
