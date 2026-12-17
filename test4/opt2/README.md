# Test 4 — Optimization 2: recovered physical GPU evidence

**Status: exploratory physical GPU pilot, not the Test 3 confirmatory result or independent replication.**

The 54.23% gross GPU-energy reduction arises from the Optimization 2 pair-ranking pilot, not the older Optimization 1 release. Two physical Tesla T4 nodes (Colab and Kaggle), two execution orders per node, nine arms and three reset seeds (3001–3003) comprise 108 node-arm-order cycles. These are not 108 independent seeds.

## Primary sources and reproducibility

- [Colab — CIaaS Test4 A Replication Triplets](https://colab.research.google.com/drive/1eL34oYlIRAg5elCjrT0fC1g-IeDVdJgl), cell `WFqOyraCktKq` (index 15). The original 793289-byte notebook was downloaded and SHA-256 verified against Google Drive metadata: `8b3df82a27a12f9e4d2f7e9c9c361c0db8e5f40ed17902709fb29ce908e84d47`.
- [Kaggle — T4 Redundancy Pilot, version 4](https://www.kaggle.com/code/ciaasi/ciaas-test4-redundancy-pilot?scriptVersionId=383019843).
- [Exact Colab POOL4/RATIO4 output](evidence/colab-pool4-ratio4.json).
- [Four decoded compact primary-output blocks](evidence/) (original and reversed order from both nodes, extracted from printed OPT2DATA and REVERSE2DATA).
- [Recomputed summary, all nine arms and per-block SHA-256](summary.json).
- Reproduce with `python test4/opt2/recompute.py` from repository root.

The whole Colab notebook is linked, not duplicated. Kaggle's complete notebook SHA-256 and the raw trace ZIP downloads were not independently verified; the extracted compact blocks are hashed. Arithmetic was independently recomputed from those blocks, not from reintegration of raw NVML traces.

## Pooled results

| Arm | Gross GPU Wh | Final accuracy | Local updates | Gross reduction vs B0 |
|---|---:|---:|---:|---:|
| B0 | 0.279562819 | 71.7192% | 1000 | — |
| share3 | 0.127959077 | 72.2928% | 350 | 54.2289% |
| skip3 (no exchange) | 0.128405412 | 72.3031% | 350 | 54.0692% |

The gross reduction is 54.23%, with 65% fewer local updates and an observed +0.57 percentage-point difference in final accuracy. The no-exchange control saves 54.07%; the incremental gross contrast is only 0.15965 percentage points of baseline energy (0.348% relative to skip3). This does **not** establish a causal or statistically confirmed Shared AI benefit. At the joint sustained threshold, share3 saves 41.67% relative to B0 but consumes 26.18% more GPU energy than skip3. Reset-excluded reduction versus B0 is 57.34%, a separate endpoint.

## Scope and limitations

Pair-ranking MLP (552→192→64→1, GELU), not OPT-125M; 490 distinct source records, 454 training and 36 evaluation records, with source overlap. GPU energy includes the measured GPU workload; message generation/transport are excluded. This is not whole-system energy or independently annotated, source-disjoint evaluation. Exact pair repetition (94.23%→85.81%) is not a measurement of semantic redundancy. No independent confidence interval or formal non-inferiority claim is supplied here.

## Evidence register

| Experimental line | Result / status |
|---|---|
| T4 Optimization 2 (this report) | 54.23% gross GPU energy; no-exchange 54.07%; exploratory |
| T4 V3 MVP + Optimization 1 | 47.31% exploratory to first shared threshold; 5.14% at 1000 updates; different protocol |
| Test 3 Slow Food confirmatory | Frozen 501-record, 30-seed, 90-run protocol; final aggregate not published on this branch |
| [T5 V7 cascade](https://github.com/DanielRoscaCIaaS/ciaas-t5-skymap) | Separate synthetic routing: 97% top-1, 76.02% candidate reduction; GPU energy pending at time of this register |
| T5 standalone | Separate synthetic seasonal routing: reported 100% on 50 scenarios; 60/60 cultural abstentions, not cultural validation |

Frozen Test 3 and T5 protocols are not altered by this evidence recovery.
