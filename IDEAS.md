# IDEAS: one result the Cosine authors do not have

Checked 2026-12-09. Each candidate is scored on consequence (does the answer change how the group reads or uses its own result), feasibility on this laptop with free tools, and fit to question one (when is an estimate reliable enough to act on, and when should a system fall back).

## Candidates

1. Price-perturbation stability of Cosine's choice. Draw independent per-VM price changes of up to plus or minus 15% (the paper's own cross-data-center spread) and real 2026 US regional prices; count how often the chosen configuration changes and how much latency is lost by keeping the original choice. Tests the report's untested Section 5.3 sentence. Consequence: high (it decides whether a continuum built once can be reused across regions and years). Feasibility: high (price enters only the cost axis, so one continuum dump per workload is re-priced in numpy). Question one: direct.
2. Re-run under 2026 list prices only. One deterministic re-price per workload with 2026 on-demand prices. Consequence: low on its own, because the on-demand prices for these exact VM families did not move between 2019 and 2026 on the Azure API (effective date 2019-01-01), so the change is mostly a price-basis change, not a time change. Kept as a secondary measure inside candidate 1.
3. Model-error stress test. Perturb the predicted latency of each configuration by the paper's reported model error (6% to 14%) and measure how often the chosen configuration is not the true best. Consequence: medium (it tests whether the 89% accuracy is enough to rank configurations). Feasibility: high. Question one: direct, but the error structure across configurations is not reported, so the noise model would be an assumption.
4. Heterogeneous clusters. The released code enumerates only homogeneous clusters, while report Algorithm 5 describes mixed VM combinations. Measure how much latency mixed clusters would gain at each budget. Consequence: medium. Feasibility: medium (needs a code patch to the search, larger compute). Question three (what decides which system answers correctly): partial.
5. New 2026 VM families. Add r7i, r8g, E v5 and E v6 types with 2026 prices and rerun the continuum. Consequence: high in principle (the report says new hardware does require a re-run), but the CPU coefficient phi is fitted per VM type and Cosine's own report says a new VM needs up to 30 hours of training on real hardware; without that, the result would rest on an unsupported phi. Feasibility: low.
6. Budget-overrun check against the 15% sentence at Figure 5 scale. Compute how far the 2021-price choice overruns the budget when billed at other US regional prices. Consequence: medium; it is bounded by construction by the price spread itself, so it reports little beyond the spread. Kept as a secondary measure.
7. Re-scoring the Azure 15% experiment. Not feasible: no released measurements, and paid Azure runs are excluded.

Chosen: candidate 1, with candidates 2 and 6 as secondary measures. It has the highest consequence among the feasible ideas, it tests a sentence the authors wrote but did not test, and it maps onto question one: the output is a rule for when a price-based choice can be reused and when the search must be re-run.

## Novelty check

Search on 2026-12-09, about 10 minutes, OpenAlex (no account): all 49 works citing Cosine (filter cites:W4205468882), plus three keyword searches ("cloud price change sensitivity instance selection", "cloud configuration selection price robustness", "cost-optimal cloud database configuration pricing changes"). Closest papers read at abstract level:

1. Limousine, SIGMOD 2024, https://doi.org/10.1145/3639302 (same group; continuum over three providers; no price-sensitivity test in the abstract).
2. TUNA: Tuning Unstable and Noisy Cloud Applications, EuroSys 2025, https://doi.org/10.1145/3689031.3717480 (performance noise, not price).
3. OLTP in the cloud: architectures, tradeoffs, and cost, VLDB Journal 2025, https://doi.org/10.1007/s00778-025-00913-z (AWS-calibrated cost model; no Cosine choice test).
4. TierBase: A Workload-Driven Cost-Optimized Key-Value Store, ICDE 2025, https://doi.org/10.1109/icde65448.2025.00049 (space-performance cost model inside one company's deployment).
5. Mimir: Finding Cost-efficient Storage Configurations in the Public Cloud, SYSTOR 2023, https://doi.org/10.1145/3579370.3594776 (fixed price table).
6. Incisor: Ex Ante Cloud Instance Selection for HPC Jobs, arXiv 2026, https://doi.org/10.48550/arxiv.2604.24464 (instance selection for HPC; title-level only).
7. Black-Box Performance Evaluation of Elastic Block Storage, arXiv 2026, https://doi.org/10.48550/arxiv.2607.20319 (storage performance contracts; title-level only).
8. The Unwritten Contract of Cloud-based Elastic Solid-State Drives, DAC 2025, https://doi.org/10.1109/dac63849.2025.11132948 (storage behavior; title-level only).

Result: no paper found that re-prices Cosine's continuum or measures choice stability under price changes. The search covered titles for all 49 citing works and abstracts for four; a paper outside OpenAlex's citation graph could still exist.

## Chosen hypothesis

Mechanism: in the released code, latency of each (provider, VM type, count) configuration does not depend on price, and each configuration's monthly cost is a sum of VM rate x 720 x count plus storage. At a fixed budget, Cosine picks the fastest configuration whose cost fits. A price change of up to 15% moves configuration costs across the budget line, so the pick changes when the fastest affordable configuration sits within 15% of the budget, which is common because the fastest affordable configuration tends to use most of the budget.

Hypothesis: under independent per-VM price changes drawn uniformly in plus or minus 15%, the material-change rate (the re-run search picks a different configuration whose latency differs from the 2021 choice by more than 5%, or the 2021 choice no longer fits the budget) is at least 10% of (workload, budget, draw) cells in the evaluation cohort.

Outcomes that can be told apart (thresholds fixed in PROTOCOL.md):
- Supports the report's sentence: material-change rate at most 2%, with the 95% interval upper bound below 5%.
- Contradicts it: material-change rate at least 10%, with the 95% interval lower bound above 5%.
- Inconclusive: anything else.
A second, separate reading comes from the split of the rate into "choice changes but latency within 5%" (the choice is unstable but the outcome is not) and "latency differs by more than 5%".
