# Test 3 preregistration — Slow Food (Romania–China–USA)

Status: frozen before confirmatory training. The 22 Slow Food pairs are context only and are not multiplied into pseudo-independent samples.

## Corpus

501 distinct historical recipe records: 167 Romania, 167 China, 167 United States. Only title and ingredients are modeled because these are the fields shared by all three sources. The country-stratified split is 399 train, 51 validation and 51 held-out test; a source record occurs in one split only. Provenance and license are retained per row.

Romania uses the 167 Kogalniceanu/Negruzzi records in `foodheritage`. China uses 167 of 181 public-domain records from *The Chinese Kitchen*. USA uses 167 public-domain records from *Ye Old American Recipe Book*. Selection is deterministic by record ID.

## Three paired arms

1. `baseline`: ordinary flat prose.
2. `ciaas_semantic`: correct P1–P8 field semantics.
3. `ciaas_scrambled`: identical facts and structure with a fixed, wrong permutation of P1–P8 labels.

For every source record, all arms are tokenized with the same frozen OPT tokenizer and truncated to the shortest of the three lengths. The released audit must show exact token-count equality for every triplet and split.

## Confirmatory design

- 30 fixed seeds.
- Arm order is independently shuffled from each seed and recorded.
- Runs are assigned in three shards of ten seeds, intended for three distinct NVIDIA T4 devices.
- Primary target: first validation checkpoint with `eval_loss <= 4.5`.
- Primary success requires paired `ciaas_semantic < ciaas_scrambled` for both held-out test loss and NVML Wh-to-target, with paired 95% confidence intervals excluding zero in the favorable direction.
- Failure to reach target is right-censored and reported; it is never dropped or replaced.
- Each run continues to the target or 1,000 optimizer steps. A run below 3 Wh is flagged as measurement-insufficient and cannot support an energy claim.

## Measurements and disclosure

NVML power is integrated at 10 Hz. CodeCarbon remains a secondary independent log. At every validation checkpoint, cumulative Wh, elapsed time and loss are recorded. The release includes GPU UUID/name, driver, CUDA, PyTorch, Transformers, PEFT, bitsandbytes, CodeCarbon, command line, seed, randomized order and raw logs.

## Publication boundary

One machine or one account does not satisfy the three-T4 or independent-replication requirements. The repository and notebook may be published first, but the result is confirmatory only after all three hardware shards and an untouched external replication have been deposited. A versioned GitHub release is archived to Zenodo only after the immutable corpus, preregistration and executable notebook are frozen.
