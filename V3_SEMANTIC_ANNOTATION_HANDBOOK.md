# Test 3 V3 — Semantic annotation handbook

Status: frozen annotation instructions. These rules do not change the original P1–P8 definitions and do not authorize invented facts.

## Independent workflow

Each record is annotated independently by Annotator A and Annotator B. Neither sees the other's labels before submission. Disagreements are resolved by an adjudicator with access to the source evidence and both submissions. Automated fields in the annotation queue are suggestions only.

For every record, annotators must identify material inputs, documented quantities, initial state, ordered operations, intermediate states, observable transformations, final state, functional family and an equivalence group. For every step they must copy the supporting source span and select only primitives directly supported by that operation.

Use `null` plus `documented: false` when a quantity, duration, temperature, state or transformation is not documented. Do not infer a modern temperature from words such as “hot”, “slow fire” or “moderate oven”. Preserve those phrases as qualitative thermal conditions.

## Frozen primitive definitions

- **P1 — Symbolic repetition / rhythm:** a repeated unit or iterative operation whose repetition is procedurally meaningful.
- **P2 — Ritual renewal cycle / temporal recurrence:** waiting, resting, recurring or cyclic action in which time or return is part of the transformation.
- **P3 — Cooperative scale / aggregation:** combining distinct materials or units into a coordinated whole.
- **P4 — Low-violence equilibrium / constraint:** controlled balance, stable condition, non-destructive regulation or explicit boundary condition.
- **P5 — Figurine-based symbolism / embodied form:** deliberate shaping, configuration or form that carries functional meaning.
- **P6 — Geometric continuity / transition:** an explicit state or form transition from input to output.
- **P7 — Abundance / exchange:** transfer, allocation, resource flow or exchange among components or stages.
- **P8 — Cyclical rebuilding / regeneration:** preservation, fermentation, reconstitution, renewal or a return/rebuild cycle.

The labels are multi-select. P6 is not automatically assigned to every sentence: a step must document an actual transition. P1 requires meaningful iteration, not merely several ingredients. P2 requires time/recurrence, not narrative order alone. P3 requires aggregation. P4 requires a documented constraint or equilibrium. P5 requires deliberate form. P7 requires transfer/resource flow. P8 requires preservation, regeneration or rebuilding.

## State and transformation rules

An initial, intermediate or final state describes observable material condition, not an interpretation of cultural meaning. Valid examples include “dry cornmeal”, “meal dispersed in boiling salted water”, “thickened cohesive porridge” and “cooled molded mass”.

An observable transformation must be supported by the source: thickening, browning, softening, emulsifying, drying, fermenting, dissolving, separating, absorbing, setting or changing shape. If the source gives no observable result, record null.

## Quantity and thermal rules

- Preserve original quantity and unit verbatim; normalized values are additional fields, never replacements.
- “To taste”, “as needed” and similar phrases are documented qualitative quantities.
- Do not calculate missing ratios.
- Preserve “boiling”, “gentle fire”, “moderate oven”, “cold” and similar source terms.
- Numeric temperature is allowed only when the source provides it.

## Equivalence groups

Equivalence means a comparable material-transformation function, not shared origin or identical recipe. A group requires documented overlap in input class, principal operations, state trajectory and functional output. Cultural differences remain explicit.

The Mămăligă–Yùmǐ Zhōu–Stone-Ground Grits convergence remains a calibration hypothesis until all three source records pass the same evidence standard. It must not be forced into the frozen corpus.

## Adjudication and agreement

Report agreement separately for primitive labels, operation boundaries, state labels and equivalence groups. Use per-primitive Cohen's kappa and macro/micro F1 for multi-label P1–P8 agreement; use exact agreement plus span overlap for step boundaries; report raw agreement for nullable factual fields. Low-agreement primitives trigger handbook clarification and re-annotation before corpus freeze, never post-hoc relabeling after model results are seen.

## Prohibited shortcuts

- no copying automated suggestions as reviewed labels without checking the source;
- no country/name-based equivalence assignment;
- no use of held-out model performance to revise annotations;
- no modernized quantities or temperatures presented as historical facts;
- no claim that DeepSeek, Grok or any external provider performed annotation or training without verifiable participation.

