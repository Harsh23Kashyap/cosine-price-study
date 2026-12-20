# Claims

Every sentence and number that may appear on the site or in the email, with its evidence label and pointers. Source of truth: claims.json; this file is generated from it. Numbers are model outputs of the released Cosine code at draw stream 0 unless a claim says otherwise. C24 to C32 come from the run under AMENDMENT-1.md; C33 to C45 and C50 to C53 from AMENDMENT-2.md and its checks; C46 and C47 from the build check; C48 and C49 from the 2026 price-basis comparison.

## C1

In the released Cosine cost models, price changes of up to 15% per VM type change the chosen configuration materially in 34.8% of budget and price draws (95% workload-resampling interval 27.5% to 44.1%, 9 reconstructed Figure 5 workload mixes x 20 budgets x 10,000 draws), which meets the frozen practical-sensitivity criterion.

- Label: actual local execution
- Evidence: `results/extension/main-1/summary.json#/primary/by_seed/0/mean`; `results/extension/main-1/summary.json#/primary/by_seed/0/ci95`; `results/extension/main-1/summary.json#/draws_per_seed`; `results/extension-validation.json#/recomputed/primary_endpoint`; `results/rerun.json#/matched`
- Display values: `34.8%`, `0.348`, `27.5%`, `44.1%`, `15%`, `9`, `5`, `20`, `10,000`, `1,800,000`, `95%`

## C2

A material change means a different configuration whose modelled latency is more than 5% away from the 2021 choice.

- Label: locally frozen
- Evidence: `PROTOCOL.md`; `results/extension/main-1/summary.json#/material_threshold`
- Display values: `5%`, `2021`

## C3

Per workload, the rate runs from 18.1% (C, 70% inserts) to 66.0% (B, 70% lookups).

- Label: actual local execution
- Evidence: `results/extension/main-1/summary.json#/primary/by_seed/0/per_workload/C`; `results/extension/main-1/summary.json#/primary/by_seed/0/per_workload/B`
- Display values: `18.1%`, `66.0%`, `70%`

## C4

Five draw streams of 10,000 draws give 34.75% to 34.80%, a spread of 0.05 percentage points.

- Label: actual local execution
- Evidence: `results/extension/main-1/summary.json#/primary/seed_spread_pp`; `results/extension/main-1/summary.json#/primary/by_seed/0/mean`; `results/extension/main-1/summary.json#/primary/by_seed/2/mean`
- Display values: `5`, `10,000`, `34.75%`, `34.80%`, `0.05`

## C5

Keeping the 2021 choice overruns the budget at the perturbed prices in 24.2% of pairs (95% interval 20.3% to 28.3%), by a median of 4.3% of the budget and at most 14.6%.

- Label: actual local execution
- Evidence: `results/extension/main-1/summary.json#/secondary/overrun/0/mean`; `results/extension/main-1/summary.json#/secondary/overrun/0/ci95`; `results/extension/main-1/summary.json#/overrun_size_when_over/median`; `results/extension/main-1/summary.json#/overrun_size_when_over/max`; `results/extension/main-1/summary.json#/overrun_size_when_over/n`
- Display values: `24.2%`, `20.3%`, `28.3%`, `4.3%`, `14.6%`, `435,017`, `2021`

## C6

The 14.6% maximum overrun is bounded by the 15% draw range and does not test the paper's measured 15% budget figure.

- Label: authored diagnostic
- Evidence: `PROTOCOL.md`; `results/extension/main-1/summary.json#/overrun_size_when_over/max`
- Display values: `14.6%`, `15%`

## C7

When the choice changed and the 2021 choice still fit, re-running the search gave a median modelled latency gain of 9.0% (95th percentile 42.9%, 421,124 pairs).

- Label: actual local execution
- Evidence: `results/extension/main-1/summary.json#/rerun_gain_when_changed_and_feasible/median`; `results/extension/main-1/summary.json#/rerun_gain_when_changed_and_feasible/p95`; `results/extension/main-1/summary.json#/rerun_gain_when_changed_and_feasible/n`
- Display values: `9.0%`, `42.9%`, `95th`, `421,124`, `2021`

## C8

Under the tested model, the 9 reconstructed workload mixes, the 20-step budget grid and these perturbations, the design class switches in 1.0% of pairs (0.3% to 1.8%) and the provider in 3.5% (0.6% to 7.4%), while any change of provider, VM type or count happens in 47.6% (40.1% to 55.5%).

- Label: actual local execution
- Evidence: `results/extension/main-1/summary.json#/secondary/class_switch/0`; `results/extension/main-1/summary.json#/secondary/provider_switch/0`; `results/extension/main-1/summary.json#/secondary/changed/0`
- Display values: `9`, `20`, `1.0%`, `0.3%`, `1.8%`, `3.5%`, `0.6%`, `7.4%`, `47.6%`, `40.1%`, `55.5%`

## C9

Dose-response: the material-change rate is 4.2% at a 2% price range, 9.6% at 5%, 25.0% at 10% and 34.8% at 15%.

- Label: actual local execution
- Evidence: `results/extension/main-1/summary.json#/dose_response_independent/0.02/mean`; `results/extension/main-1/summary.json#/dose_response_independent/0.05/mean`; `results/extension/main-1/summary.json#/dose_response_independent/0.1/mean`; `results/extension/main-1/summary.json#/dose_response_independent/0.15/mean`
- Display values: `4.2%`, `2%`, `9.6%`, `5%`, `25.0%`, `10%`, `34.8%`, `15%`

## C10

Dose-response intervals: 1.8% to 7.6% at 2%, 4.2% to 17.1% at 5%, 18.5% to 34.0% at 10%, 27.4% to 44.2% at 15%.

- Label: actual local execution
- Evidence: `results/extension/main-1/summary.json#/dose_response_independent/0.02/ci95`; `results/extension/main-1/summary.json#/dose_response_independent/0.05/ci95`; `results/extension/main-1/summary.json#/dose_response_independent/0.1/ci95`; `results/extension/main-1/summary.json#/dose_response_independent/0.15/ci95`
- Display values: `1.8%`, `7.6%`, `4.2%`, `17.1%`, `18.5%`, `34.0%`, `27.4%`, `44.2%`, `2%`, `5%`, `10%`, `15%`

## C11

One price draw per provider gives almost the same rates: 4.1%, 9.5%, 24.8% and 34.4%.

- Label: actual local execution
- Evidence: `results/extension/main-1/summary.json#/dose_response_provider_level/0.02/mean`; `results/extension/main-1/summary.json#/dose_response_provider_level/0.05/mean`; `results/extension/main-1/summary.json#/dose_response_provider_level/0.1/mean`; `results/extension/main-1/summary.json#/dose_response_provider_level/0.15/mean`
- Display values: `4.1%`, `9.5%`, `24.8%`, `34.4%`

## C12

On the four-point grid of price ranges, the rate is 9.6% (4.2% to 17.1%) at a 5% range and 25.0% (18.5% to 34.0%) at 10%; the 5% interval contains 10%, so the grid does not locate where the rate crosses 10%.

- Label: actual local execution
- Evidence: `results/extension/main-1/summary.json#/dose_response_independent/0.05/mean`; `results/extension/main-1/summary.json#/dose_response_independent/0.05/ci95`; `results/extension/main-1/summary.json#/dose_response_independent/0.1/mean`; `results/extension/main-1/summary.json#/dose_response_independent/0.1/ci95`
- Display values: `9.6%`, `4.2%`, `17.1%`, `5%`, `25.0%`, `18.5%`, `34.0%`, `10%`

## C13

In a one-day cross-section of real 2026 regional on-demand prices (40 AWS x Azure region pairs, GCP at the code rates), the 10 pairs with AWS us-west-1 give 33.9% to 46.1% and the other 30 give 0.0% to 12.2%; pooled, the rate is 14.0% (11.6% to 16.2%).

- Label: actual local execution
- Evidence: `results/extension/main-1/summary.json#/regional_2026/pooled/mean`; `results/extension/main-1/summary.json#/regional_2026/pooled/ci95`; `results/extension/main-1/summary.json#/regional_2026/per_scenario_mean`; `data/prices-2026.csv`
- Display values: `2026`, `40`, `14.0%`, `11.6%`, `16.2%`, `10`, `33.9%`, `46.1%`, `30`, `0.0%`, `12.2%`

## C14

In a nominal list-price counterfactual that replaces the code's AWS and Azure rates with 2026 us-east on-demand rates, the choice changes materially in 81.7% of the 180 cells (73.9% to 88.9%); the code's rates sit 31% to 41% below those on-demand rates.

- Label: actual local execution
- Evidence: `results/extension/main-1/summary.json#/ondemand_2026_basis_aws_azure/mean`; `results/extension/main-1/summary.json#/ondemand_2026_basis_aws_azure/ci95`; `PROTOCOL.md`; `FEASIBILITY.md`
- Display values: `2026`, `81.7%`, `180`, `73.9%`, `88.9%`, `31%`, `41%`

## C15

The rebuilt Figure 5(D) continuum is a partial match: it switches from B-tree on AWS to LSH on Azure as the budget grows and matches both readable labels, 30 x r5d.2xlarge on AWS at $20K with T, K, Z = 64, 1, 1, and 24 x E64 v3 on Azure at $45K, but N was chosen to reproduce the ordering, the code prints Z = -1 where the paper prints 24, and n is unresolved.

- Label: actual local execution
- Evidence: `BASELINE_FIDELITY.md`; `results/baseline/B3-devD-N1e12`
- Display values: `5`, `30`, `r5d.2xlarge`, `$20K`, `64, 1, 1`, `24`, `E64 v3`, `$45K`, `-1`

## C16

My re-selection code agrees with the C code at 21 of 21 budget steps and rebuilds every dumped cost with a worst relative error of 2.2e-16 over 600 configurations.

- Label: actual local execution
- Evidence: `results/baseline/B4-and-power-check.txt`; `BASELINE_FIDELITY.md`
- Display values: `21`, `2.2e-16`, `600`

## C17

A second implementation recomputed every reported rate from the 9 raw dumps, passed 216 of 216 checks and rejected 14 of 14 planted corruptions.

- Label: separately implemented local validation
- Evidence: `results/extension-validation.json#/passed`; `results/extension-validation.json#/checks`; `results/extension-validation.json#/corruption_tests`
- Display values: `9`, `216`, `14`

## C18

A clean rerun in a fresh environment matched the sealed run with 0 differences over 56 files; it ran in place, not from a fresh clone.

- Label: clean rerun
- Evidence: `results/rerun.json#/matched`; `results/rerun.json#/differences`; `results/rerun.json#/compared`; `results/rerun-1-validation.json#/passed`
- Display values: `0`, `56`

## C19

The technical report suggests re-running the search "after every 4-5 years"; this study does not measure how far prices move over that period.

- Label: authored diagnostic
- Evidence: `SOURCES.md`
- Display values: `4-5`, `4`, `5`

## C20

The paper's figure that Cosine "never exceeds the budget by more than 15%" comes from paid Azure runs and was not tested here.

- Label: unrun
- Evidence: `PROTOCOL.md`; `SOURCES.md`
- Display values: `15%`

## C21

All 180 of 180 workload and budget cells had a valid 2021 choice.

- Label: actual local execution
- Evidence: `results/extension/main-1/summary.json#/valid_2021_cells_total`
- Display values: `180`, `2021`

## C22

Per workload at a 15% price range, draw stream 0, the material-change rate is A 37.6%, B 66.0%, C 18.1%, E 23.7%, F 37.4%, G 35.4%, H 33.5%, I 35.2% and J 25.8% (descriptive, no per-workload interval).

- Label: actual local execution
- Evidence: `results/extension/main-1/summary.json#/primary/by_seed/0/per_workload`; `results/extension-validation.json#/recomputed/primary_endpoint`
- Display values: `15%`, `37.6%`, `66.0%`, `18.1%`, `23.7%`, `37.4%`, `35.4%`, `33.5%`, `35.2%`, `25.8%`

## C23

In the rebuilt Figure 5(D) continuum at 10^12 entries the search picks LSM on Azure from $5K to $10K, B-tree on AWS from $15K to $30K, LSH on Azure from $35K to $45K and LSH on AWS from $50K.

- Label: actual local execution
- Evidence: `BASELINE_FIDELITY.md`; `results/baseline/B3-devD-N1e12/stdout.txt`
- Display values: `5`, `10^12`, `10`, `12`, `$5K`, `$10K`, `$15K`, `$30K`, `$35K`, `$45K`, `$50K`

## C24

At a 10% latency threshold, a plain sensitivity threshold above the sealed 5%, the material-change rate at a 15% price range is 22.1% (95% workload-resampling interval 15.1% to 32.2%, 9 workloads x 20 budgets x 10,000 draws), which meets the frozen practical-sensitivity criterion.

- Label: actual local execution
- Evidence: `results/extension/amend-1-main/summary.json#/cohort_thresholds/by_seed/0/0.10/mean`; `results/extension/amend-1-main/summary.json#/cohort_thresholds/by_seed/0/0.10/ci95`; `results/extension/amend-1-main/summary.json#/cohort_thresholds/verdict_first_seed/0.10`; `results/amendment-1-validation.json#/recomputed/cohort_thresholds_seed_0/0.10/mean`; `AMENDMENT-1.md`
- Display values: `5%`, `10%`, `15%`, `22.1%`, `15.1%`, `32.2%`, `95%`, `9`, `20`, `10,000`

## C25

At a 15% latency threshold the rate falls to 10.8% (95% workload-resampling interval 4.5% to 19.4%): inconclusive under the frozen rule, because the lower bound is under 5%.

- Label: actual local execution
- Evidence: `results/extension/amend-1-main/summary.json#/cohort_thresholds/by_seed/0/0.15/mean`; `results/extension/amend-1-main/summary.json#/cohort_thresholds/by_seed/0/0.15/ci95`; `results/extension/amend-1-main/summary.json#/cohort_thresholds/verdict_first_seed/0.15`; `results/amendment-1-validation.json#/recomputed/cohort_thresholds_seed_0/0.15/verdict`; `AMENDMENT-1.md`
- Display values: `15%`, `10.8%`, `4.5%`, `19.4%`, `95%`, `5%`

## C26

Of the 856,141 pairs where the choice changed (seed 0), 73.1% move modelled latency by more than 5%, 46.5% by more than 10% and 22.7% by more than 15%; the median move is 9.1%.

- Label: actual local execution
- Evidence: `results/extension/amend-1-main/summary.json#/cohort_thresholds/changed_pairs_first_seed/n`; `results/extension/amend-1-main/summary.json#/cohort_thresholds/changed_pairs_first_seed/share_rel_latency_above`; `results/extension/amend-1-main/summary.json#/cohort_thresholds/changed_pairs_first_seed/quantiles/50`
- Display values: `856,141`, `73.1%`, `5%`, `46.5%`, `10%`, `22.7%`, `15%`, `9.1%`

## C27

At a 10% latency threshold the dose-response is 1.4% at a 2% price range, 3.9% at 5%, 11.5% at 10% and 22.2% at 15%; at a 15% threshold it is 0.6%, 2.3%, 5.7% and 10.9%.

- Label: actual local execution
- Evidence: `results/extension/amend-1-main/summary.json#/cohort_dose_response_independent/0.10`; `results/extension/amend-1-main/summary.json#/cohort_dose_response_independent/0.15`
- Display values: `10%`, `1.4%`, `2%`, `3.9%`, `5%`, `11.5%`, `22.2%`, `15%`, `0.6%`, `2.3%`, `5.7%`, `10.9%`

## C28

With real 2026 regional prices the pooled rate is 13.1% (11.0% to 14.9%) at a 10% latency threshold and 5.9% (3.7% to 8.3%) at 15%, against 14.0% at 5%.

- Label: actual local execution
- Evidence: `results/extension/amend-1-main/summary.json#/cohort_regional_2026/0.10/mean`; `results/extension/amend-1-main/summary.json#/cohort_regional_2026/0.10/ci95`; `results/extension/amend-1-main/summary.json#/cohort_regional_2026/0.15/mean`; `results/extension/amend-1-main/summary.json#/cohort_regional_2026/0.15/ci95`; `results/extension/amend-1-main/summary.json#/cohort_regional_2026/0.05/mean`
- Display values: `2026`, `13.1%`, `11.0%`, `14.9%`, `10%`, `5.9%`, `3.7%`, `8.3%`, `15%`, `14.0%`, `5%`

## C29

On the development slice, Figure 5(D) (one workload, 20 budgets x 10,000 draws, run under AMENDMENT-1), a 15% price range changes the choice materially in 60.9% of pairs at a 5% latency threshold, 54.9% at 10% and 47.1% at 15%; the budget-resampling intervals (48.8% to 71.4%, 42.8% to 66.7%, 33.2% to 60.3%) are descriptive, because budgets are not independent units.

- Label: actual local execution
- Evidence: `results/extension/amend-1-main/summary.json#/development_slice_D/by_seed/0/material_0.05`; `results/extension/amend-1-main/summary.json#/development_slice_D/by_seed/0/material_0.10`; `results/extension/amend-1-main/summary.json#/development_slice_D/by_seed/0/material_0.15`; `results/extension/amend-1-main/summary.json#/development_slice_D/interval_note`; `results/amendment-1-validation.json#/recomputed/development_slice_D_seed_0`
- Display values: `5`, `1`, `20`, `10,000`, `15%`, `60.9%`, `5%`, `54.9%`, `10%`, `47.1%`, `48.8%`, `71.4%`, `42.8%`, `66.7%`, `33.2%`, `60.3%`

## C30

On the same slice the design class switches in 3.5% of pairs, keeping the 2021 choice overruns the budget in 38.3%, and already a 2% price range gives 10.6% material change at a 5% threshold.

- Label: actual local execution
- Evidence: `results/extension/amend-1-main/summary.json#/development_slice_D/by_seed/0/class_switch/mean`; `results/extension/amend-1-main/summary.json#/development_slice_D/by_seed/0/overrun/mean`; `results/extension/amend-1-main/summary.json#/development_slice_D/dose_response_independent/0.02/0.05/mean`
- Display values: `3.5%`, `2021`, `38.3%`, `2%`, `10.6%`, `5%`

## C31

A second implementation recomputed the slice D and threshold results from the 10 raw dumps, passed 212 of 212 checks and rejected 15 of 15 planted corruptions; the 5% column equals the sealed run to the last digit.

- Label: separately implemented local validation
- Evidence: `results/amendment-1-validation.json#/passed`; `results/amendment-1-validation.json#/checks`; `results/amendment-1-validation.json#/corruption_tests`; `results/extension/amend-1-main/summary.json#/cohort_thresholds/five_percent_equals_main_1_primary`
- Display values: `10`, `212`, `15`, `5%`

## C32

A clean rerun of the amendment in a fresh venv matched its first run with 0 differences over 62 compared files; it ran in place, not from a fresh clone.

- Label: clean rerun
- Evidence: `results/amendment-1-rerun.json#/matched`; `results/amendment-1-rerun.json#/differences`; `results/amendment-1-rerun.json#/compared`
- Display values: `0`, `62`

## C33

The sealed 34.8% splits into two halves: in 17.3% of all pairs (workload-resampling interval 13.4% to 22.1%; 312,083 of 1,800,000) the 2021 choice no longer fits the budget at the new prices (cap-forced), and in 17.4% (13.9% to 21.8%; 313,481) it still fits but a configuration more than 5% faster now fits too (feasible regret); both meet the frozen practical-sensitivity criterion.

- Label: actual local execution
- Evidence: `results/extension/amend-2-main/summary.json#/slack_sweep/0.0000/first_seed/cap_forced`; `results/extension/amend-2-main/summary.json#/slack_sweep/0.0000/first_seed/feasible_regret`; `results/extension/amend-2-main/summary.json#/slack_sweep/0.0000/totals_first_seed`; `results/extension/amend-2-main/summary.json#/primary_split_check`; `AMENDMENT-2.md`
- Display values: `34.8%`, `17.3%`, `13.4%`, `22.1%`, `312,083`, `1,800,000`, `2021`, `17.4%`, `13.9%`, `21.8%`, `313,481`, `5%`

## C34

No new-price pair was left without a feasible configuration: 0 of 1,800,000.

- Label: actual local execution
- Evidence: `results/extension/amend-2-main/summary.json#/slack_sweep/0.0000/first_seed/no_feasible_new/mean`; `results/extension/amend-2-main/summary.json#/slack_sweep/0.0000/totals_first_seed/no_feasible_new_count`
- Display values: `0`, `1,800,000`

## C35

At the same new spend as the 2021 choice, a configuration more than 5% faster exists in 2.9% of pairs (1.2% to 5.1%; 52,361 of 1,800,000), which is inconclusive under the frozen rule.

- Label: actual local execution
- Evidence: `results/extension/amend-2-main/summary.json#/slack_sweep/0.0000/first_seed/equal_spend_regret`; `results/extension/amend-2-main/summary.json#/slack_sweep/0.0000/totals_first_seed/equal_spend_regret_count`
- Display values: `2021`, `5%`, `2.9%`, `1.2%`, `5.1%`, `52,361`, `1,800,000`

## C36

A selector that keeps a slack margin under the budget barely moves the material-change rate: 34.8% with no margin, 34.3% at 2%, 32.8% at 5%, 32.4% (25.0% to 41.0%) at 10% and 32.4% (25.3% to 40.7%) at 13.04%, the smallest margin that rules out an overrun under these draws; no tested margin meets the frozen stability criterion.

- Label: actual local execution
- Evidence: `results/extension/amend-2-main/summary.json#/slack_sweep/0.0000/first_seed/material/mean`; `results/extension/amend-2-main/summary.json#/slack_sweep/0.0200/first_seed/material/mean`; `results/extension/amend-2-main/summary.json#/slack_sweep/0.0500/first_seed/material/mean`; `results/extension/amend-2-main/summary.json#/slack_sweep/0.1000/first_seed/material`; `results/extension/amend-2-main/summary.json#/slack_sweep/0.1304/first_seed/material`
- Display values: `34.8%`, `34.3%`, `2%`, `32.8%`, `5%`, `32.4%`, `25.0%`, `41.0%`, `10%`, `25.3%`, `40.7%`, `13.04%`

## C37

Slack removes the overruns but not the regret: keeping the 2021 choice overruns the full budget in 24.2% of pairs with no margin, 16.3% at a 2% margin, 7.0% at 5%, 0.3% at 10% and 0.0% at 13.04%, while feasible regret stays between 17.4% and 19.3%.

- Label: actual local execution
- Evidence: `results/extension/amend-2-main/summary.json#/slack_sweep/0.0000/first_seed/hard_overrun/mean`; `results/extension/amend-2-main/summary.json#/slack_sweep/0.0200/first_seed/hard_overrun/mean`; `results/extension/amend-2-main/summary.json#/slack_sweep/0.0500/first_seed/hard_overrun/mean`; `results/extension/amend-2-main/summary.json#/slack_sweep/0.1000/first_seed/hard_overrun/mean`; `results/extension/amend-2-main/summary.json#/slack_sweep/0.1304/first_seed/hard_overrun/mean`; `results/extension/amend-2-main/summary.json#/slack_sweep/0.0000/first_seed/feasible_regret/mean`; `results/extension/amend-2-main/summary.json#/slack_sweep/0.0500/first_seed/feasible_regret/mean`
- Display values: `2021`, `24.2%`, `16.3%`, `2%`, `7.0%`, `5%`, `0.3%`, `10%`, `0.0%`, `13.04%`, `17.4%`, `19.3%`

## C38

The margin costs speed at the 2021 prices: over the 180 cells the chosen configuration is slower by a median of 2.7% at a 5% margin, 7.2% at 10% and 11.5% at 13.04%, and slower by more than 5% in 105 of 180 cells at 13.04%.

- Label: actual local execution
- Evidence: `results/extension/amend-2-main/summary.json#/latency_cost_of_slack_2021_prices/0.0500/median_rel_latency_increase`; `results/extension/amend-2-main/summary.json#/latency_cost_of_slack_2021_prices/0.1000/median_rel_latency_increase`; `results/extension/amend-2-main/summary.json#/latency_cost_of_slack_2021_prices/0.1304/median_rel_latency_increase`; `results/extension/amend-2-main/summary.json#/latency_cost_of_slack_2021_prices/0.1304/cells_with_increase_above_5pct`
- Display values: `2021`, `180`, `2.7%`, `5%`, `7.2%`, `10%`, `11.5%`, `13.04%`, `105`

## C39

A single common price multiplier per draw, applied to every VM type, gives a material-change rate of 34.3% (26.5% to 44.1%) against 34.8% for independent per-VM draws; the difference is 0.5 percentage points (-0.2 to 1.2), so a common price-level change explains most of the effect.

- Label: actual local execution
- Evidence: `results/extension/amend-2-main/summary.json#/global_multiplier_control/first_seed/material`; `results/extension/amend-2-main/summary.json#/global_multiplier_control/independent_minus_global/material`
- Display values: `34.3%`, `26.5%`, `44.1%`, `34.8%`, `0.5`, `-0.2`, `1.2`

## C40

Under the common multiplier, equal-spend regret is 0.0% (0 of 1,800,000); this follows almost by construction, because configurations on one provider share a storage cost, so a common factor keeps their cost order.

- Label: authored diagnostic
- Evidence: `results/extension/amend-2-main/summary.json#/global_multiplier_control/first_seed/equal_spend_regret/mean`; `results/extension/amend-2-main/summary.json#/global_multiplier_control/totals/equal_spend_regret_count`
- Display values: `0.0%`, `0`, `1,800,000`

## C41

Leaving one workload out, the material-change rate ranges from 30.9% to 36.8% at a 5% latency threshold, 17.7% to 23.6% at 10% and 7.0% to 12.0% at 15%; at each threshold the low end is the run without workload B.

- Label: actual local execution
- Evidence: `results/extension/amend-2-main/summary.json#/slack_sweep/0.0000/first_seed/material_0.05/leave_one_workload_out`; `results/extension/amend-2-main/summary.json#/slack_sweep/0.0000/first_seed/material_0.10/leave_one_workload_out`; `results/extension/amend-2-main/summary.json#/slack_sweep/0.0000/first_seed/material_0.15/leave_one_workload_out`
- Display values: `30.9%`, `36.8%`, `5%`, `17.7%`, `23.6%`, `10%`, `7.0%`, `12.0%`, `15%`

## C42

Without workloads G and H, whose range length is the code's built-in setting, the rate over 7 workloads is 34.8% (25.3% to 46.3%) at a 5% threshold, 23.7% (14.6% to 36.3%) at 10% and 13.2% (5.5% to 23.7%) at 15%.

- Label: actual local execution
- Evidence: `results/extension/amend-2-main/summary.json#/slack_sweep/0.0000/first_seed/without_G_and_H/material_0.05`; `results/extension/amend-2-main/summary.json#/slack_sweep/0.0000/first_seed/without_G_and_H/material_0.10`; `results/extension/amend-2-main/summary.json#/slack_sweep/0.0000/first_seed/without_G_and_H/material_0.15`
- Display values: `7`, `34.8%`, `25.3%`, `46.3%`, `5%`, `23.7%`, `14.6%`, `36.3%`, `10%`, `13.2%`, `5.5%`, `15%`

## C43

Feasible regret alone is 10.6% (7.0% to 15.7%) at a 10% latency threshold and 4.5% (1.6% to 8.8%) at 15%, which is inconclusive.

- Label: actual local execution
- Evidence: `results/extension/amend-2-main/summary.json#/slack_sweep/0.0000/first_seed/feasible_regret_0.10`; `results/extension/amend-2-main/summary.json#/slack_sweep/0.0000/first_seed/feasible_regret_0.15`
- Display values: `10.6%`, `7.0%`, `15.7%`, `10%`, `4.5%`, `1.6%`, `8.8%`, `15%`

## C44

In 18 fresh continuum runs of the nine mixes at other data sizes, all 180 of 180 cells stay valid and the rate is 32.5% (26.9% to 39.3%) at N = 5 x 10^11 and 30.9% (26.9% to 34.6%) at N = 2 x 10^12, against 34.8% at the sealed 10^12.

- Label: actual local execution
- Evidence: `results/extension/amend-2-main/summary.json#/n_sensitivity/500000000000/rates/material`; `results/extension/amend-2-main/summary.json#/n_sensitivity/2000000000000/rates/material`; `results/extension/amend-2-main/summary.json#/n_sensitivity/500000000000/valid_2021_cells_total`
- Display values: `18`, `180`, `32.5%`, `26.9%`, `39.3%`, `5 x 10^11`, `30.9%`, `34.6%`, `2 x 10^12`, `34.8%`, `10^12`

## C45

On development slice D (descriptive), the 60.9% splits into 31.4% cap-forced and 29.5% feasible regret, equal-spend regret is 2.5%, and a 13.04% margin still leaves 55.7% material change with no overrun.

- Label: actual local execution
- Evidence: `results/extension/amend-2-main/summary.json#/development_slice_D_descriptive/0.0000/rates`; `results/extension/amend-2-main/summary.json#/development_slice_D_descriptive/0.1304/rates`
- Display values: `60.9%`, `31.4%`, `29.5%`, `2.5%`, `13.04%`, `55.7%`

## C46

A pristine build of the released code, changed only to run the continuum from the command line, printed the same continuum rows and wrote byte-identical configuration dumps as the instrumented build on all 10 workloads, and the re-selection matched the C code's printed choice on provider, VM type, count, latency and design class at 200 of 200 cells.

- Label: authored diagnostic
- Evidence: `results/build-equivalence/summary.json#/all_dumps_byte_equal`; `results/build-equivalence/summary.json#/all_printed_rows_equal`; `results/build-equivalence/summary.json#/reselect_cells_compared`; `results/build-equivalence/summary.json#/reselect_mismatches`
- Display values: `10`, `200`

## C47

In the released code the cost printed beside a chosen configuration is the cost of its list slot, not of the configuration: it exceeds the configuration's own cost at 134 of 200 cells, by up to 1.796 times; selection is unaffected.

- Label: authored diagnostic
- Evidence: `results/build-equivalence/summary.json#/reselect`
- Display values: `134`, `200`, `1.796`

## C48

For all 6 AWS VM types, the public 1-year standard reserved no-upfront rates in us-east-1 in December 2026 differ from the code's 2021 rates by up to about 0.5% (r5d.large is $0.091 in both), so these rates remain close on a like-for-like basis.

- Label: authored diagnostic
- Evidence: `results/price-basis-2026.json#/summary/aws_vm_types`; `results/price-basis-2026.json#/summary/aws_max_abs_change`; `results/price-basis-2026.json#/aws_us_east_1/0/reserved_1yr_standard_no_upfront`
- Display values: `6`, `1`, `2026`, `2021`, `0.5%`, `$0.091`

## C49

For the 7 Azure Ev3 types, the public Retail Prices API listed no reservation price in eastus (0 of 7), so no like-for-like Azure comparison was possible; the 1-year savings plan, a different commitment product, is 0.1% to 17.3% above the code's rates.

- Label: authored diagnostic
- Evidence: `results/price-basis-2026.json#/summary/azure_vm_types_with_reservation_rows`; `results/price-basis-2026.json#/summary/azure_savings_plan_over_code_min`; `results/price-basis-2026.json#/summary/azure_savings_plan_over_code_max`
- Display values: `7`, `0`, `1`, `0.1%`, `17.3%`

## C50

A second implementation recomputed the AMENDMENT-2 results from the raw dumps with its own selector, passed 1,115 of 1,115 checks and rejected 20 of 20 planted corruptions.

- Label: separately implemented local validation
- Evidence: `results/amendment-2-validation.json#/checks_passed`; `results/amendment-2-validation.json#/corruption_tests`; `results/amendment-2-validation.json#/passed`
- Display values: `2`, `1,115`, `20`

## C51

A clean rerun of AMENDMENT-2 in a fresh venv kept outside environment/ matched its first run with 0 differences over 157 compared files.

- Label: clean rerun
- Evidence: `results/amendment-2-rerun.json#/matched`; `results/amendment-2-rerun.json#/differences`; `results/amendment-2-rerun.json#/compared`
- Display values: `2`, `0`, `157`

## C52

A rerun of the sealed primary from a fresh copy of the package, with its own fresh venv, matched the sealed run with 0 differences over 56 compared files.

- Label: clean rerun
- Evidence: `results/rerun-2.json#/matched`; `results/rerun-2.json#/differences`; `results/rerun-2.json#/compared`
- Display values: `0`, `56`

## C53

AMENDMENT-2 was locally hash-sealed before its run started and leaves the protocol, AMENDMENT-1 and every earlier run unchanged.

- Label: locally frozen
- Evidence: `results/freeze-amendment-2.json`; `AMENDMENT-2.md`
- Display values: `2`, `1`
