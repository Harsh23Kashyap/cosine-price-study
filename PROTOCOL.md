# PROTOCOL: does a price change of up to 15% change Cosine's choice?

## Status at registration

UNRUN; locally frozen on 2026-12-09 by `python3 -m prt seal` (results/freeze.json). Before the seal only the development slice (Figure 5(D)) and the released default workload were run; results/exposure-ledger.md lists everything seen.

## Question

The Cosine technical report (Section 5.3) says that unless a price change "is significantly large, it will anyway not create a difference in Cosine's choices", so the search need only be re-run "after every 4-5 years". The paper also reports that the same VM is "charged differently across different Azure data centers" by up to 15%. When prices move by up to that 15%, how often does re-running the released search give a materially different configuration, and how much latency is at stake? This is question one in a concrete form: when is a cost-based choice reliable enough to reuse, and when should the system re-run its search.

## Hypothesis

In the released code, latency is independent of price and cost is linear in the hourly rates, so the choice at a fixed budget is the fastest configuration whose cost fits. On the development slice, the 2021 choice left a median of 1.35% of the budget unused (20 budgets), so a price change of a few percent can push it over the budget or bring a faster configuration within it.

H1: under independent per-VM price multipliers drawn uniformly in [0.85, 1.15], the material-change rate on the evaluation cohort is at least 10%, with the lower bound of its 95% interval above 5% (contradicts the report sentence).
H0 for the report: the rate is at most 2%, with the upper bound below 5% (supports the report sentence). Anything else is inconclusive.

## Data

- Released Cosine cost models (CosineCodeBase f8e48b90a62f42e75f108e4a6297fa0533e73d10, `cosine_models`), instrumented build described in BASELINE_FIDELITY.md (Ours). Binary sha256 9adc98a1d79529b6b4515c0a94c9674e9ccdcad981fee39f6f09fd67c4d3bf32.
- 2021 prices: the hourly rates in `VM_library.c` (technical report Table 2), held in `src/reprice.py` as `RATES_2021`, and the code's storage costs as dumped per configuration.
- 2026 prices: `data/prices-2026.csv` (sha256 in data/prices-2026.manifest.json), AWS r5d on-demand in 4 US regions and Azure E v3 on-demand in 10 US regions, fetched 2026-12-09.

## Evaluation cohort

- Workloads: the nine Figure 5 panels other than the development slice D, with the mixes printed in the panel titles: A (10% lookups, 20% rmw, 70% blind updates), B (70% lookups, 25% inserts, 5% blind updates), C (70% inserts, 30% blind updates), E (10% lookups, 25% inserts, 5% rmw, 30% blind updates, 10% ranges, 20% empty ranges), F (10% lookups, 70% rmw, 20% blind updates), G (30% blind updates, 70% ranges), H (30% blind updates, 20% ranges, 50% empty ranges), I (mix of D, skewed), J (mix of E, skewed).
- Fixed settings: N = 10^12 entries of 128 bytes (fixed by the development-slice rule in BASELINE_FIDELITY.md), 10^10 queries, uniform keys over 10^14 for A to H, and for I and J the code's skew defaults (U_1 = 10^5, U_2 = 10^12, p_put = 0.2, p_get = 0.05). The command line cannot set the range length, so G and H use the code's built-in range setting, not the panels' R = 4096 and R = 128.
- Budgets: $5,000 to $100,000 per month in $5,000 steps (20 budgets), the range of Figure 5.
- Cells: 9 workloads x 20 budgets = 180. A cell where nothing fits at the 2021 or the new prices is excluded from the rate's numerator and counted separately.
- Development slice: workload D at N = 10^12 (and 10^10, 10^11 for the N rule). It is not part of the cohort and is reported apart.

## Methods

1. Run the instrumented binary once per cohort workload and dump every evaluated configuration (provider, VM type, count, storage cost, cost, latency, design). Check that every dumped cost equals storage + count x 720 x 2021 rate (relative error at most 1e-6), else stop.
2. 2021 choice per budget: the fastest configuration with cost at most the budget; ties go to the cheaper one, then lower VM index and count. This reproduced the C code's own choice at 21 of 21 budget steps on the development slice (B4).
3. Price draw: one multiplier per VM type (20 types), independent, uniform in [1 - s, 1 + s]; storage prices unchanged. Re-select at the new costs.
4. Material change in a cell for a draw: the re-selected configuration differs from the 2021 choice and its latency differs from the 2021 choice's latency by more than 5% (relative to the 2021 choice).
5. Draws: 10,000 per workload per seed; 5 seeds (0 to 4), each workload's generator seeded with (seed, workload letter); numpy PCG64.

## Control

The 2021 choice itself, that is, keeping the configuration chosen at the code's prices without re-running the search. This is the policy the report recommends between re-runs, and it uses the same model, workload and budget, so the comparison isolates price.

## Primary endpoint

Material-change rate: the mean over the 9 cohort workloads of each workload's share of (budget, draw) pairs with a material change, at s = 0.15, seed 0. Numerical targets: at most 0.02 (with 95% upper bound below 0.05) supports the report sentence; at least 0.10 (with 95% lower bound above 0.05) contradicts it.

## Analysis plan

- Independent unit: the workload (9 clusters). Budgets and draws are nested within workloads and are not treated as independent.
- Interval: percentile 95% interval from a cluster bootstrap over workloads, 10,000 resamples, generator PCG64(20261209). Monte Carlo error within a workload is reported through the seed spread.
- Minimum detectable effect and sample size: on the development slice the per-budget material-change rate had SD 0.263 over 20 budgets. Taking that SD as a conservative between-workload SD, a 9-workload mean has a 95% half-width of about 1.96 x 0.263 / 3 = 0.17. The two thresholds (0.02 and 0.10, with the 0.05 boundary) are therefore separable when the true rate is above about 0.22 or below the 0.02 floor; a true rate between those values can come out inconclusive, which is stated as such.
- Discordant-pair floor: not applicable (no paired binary comparison between two systems). The analogue: at least 100 of 180 cells must have a valid 2021 choice, else the result is reported as inconclusive.
- Equivalence margin for a tie: a latency difference of at most 5% counts as no material change. A changed choice within that margin is counted in the secondary "changed" rate only.
- Inconclusive: any result outside both target regions, or a seed spread larger than the rerun tolerance.
- Seeds: 5 seeds of 10,000 draws (the paper reports no repeated draws).

## Secondary measures

- Raw change rate (any change of provider, VM type or count), provider-switch rate, design-class-switch rate, and overrun rate (the 2021 choice costs more than the budget at the new prices), each with the same cluster bootstrap, for every seed.
- Size of the overrun when it happens (median and maximum, as a share of the budget), and the latency gain from re-running when the choice changes and the 2021 choice still fits (median and 95th percentile).
- Dose-response: the material-change rate at s = 0.02, 0.05, 0.10 and 0.15, for independent per-VM multipliers and for provider-level multipliers (one draw per provider applied to all its VM types), 10,000 draws each. The smallest s at which the rate reaches 0.10 is the price tolerance below which the 2021 continuum can be reused.
- Real 2026 regional prices: 40 scenarios (4 AWS regions x 10 Azure regions), each VM's multiplier equal to its 2026 on-demand price in that region divided by the price in us-east-1 or eastus; GCP held at 1.0. Pooled material-change rate with the cluster bootstrap.
- 2026 on-demand basis: replace the code's AWS and Azure rates with the 2026 us-east on-demand list rates, with GCP removed from both the 2021 and the new configuration sets, and report the material-change rate. The code's rates sit 31% to 41% below these list rates for the same 13 AWS and Azure VM types, which suggests a commitment price basis that the paper does not state; this measure shows what a reader using today's on-demand prices would get.
- Development slice D, reported apart with the same measures.

## Costs

About 11 minutes of one CPU core (4 minutes of continuum runs, 7 minutes of re-pricing), under 1 GB of memory, under 50 MB of output. No network, no credentials, no paid service. The run goes through the heavy queue because it may exceed 15 minutes on a loaded machine.

## Rerun tolerance

- Same seed, clean rerun from a fresh output directory: configuration dumps byte-identical and every reported rate identical.
- Across the 5 seeds: primary rate spread at most 1 percentage point; a larger spread makes the primary result inconclusive.

## Failure handling

- A binary failure, a cost-rebuild error above 1e-6, or a seal mismatch stops the run (exit codes 4, 5 and 3) with the progress log kept.
- A failed or partial run stays in its directory; a corrected run gets a new run id and an AMENDMENT-<n>.md that says what changed and why. First results are never overwritten (the runner creates its directory with exist_ok=False and writes JSON in exclusive mode).

## Validation scope

- Validated before the seal: the instrumented build prints the same continuum as the pristine build on the default workload (21 of 21 rows); the re-selection code agrees with the C code on the development slice (21 of 21 steps); 13 unit tests cover selection, tie-breaks, the material and overrun rules, the bootstrap, seal checking and write-once outputs.
- Not validated: the Cosine cost model itself against measured cloud runs (the paper's own accuracy figures are the only evidence), latency effects of real price-region choices (network, availability), and the GCP part of the regional scenarios.
- The result describes the released model's choices under price changes. It does not say that a deployed system would lose the same latency, and it does not test the 15% budget sentence, which comes from paid Azure runs.

## Unrun

- The sealed extension: `cd ../../toolkit && PRT_HEAVY_GB=1 python3 -m prt heavy -- ./environment/.venv/bin/python ./scripts/run_extension.py main-1`
- The clean rerun of the same command with run id `rerun-1` from a fresh clone of the package.
- GCP 2026 prices (no public source without an API key was found).
- The 15% budget figure and every cloud-measured number (need paid Azure runs).
