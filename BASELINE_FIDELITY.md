# BASELINE_FIDELITY: Cosine continuum rebuilt from the released code

Reported, Ours and Tolerance were written on 2026-12-09 before any baseline run. Verdict was filled after the runs.

## Reported

- Runtime: "Continuum construction takes 40 to 50 seconds for three providers" on a Core i5 with 16 GB RAM (paper Section 7, setup).
- Figure 5(D), page 122, workload "YCSB extended: mixed without range (25% lookups, 25% inserts, 25% rmws, 25% blind updates)", budgets about $5K to $100K per month. Text on the same page: "as the budget increases for mixed workloads (5(D)), Cosine's optimal configuration uses the same memory footprint but switches the storage engine design from B-tree-like to LSH-like and the cloud provider from AWS to Azure." Readable labels in the panel: "(64,1,1), (64,4), (r5d.2xlarge, AWS)" and "(25,24,24), (64,32), (E64 v3, Azure)".
- Prices: technical report Table 2 hourly rates (AWS r5d.large $0.091 to r5d.24xlarge $4.362; GCP n1-highmem-2 $0.0745 to n1-highmem-96 $3.5773; Azure E2 v3 $0.0782 to E64 v3 $2.5024), the same values as `VM_library.c`.

## Ours

- Code: CosineCodeBase at f8e48b90a62f42e75f108e4a6297fa0533e73d10, `cosine_models`, built with the released Makefile and Apple clang 21.0.0 on an Apple M4 Pro (arm64), not gcc on x86. No `-fcommon` flag was needed.
- Two private builds: (1) pristine, exactly as released; (2) instrumented copy with three changes recorded in a private patch: `execution_mode` set to 'Q' (continuum with command-line workload, a mode the released code already has); the VM combination buffer allocated with `calloc(8)` instead of an uninitialized `malloc` of 6 ints that is written with 7 (a memory-safety fix); and print-only additions (one line per evaluated configuration to a dump file, and the VM type and count of each chosen configuration). The patch does not change any formula.
- Runs:
  - B1: pristine build, default workload of `workload.c` (10^12 entries of 128 bytes, 10^10 queries, 50% lookups and 50% inserts, uniform), continuum mode.
  - B2: instrumented build, the same default workload passed on the command line.
  - B3 (development slice): instrumented build, Figure 5(D) mix (25% lookups, 25% inserts, 25% rmws, 25% blind updates, uniform, 10^10 queries). The data size per panel is not stated in the paper, so B3 runs at N = 10^10, 10^11 and 10^12 entries, and the rule for choosing N is fixed here: the smallest N whose continuum shows the reported ordering; ties broken by the number of readable labels matched.
  - B4: my re-pricing code (`src/reprice.py`) re-selects the configuration at each $5,000 budget step from the B3 dump at the 2021 prices and is compared with the C code's own printed choice.
- Not reproduced: the (T, K, Z), (M, n) tuples beyond what the printout shows, any baseline engine curve (RocksDB, WiredTiger, FASTER), and every cloud-measured number.

## Tolerance

- B1: runs to completion and prints a continuum. Runtime is recorded, not tested.
- B2 against B1: every printed continuum row (budget, SLA cost, latency, provider, class) identical. Any difference means the instrumentation or the buffer fix changed behavior, and it is reported as a deviation.
- B3, ordering (the fidelity test): at the chosen N, the $5K to $100K sweep shows a B-tree class on AWS before an LSH class on Azure. Labels: r5d.2xlarge on AWS and E64 v3 on Azure each counted as matched if chosen at some budget in the sweep; reported as k of 2.
  - Full match: ordering reproduced and 2 of 2 labels.
  - Partial match: ordering reproduced, fewer than 2 labels.
  - Fail: ordering not reproduced at any of the three N values. Then the extension would describe a different continuum, and the design must change before the seal.
- B4: the re-selected latency equals the C code's printed latency at every printed budget step (relative difference at most 1e-9), and the provider agrees. One mismatch fails B4.

## Verdict

Filled on 2026-12-09 after the runs (actual local execution; logs, stdout, dumps and gzip receipts in `results/baseline/<run>/`).

- B1: ran to completion; continuum built in 7.0 s of CPU on the M4 Pro (paper: 40 to 50 s on a Core i5); 21 budget rows from $5,000 to $105,000.
- B2 against B1: the first B2 attempt exited with signal 11 before writing a dump, because the runner passed a relative dump path while the binary ran in its own directory (kept in `results/baseline/B2-dump-default/FAILED.txt`). After the runner fix, B2b printed 21 of 21 rows identical to B1 (budget, SLA cost, latency, provider, class). The instrumentation and the buffer fix did not change the output on this workload.
- B3 (development slice, Figure 5(D) mix): N = 10^10 and N = 10^11 do not show the ordering (10^10: every pick fits in memory; 10^11: LSH on AWS, then in-memory picks). N = 10^12 shows LSM on Azure at $5K to $10K, B-tree on AWS at $15K to $30K, LSH on Azure at $35K to $45K, then LSH on AWS from $50K. The reported switch "from B-tree-like to LSH-like and the cloud provider from AWS to Azure" is reproduced, and the class order matches the shading of panel 5(D) (LSM, B-tree, LSH). Labels: 2 of 2. At $20K the pick is 30 x r5d.2xlarge on AWS with T = 64, K = 1, Z = 1 and 63.7 GB of buffer per machine, the paper's "(64,1,1), (64,4), (r5d.2xlarge, AWS)" in T, K, Z and memory per machine. At $45K the pick is 24 x E64 v3 on Azure with T = 25, K = 24 (the code prints Z = -1 for this single-level LSH design; the paper prints 24). By the rule fixed above, N = 10^12 is used for the evaluation cohort. Verdict: full match (ordering and 2 of 2 labels).
- B4: `src/reprice.py` re-selected the same latency and provider as the C code at 21 of 21 printed budget steps of B3 at N = 10^12, and rebuilt every dumped cost from count x 720 x rate plus storage with a worst relative error of 2.2e-16 over 600 configurations. Within tolerance.
- Not checked: the meaning of n in the paper's "(M, n)" labels (the printout has no field that equals 4 or 32 for these picks); the 7th AWS VM type (r5d.metal, same price as r5d.24xlarge in report Table 2) is absent from the code and was not added.

## Erratum (2026-12-15, fix round 1)

The verdict lines above are kept as written. Read them as a partial match, not a full match. The ordering and 2 of 2 labels were reproduced, but N = 10^12 was chosen as the smallest tested N whose continuum shows the reported ordering, the code prints Z = -1 for the $45K LSH pick where the paper prints 24, and the meaning of n in the "(M, n)" labels is unresolved. B4 compared latency and provider only; on 2026-12-15 a check of the full tuple (provider, VM type, count, printed latency and design class) matched at 200 of 200 cells over slice D and the nine cohort mixes, and a pristine build with only `execution_mode` changed printed the same continua and wrote byte-identical dumps on all 10 workloads (results/build-equivalence/summary.json).
