# CIaaS Superintelligence — Test 4 / T4
Status: draft protocol; GPU execution not started. Corpus manifest preflight passed. Freeze the final protocol before confirmatory execution.

## Corpus and three-cycle workload
**490 distinct recipe records per cycle × 3 consecutive learning cycles = 1,470 record-cycle instances.** The same 490 source records are reused, not 1,470 unique recipes. Each cycle includes the original 454 training and 36 evaluation records, for 1,362 training and 108 evaluation record-cycle instances across the three cycles. The 2,736 procedural operations per corpus pass correspond to 8,208 operation-cycle instances across three nominal passes. Actual sampled pair exposures and optimizer updates must be logged separately. The existing split is exploratory and permits source overlap; a separate source-disjoint corpus split with locked test set is required for confirmatory inference and genuine corpus scaling.

## Continuous reset-and-relearn
Run three consecutive cycles per seed and arm without ending the GPU session or power trace. Reset weights, optimizer, gradients, RNG and caches between cycles with matched preregistered seed schedules. Record reset time and energy separately; exclude them only from the net learning metric, include them in gross end-to-end metrics. A retention arm preserving shared memory is separate from the reset-and-relearn arm. Require three consecutive prespecified evaluation checkpoints meeting accuracy >=65% and loss <=0.68; retain first-hit and fixed-budget metrics. Freeze maximum updates, censoring and recovery rules before execution.

## Phase A: single-GPU
A1 conventional; A2 CIaaS P1–P8 semantic; A3 independently randomized semantic mapping; A4 neutral. Match seeds, architecture, pair draws, evaluation, input budget and optimizer. Initial design: 30 paired seeds, subject to instrumentation pilot and prespecified power analysis. Cycles are repeated observations, not independent seeds.

## Phase B: physical Shared AI
Use Kaggle and Google Colab on distinct physical GPUs, verify UUIDs and runtime environments, and authorize an authenticated network transport before execution. Three physical nodes may be a separate scaling condition. No simulated single-GPU transfer may be labeled physical distribution.
B0 independent without exchange; B1 naive exchange; B2 exact dedup/cache; B3 semantic selection with cache policy controlled; B4 complete Shared CIaaS; B5 randomized exchange control. Exchange model-derived knowledge (predictions, confidence, embeddings or logits over permitted training anchors), not merely randomly sampled raw pairs. No test leakage. Match local partitions, initialization, training budgets, sharing schedule and hardware conditions; counterbalance platform and execution order where possible. Measure payload, latency, message utility, energy, learning quality, failures and overhead. Calculate expected exact repetition from the actual sampling distribution; distinguish repeated samples from semantic redundancy and wasted energy. Include exact replay controls and ablations.

## Measurement and audit
Continuous NVML power traces per GPU with actual timestamp and cadence; nominal 10 Hz or better where supported. CUDA synchronization at marked phases. Integrate with trapezoidal rule. Log initialization, warmup, learning, reset, message generation, encoding, network, decoding, cache, integration, evaluation and checkpoint phases. Separate net and gross GPU energy/time, measurable host/network costs, and unknown system costs. Sum energy across nodes; wall time is elapsed overlapping duration, not sum of parallel durations. Pilot must establish adequate sampling windows; aim for prior confirmatory 3 Wh floor per block or freeze a justified alternative before outcomes. Repeat complete triplets if needed; no idle padding. Retain all runs including failures. Analyze paired blocks with uncertainty, accounting for cycles and multiplicity.

## Targets
A2 vs A1: independently reproduce prior exploratory 47.31% energy-to-first-threshold result under specified comparators. B4 vs B0 and B1: test net energy advantage at sustained equal threshold. 30%, 50%, 63%+ are engineering targets, not measured outcomes or statistically supported forecasts. Prior 30.85% and 47.31% have different denominators. Do not combine as demonstrated saving. Report negative results and all quality tradeoffs.

## Gates
0. Draft and manifest verification (manifest verified; final freeze pending).
1. CPU/unit tests for reset correctness, leakage, sampling null, message provenance and integration.
2. GPU/transport pilot on authorized runtimes (blocked pending access).
3. Freeze and preregister final protocol and measurement schedule; run with checkpoint/resume.
4. Audit, independent replication and publish raw traces, exact durations, environment, code, provenance and failures.

## Manifest preflight, 2026-12-15
Read from immutable source tag v3.0.1-mvp-opt1, releases/v3-mvp-opt1/features490.json, Git blob cb0abe3231d9285bb5b9402a1fe58f1a26a99459. Parsed and asserted: 490 records, 2,736 procedural steps, 454 training and 36 evaluation. Country code 0: 152 train/12 eval; 1: 152/12; 2: 150/12. No training or GPU energy measurement performed during this check.
