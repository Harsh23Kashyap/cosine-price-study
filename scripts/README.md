# Scripts

The scripts below describe the historical study. They are not required to build the website or inspect its saved results. Run import-based checks from the repository root with `PYTHONPATH=vendor`; the bundled helper provides hashes and receipts, not the original toolkit CLI.

| Script | Behavior and required inputs |
|---|---|
| `run_extension.py <run-id>` | Checks the original seal, calls the private instrumented Cosine binary, then generates price draws and workload-resampling intervals. Refuses an existing run directory. The published copy lacks required inputs and a matching original seal. |
| `run_amendment_1.py <run-id>` | Checks the original and amendment seals, then computes the development-slice and latency-threshold analyses. This includes statistical resampling. |
| `run_amendment_2.py <run-id>` | Computes the slack sweep, mechanism split, controls and robustness analyses from sealed dumps; its N checks also require upstream execution. Inspect its resume guards before attempting an independent run. |
| `build_env.sh` | Retained build record, not a portable installer. Relative paths after directory changes do not resolve consistently. See environment/README.md. |
| `write_claims_md.py` | Writes CLAIMS.md from claims.json. It changes a tracked output. |
| `compare_reserved_prices.py` | Reads private raw provider-price rows and writes results/price-basis-2026.json. Those acquisition inputs are withheld. |
| `check_build_equivalence.py` | Builds and runs private upstream copies, compares continua and configuration dumps, then writes results/build-equivalence/. Requires upstream sources and instrumentation. |

Use a separate execution copy for a new experiment. Keep the supplied protocols, seals, saved outputs and failed first attempts unchanged. For checks that use only the distributed data, follow the website build and export instructions in the root README.
