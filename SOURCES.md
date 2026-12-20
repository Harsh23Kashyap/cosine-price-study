# SOURCES

All sources were fetched on 2026-12-09 without an account.

## Primary paper

- Subarna Chatterjee, Meena Jagadeesan, Wilson Qin, Stratos Idreos. "Cosine: A Cloud-Cost Optimized Self-Designing Key-Value Storage Engine." PVLDB 15(1): 112 to 126, 2022. DOI 10.14778/3485450.3485461.
  - URL: https://www.vldb.org/pvldb/vol15/p112-chatterjee.pdf
  - Version: published PVLDB PDF, 15 pages, sha256 c4a8def566ecbd21a484e6e58a60a4fe038044b63347b8402806f5436551c5c6
  - License: CC BY-NC-ND 4.0 (stated on page 1)
  - Used for: method, evaluation, reported numbers, the 15% budget sentence, Figure 5 design labels. The PDF is kept in private/ and not redistributed.
- "Technical Report for Cosine" (same authors, 2021).
  - URL: http://daslab.seas.harvard.edu/cosine/appendix.pdf
  - Version: 21 pages, created 2021-09-23, sha256 34ee99984b760023581e8bb89ff5f9c2205e795da3073051d673d78e699f4792
  - License: none stated
  - Used for: I/O model derivations, VM price table (Table 2), robustness and noise model, the note on re-running the search after price changes. Kept in private/.

## Code

- CosineCodeBase, https://github.com/cloud-demo-2021/CosineCodeBase
  - Commit: f8e48b90a62f42e75f108e4a6297fa0533e73d10 (2021-04-12)
  - License: none (no LICENSE file in the tree). Used only inside private/ for building and running the released cost models; no file from it is copied into a public file.
  - Used for: rebuilding the cost-performance continuum and reading the hard-coded 2021 prices.
- Cosine online demo, https://github.com/cloud-demo-2021/cloud-demo-2021.github.io
  - Commit: beff27f984313fb7f8bfc3e95ff46d1190e5dd2b (2021-04-27)
  - License: none found
  - Used for: reference only (not read in this stage).

## Candidate papers checked in SELECTION.md

- Limousine, SIGMOD 2024, DOI 10.1145/3639302; PDF https://chatterjeesubarna.github.io/files/Limousine.pdf. Used for: authorship and artifact check.
- The Image Calculator, SIGMOD 2024, DOI 10.1145/3639307. Used for: authorship check via the DASlab page.
- Frequency-Store, CIDR 2025, https://vldb.org/cidrdb/papers/2025/p27-sirin.pdf. Used for: authorship and setup check.
- TorchTitan, arXiv 2410.06511v3 (ICLR 2025); code https://github.com/pytorch/torchtitan, BSD 3-Clause. Used for: authorship, license and compute check.
- Flash Inference, arXiv 2410.12982v2 (ICLR 2025). Used for: authorship and artifact check.
- How to Grow an LSM-tree?, arXiv 2504.17178v1 (SIGMOD 2025). Used for: authorship and artifact check.
- Low-Frequency Shortcuts in Texture-Driven Visual Learning, arXiv 2606.03493v2. Used for: authorship and artifact check.
- Agentic Context Cracking, arXiv 2608.31082v2. Used for: authorship and artifact check.

## Lab and faculty pages

- Harvard DASlab, http://daslab.seas.harvard.edu/ : publication list, author lists, project descriptions.
- Harvard SEAS directory, https://seas.harvard.edu/person/stratos-idreos : current title.
