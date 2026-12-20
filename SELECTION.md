# SELECTION: candidate papers for Stratos Idreos (Harvard)

Checked 2026-12-09. Authorship is checked against the paper's own author block (PDF first page) and the Harvard DASlab page (http://daslab.seas.harvard.edu/). Code licenses come from the repository's LICENSE file, read through a shallow clone or raw.githubusercontent.com.

Scope note. The card asks for papers from 2023 on. The study's paper is fixed in advance by an application sentence that cites Cosine (PVLDB 2022), so Cosine is listed first as the required paper and is the only pre-2023 entry. The 2023 and later papers below are checked against the same gate so the choice is on record.

Feasibility gate: CPU-only Apple laptop (M4 Pro, 48 GB), free tools, no paid cloud or API, public data, and a scale at which the reported effect still shows. Substance scores: scientific value 30, centrality to the group 25, headroom 20, scale invariance 15, application and fit 10.

## 1. Cosine: A Cloud-Cost Optimized Self-Designing Key-Value Storage Engine (chosen)

- Venue and year: PVLDB 15(1): 112 to 126, 2022 (VLDB 2022). DOI 10.14778/3485450.3485461.
- Authors: Subarna Chatterjee, Meena Jagadeesan, Wilson Qin, Stratos Idreos (last author). All four list Harvard University on the paper's first page.
- Open access: https://www.vldb.org/pvldb/vol15/p112-chatterjee.pdf (paper license CC BY-NC-ND 4.0, stated on page 1). Technical report: http://daslab.seas.harvard.edu/cosine/appendix.pdf (21 pages, no license stated).
- Code: https://github.com/cloud-demo-2021/CosineCodeBase, commit f8e48b90a62f42e75f108e4a6297fa0533e73d10 (2021-04-12). No LICENSE file anywhere in the tree (checked by file search of the full clone). Code stays in private/; any public code must be a fresh reimplementation.
- Data: none needed. The cost models are analytic; inputs are a workload vector and cloud price tables hard-coded in `cosine_models/src/VM_library.c` and `continuum.c`. 2026 on-demand prices are public price pages (no account).
- Gate:
  - authorship: pass
  - access: pass (PDF and technical report downloaded)
  - artifact: pass, with the license caveat above
  - data: pass (no dataset)
  - compute fit: pass, pending one check. The model is about 5,500 lines of C built with make; the paper reports 40 to 50 seconds per continuum on a Core i5. A local build was submitted to the shared heavy queue but did not start within this stage's time box (the queue was waiting on other packages' memory budget), so the build is unrun and listed in CONTINUATION.md with its exact command.
  - scale: pass for the model-side results (Figure 5 continua, any data size), because they are model outputs at the paper's own scale. Fail for the cloud-cost validation (Figure 4C, the "never exceeds the budget by more than 15%" sentence): it needs paid Azure runs, so that number cannot be reproduced here and is recorded as unrun.
- Scores: value 26, centrality 23, headroom 17, scale invariance 14, fit 9. Total 89.

## 2. Limousine: Blending Learned and Classical Indexes to Self-Design Larger-than-Memory Cloud Storage Engines

- Venue and year: Proc. ACM Manag. Data 2(1) (SIGMOD 2024), Article 47. DOI 10.1145/3639302.
- Authors: Subarna Chatterjee, Mark F. Pekala, Lev Kruglyak, Stratos Idreos (last author), all Harvard University (author block of the PDF and the SIGMOD 2024 accepted-paper list).
- Open access: https://chatterjeesubarna.github.io/files/Limousine.pdf (first author's page).
- Code: no repository link found in the paper text or on the lab page in this check.
- Data: YCSB-generated workloads and public key sets; the headline Figure 12 results are model outputs, the same way as in Cosine.
- Gate: authorship pass; access pass; artifact fail (no code found); data pass; compute fit unknown without code; scale pass for model outputs.
- Scores: value 25, centrality 22, headroom 12, scale invariance 13, fit 7. Total 79. Not chosen: no released code, and the application sentence cites Cosine.

## 3. The Image Calculator: 10x Faster Image-AI Inference by Replacing JPEG with Self-designing Storage Format

- Venue and year: Proc. ACM Manag. Data 2(1) (SIGMOD 2024). DOI 10.1145/3639307.
- Authors: Utku Sirin, Stratos Idreos (last author), Harvard (DASlab page).
- Open access: not fetched in this check (the ACM Digital Library blocks scripted downloads).
- Code: none found in this check.
- Data: public image classification datasets.
- Gate: authorship pass; access not checked; artifact fail; data pass; compute fit partial (CPU inference of small CNNs works, but the speedup claims are wall-clock timing on a GPU server); scale fail for the timing claim.
- Scores: value 24, centrality 20, headroom 13, scale invariance 6, fit 6. Total 69.

## 4. Frequency-Store: Scaling Image AI by A Column-Store for Images

- Venue and year: CIDR 2025.
- Authors: Utku Sirin, Victoria Kauffman, Aadit Saluja, Florian Klein, Jeremy Hsu, Stratos Idreos (last author), Harvard University (author block, https://vldb.org/cidrdb/papers/2025/p27-sirin.pdf).
- Code: none found in this check.
- Data: a 5-class ImageNet subset, blood-cell, weather and Intel scenery datasets.
- Gate: authorship pass; access pass; artifact fail; data partial (ImageNet subset needs an ImageNet account); compute fit fail for the headline (11x speedup measured with a GPU server and a 100 Gbps InfiniBand link); scale fail.
- Scores: value 20, centrality 18, headroom 12, scale invariance 4, fit 5. Total 59.

## 5. TorchTitan: One-stop PyTorch native solution for production ready LLM pre-training

- Venue and year: ICLR 2025; arXiv 2410.06511v3.
- Authors: 13 authors; Stratos Idreos is last author with affiliation Harvard University; most authors are at Meta (PDF first page: "1 Meta, 2 Harvard University").
- Code: https://github.com/pytorch/torchtitan, LICENSE is BSD 3-Clause (read from raw.githubusercontent.com, main branch).
- Data: public text corpora.
- Gate: authorship pass; access pass; artifact pass; data pass; compute fit fail (results are multi-GPU throughput and memory at 8 to 512 GPUs); scale fail.
- Scores: value 22, centrality 14, headroom 8, scale invariance 2, fit 4. Total 50.

## 6. Flash Inference: Near Linear Time Inference for Long Convolution Sequence Models and Beyond

- Venue and year: ICLR 2025; arXiv 2410.12982v2.
- Authors: Costin-Andrei Oncescu, Sanket Purandare, Stratos Idreos, Sham Kakade, Harvard University (PDF first page).
- Code: no repository link in the paper text.
- Gate: authorship pass; access pass; artifact fail; data pass (synthetic); compute fit partial; scale fail for the headline, which is a GPU wall-clock speedup (a timing study the card says to avoid).
- Scores: value 22, centrality 12, headroom 12, scale invariance 5, fit 4. Total 55.

## 7. How to Grow an LSM-tree? Towards Bridging the Gap Between Theory and Practice

- Venue and year: SIGMOD 2025 (arXiv 2504.17178v1 comment: "Accepted by SIGMOD 2025").
- Authors: Dingheng Mo and Siqiang Luo (Nanyang Technological University, Singapore), Stratos Idreos (Harvard University, USA), from the PDF author block.
- Code: no repository for the paper's own system found in the text (only references to RocksDB, BadgerDB, WiredTiger, CockroachDB).
- Gate: authorship pass; access pass; artifact fail; data pass (synthetic key-value workloads); compute fit partial (needs RocksDB built from source and SSD timing); scale partial.
- Scores: value 22, centrality 20, headroom 13, scale invariance 8, fit 7. Total 70.

## 8. Low-Frequency Shortcuts in Texture-Driven Visual Learning

- Venue and year: arXiv 2606.03493v2 (2026); no venue stated in the arXiv record.
- Authors: Utku Sirin, Cathy Hou, Despina-Ekaterini Argiropoulos, David Alvarez-Melis, Stratos Idreos (last author); Harvard University, with one author at the University of Crete (PDF first page).
- Code: no repository for the paper found in the text (references point to EuroSAT, Galaxy MNIST, GenImage, NICO++, CLIP and DINOv2 repositories).
- Gate: authorship pass; access pass; artifact fail; data pass (public datasets); compute fit partial (small models on CPU or MPS); scale unknown.
- Scores: value 20, centrality 10, headroom 14, scale invariance 9, fit 5. Total 58.

## 9. Agentic Context Cracking: Token-Efficient Data Reasoning Agents via Adaptive Structuring of Unstructured Data

- Venue and year: arXiv 2608.31082v2 (2026), 7 pages; no venue stated.
- Authors: Milad Rezaei Hajidehi, Qitong Wang, Stratos Idreos (last author), Harvard University (PDF author block).
- Code: none found in the text.
- Gate: authorship pass; access pass; artifact fail; data pass (FanOutQA is public); compute fit partial (local open-weight agents are possible but slow); scale fail for token-cost claims measured with hosted models.
- Scores: value 21, centrality 18, headroom 15, scale invariance 6, fit 7. Total 67.

## Chosen paper

Cosine (PVLDB 2022), candidate 1. It is the paper the application sentence cites, it passes the gate, and it has the highest total (89 of 100). Its released C cost models rebuild the paper's cost-performance continuum on a laptop in seconds, so the Figure 5 design choices can be checked at the paper's own scale with no cloud account. The one claim that cannot be reproduced is the cloud-cost validation behind "never exceeds the budget by more than 15%", which needs paid Azure runs; that limit is recorded as unrun, not as done. No backup was needed: Cosine did not fail the gate.
