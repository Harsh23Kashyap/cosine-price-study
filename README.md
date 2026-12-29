# Cosine price study

[Open the website](https://harsh-cosine-price-study.dhruv249983.chatgpt.site) · [Browse the source](https://github.com/Harsh23Kashyap/cosine-price-study)

**Project guide:** [Results and limitations](FINDINGS.md) · [Study plan](PROTOCOL.md) · [Website setup](website/README.md) · [Release notes](SOURCE_RELEASE_NOTES.md)

This project reproduces and extends the released cost models from "Cosine: A Cloud-Cost Optimized Self-Designing Key-Value Storage Engine" (Chatterjee, Jagadeesan, Qin, Idreos, PVLDB 15(1), 2022, DOI 10.14778/3485450.3485461).

## Question

Cosine picks the fastest storage-engine design, cloud provider, VM type and cluster size that fits a monthly budget. Its technical report (Section 5.3) says that "unless this change in pricing is significantly large, it will anyway not create a difference in Cosine's choices". This study asks: if each VM price moves by up to 15%, how often does the released search choose a materially different configuration, and why?

## Finding

- Under independent per-VM price multipliers drawn uniformly in [0.85, 1.15], the re-run search picks a materially different configuration (different, with modelled latency more than 5% away) in 34.8% of 1,800,000 budget and draw pairs. The 95% workload-resampling interval is 27.5% to 44.1% (9 reconstructed Figure 5 workload mixes x 20 budgets x 10,000 draws). This meets the frozen practical-sensitivity criterion.
- The 34.8% splits in two (AMENDMENT-2): in 17.3% of pairs (13.4% to 22.1%) the 2021 choice no longer fits the budget (cap-forced); in 17.4% (13.9% to 21.8%) it still fits but a configuration more than 5% faster now fits too (feasible regret). No pair was left without a feasible configuration (0 of 1,800,000).
- At the same new spend as the 2021 choice, a configuration more than 5% faster exists in 2.9% of pairs (1.2% to 5.1%), which is inconclusive. One common price multiplier per draw gives 34.3% (26.5% to 44.1%), so a common price-level change explains most of the effect.
- A slack margin under the budget removes the overruns but not the change: 34.8% with no margin, 32.4% (25.3% to 40.7%) at a 13.04% margin, which rules out every overrun under these draws and makes the chosen configuration slower by a median 11.5% at 2021 prices.
- Control, keeping the 2021 choice: it overruns the budget at the new prices in 24.2% of pairs (20.3% to 28.3%), with a median overrun of 4.3% of the budget.
- Under the tested model, workloads, budget grid and perturbations, the design class rarely changes (1.0%, 0.3% to 1.8%); VM size and count do.
- Price basis: the code's 6 AWS rates equal the public 1-year standard reserved no-upfront rates in us-east-1 in December 2026 within about 0.5%, so these rates remain close on a like-for-like basis. Azure lists no Ev3 reservation in eastus (0 of 7), so Azure has no like-for-like check.

Every number is a model output of the released code, not a measured cloud deployment. FINDINGS.md has the full results and CLAIMS.md maps each number to its evidence file.

## What was reproduced, extended and built

- Reproduced (actual local execution): a partial match on the Figure 5(D) continuum at 10^12 entries, with the paper's design switches and both readable labels (2 of 2): 30 x r5d.2xlarge on AWS at $20K with T, K, Z = 64, 1, 1, and 24 x E64 v3 on Azure at $45K. N was chosen to reproduce the ordering, the code prints Z = -1 where the paper prints 24, and n is unresolved. A pristine build of the released code printed the same continua and wrote byte-identical dumps as the instrumented build on all 10 workloads, and re-selection matched the C code on the full tuple at 200 of 200 cells.
- Extended and measured: a locally hash-sealed price-perturbation protocol (PROTOCOL.md, results/freeze.json) and two locally hash-sealed amendments (AMENDMENT-1.md for slice D and the 10% and 15% latency thresholds; AMENDMENT-2.md for the split, the slack sweep and the controls). Each was checked by a second implementation (216 of 216, 212 of 212 and 1,115 of 1,115 checks; 14 of 14, 15 of 15 and 20 of 20 planted corruptions rejected) and a clean rerun in a fresh venv (0 differences over 56, 62 and 157 files). A rerun from a fresh copy of the package matched the sealed run with 0 differences over 56 files.
- Found in the released code: the cost printed beside a chosen configuration is the cost of its list slot, not of the configuration (higher at 134 of 200 cells, up to 1.796 times). Selection is unaffected.
- Website (website/): an explorer where a visitor picks a workload, a budget and an AWS and Azure region pair, repeats the search in the browser at 2021 and 2026 price ratios, and exports a comparison file that website/tools/check_export.py re-checks.

## Build the website and check saved results

The public release includes the saved configurations, analysis outputs and browser explorer. Building the website does not run Cosine, draw new price samples or measure a cloud deployment.

From the repository root, with Python 3 and the locked Node dependencies available:

```sh
cd website
npm ci
SITE_URL=https://harsh-cosine-price-study.dhruv249983.chatgpt.site npm run build
npm run check
npm run preview
```

The build checks the distributed inputs, reconstructs the regional choices from saved configuration dumps and compares all 40 region-pair rates with the saved run. It explicitly reports the original execution receipts withheld from this release. Those checks do not reproduce the original executions or establish that the original protocol seal matches this path-redacted copy.

After exporting a comparison from the explorer, check it from the repository root:

```sh
python3 website/tools/check_export.py /path/to/comparison.json
```

The checker compares the exported picks, costs, change flags and counts with the bundled saved configurations. It also checks the data hash and the recorded claim IDs.

## Python checks and historical experiments

The analysis environment pins CPython 3.13 and its dependencies. To install it outside the sealed environment directory, run from the repository root:

```sh
UV_PROJECT_ENVIRONMENT="$PWD/private/.venv" uv sync --frozen --project environment
PYTHONPATH=vendor private/.venv/bin/python -B -m pytest -q -p no:cacheprovider tests
```

The 13 tests include small synthetic selection cases, price-multiplier generation and a bootstrap exercise. They do not rerun the research cohort or measure model accuracy. The vendored `prt.integrity` module supplies hashes and run receipts; the full original toolkit CLI and scheduler are not included.

The original experiment runners require upstream binaries and private inputs that are absent here. Their seal checks are expected to reject this publication copy. Keep the original seals and results intact; use a separate execution copy and a new protocol if reconstructing an experiment. The historical methods and limitations are in PROTOCOL.md, BASELINE_FIDELITY.md, environment/README.md and SOURCE_RELEASE_NOTES.md. The saved validators also include resampling, so they are separate from the website and export checks above.

## Evidence labels

Each claim in CLAIMS.md carries one label: `actual local execution` (ran here), `locally frozen` (fixed in the sealed protocol), `authored diagnostic` (a reasoning step, not a run), `separately implemented local validation`, `clean rerun`, or `unrun`.

## Limits

- No cloud runs: neither the cost model nor the latency model was checked against real deployments. The 10% and 15% latency thresholds are plain sensitivity thresholds; at 15% the rate is 10.8% (4.5% to 19.4%), inconclusive.
- The paper's measured figure that "Cosine never exceeds the budget by more than 15%" comes from paid Azure runs and is not tested here.
- Uniform independent multipliers are a modelling choice; storage prices stay fixed; GCP has no 2026 prices on any basis; the interval rests on 9 workload clusters.
- The 81.7% figure for 2026 us-east on-demand rates is a nominal list-price counterfactual, not a price change, because the code's AWS rates match today's reserved rates. The regional 14.0% (11.6% to 16.2%) is a one-day cross-section: the 10 pairs with AWS us-west-1 give 33.9% to 46.1% and the other 30 give 0.0% to 12.2%.

## Licenses and credits

- Our code and text: MIT (LICENSE).
- Paper: CC BY-NC-ND 4.0 (VLDB Endowment); quoted, not redistributed.
- Released Cosine code: no license; used privately to run the models and never copied here. The re-pricing step is a fresh implementation.
- Website fonts, page kit and icons: THIRD_PARTY_NOTICES.md. Data sources: DATA_AND_LICENSES.md.

This project is not affiliated with or endorsed by the Cosine authors or Harvard University.

## Helper imports

When inspecting Python scripts from the repository root, use `PYTHONPATH=vendor` for the included hash and receipt helpers. This resolves imports only; it does not supply the missing upstream binary, original toolkit services or a matching original execution seal.
