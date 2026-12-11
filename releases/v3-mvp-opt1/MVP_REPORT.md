# CIaaS V3 · Exploratory MVP · 11 December 2026

[Colab notebook and embedded evidence](https://colab.research.google.com/github/DanielRoscaCIaaS/ciaas-superintelligence-t4/blob/v3.0.1-mvp-opt1/releases/v3-mvp-opt1/CIaaS.ipynb)

The three paired seeds (41–43) give no reliable evidence of energy savings at equivalent performance. All 18 runs finished. The measured GPU windows sum to 0.587592 Wh. Local preparation, model setup, feature generation, warm-up, checkpoint writes, host CPU and physical network energy are outside that total.

|Arm|Mean GPU Wh|Final order accuracy|Pairwise logistic loss|Approx. Wh to first threshold|
|---|---:|---:|---:|---:|
|A1 text|0.018164|71.41%|0.6258|0.0008724|
|A2 semantic|0.017230|72.29%|0.5799|0.0003948|
|A3 shuffled|0.017040|72.22%|0.6381|0.0009981|
|A4 neutral|0.016480|71.59%|0.6211|0.0008058|
|B1 independent|0.050229|73.10%|0.5703|0.0012905|
|B5 collaborative|0.076721|63.67%|1.7794|0.0029958|

At 1,000 steps per model the ratio of mean energy gives 5.14% lower A2 than A1. Paired mean difference A1 minus A2 is 0.000934 Wh with exploratory Student 95% interval [−0.000392, 0.002260] Wh, df 2. A2 used 1.12% more than A3 and 4.56% more than A4. B5 used 52.74% more than B1 and scored 9.44 percentage points lower. B1 minus B5 interval [−0.033906, −0.019077] Wh. These intervals describe seed variability only.

First checkpoint at ≥65% accuracy and loss ≤0.68, sampled every 25 steps. Some crossings occurred in less than a single nominal 100 ms NVML polling period. Endpoint estimates are descriptive only. No sustained equivalence or reliable saving at target was established. Thirty and fifty percent remain unconfirmed targets.

## Scope and reproducibility

490 candidates, 2,736 steps. Nine V3 holdouts and two non-food items isolated. Training RO/CN/US 152/152/150 sampled with equal country probability for A and B1. Evaluation 12 per country, averaged by recipe. MVP partitions keep the recorded similarity components, identical steps and explicitly linked dependencies together. Sources can overlap. The original V3 requires source isolation. Family heuristics cannot certify every relationship. Screening keywords are candidate evidence only. No whole-dish equivalence claims enter the model. The second internal reading retained 13 provisional positives. 67 other provisional and 25 unresolved slots were masked. This is not independent validation.

One Colab T4, feedforward pairwise ranking on hashed byte bigrams and eight categorical slots. 274,492 byte-plus-slot units per corpus pass per arm, fixed vector widths. IDs and routing fields stay outside model features. Native language remains visible. A1 and A4 use different constant slot codes. Three logical nodes run sequentially on one GPU. B5 replaces every fourth update with remote ordered primitive pairs serialized locally. GPU windows include validation, waiting and replay. No separate physical nodes or full V3 B2–B4 graph study. Repeated evaluation uses the same 36 recipes. No independent final test.

[Public evidence and reproduction guide](README.md) · Public edition uses numerical features. The original source-text package remains private.

## Project context and contact

An AI research project within Place Branding Hunedoara and the Just Transition of the Jiu Valley — The Land of the Momârlani. Strategic growth context: UNRIVALS — Fractional CMO + Growth ABM for Big Tech.

- **English methodology:** [Europe Genesys — Superintelligence](https://europegenesys.com/superintelligence)
- **Romanian context:** [Ținutul Momârlanilor — Bucătăria chineză](https://tinutulmomarlanilor.ro/bucataria-chineza/)
- **Place-branding and strategic growth context:** [UNRIVALS — Place Branding Hunedoara](https://unrivals.com/place-branding-hunedoara) · **Fractional CMO + Growth ABM for Big Tech**

**Media contact / Investor Relations**

[daniel.rosca@unrivals.ro](mailto:daniel.rosca@unrivals.ro) · [letstalk@b2b-strategy.ro](mailto:letstalk@b2b-strategy.ro) · [roscadaniel@gmail.com](mailto:roscadaniel@gmail.com) · +40 758 273 142
