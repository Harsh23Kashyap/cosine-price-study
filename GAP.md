# GAP: Cosine (PVLDB 15(1), 2022)

Checked 2026-12-09. Paper: Chatterjee, Jagadeesan, Qin, Idreos, "Cosine: A Cloud-Cost Optimized Self-Designing Key-Value Storage Engine", DOI 10.14778/3485450.3485461. Technical report: http://daslab.seas.harvard.edu/cosine/appendix.pdf. Code: https://github.com/cloud-demo-2021/CosineCodeBase at f8e48b90a62f42e75f108e4a6297fa0533e73d10 (no license).

## Demonstrated

- Cosine takes a key-value workload, a monthly cloud budget and three providers (AWS, GCP, Azure) and returns one configuration: storage engine design (T, K, Z, memory split, cores), VM type and count, and provider, with predicted latency and monthly cost.
- I/O model accuracy against measured runs: 89% (RocksDB), 86% (WiredTiger) and 93% (FASTER) on average over 75 workload, operation and engine combinations (Figure 3B); 94% over 30 new designs (Figure 4A); the CPU model is never below 82% accurate (Figure 4B).
- Cloud cost (Figure 4C, page 122): one Azure experiment with five small VM types, a 3-VM cluster and costs of $11.4 to $159.87 per month. The paper states "Cosine never exceeds the budget by more than 15% or misses the performance target by more than 12%", and ties a "variability of up to 15% on cloud-cost for the same performance" to price differences across 6 US Azure data centers.
- Figure 5: ten workloads (A to J) at budgets of about $5K to $100K per month, with model outputs only ("we would otherwise need a budget in the order of 8 million dollars"). Cosine matches or beats RocksDB, WiredTiger and FASTER in every panel, and switches provider and design class as the budget grows (for 5(D), from B-tree-like on AWS to LSH-like on Azure).
- Assumptions: one fixed price table per provider (technical report Table 2, matching `VM_library.c`), homogeneous clusters of 1 to 30 machines in the released code, a closed-form I/O model, and an Amdahl CPU model fitted on three Azure VMs.

## Reproducible here

- The released C cost models build with make and run on a laptop; the paper reports 40 to 50 seconds per continuum on a Core i5. The continuum at the 2021 prices, its chosen provider, VM type and design class per budget, and the Figure 5(D) provider and class switch can be regenerated locally.
- Exact Figure 5 tuples are only partly reproducible: the data size per panel is not stated, the code prints the design class only, and the range length R of panels G and H cannot be set from the command line.
- Cloud-measured numbers (the 15% budget figure, Figure 4C throughput) need paid Azure runs and are not reproducible here.
- Prices: 2026 on-demand list prices for the same VM types are public without an account (AWS pricing page JSON for four US regions, Azure Retail Prices API for ten US regions). A public GCP price source without an API key was not found on 2026-12-09.

## Weakness

- The technical report (Section 5.3) states that "unless this change in pricing is significantly large, it will anyway not create a difference in Cosine's choices" and that "it only makes sense to re-run the search after every 4-5 years". No experiment in the paper or report tests this.
- The paper's own price variability (up to 15% across Azure data centers) is shown as error bars on cost, but no experiment asks whether a price change of that size changes the configuration Cosine picks, or how much latency is lost by keeping a configuration chosen under other prices.
- In the released code, price enters only the cost of each configuration (VM hourly rate x 720 plus storage); latency does not depend on price. The continuum is therefore a step function of price over a discrete set of (provider, VM type, count) points, and the choice at a fixed budget can flip whenever a price moves one configuration across the budget line.
- The 2021 hourly rates in the code are below 2026 on-demand list rates for the same VM types by a nearly constant factor (for example r5d.large $0.091 in code vs $0.144 on-demand; E2 v3 $0.0782 vs $0.126), which suggests a commitment price basis that the paper does not state. This is an inference from the ratios, not a statement in the paper.

## Prior work

- The paper and technical report: no price-sensitivity experiment; Section 5.3 discusses re-running after price changes in words only.
- Limousine (SIGMOD 2024, DOI 10.1145/3639302), the follow-up from the same group, extends the design space with learned indexes over the same three providers; its abstract describes the continuum and budget inputs and does not describe a price-sensitivity test.
- TUNA (EuroSys 2025, DOI 10.1145/3689031.3717480) shows that performance noise makes tuned cloud configurations unstable (63.3% of "best" configurations degrade by 30% or more when deployed); it studies performance noise, not price changes.
- "OLTP in the cloud: architectures, tradeoffs, and cost" (VLDB Journal 2025, DOI 10.1007/s00778-025-00913-z) builds an analytical cost-optimal model calibrated on AWS prices; it does not test Cosine's choices.
- Cloud configuration search (CherryPick, NSDI 2017; Mimir, SYSTOR 2023, DOI 10.1145/3579370.3594776) searches VM or storage options under a fixed price table.
- None of the 49 works citing Cosine in OpenAlex (queried 2026-12-09) reports a test of Cosine's choices under price perturbation, from their titles and the abstracts read (IDEAS.md lists the search).

## Outcomes

- Useful: a stated rate at which a price change of up to 15% (the paper's own spread) changes Cosine's choice, and the latency cost of not re-running the search, both with 95% intervals, on workloads the design was not tuned on. Either direction is useful: a low rate supports the report's sentence with numbers; a high rate gives a concrete rule for when the estimate is safe to act on.
- Tie: the material-change rate falls between the two thresholds in the locally hash-sealed protocol (PROTOCOL.md), or its interval spans both.
- Failure: the rebuilt continuum does not match the paper's Figure 5(D) ordering on the development slice, so the re-pricing would describe a different system; or the re-pricing reimplementation disagrees with the C code's own choices at the 2021 prices.
