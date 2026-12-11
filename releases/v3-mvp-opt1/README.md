# CIaaS Superintelligence · Slow Food 490 · MVP + Optimization 1

**⚡ 47.31% lower measured GPU energy to the first common learning threshold** for semantic A2 versus conventional A1 on one NVIDIA Tesla T4. This exploratory result concerns ordering pairs of recipe steps on a fixed evaluation set. It does not establish a general saving for AI training, a whole-system reduction or independent replication.

[Open the read-only Colab notebook](https://colab.research.google.com/github/DanielRoscaCIaaS/ciaas-superintelligence-t4/blob/v3.0.0-mvp-opt1/releases/v3-mvp-opt1/CIaaS.ipynb) · [Download the public reproduction archive](CIaaS-Opt1.zip) · [SHA-256](CIaaS-Opt1.zip.sha256) · [English MVP report](MVP_REPORT.md) · [Optimization report in Romanian](OPT1_ENERGY_CO2_RO.md) · [Machine-readable statistics](carbon_summary.json)

## What the experiment measured

A small feedforward network scores individual operations. It learns to rank an earlier operation below a later one from the same recipe using pairwise logistic loss. Each step has a normalized 512-bin hashed byte-bigram vector and eight categorical slots. No recipe ID, country, title or partition column is passed to the network. The language and wording can still reveal provenance. There are 274,492 byte-plus-slot units per full corpus pass. Actual training work to threshold differs because stopping times differ.

Of 501 records, nine remain reserved for V3 and two non-food items are isolated. Of 490 candidates, 454 train (152 RO, 152 CN, 150 US) and 36 evaluate (12 each). Countries have equal sampling probability for A and B1. The MVP groups screened near-duplicates, identical steps and identified dependencies. Source overlap is allowed in this exploratory split. Family coverage is heuristic. Confirmatory V3 still requires source isolation. No validated whole-recipe cultural equivalence is assumed. The 1,002 A/B annotations are historical inputs. Screening 3,640 assignments and reviewing documentary evidence led to 107 uncertain cases. Of these, two were isolated, 25 were unresolved and 67 provisional decisions were masked on rereading. Thirteen provisional positives were retained internally. The 92 masked slots are shared across arms. This adjudication is not independent expert certification.

### Individual models

A1 has constant text-baseline slots. A2 uses semantic P1–P8. A3 shuffles applicable slots with a reproducible permutation per recipe and seed. A4 uses neutral constant slots. A1 and A4 differ only in their constant code identities. The eight primitives concern repetition, time, aggregation, constraints, functional form, state change, resource transfer and regeneration.

| Arm | Mean steps to target | Accuracy at first hit | Loss | GPU Wh per trial | Scenario gCO₂e per trial |
|---|---:|---:|---:|---:|---:|
| A1 | 54.10 | 67.17% | 0.6234 | 0.000940992 | 0.000168601 |
| A2 | 29.30 | 67.05% | 0.6525 | 0.000495794 | 0.000088833 |
| A3 | 52.93 | 66.98% | 0.6257 | 0.000863566 | 0.000154729 |
| A4 | 54.30 | 67.19% | 0.6228 | 0.000904487 | 0.000162061 |

Optimization 1 used seeds 1001–1128 in eight blocks of 16 for each arm. All 512 trials reached ≥65% accuracy and ≤0.68 loss at a 25-step evaluation, capped at 1,000 updates. No sustained-performance test was applied. A2 reached the threshold sooner but with higher mean loss at crossing. Energy was measured for each entire block, including model initialization, updates and evaluation, then divided by 16. No per-seed power traces are inferred. Order was counterbalanced. The ratio of sums gives savings of 47.31% vs A1, 42.59% vs A3 and 45.19% vs A4. The distinct mean of eight paired A1–A2 percentages is 46.51% (Student 95% CI 40.41–52.61%, df 7). The interval reflects these blocks on one device. The very short runs and repeated use of the same evaluation set limit inference.

### Fixed-step and distributed results

| Arm | Mean GPU Wh | Scenario gCO₂e | Accuracy | Loss |
|---|---:|---:|---:|---:|
| A1 | 0.018164 | 0.003255 | 71.41% | 0.6258 |
| A2 | 0.017230 | 0.003087 | 72.29% | 0.5799 |
| A3 | 0.017040 | 0.003053 | 72.22% | 0.6381 |
| A4 | 0.016480 | 0.002953 | 71.59% | 0.6211 |
| B1 independent | 0.050229 | 0.009000 | 73.10% | 0.5703 |
| B5 collaborative | 0.076721 | 0.013746 | 63.67% | 1.7794 |
| B1p instrumented | 0.055500 | 0.009944 | 73.41% | 0.5823 |
| B5p instrumented | 0.078502 | 0.014066 | 63.21% | 1.7113 |
| B6 selective cache | 0.054286 | 0.009727 | 69.01% | 0.6729 |

The original 18 runs (41–43, six arms) at 1,000 steps per model yielded only 5.14% lower energy for A2 vs A1. The paired Wh interval includes zero. The initial 54.75% first-hit estimate had only one periodic A2 reading before the threshold. Optimization 1 lengthened the measurement window. Its 10–24 readings per block remain short. None meets the separate confirmatory 3 Wh floor.

B1 trains three independent full-corpus models. B5 replaces every fourth local update with an ordered remote P-only batch. Three logical nodes run sequentially on one GPU. B5 used 52.74% more energy and performed worse. B2, B3 and B4 were protocol proposals without measured runs in this release. No fabricated rows or zero values are assigned. Nine additional profiles cover B1p, B5p and B6. B6 caches one example per primitive-pair signature per sender, with compressed text features. B6 used 30.85% less than B5p but only 2.19% less than B1p at fixed steps and scored 4.40 percentage points below it. B6 used 77.83% more energy to first target than B1p. The 50% distributed target was missed.

### Measurement and carbon

NVML board power in mW is integrated against monotonic seconds by the trapezoid rule. For one interval, Wh = (mW₁ + mW₂) × Δseconds / 7,200,000. Sampling is nominally 10 Hz. Setup, feature generation, archiving and warm-up are outside the training windows. Original fixed-step windows exclude model initialization. Distributed windows include GPU time during serialization, transfer, integration and evaluation. Phase allocations interpolate sampled power and include synchronization overhead. CPU, RAM, physical networking, data-centre overhead and total-system emissions are unknown.

A concrete example is the first 16-trial block. A1 measured 0.018306 Wh and A2 0.008178 Wh. At the common scenario factor of 179.173976 gCO₂e/kWh these imply 0.003280 and 0.001465 gCO₂e. The [factor record](history/factor.json) comes from an earlier CodeCarbon 3.3.3 smoke test reporting District of Columbia, USA and PUE 1.0. Colab geography is unknown. Estimated GPU gCO₂e = GPU Wh × factor / 1,000. Identical percentage changes follow algebraically. No direct carbon measurements are claimed.

The previous Slow Food 22 estimate was 24.457583% (95% CI 5.27–43.65%) averaged across five paired CodeCarbon percentages. The old code mislabeled kgCO₂e × 1,000 as Wh. See [historical reproduction](historical_carbon.json) and [original code](history/paired_slow_food_benchmark.py). Its system boundary, task and hardware conditions differ. Historical energy cannot be recovered from that percentage.

## Reproduce without rerunning training

1. Download CIaaS-Opt1.zip and its checksum. Verify with `sha256sum -c CIaaS-Opt1.zip.sha256`, extract into a new directory and enter it.
2. Run `python verify.py` with Python 3.10+ and no GPU. It verifies file hashes, the frozen routing, traces, threshold crossings and paired statistics. Inspect [results](results) and [opt1](opt1). A files contain 16 seed curves plus the measured block trace. B files contain phase stamps, message hashes, power and curves. The original periodic traces reproduce full-run energy. The extra endpoint reads used for the original first-hit estimates were not individually retained.
3. For an optional new experiment use an empty Linux working directory with one T4, Python 3.10+, PyTorch (observed 2.14.1+cu130), CUDA 13.0, NVIDIA driver 580.82.07 or compatible, NumPy and nvidia-ml-py. Copy only features490.json, run_mvp.py, opt_A.py and opt_B.py there. Run `python run_mvp.py`, then `python opt_A.py`, then `python opt_B.py` sequentially. Never mix new outputs with reference checkpoints. Use carbon.py in a scratch copy of the archived evidence to recalculate the archived statistics. For new fixed-step observations regenerate observations.txt from the new results before using carbon.py. Hardware timing will vary.

[Provenance](provenance501.json) · [Experimental partitions](partitions490.json) · [Grouped IDs](linked.json) · [Numerical inputs](features490.json). Each numerical record stores country routing 0/1/2 for RO/CN/US, evaluation flag and ordered steps. Each step holds [byte count, sparse bin counts] and eight labels (−1 masked). These are the exact counts before normalization. The public adapter reconstructs them without the prose. The Romanian digital edition adds modern editorial material. Verbatim transcriptions, private input archives and model weights are excluded from this public edition. The numerical dataset supports the model experiment, not full documentary reannotation. Original execution code in original_code requires the private payload and prior workspace. The public adapter was checked for feature equivalence without retraining. The original private Opt1 archive SHA-256 is 63d6d4c9b05e804fed7a44a5eb1059f34d47775e8c11b7c4dfaa43aeb33799bb. The public archive has a separate checksum.

## Industrialization and project context

Sequential scheduling with verified checkpoints reduced idle time. The reported 82.9× triage throughput change describes examination speed only. Recovery after an ordering error, 107 review questions and two non-food procedures motivate a Cognitive Expert Review Engine. B5p encoding and transfer together occupied about 0.01890 Wh per run. Caching reduced this cost but increased repeated replay. Of 144,000 received pairs, 109,323 repeated in B5p and 124,402 in B6. The energy of avoidable work cannot be isolated from mixed batches. Independent replication should test new sources, longer windows and physically separated nodes.

## Project context and contact

An AI research project within Place Branding Hunedoara and the Just Transition of the Jiu Valley — The Land of the Momârlani. Strategic growth context: UNRIVALS — Fractional CMO + Growth ABM for Big Tech.

- **English methodology:** [Europe Genesys — Superintelligence](https://europegenesys.com/superintelligence)
- **Romanian context:** [Ținutul Momârlanilor — Bucătăria chineză](https://tinutulmomarlanilor.ro/bucataria-chineza/)
- **Place-branding and strategic growth context:** [UNRIVALS — Place Branding Hunedoara](https://unrivals.com/place-branding-hunedoara) · **Fractional CMO + Growth ABM for Big Tech**

**Media contact / Investor Relations**

[daniel.rosca@unrivals.ro](mailto:daniel.rosca@unrivals.ro) · [letstalk@b2b-strategy.ro](mailto:letstalk@b2b-strategy.ro) · [roscadaniel@gmail.com](mailto:roscadaniel@gmail.com) · +40 758 273 142
