# Python tests

From the repository root, after installing the analysis environment described in environment/README.md:

```sh
PYTHONPATH=vendor private/.venv/bin/python -B -m pytest -q -p no:cacheprovider tests
```

`test_reprice.py` has 13 tests. Eleven cover deterministic synthetic selection cases, cost rebuilding, ties, material-change and overrun rules, dump rejection, write-once output, seal refusal, historical verdict strings, regional ratios and workload mixes. The other two exercise price-multiplier generation and cluster-bootstrap behavior. These tests do not run the research cohort, invoke the upstream binary or validate cloud performance.

To run the deterministic subset only:

```sh
PYTHONPATH=vendor private/.venv/bin/python -B -m pytest -q -p no:cacheprovider tests/test_reprice.py -k 'not multipliers_bounds_and_seed and not cluster_bootstrap_brackets_mean'
```

The historical verdict test preserves the runner's original strings. FINDINGS.md explains their corrected interpretation as practical-sensitivity and stability criteria; passing that test does not reinstate the withdrawn claim about contradicting the paper.
