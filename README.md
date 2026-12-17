# CIaaS T4 Transfer Benchmark

## Test 4 — Optimization 2 · 54.23% gross GPU-energy reduction

Recovered original Colab and Kaggle measurements on two physical Tesla T4 nodes (two orders per node, three reset seeds, nine arms). Baseline **0.279562819 Wh → share3 0.127959077 Wh (54.23% less gross GPU energy)**; observed final accuracy **71.72% → 72.29%**; local updates **1,000 → 350 (−65%)**. The matched no-exchange control skip3 saved **54.07%**; the incremental gross contrast is **0.16 percentage points**, not a separately validated Shared AI effect. At the joint sustained threshold, share3 saves 41.67% versus B0 but consumes 26.18% more GPU energy than skip3. This exploratory pair-ranking GPU pilot is distinct from Optimization 1, the frozen Test 3 confirmatory protocol, and [T5 SkyMap](https://github.com/DanielRoscaCIaaS/ciaas-t5-skymap). No whole-system or independent validation claim.

[Evidence register and primary notebook links](test4/opt2/README.md) · [Original Colab POOL4/RATIO4 output and notebook SHA-256](test4/opt2/evidence/colab-pool4-ratio4.json) · [Recomputed JSON](test4/opt2/summary.json) · [Recompute script](test4/opt2/recompute.py)

## New release · CIaaS V3 MVP + Optimization 1

**47.31% lower GPU energy to first common threshold** on one T4 across 128 paired seeds, measured in eight blocks per arm. At 1,000 steps the original difference was 5.14%. Distributed B5 consumed 52.74% more. Emissions are scenario estimates. This exploratory release is separate from the confirmatory protocol below.

[Results, limitations, contacts and replication](releases/v3-mvp-opt1/README.md) · [Download ZIP](releases/v3-mvp-opt1/CIaaS-Opt1.zip) · [SHA-256](releases/v3-mvp-opt1/CIaaS-Opt1.zip.sha256) · [Read-only Colab](https://colab.research.google.com/github/DanielRoscaCIaaS/ciaas-superintelligence-t4/blob/v3.0.1-mvp-opt1/releases/v3-mvp-opt1/CIaaS.ipynb)

## Project context and contact

An AI research project within Place Branding Hunedoara and the Just Transition of the Jiu Valley — The Land of the Momârlani. Strategic growth context: UNRIVALS — Fractional CMO + Growth ABM for Big Tech.

- **English methodology:** [Europe Genesys — Superintelligence](https://europegenesys.com/superintelligence)
- **Romanian context:** [Ținutul Momârlanilor — Bucătăria chineză](https://tinutulmomarlanilor.ro/bucataria-chineza/)
- **Place-branding and strategic growth context:** [UNRIVALS — Place Branding Hunedoara](https://unrivals.com/place-branding-hunedoara) · **Fractional CMO + Growth ABM for Big Tech**

**Media contact / Investor Relations**

[daniel.rosca@unrivals.ro](mailto:daniel.rosca@unrivals.ro) · [letstalk@b2b-strategy.ro](mailto:letstalk@b2b-strategy.ro) · [roscadaniel@gmail.com](mailto:roscadaniel@gmail.com) · +40 758 273 142

## Test 3 — Slow Food confirmatory protocol (501 records, 30 seeds)

Test 3 is frozen as a Romania–China–USA comparison with exactly 167 distinct
historical recipe records per country. It does not inflate the earlier 22 pairs
through paraphrases. Every record retains source and license metadata, and the
three arms contain the same facts with post-tokenization length matching:

1. flat baseline;
2. correct CIaaS semantic structure;
3. label-scrambled CIaaS control.

The primary endpoint is NVML Wh to the first validation checkpoint at
`eval_loss <= 4.5`; held-out test loss is evaluated separately. Thirty fixed
seeds are divided into three shards of ten, with arm order randomized within
each seed. Runs below 3 Wh are flagged as measurement-insufficient.

Energy is reported in **Wh (watt-hours)**, not W/h. Instantaneous GPU power is
sampled in W; integrating those samples over time produces NVML Wh. CodeCarbon's
raw kWh value is retained for audit and also exported as `codecarbon_energy_wh`.
Paired semantic-vs-baseline and semantic-vs-scrambled savings are published in
Wh, percent and 95% confidence intervals.

- Frozen protocol: [TEST3_SLOW_FOOD_PROTOCOL.md](TEST3_SLOW_FOOD_PROTOCOL.md)
- Dataset manifest and source hashes: [data/slow_food_test3_manifest_v1.json](data/slow_food_test3_manifest_v1.json)
- Confirmatory runner: `slow_food_test3_confirmatory.py`

Run one shard on each distinct T4:

```bash
python slow_food_test3_confirmatory.py --shard 0 --output-root /persistent/CIaaS_Test3
python slow_food_test3_confirmatory.py --shard 1 --output-root /persistent/CIaaS_Test3
python slow_food_test3_confirmatory.py --shard 2 --output-root /persistent/CIaaS_Test3
python aggregate_slow_food_test3.py --output-root /persistent/CIaaS_Test3
```

In Colab, mount Google Drive and use
`--output-root /content/drive/MyDrive/CIaaS_Test3`. Completed arms are detected
from their metadata and skipped after a reconnect, so a runtime expiration no
longer erases or repeats finished work. The aggregator refuses publication
unless all 90 runs, all 30 seeds, all three arms and at least three distinct T4
GPU UUIDs are present.

Do not describe the result as confirmed until all three hardware shards and an
untouched external replication are published. Repository publication alone is
not independent replication.

## Test 2 — Star Maps (22 records, five seeds)

The Star Maps ablation compares exact post-tokenization length-matched `baseline_flat`, `ciaas_dsl`, and `scrambled_prior` arms on a Tesla T4. It reports energy in both Wh and kWh and includes steps-to-target curves. The structured arm improved test loss against both controls; the energy confidence intervals crossed zero, so this exploratory run does **not** establish an energy-saving claim.

- Method and interpretation: [BLOG_STAR_MAPS_TEST_2_EN.md](BLOG_STAR_MAPS_TEST_2_EN.md)
- Aggregate measurements: [outputs/star_maps_test_2/aggregate_statistics.csv](outputs/star_maps_test_2/aggregate_statistics.csv)
- Paired contrasts: [outputs/star_maps_test_2/paired_contrasts_summary.csv](outputs/star_maps_test_2/paired_contrasts_summary.csv)
- Rebuild the 22-record source-tracked corpus: `python build_star_maps_dataset.py`
- Run all five seeds: `python run_star_maps_multiseed.py`

## Successive controlled ablation

The minimal loop runs the same paired comparison successively across the ceramic, Slow Food and linguistic layers:

```bash
python run_successive_ablation.py --smoke
python run_successive_ablation.py
```

Each layer restarts both arms from the same pretrained checkpoint and seed, equalizes token exposure pair by pair and records energy plus held-out loss. The smoke command validates the pipeline only. A single run, even if favorable, is not independent replication and cannot substantiate the published 96% figure.

Official experiment name: **CIaaS Superintelligence — Civilizational
Infrastructure as a Service for Superintelligence Future**.

> The ceramic pilot is balanced at 22 Cucuteni and 22 Yangshao records, with
> identical 16/3/3 splits. Visual annotations remain provisional pending
> archaeological expert review.

This benchmark tests a precise question: does a QLoRA adapter that starts with
ceramic structural primitives adapt to later CIaaS maps with better loss and/or
lower measured energy than independent adapters trained from the same OPT-125m
checkpoint?

## The map path

`ceramics → core CIaaS → language (Navajo + Oracle Bones + Vinereanu) → Slow Food → cosmic`

The order is explicit and editable in `config.yaml`. `maps.yaml` is the registry
for adding further CIaaS maps without changing the experimental design.

## Experimental arms

1. **Baseline independent** — a fresh OPT-125m + QLoRA adapter for every map.
2. **CIaaS curriculum** — one adapter trained cumulatively, beginning with
   ceramics and continuing through every map.

Both arms use the same model, quantization, LoRA configuration, map data,
epochs, batch size and seed. CodeCarbon records total tracked system energy for
each map. The benchmark reports loss, perplexity, steps, elapsed time and Wh.

The included `data/ciaas_maps_v0.jsonl` is a structured transcription of the
user-supplied conceptual maps. It verifies the pipeline only and **cannot support
efficiency, linguistic, cultural, archaeological or AGI claims**. Study mode
requires every row to be independently sourced and marked `open_verified`.

## Slow Food 22 — Romania–China–USA v2

- Active registry: `data/slow_food_pairs_22_ro_cn_us_v2.csv`
- Evidence register: `data/slow_food_evidence_ro_cn_us_v2.csv`
- Neutral paired arm: `data/slow_food_baseline_22_v2.jsonl`
- CIaaS paired arm: `data/slow_food_ciaas_22_v2.jsonl`
- Deterministic builder: `tools/build_slow_food_paired_dataset.ps1`
- Fixed composition: 14 Romania–China comparisons and 8 Romania–USA comparisons
- Fixed split per arm: 16 train / 3 evaluation / 3 held-out test

The earlier international Slow Food registry is archived research history and
is not an active benchmark input. Current Slow Food records retain provisional
source status until the final provenance, rights and leakage audit is complete.

## Run on Google Colab T4

The simplest route is to open `CIaaS_T4_Colab.ipynb`, select **T4 GPU**, and
upload `ciaas-t4-benchmark.zip` when prompted. T4 availability is subject to
Colab capacity and account limits; do not silently substitute another GPU in a
controlled comparison.

For a manual run:

1. Create a Colab runtime and select **T4 GPU**.
2. Upload this directory or clone its public repository.
3. Run:

```bash
pip install -r requirements.txt
python run_benchmark.py --mode smoke --data data/ciaas_maps_v0.jsonl
```

For the paired, token-equalized ceramic pilot:

```bash
python paired_ceramic_benchmark.py
```

For the scoped Slow Food 22 paired pilot (pipeline mode until final provenance
status becomes `open_verified`):

```bash
python paired_slow_food_benchmark.py --allow-provisional
```

The paired script tokenizes both representations with the OPT-125m tokenizer
and truncates every baseline/CIaaS pair to the same usable token length. It
writes `token_equalization_audit.csv` before training.

For a real study, replace the smoke corpus with a versioned JSONL file backed by
open, licensed sources and run:

```bash
python run_benchmark.py --mode study --data data/ciaas_open_v1.jsonl
```

Each JSONL row must contain `map`, `split`, `text`, `evidence_status` and source
metadata. Every map needs train and evaluation rows. Do not mix near-duplicate
artifacts or descriptions between splits. Source, license and claim status remain
mandatory metadata; diplomatic outreach is outside benchmark scope.

## What would count as evidence

Do not compare raw Wh alone. A curriculum advantage exists only if it reaches
comparable or better held-out performance with less energy, fewer examples or
fewer optimization steps. Run at least five seeds, publish all runs (including
failures), and report mean, standard deviation, GPU energy and total tracked
system energy separately.

This scaffold currently measures CodeCarbon total energy. For a public study,
also capture GPU-only energy from NVML and freeze the Colab image/package
versions. An independent third party must rerun the released protocol before the
result may be called independently replicated.

