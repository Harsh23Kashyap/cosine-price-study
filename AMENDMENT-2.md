# AMENDMENT-2: slack-margin selector, cap-forced versus feasible-regret split, equal-spend regret and a global-price control

## Status at registration

UNRUN; locally frozen on 2026-12-15 by `python3 -m prt seal <pkg> ... --out results/freeze-amendment-2.json --label amendment-2`. PROTOCOL.md, AMENDMENT-1.md, their seals, their runners and their run directories (main-1, rerun-1, amend-1-main, amend-1-rerun) are unchanged. This amendment adds one runner, scripts/run_amendment_2.py, and one new run directory; it edits no sealed file and no first output.

## Why

The sealed primary rate (34.8% of (budget, draw) pairs at a 5% latency threshold, s = 0.15) counts every material change, whatever caused it. Two causes are mixed in it:
- cap-forced changes: the 2021 choice no longer fits under the selector's cost cap at the new prices, so the search must move (many of these are moves to a slower configuration);
- feasible regret: the 2021 choice still fits, but a configuration more than 5% faster now fits too.
Only the second is a choice the reused configuration gets wrong while still being allowed. The first depends on how close to the budget the selector buys. This amendment separates the two, tests a selector that keeps a slack margin under the budget, measures what the same spend would buy at the new prices, and separates a common price-level change from relative price drift between VM types.

## Build check done before this seal

A pristine build of the released code with only `execution_mode` changed from 'C' to 'Q', and a second build that adds only the print-only dump hunk (no buffer fix, no extra print), were run on slice D and the nine cohort mixes (results/build-equivalence/, authored diagnostic). Against the instrumented build used by main-1 and amend-1-main: every printed continuum row equal on all 10 workloads (21 rows each), the three VM combination files byte-equal, all 10 configuration dumps byte-equal (600 rows each, every field). The Python re-selection at the 2021 rates matched the C code's own printed choice on provider, VM type, count, printed latency and design class at 200 of 200 cells (10 workloads x 20 budgets), with (provider, VM type, count) unique in every dump and no equal-latency tie among feasible configurations. No cohort choice changes, so this amendment runs on the sealed dumps.

## Measures

All on the sealed dumps (main-1 for the nine cohort workloads, amend-1-main for D; their sha256 must equal the values recorded in amend-1-main/summary.json, else exit 6), with the sealed rates, budgets, selection rule and tie-breaks (src/reprice.py, unchanged). Per workload, a rate is the share of its 200,000 (budget, draw) pairs; the cohort value is the mean over the 9 workloads.

1. Slack-margin selector, m = 0, 2%, 5%, 10%, plus m = 1 - 1/1.15 (13.04%, the smallest margin that rules out a hard overrun under draws of at most +15%, since storage prices do not move). The 2021 choice and the re-run choice are both the fastest configuration with cost at most (1 - m) x budget. At m = 0 this is the sealed selector, and the material rate must equal main-1 at all 5 streams and the 10% and 15% threshold rates must equal amend-1-main (recorded as identities).
2. Split of the material rate, per m: cap-forced (material, and the 2021 choice costs more than the cap at the new prices) and feasible regret (material, and the 2021 choice still fits under the cap). The two add up to the material rate exactly. Also at the 10% and 15% thresholds.
3. Hard overrun per m: the 2021 slack-m choice costs more than the full budget at the new prices.
4. New-price cells with no feasible configuration: pairs where the 2021 choice exists but nothing fits under the cap at the new prices (rate and count).
5. Equal-spend regret (m = 0): among configurations whose new cost is at most the new cost of the 2021 choice, the fastest one is more than 5% faster than the 2021 choice. This removes the hard cap from the comparison.
6. Latency cost of slack at the 2021 prices: latency of the slack-m choice relative to the m = 0 choice (median, 90th percentile, count above 5%).
7. Global price multiplier control (m = 0): one multiplier per draw, uniform in [0.85, 1.15], applied to all 20 VM types (stream PCG64([3015, workload letter])); measures 2 to 5 under it, and the per-workload difference independent minus global with its interval. A common price level change moves every VM's cost by the same factor, so what remains of a rate under the global control is the part a common price level explains; the difference is the part that needs relative drift between VM types.
8. Leave-one-workload-out means for every rate above, including the material rate at 5%, 10% and 15%.
9. Exclusion of G and H (whose range length is the code's built-in setting, not the panels' R): every rate over the 7 remaining workloads.
10. N sensitivity: the nine cohort mixes rerun through the sealed instrumented binary (sha256 9adc98a1...bf32) at N = 5 x 10^11 and 2 x 10^12 entries, one receipt each, with the cost-rebuild check; valid 2021 cells (floor 100 of 180), and measures 2 to 5 at m = 0, stream 0.
11. Development slice D: measures 1 to 5 at stream 0, descriptive only, never pooled with the cohort.

## Draws and streams

Independent per-VM multipliers in [0.85, 1.15] from the sealed streams PCG64([seed, ord(letter)]), 10,000 draws per stream, streams 0 to 4 for the slack sweep (measures 1 to 4), stream 0 elsewhere. These are resampling streams of the same price model, not fresh model runs.

## Pre-specified readings

- Verdict wording for any rate (cohort, stream 0, the sealed thresholds): at least 0.10 with the 95% lower bound above 0.05 "meets the frozen practical-sensitivity criterion"; at most 0.02 with the upper bound below 0.05 "meets the frozen stability criterion"; anything else "inconclusive". The 5%, 10% and 15% latency thresholds are plain sensitivity thresholds.
- Lead result: the cap-forced and feasible-regret rates at m = 0, each with its interval and verdict, reported before anything else, whatever they show.
- If the feasible-regret rate at m = 0 meets the practical-sensitivity criterion, the sealed result is not only a crossing of the hard budget line: a reused configuration forgoes more than 5% latency while still fitting. If it is inconclusive or meets the stability criterion, the findings say that the 34.8% is mostly cap-forced.
- Slack sweep: report, per m, the material rate, its split, the hard-overrun rate and the latency cost of slack. The smallest tested m whose material rate meets the stability criterion is reported as the slack at which the 2021 continuum can be reused under these draws; if none does, say so.
- Global control: if the rate under the global multiplier is at most half the independent rate, the findings say most of the effect needs relative price drift between VM types; otherwise that a common price level change explains most of it.
- N: if a tested N gives fewer than 100 valid 2021 cells, that N is reported as not informative. Otherwise its material rate is reported beside the sealed N = 10^12 value with both intervals; no verdict is drawn from N alone.
- Leave-one-out and exclusion results are descriptive robustness checks; the cohort verdict is the 9-workload one.

## Analysis plan

- Independent unit: the workload (9 clusters, 7 for the exclusion). Interval: the workload-resampling interval, percentile 95% of 10,000 resamples of the workloads with replacement (generator PCG64([20261218, k]) with a fixed k per measure family). With 9 non-random, partly paired workloads this interval can under-cover; it is not a confidence interval over a population of workloads.
- Monte Carlo spread: the 5 streams of the slack sweep; a spread above 1 percentage point on a rate makes that rate inconclusive.
- Equivalence margin: a latency difference at or under the threshold counts as no material change.

## Exposure before this seal

- Seen: every main-1, rerun-1, amend-1-main and amend-1-rerun output, and the panel's arithmetic on them: of the 856,141 changed pairs at stream 0, 435,017 are pairs where the 2021 choice overruns and 421,124 where it still fits (these counts are over changed pairs at any latency difference, not over material changes). The build check above. A crash check of the new functions on the D dump with 20 draws, with no rate printed.
- Not seen: any slack-m rate for m above 0, any material-change split, equal-spend regret, the global control, leave-one-out or exclusion rates, and any continuum at N other than 10^10, 10^11 and 10^12 (the last three only for D, pre-seal).

## Costs

About 10 to 15 minutes of one CPU core (18 continuum runs of about 15 s each for the N check, the rest re-pricing), peak memory under 1 GB (the crash check peaked at 40 MB), under 60 MB of output. No network, no credentials, no paid service. Run through `prt heavy` with PRT_HEAVY_GB=1. The runner is resumable: each finished part is written once to parts/<name>.json, and `--resume` continues a stopped run without recomputing or overwriting a finished part; a partly written continuum directory is kept as `<dir>.partial-<k>`.

## Rerun tolerance

Clean rerun in a fresh venv into a new run directory: every reported value identical, excluding only wall-clock seconds, the run id and the resume flag; N-check dumps byte-identical.

## Failure handling

Exit 3 on a seal mismatch (any of the three seals), 4 on a binary failure, 5 on a cost-rebuild error above 1e-6, 6 when an input dump hash differs from the sealed run. A failed run stays in its directory with its progress log; a correction gets a new run id and AMENDMENT-3.md.

## Validation scope

A second implementation (validate/validate_amendment_2.py, written without importing producer modules) recomputes the split, the slack sweep, equal-spend regret and the global control from the raw dumps with its own parser and selector, checks the three seals, the identities with main-1 and amend-1-main, and must reject planted corruptions listed in corruption_tests. Like the protocol, the amendment describes the released model's choices, not a deployed system, and does not test the paper's 15% budget figure, which comes from paid Azure runs.

## Unrun

- Run: `cd ../../toolkit && PRT_HEAVY_GB=1 python3 -m prt heavy -- ./private/.venv/bin/python -B ./scripts/run_amendment_2.py amend-2-main`
- Clean rerun with run id `amend-2-rerun` in a fresh venv kept outside environment/.
