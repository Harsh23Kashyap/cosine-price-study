# Analysis environment and upstream inputs

The website and export checker use saved public results and Python's standard library. The historical analysis environment separately pins CPython 3.13, NumPy 2.3.5 and pytest 8.4.2 in pyproject.toml and uv.lock.

From the repository root, install that environment outside this directory:

```sh
UV_PROJECT_ENVIRONMENT="$PWD/private/.venv" uv sync --frozen --project environment
```

For the Python tests, set `PYTHONPATH=vendor`; tests/README.md explains their scope. The full original toolkit CLI and scheduler are not distributed.

## Historical upstream build

The original experiment used CosineCodeBase at commit f8e48b90a62f42e75f108e4a6297fa0533e73d10. Its implementation has no stated licence, so its source, binaries and instrumentation patch are withheld. The historical runner expects pristine and instrumented binaries at `private/upstream/cosine_models/build/a.out` and `private/upstream/cosine_dump/build/a.out`.

BASELINE_FIDELITY.md describes the execution-mode, buffer-allocation and dump changes. That description is a record of the work, not an automated reconstruction of the private patch. Without those inputs and matching original seals, the published runners cannot reproduce the historical execution.

Do not use scripts/build_env.sh as a portable installer. Its paths are a retained release copy of the historical script: its relative log directory and subsequent directory changes do not resolve consistently from this checkout. If independently reconstructing an upstream build, use absolute paths and `make -C` in a separate execution copy. Do not replace the supplied seals or overwrite the first-run records.

The archived prices are dated snapshots. Refetching a provider price list today will produce a different acquisition; it cannot replace the saved rows while preserving their hashes. No credentials or cloud account are needed to build this website, and no cloud deployment is measured by its checks.
