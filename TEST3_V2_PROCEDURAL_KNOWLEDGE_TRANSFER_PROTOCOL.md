# CIaaS Superintelligence — Slow Food Test 3 — 501

## TEST 3 V2 — PROCEDURAL KNOWLEDGE TRANSFER

Status: protocol revision. V1 is preserved as a separate exploratory experiment and is not overwritten or pooled with V2.

## Primary hypothesis

Structured CIaaS cognitive primitives enable AI to learn transferable procedural knowledge rather than memorize textual descriptions, ingredient combinations, recipe names, countries, source metadata or repetitive labels.

The model must learn a transformation algorithm that can transfer across culturally comparable preparations. The initial reference convergence is:

- Romania: Mămăligă
- China: Yùmǐ Zhōu (玉米粥)
- United States: Stone-Ground Grits

This triad is a methodological anchor, not evidence of common origin or direct historical transmission.

## Corpus and acceptance rule

The target corpus contains exactly 501 documented procedural records: 167 Romania, 167 China and 167 United States. A record is admissible only when its source supports an ordered preparation procedure. Ingredient-only records from V1 are not automatically admissible.

Every record must contain:

1. preparation name;
2. country and cultural provenance;
3. source reference and stable record identifier;
4. source/license status;
5. material inputs;
6. ingredient quantities where documented (unknown values remain null; they are never invented);
7. initial material state;
8. ordered procedural operations;
9. temperature or documented thermal condition per applicable step;
10. duration per applicable step;
11. mechanical operations per applicable step;
12. final material state;
13. functional family and, when supported, cross-cultural convergence group;
14. evidence notes distinguishing source text, normalized extraction and researcher annotation.

No synthetic recipe may be counted among the 501 documented records. Automated extraction is allowed, but every accepted record must retain a source pointer and pass schema and provenance validation.

## Procedural representation

Each procedure is represented as an ordered state-transition graph. A step contains an input state, operation, parameters, output state and evidence pointer. CIaaS primitives annotate transformations rather than repeat a fixed template:

- P1 repetition / iterative action;
- P2 temporal cycle / waiting / recurrence;
- P3 cooperative aggregation / combining components;
- P4 constraint / equilibrium / controlled condition;
- P5 form / embodied configuration;
- P6 state transition;
- P7 exchange / transfer / resource flow;
- P8 regeneration / preservation / return cycle.

## Experimental arms

All arms use the same accepted records, train/evaluation examples, tokenizer, token budget and targets.

1. `baseline_procedure`: normalized procedural language without CIaaS labels.
2. `ciaas_semantic`: the same procedure with correct step-level primitive annotations.
3. `ciaas_scrambled_per_record`: identical tokens and graph structure, but primitive labels are independently permuted for every record and seed. No fixed corpus-wide cipher is permitted.
4. `anonymous_structure_control`: identical graph and slots labeled S1–S8, testing structure without CIaaS semantics.

Token equality is enforced after tokenization by deterministic padding/truncation rules declared before training. Country, title, source name and culturally identifying lexical cues are masked in the transfer target where they would leak the answer.

## Transfer evaluation

The primary evaluation is leave-one-country-out transfer. For each fold, the model trains on two countries and is tested on the third. Splits are grouped by procedural family and source, preventing variants of the same preparation or source passage from crossing train/test boundaries.

Primary tasks:

- predict the next valid operation from the current material state;
- reconstruct a missing middle step;
- order shuffled procedural steps;
- predict the final material state;
- select the valid procedure under ingredient, time and thermal constraints;
- retrieve a culturally different procedure with the same transformation function.

The primary endpoint is held-out procedural accuracy at matched compute. A secondary endpoint is NVML-integrated Wh required to reach a preregistered target accuracy/loss. A semantics claim requires `ciaas_semantic` to outperform both `ciaas_scrambled_per_record` and `anonymous_structure_control` with paired 95% confidence intervals excluding zero. Energy is reported in Wh and kWh; runs below the preregistered measurement floor are flagged as insufficient.

## Leakage and falsification controls

- exact and near-duplicate procedures are clustered before splitting;
- titles, countries and source identifiers are removed from model inputs for transfer tasks;
- quantities and steps are not generated when absent from the source;
- the scrambled permutation changes per record and seed;
- convergence groups are assigned without using held-out answers;
- an ingredient-only model is reported as a negative control;
- performance is reported separately for Romania, China and the United States;
- V1 evidence is never relabeled as V2 evidence.

## Reproducibility and persistence

The release must include the frozen schema, accepted/rejected record ledger, source and license ledger, extraction code, validation report, split manifest, hashes, seeds, environment lock, raw NVML/CodeCarbon telemetry, checkpoints and per-run logs. Every completed seed/fold/arm unit is uploaded to persistent storage and verified from outside the active compute session before the next unit begins.

The 501-record corpus is frozen before confirmatory training. Pilot runs used to debug the pipeline are labeled exploratory and excluded from confirmatory inference.

