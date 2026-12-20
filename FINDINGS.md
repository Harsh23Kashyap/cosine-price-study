# Findings

Study: does a price change of up to 15% change the configuration that the released Cosine cost models choose, and why? Paper: Chatterjee, Jagadeesan, Qin, Idreos, "Cosine: A Cloud-Cost Optimized Self-Designing Key-Value Storage Engine", PVLDB 15(1), 2022. Protocol: PROTOCOL.md, locally hash-sealed on 2026-12-09 (results/freeze.json), plus AMENDMENT-1.md and AMENDMENT-2.md, each sealed before its run. Every number below is a model output from the released code, not a measured cloud deployment. Verdict wording (fix round 1): a rate of at least 10% with its lower bound above 5% "meets the frozen practical-sensitivity criterion"; at most 2% with its upper bound below 5% "meets the frozen stability criterion"; anything else is inconclusive. All intervals are 95% workload-resampling intervals (10,000 resamples of the 9 workloads with replacement); with 9 non-random, partly paired workloads they can under-cover and are not confidence intervals over a population of workloads.

## Primary result

Under independent per-VM price multipliers drawn uniformly in [0.85, 1.15], re-running the released search gives a materially different configuration in 34.8% of (budget, draw) pairs (27.5% to 44.1%). This meets the frozen practical-sensitivity criterion.

- Denominator: 9 reconstructed Figure 5 workload mixes (A, B, C, E, F, G, H, I, J) x 20 budgets ($5,000 to $100,000 per month in $5,000 steps) x 10,000 price draws, so 1,800,000 pairs at draw stream 0. All 180 of 180 cells had a valid 2021 choice (floor: 100).
- Material change: the re-selected configuration differs from the 2021 choice and its modelled latency is more than 5% away from the 2021 choice's latency.
- Why it changes (AMENDMENT-2, sealed before it ran): the 34.8% splits into two halves. In 17.3% of all pairs (13.4% to 22.1%; 312,083 of 1,800,000) the 2021 choice no longer fits the budget at the new prices, so the search must move (cap-forced). In 17.4% (13.9% to 21.8%; 313,481) the 2021 choice still fits but a configuration more than 5% faster now fits too (feasible regret). Both halves meet the frozen practical-sensitivity criterion, so the sealed rate is not only a crossing of the hard budget line. The two counts add up to the 625,564 material pairs exactly.
- No new-price pair was left without a feasible configuration: 0 of 1,800,000.
- At the same new spend as the 2021 choice, a configuration more than 5% faster exists in only 2.9% of pairs (1.2% to 5.1%; 52,361 of 1,800,000), which is inconclusive. So feasible regret comes from options that cost more than the 2021 choice but still fit the budget: when a VM gets cheaper, a larger or faster cluster fits under the same budget.
- Per workload the rate runs from 18.1% (C, 70% inserts) to 66.0% (B, 70% lookups); these are descriptive, with no per-workload interval.
- Draw streams: 5 streams of 10,000 draws give 34.75% to 34.80%, a spread of 0.05 percentage points (tolerance: 1). These are resampling streams of the same price model, not fresh model runs.
- Context: the technical report's Section 5.3 says that "unless this change in pricing is significantly large, it will anyway not create a difference in Cosine's choices". The report gives no size for "significantly large", so this study does not test the sentence as written; it measures how the released models' choice responds to hypothetical price moves of up to 15% at fixed $5,000 budget steps.

## Control: keep the 2021 choice

The control is the policy the report recommends between re-runs: keep the configuration chosen at the code's 2021 prices.

- At the perturbed prices that 2021 choice costs more than the budget in 24.2% of pairs (20.3% to 28.3%; 435,017 of 1,800,000). When it overruns, the median overrun is 4.3% of the budget and the maximum is 14.6%. The maximum is bounded by the draw range, because storage prices stay fixed and no VM price rises by more than 15%; it does not test the paper's measured 15% budget figure.
- When the choice changed and the 2021 choice still fit the budget (421,124 pairs), re-running gave a median modelled latency gain of 9.0%, with a 95th percentile of 42.9%.

## AMENDMENT-2: slack margin, common price level and robustness

AMENDMENT-2.md was locally hash-sealed on 2026-12-15 at 08:58:11 +0530 (results/freeze-amendment-2.json), 8 seconds before its run started. It runs on the sealed dumps and leaves PROTOCOL.md, AMENDMENT-1.md and every earlier run unchanged. Run `amend-2-main`: prt heavy, PRT_HEAVY_GB=1, exit 0, measured peak memory 92 MB, 499 s of CPU over 2,773 s of wall time on a shared machine (results/amendment-2-run.json). Identities held: with no margin the material rate equals the sealed primary at all 5 draw streams, and the 10% and 15% threshold rates equal the AMENDMENT-1 run.

Slack sweep. The 2021 choice and the re-run choice are both the fastest configuration costing at most (1 minus m) times the budget:

- Material-change rate: 34.8% at m = 0, 34.3% at 2%, 32.8% at 5%, 32.4% (25.0% to 41.0%) at 10% and 32.4% (25.3% to 40.7%) at 13.04%, the smallest margin that rules out an overrun under these draws (1 minus 1/1.15, since storage prices do not move). No tested margin meets the frozen stability criterion, so no tested slack makes the 2021 continuum reusable under these draws.
- Slack removes the overruns but not the regret: keeping the 2021 choice overruns the full budget in 24.2% of pairs at m = 0, 16.3% at 2%, 7.0% at 5%, 0.3% at 10% and 0.0% at 13.04%, while feasible regret stays between 17.4% and 19.3%.
- The margin costs speed at the 2021 prices: over the 180 cells the slack choice is slower than the no-margin choice by a median of 0.0% at 2%, 2.7% at 5%, 7.2% at 10% and 11.5% at 13.04%, and slower by more than 5% in 35, 84, 98 and 105 of 180 cells.
- Draw-stream spread over 5 streams is at most 0.11 percentage points for every rate and margin (tolerance: 1).

Common price level against relative drift (one multiplier per draw, uniform in [0.85, 1.15], applied to all 20 VM types):

- Material-change rate 34.3% (26.5% to 44.1%), cap-forced 18.0%, feasible regret 16.3%, against 34.8%, 17.3% and 17.4% under independent per-VM draws. Independent minus common: 0.5 percentage points (-0.2 to 1.2). By the pre-specified reading, a common price-level change explains most of the effect; relative drift between VM types adds little.
- Under the common multiplier, equal-spend regret is 0.0% (0 of 1,800,000). This follows almost by construction: configurations on one provider share a storage cost, so a common factor keeps their cost order. It is not separate evidence.

Robustness of the latency thresholds (all at m = 0, draw stream 0):

- Leaving one workload out, the material-change rate ranges from 30.9% to 36.8% at a 5% latency threshold, 17.7% to 23.6% at 10% and 7.0% to 12.0% at 15%. At each threshold the low end is the run without workload B; the 15% result rests most on B.
- Without workloads G and H, whose range length is the code's built-in setting and not the panels' R, the rate over 7 workloads is 34.8% (25.3% to 46.3%) at 5%, 23.7% (14.6% to 36.3%) at 10% and 13.2% (5.5% to 23.7%) at 15%; at 15% this subset meets the practical-sensitivity criterion while the 9-workload cohort is inconclusive. The cohort verdict is the 9-workload one.
- Feasible regret alone is 10.6% (7.0% to 15.7%) at a 10% latency threshold, which meets the practical-sensitivity criterion, and 4.5% (1.6% to 8.8%) at 15%, which is inconclusive.

Data size. In 18 fresh continuum runs of the nine mixes through the sealed binary, all 180 of 180 cells stay valid at each N. The material-change rate is 32.5% (26.9% to 39.3%) at N = 5 x 10^11 and 30.9% (26.9% to 34.6%) at N = 2 x 10^12, against 34.8% at the sealed 10^12; both meet the practical-sensitivity criterion. No verdict is drawn from N alone.

Development slice D (Figure 5(D) mix, one workload, reported apart and never pooled; descriptive): material 60.9% splits into 31.4% cap-forced and 29.5% feasible regret; equal-spend regret 2.5%; at a 13.04% margin the material rate is still 55.7% with no overrun.

## Latency thresholds (AMENDMENT-1)

AMENDMENT-1.md was locally hash-sealed on 2026-12-15 (results/freeze-amendment-1.json) before either result was computed. The 10% and 15% latency thresholds are plain sensitivity thresholds (see Errata).

- 5% (sealed): 34.8% (27.5% to 44.1%), meets the frozen practical-sensitivity criterion.
- 10%: 22.1% (15.1% to 32.2%), meets the frozen practical-sensitivity criterion.
- 15%: 10.8% (4.5% to 19.4%), inconclusive, because the lower bound is under 5%.
- Of the 856,141 pairs where the choice changed, 73.1% move modelled latency by more than 5%, 46.5% by more than 10% and 22.7% by more than 15%; the median move is 9.1%.
- Per workload at 15% (descriptive): B 41.6%, I 13.7%, A 13.1%, F 13.1%, C 4.6%, J 4.4%, G 2.6%, H 2.6%, E 1.6%.
- Dose-response at 10%: 1.4%, 3.9%, 11.5% and 22.2% at s = 2%, 5%, 10% and 15%; at 15%: 0.6%, 2.3%, 5.7% and 10.9%.
- Slice D (descriptive budget-resampling intervals, since budgets are not independent units): 60.9% (48.8% to 71.4%) at 5%, 54.9% (42.8% to 66.7%) at 10%, 47.1% (33.2% to 60.3%) at 15%; design-class switch 3.5%; overrun of the 2021 choice 38.3%; already 10.6% at a 2% price range.

Some numbers differ slightly between files, for known reasons. The dose-response arm uses its own draw stream, so at s = 15% it gives 34.8% (27.4% to 44.2%) against the primary's 34.8% (27.5% to 44.1%), and 22.2% against 22.1% at a 10% threshold; AMENDMENT-2's own resampling of the 15% threshold rate gives 4.6% to 19.5% against AMENDMENT-1's 4.5% to 19.4%, because the resampling stream differs. Where the draws are the same, the point values are the same.

## What changes and what does not

Under the tested model, the 9 reconstructed workload mixes, the 20-step budget grid and these perturbations:

- Any change of provider, VM type or count: 47.6% (40.1% to 55.5%).
- Provider switch: 3.5% (0.6% to 7.4%).
- Design-class switch (for example B-tree to LSH): 1.0% (0.3% to 1.8%).
- Most changes are therefore in VM size and count within one provider; the storage-engine design rarely changes.

## Dose-response

Material-change rate by the size of the price range s (independent per-VM multipliers, 10,000 draws per workload, intervals over the 9 workloads):

- s = 2%: 4.2% (1.8% to 7.6%)
- s = 5%: 9.6% (4.2% to 17.1%)
- s = 10%: 25.0% (18.5% to 34.0%)
- s = 15%: 34.8% (27.4% to 44.2%)

One draw per provider applied to all its VM types gives almost the same rates: 4.1%, 9.5%, 24.8% and 34.4%. This is a four-point grid: the 5% interval contains 10%, so the grid does not locate where the rate crosses 10%.

## Price basis and 2026 prices

Same-basis comparison (fetched 2026-12-15 from public price lists, no login, key or paid call; results/price-basis-2026.json):

- AWS, 6 of 6 VM types: the 1-year standard reserved no-upfront rates in us-east-1 (AWS bulk price list, publication 2026-12-14) differ from the code's rates by up to about 0.5%; r5d.large is $0.091 in both, and the other five are 0.1% to 0.5% lower today. On a like-for-like basis these AWS rates remain close to the code's 2021 rates, so the earlier "price drift since 2021" framing is withdrawn.
- Azure, 7 Ev3 types: the public Retail Prices API listed no reservation price for Ev3 in eastus (0 of 7, all price types queried per SKU), so no like-for-like Azure comparison was possible. The 1-year savings plan, a different commitment product, is 0.1% to 17.3% above the code's rates (11.2% for five of the seven sizes).
- GCP was not compared: no public GCP price source without an API key was found.

Counterfactuals with 2026 on-demand prices (main-1):

- Regional cross-section, one day (2026-12-09), 40 AWS x Azure region pairs, each VM's multiplier set to its regional on-demand price divided by its us-east-1 or eastus price, GCP at the code rates: the 10 pairs with AWS us-west-1 give 33.9% to 46.1% and the other 30 give 0.0% to 12.2%; pooled, 14.0% (11.6% to 16.2%). This is variation across regions at one date, not change over time.
- Nominal list-price counterfactual: replacing the code's AWS and Azure rates with 2026 us-east on-demand rates (GCP removed from both sides) changes 81.7% (73.9% to 88.9%) of the 180 cells materially. The code's rates sit 31% to 41% below these on-demand rates; for AWS the gap is the reserved-instance discount shown above, so this counterfactual changes the price basis, not the price level.

## Reproduction of the paper's continuum

- Code: CosineCodeBase at commit f8e48b90a62f42e75f108e4a6297fa0533e73d10 (`cosine_models`), built with Apple clang 21.0.0 on an M4 Pro. A private instrumented copy adds a dump of every evaluated configuration and fixes an uninitialized 6-entry buffer that the code writes with 7 entries; no formula changed.
- Build check (fix round 1, authored diagnostic, results/build-equivalence/summary.json): a pristine build with only `execution_mode` changed from 'C' to 'Q', and a second build with only the print-only dump hunk added (no buffer fix), printed the same continuum rows as the instrumented build on all 10 workloads (slice D and the nine mixes, 21 rows each, every printed field) and wrote byte-identical configuration dumps (600 rows each). The re-selection matched the C code's printed choice on provider, VM type, count, printed latency and design class at 200 of 200 cells, with (provider, VM type, count) unique in every dump and 0 equal-latency ties among feasible configurations. No cohort choice changes, so every rate above describes the released build.
- Development slice, Figure 5(D), at 10^12 entries: the continuum moves from LSM on Azure ($5K to $10K) to B-tree on AWS ($15K to $30K) to LSH on Azure ($35K to $45K) to LSH on AWS (from $50K), which reproduces the paper's switch "from B-tree-like to LSH-like and the cloud provider from AWS to Azure". Both readable labels match (2 of 2): 30 x r5d.2xlarge on AWS at $20K with T, K, Z = 64, 1, 1, and 24 x E64 v3 on Azure at $45K.
- Verdict: partial match (see Errata). N = 10^12 was chosen as the smallest tested N whose continuum shows the reported ordering; the code prints Z = -1 for the $45K LSH pick where the paper prints 24; the meaning of n in the "(M, n)" labels is unresolved.

## Validation and reruns

- Sealed primary: a second implementation (validate/validate_extension.py, no imports from the producer code) passed 216 of 216 checks, rejected 14 of 14 planted corruptions and recomputed the primary as 0.34753555, equal to the run. Clean rerun `rerun-1` (fresh venv, `env -i`, in place): 0 differences over 56 files.
- Rerun from a fresh copy (`rerun-2`, fix round 1): the package was copied with rsync into a new temporary directory, a fresh venv was built there with `uv sync --frozen --no-cache`, the seal check passed in the copy, and the sealed runner reran under `env -i`. It matched the sealed run with 0 differences over 56 compared files (results/rerun-2.json); the temporary directory was removed. This is a fresh copy of the package, not a git clone.
- AMENDMENT-1: second implementation 212 of 212 checks, 15 of 15 planted corruptions rejected; clean rerun in a fresh venv, 0 differences over 62 files, in place.
- AMENDMENT-2: second implementation (validate/validate_amendment_2.py, own selector, no producer import) passed 1,115 of 1,115 checks and rejected 20 of 20 planted corruptions (results/amendment-2-validation.json); every rate, count, stream mean, leave-one-out mean and exclusion rate matched exactly, and workload-resampling intervals matched within 1 percentage point of a second resampling stream. Clean rerun `amend-2-rerun` in a fresh venv kept outside environment/: 0 differences over 157 compared files (results/amendment-2-rerun.json), and the second implementation passed on the rerun as well.
- Claims: validate/check_amendment_claims.py (46 values) and validate/check_amendment_2_claims.py (104 values) re-read every computed display value from its JSON pointer: both PASS.

## Errata

Sealed and first-record files are not edited; these readings replace their wording.

- PROTOCOL.md (H1 and the numerical targets) and AMENDMENT-1.md say a rate "contradicts" or "supports" the report sentence. Read these as "meets the frozen practical-sensitivity criterion" and "meets the frozen stability criterion". The thresholds and the rule are unchanged.
- AMENDMENT-1.md ties the 10% threshold to the paper's model accuracy and the 15% threshold to its 12% performance miss, and its pre-specified reading says an inconclusive 15% result means the primary depends on differences inside the model's reported error. That link is withdrawn: the 12% figure comes from deployed Azure runs, not from a bound on pairwise latency error, so 10% and 15% are plain sensitivity thresholds. The 15% result stays inconclusive.
- BASELINE_FIDELITY.md says "full match"; read it as a partial match (erratum appended there).
- Earlier versions of this file said the result "runs against" the report sentence, linked a 10% price change to the report's "every 4-5 years", read the code's lower rates as an unstated commitment basis, and named the dose-response crossing point. Those sentences are replaced above by the same-basis price comparison and the four-point grid reading.

## What failed

- Defect in the released code: the cost printed beside a chosen configuration is the cost of its list slot, not of the configuration. In continuum.c, `updateContinuumNode` copies every field of a cheaper, faster node into a dominated slot except `cost`, and `correctContinuum` sets `node->cost = head->cost` on cross-provider nodes. Printed cost exceeds the configuration's own cost at 134 of 200 cells, by up to 1.796 times (for workload A, 30 x E32 v3 is printed with 29,709, 34,861 and 39,897 at the $30K, $35K and $40K budgets, while its own cost is 27,285). The dump writes the cost before insertion, and the cost rebuild (storage + count x 720 x rate, worst relative error 2.2e-16) shows no missing component. Selection is unaffected, because the search picks the fastest configuration whose own cost fits; no result here uses the printed field.
- The first instrumented baseline run (B2) exited with signal 11 before writing a dump because the runner passed a relative dump path; kept in results/baseline/B2-dump-default/FAILED.txt. The fixed run (B2b) matched 21 of 21 rows.
- Two queued attempts at the first clean rerun were stopped before they started; no output was produced.
- In the AMENDMENT-1 summary, the field `latency_h` of each slice D 2021 choice holds seconds, not hours (8,100.4 at $5K is 2.25 hours). It is a first output, so it stays; no rate uses it.
- The `environment` field of results/rerun-2.json is a fixed string written by validate/compare_rerun.py and names private/rerun-venv; the fresh venv was in fact built inside the temporary copy (private/notes/rerun-2/run.sh). The record is kept as written.
- The fresh venvs of the AMENDMENT-1 and AMENDMENT-2 clean reruns could not be deleted (the permission check denied the command); see Unrun.
- Not resolved: the meaning of n in the paper's "(M, n)" labels, and Z = -1 against the paper's 24.

## Limits

- Every rate describes the released models' choices. Neither the cost model nor the latency model was checked against cloud runs here.
- The paper's sentence that "Cosine never exceeds the budget by more than 15%" comes from paid runs on Azure with five small VM types, a 3-VM cluster and $11.4 to $159.87 per month. This study does not test it, and no model-only selector can.
- Uniform price multipliers of up to 15% are hypothetical. On a like-for-like basis, today's AWS reserved rates remain within about 0.5% of the code's, so the AWS prices that the code uses have not moved by anything like 15%.
- Storage prices are held fixed in every scenario.
- The cohort is 9 reconstructed workload mixes, not the exact Figure 5 panels: N is inherited from D, G and H use the code's built-in range length because the command line cannot set the panels' R = 4096 and R = 128, and design labels for the 9 cohort panels were not compared with Figure 5. The exclusion and N checks above bound part of this.
- The workload-resampling intervals rest on 9 workloads that are not a random sample, and similar mixes may move together, so the effective number of independent units can be below 9.
- The code has 6 AWS VM types where the paper says 7; r5d.metal was not added.
- GCP stays at the code rates in the regional scenarios and is removed in the on-demand counterfactual.

## Unrun

- Every cloud-measured number, including the paper's 15% budget figure: needs paid Azure runs.
- GCP 2026 prices on any basis: no public source without an API key was found.
- A like-for-like Azure reserved comparison: the public Retail Prices API lists no Ev3 reservation in eastus.
- A rerun from a git clone of a published repository (the fresh-copy rerun used rsync of the local package).
- Deleting the clean-rerun venvs: `rm -rf private/amend1-venv private/amend2-venv private/notes/amend-2-rerun/pycache-empty`, run from the package root.
