# Exposure ledger

What was seen before the seal, so the reader can judge which choices could have been tuned on results.

| Date | What ran | Workload | What was seen | Used for |
|---|---|---|---|---|
| 2026-12-09 | B1, pristine build | released default (50% lookups, 50% inserts, 10^12 entries) | continuum rows | build check |
| 2026-12-09 | B2, B2b, instrumented build | same default | continuum rows, configuration dump | patch neutrality check |
| 2026-12-09 | B3, instrumented build | Figure 5(D) mix at N = 10^10, 10^11, 10^12 | continuum rows, dumps | fidelity test and the N rule |
| 2026-12-09 | B4 and discriminating-power check | Figure 5(D) at N = 10^12 | re-selection agreement; material-change rate under plus or minus 15% (2,000 draws, seed 12345): 0.607 pooled over 20 budgets, per-budget SD 0.263 | design check (results/baseline/B4-and-power-check.txt) |
| 2026-12-09 | runner smoke test in a private scratch copy | Figure 5(D) at N = 10^12 only | every secondary measure at 200 draws and 2 seeds | crash check of the runner; outputs kept out of results/ |

Not seen before the seal: any continuum, dump or price re-selection for workloads A, B, C, E, F, G, H, I and J. 2026 price files were downloaded and tabulated (data/prices-2026.csv) and only applied to workload D.
