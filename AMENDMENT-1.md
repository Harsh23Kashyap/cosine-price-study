# AMENDMENT-1: development slice D in a sealed run, and wider latency thresholds

## Status at registration

UNRUN; locally frozen on 2026-12-15 by `python3 -m prt seal <pkg> ... --out results/freeze-amendment-1.json --label amendment-1`. PROTOCOL.md, its seal (results/freeze.json), the sealed runner and the sealed run main-1 are unchanged. This amendment adds one runner, scripts/run_amendment_1.py, and new run directories; it edits no sealed file and no first output.

## What changed and why

1. Development slice D. PROTOCOL.md promises "Development slice D, reported apart with the same measures", but the sealed runner scripts/run_extension.py never runs D. The only D numbers so far are pre-seal (2,000 draws, seed 12345, results/baseline/B4-and-power-check.txt). This amendment runs D through the same binary, the same draw streams and the same measures, and reports it apart from the cohort.
2. Latency thresholds of 10% and 15%. The sealed material-change rule counts a change only when modelled latency moves by more than 5%. The paper reports predicted performance accurate "to up to 91%" and says Cosine never "misses the performance target by more than 12%", so a 5% threshold may sit inside the model's own error. This amendment applies the same rule at 10% (about the model's reported error) and 15% (beyond the 12% performance miss) to the cohort, so the primary contradiction can be read against model error.

## What stays the same

- Binary (sha256 9adc98a1d79529b6b4515c0a94c9674e9ccdcad981fee39f6f09fd67c4d3bf32), workloads, N = 10^12, budgets, 2021 rates, 2026 price table, selection rule and tie-breaks (src/reprice.py, unchanged).
- Price draws: identical generator streams to the sealed runner (PCG64([seed, ord(workload letter)]) for s = 0.15; PCG64([1000 + 100 s, letter]) and PCG64([2000 + 100 s, letter]) for the dose-response). The 5% column of this run must therefore equal main-1 exactly; the runner records that identity (five_percent_equals_main_1_primary, cohort_dose_five_percent_equals_main_1) and a byte comparison of each cohort dump with main-1.
- The sealed primary endpoint (5%, s = 0.15, seed 0) is not replaced. The 10% and 15% rates are sensitivity results beside it.

## Measures

Part A, development slice D (25% lookups, 25% inserts, 25% rmw, 25% blind updates, uniform keys, N = 10^12, 10^10 queries):
- At s = 0.15, seeds 0 to 4, 10,000 draws each: material-change rate at 5%, 10% and 15%; any change; provider switch; design-class switch; overrun of the 2021 choice; overrun size (median, maximum) and latency gain from re-running when the choice changed and the 2021 choice still fit (seed 0).
- Dose-response at s = 0.02, 0.05, 0.10, 0.15, independent per-VM and provider-level multipliers, at each threshold.
- Real 2026 regional prices (the 40 sealed scenarios) and the 2026 on-demand basis (AWS and Azure only), at each threshold.
- The 2021 choice per budget (provider, VM, count, design, latency), to tie D to Figure 5(D).

Part B, evaluation cohort (the 9 sealed workloads):
- Material-change rate at 5%, 10% and 15%, s = 0.15, seeds 0 to 4, with the sealed cluster bootstrap.
- Dose-response (independent per-VM) at each threshold; real 2026 regional prices and the 2026 on-demand basis at each threshold.
- Among changed pairs at seed 0, the share whose latency moves by more than each threshold, and the quartiles of the relative latency difference.

## Pre-specified readings

- Cohort, per threshold, seed 0, with the sealed verdict rule: at least 0.10 with the 95% lower bound above 0.05 contradicts the report sentence; at most 0.02 with the upper bound below 0.05 supports it; anything else is inconclusive.
- If the 15% rate contradicts the sentence, the primary contradiction does not rest on latency differences inside the model's reported error. If the 15% rate is inconclusive or supports the sentence, the findings say that the primary result depends on differences smaller than the model's reported error.
- Development slice D is one workload. Its interval resamples the 20 budgets (10,000 resamples, PCG64(20261216)); budgets are not independent units, so the D interval is descriptive and D is never pooled with the cohort or given a verdict.

## Analysis plan

- Independent unit for the cohort: the workload (9 clusters), percentile 95% interval from 10,000 cluster-bootstrap resamples, generator PCG64(20261215).
- Monte Carlo spread: five resampling streams (seeds 0 to 4) of 10,000 draws; a spread above 1 percentage point at any threshold makes that threshold's result inconclusive.
- Equivalence margin: a latency difference at or under the threshold counts as no material change.

## Exposure before this seal

- Seen for the cohort: every sealed main-1 output, including the latency gain from re-running when the choice changed and still fit (median 9.0%, 95th percentile 42.9%, n = 421,124), which bears on the threshold result. No material-change rate at a 10% or 15% threshold was computed before this seal. A pre-seal check of the new runner's code on workload A at the 5% threshold only reproduced the sealed per-workload rate exactly.
- Seen for D: the pre-seal B3 and B4 outputs (results/exposure-ledger.md), a 50-draw crash check of the new code on the pre-seal D dump with no rate printed.

## Costs

About 10 minutes of one CPU core (under 3 minutes of continuum runs for 10 workloads, the rest re-pricing), under 1 GB of memory, under 60 MB of output. No network, no credentials, no paid service. Run through the heavy queue with PRT_HEAVY_GB=1.

## Rerun tolerance

Clean rerun in a fresh venv into a new run directory: configuration dumps byte-identical and every reported value identical, excluding only wall-clock seconds and the run id.

## Failure handling

The runner stops with exit code 3 on a seal mismatch (either seal), 4 on a binary failure and 5 on a cost-rebuild error above 1e-6, keeping its progress log. A failed run stays in its directory and a correction gets a new run id and AMENDMENT-2.md.

## Validation scope

A second implementation (validate/validate_amendment_1.py, no producer imports) recomputes the D and threshold results from the raw dumps with its own parser and selection code, checks both seals, the binary hash and the identity with main-1, and must reject planted corruptions listed in corruption_tests. The amendment, like the protocol, tests the released models only, not a deployed system.

## Unrun

- Run: `cd ../../toolkit && PRT_HEAVY_GB=1 python3 -m prt heavy -- ./private/.venv/bin/python -B ./scripts/run_amendment_1.py amend-1-main`
- Clean rerun with run id `amend-1-rerun` in a fresh venv.
- A selector with a budget slack margin, and every cloud-measured check, stay outside this amendment.
