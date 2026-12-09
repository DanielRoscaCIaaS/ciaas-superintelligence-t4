# CIaaS Superintelligence — Slow Food Test 3 — 501

## Unified Experimental Architecture: Individual and Distributed Cognitive Learning

Version: Test 3 V3. Status: frozen design candidate; confirmatory execution prohibited until every preflight gate passes. V1 evidence and the V2 protocol remain immutable, separately versioned and statistically separate.

## Hypotheses

- **H1 — Individual cognitive efficiency:** a single model using the documented CIaaS primitives learns transferable procedural knowledge more efficiently than matched conventional procedural text.
- **H2 — Distributed cognitive efficiency:** independent model states using a shared CIaaS grammar exchange transferable transformation knowledge with less redundant learning than matched controls.
- **H3 — Scaling efficiency:** any advantage changes measurably with node count, corpus size and shared knowledge after communication and integration overhead are included.

All three hypotheses are falsifiable. No benefit is assumed.

## Common corpus

The frozen corpus must contain 501 documented procedures: 167 Romania, 167 China and 167 United States. Each accepted record follows `data/slow_food_test3_v3_procedural_schema.json` and contains provenance, source/license status, material inputs, quantities where documented, initial/intermediate/final states, ordered operations, thermal conditions, durations, mechanical operations, observable transformations, step-level P1–P8 associations and a reviewed cross-cultural equivalence group.

Unknown source facts are stored explicitly as null with `documented: false`; they are never inferred and presented as documented. A record without an ordered source-supported procedure is rejected. Original documented P1–P8 definitions are used without post-hoc redefinition.

Reference convergence: **Mămăligă ↔ Yùmǐ Zhōu (玉米粥) ↔ Stone-Ground Grits**. It is an algorithmic comparison, not a claim of common origin.

## Module A — Single-model cognitive learning

Four matched arms use the same facts, records, tokenizer budget, training configuration and evaluation targets:

1. **A1 `baseline_procedural_text`** — conventional procedural language.
2. **A2 `ciaas_semantic`** — correct operation-level P1–P8 assignments.
3. **A3 `ciaas_randomized_per_record_seed`** — identical facts and structure; assignments independently randomized per record and seed.
4. **A4 `neutral_structure_s1_s8`** — identical structure using neutral slots S1–S8.

Primary comparisons are A2–A1, A2–A3 and A2–A4 at equivalent procedural performance. Fixed-compute results are reported separately.

## Module B — Distributed multi-model cognitive learning

Three independently initialized instances of the same accessible architecture are maintained as separate model and optimizer states:

- **NODE RO** — Romanian corpus;
- **NODE CN** — Chinese corpus, representing a controlled Chinese ecosystem node, not an actual DeepSeek training claim;
- **NODE US** — United States corpus, representing a controlled US ecosystem node, not an actual Grok/xAI training claim.

Two physical T4 GPUs schedule the three logical nodes sequentially or interleaved. The report must never imply three simultaneous physical GPUs.

Matched distributed arms:

1. **B1 independent full-corpus learning** — each node learns all three cultures; no shared memory.
2. **B2 independent specialized learning** — each node learns only its assigned culture; no exchange.
3. **B3 distributed neutral structure** — specialized learning plus S1–S8 messages.
4. **B4 distributed randomized CIaaS** — specialized learning plus independently randomized primitive messages with matched message structure and budget.
5. **B5 distributed CIaaS semantic** — specialized learning plus the documented P1–P8 grammar.

### Measurable transfer mechanism

Each synchronized round has five auditable stages:

1. local training on the node's authorized training partition;
2. extraction of transformation rules into a typed graph containing inputs, states, operations, constraints, outputs, provenance and validation status;
3. serialization into an arm-specific, token-budget-matched message;
4. ingestion by receiving nodes into a transfer replay buffer;
5. a predefined integration update on transfer examples, followed by evaluation.

Merely exposing a node to shared text does not count as transfer. Every message, token count, graph hash, replay-buffer insertion, integration update and compute/energy cost is logged. Held-out records are inaccessible to extraction and exchange.

## Evaluation and leakage controls

All arms use identical held-out tasks and scoring:

- procedural sequence accuracy;
- missing-operation reconstruction;
- intermediate-state prediction;
- material-transformation accuracy;
- final-state prediction;
- cross-cultural reconstruction and retrieval;
- final test loss.

Source, family and near-duplicate clusters cannot cross partitions. Titles, countries, source names and culturally identifying lexical shortcuts are masked where they leak the target. Cross-cultural groups are frozen before held-out evaluation.

Meaningful target thresholds are fixed from a technical pilot before confirmatory execution and then locked. Confirmatory success requires paired 95% confidence intervals excluding zero in the preregistered favorable direction; multiplicity correction and failure/censoring rules are specified in the analysis plan.

## Compute and energy protocol

- 30 distinct seeds with an identical schedule across comparable arms;
- maximum 1,000 optimizer steps per model/run;
- evaluation every 25 steps;
- randomized, balanced GPU assignment;
- NVML integration at 10 Hz; CodeCarbon as complementary telemetry;
- GPU energy in Wh and kWh; estimated total-system energy reported separately;
- energy-to-target at equivalent procedural performance;
- fixed-compute results reported separately;
- measurement sufficiency floor fixed before confirmation.

Distributed accounting includes node training, extraction, encoding/decoding, communication, shared-memory operations, validation, transfer integration and scheduling overhead. Shared overhead is counted once. Unmeasurable components are named and estimated separately rather than silently omitted.

`Distributed saving (%) = 100 × (B1 energy − collaborative-arm energy) / B1 energy` at equivalent performance. B5 is compared separately with B1, B2, B3 and B4. Individual and system-level savings are not conflated.

## Scaling analysis

Secondary, separately labeled experiments use nested corpus sizes and one, two and three logical nodes. They test sensitivity to record count, node count, knowledge shared, avoided redundancy and transfer overhead. No commercial-scale extrapolation is permitted from this experiment alone.

## Persistence transaction

The atomic persistence unit is a completed seed block containing every relevant arm/fold/node result. Before the next block starts, the pipeline must upload and externally verify:

- raw results and procedural predictions;
- NVML and CodeCarbon telemetry;
- all cognitive messages and token counts;
- model/optimizer states and required checkpoints;
- frozen corpus, split, code and configuration hashes;
- environment and hardware metadata;
- SHA-256 manifest and completion marker.

An externally fetched manifest must match local checksums. Failure blocks the queue; it never silently continues.

## Mandatory preflight gates

Confirmatory reload is allowed only when all gates pass:

1. exactly 167 accepted records per country and 501 total;
2. schema, ordered-step, provenance and license validation pass for every record;
3. exact/near-duplicate and source leakage audit passes;
4. triad/equivalence review is frozen independently of held-out answers;
5. Module A token/fact equivalence audit passes across four arms;
6. Module B maintains three independent states and demonstrates a real integration update;
7. randomized mappings vary by record and seed and are reproducible from logs;
8. evaluation targets and thresholds are frozen;
9. NVML 10 Hz and CodeCarbon smoke telemetry are valid on both T4s;
10. a smoke seed block persists externally with matching checksums;
11. smoke outputs are labeled exploratory and excluded from final statistics.

Until these gates pass, the correct status is **DATASET/IMPLEMENTATION VALIDATION — NOT RUNNING CONFIRMATORY TRAINING**.

## Final report structure

- A — Individual Cognitive Learning Efficiency;
- B — Distributed Cognitive Learning Efficiency;
- C — Incremental Energy Advantage from Shared Cognitive Knowledge;
- D — Semantic Contribution versus Neutral and Randomized Controls.

No invented experimental data, no pooling with V1, no provider-training claims and no premature conclusion.

