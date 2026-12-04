# Slow Food 22 — Romania–China–USA Dataset Card v2

## Status

**Paired corpus constructed; source validation provisional; not yet a public scientific release.**

The active corpus contains 22 Romanian food nodes paired with 14 Chinese and 8
United States comparison nodes. Other countries are excluded from this layer.
Each pair has a bounded functional claim and at least one accepted external
evidence path. A pair does not establish identity, common origin or direct
cultural contact.

## Experimental arms

The same 22 records are represented twice:

- `data/slow_food_baseline_22_v2.jsonl`: neutral prose;
- `data/slow_food_ciaas_22_v2.jsonl`: CIaaS DSL.

The arms share IDs, nodes, countries, claim labels and splits. The paired T4
runner truncates each baseline/CIaaS pair to the same token count before
training. This prevents a longer representation from receiving more training
tokens merely because of formatting.

## Splits

| Split | Records per arm |
|---|---:|
| Train | 16 |
| Evaluation | 3 |
| Held-out test | 3 |

The dataset is too small to support broad cultural or efficiency conclusions.
It is a controlled pilot for pipeline behavior and paired representation tests.

## Evidence and claim policy

- Evidence is recorded in `data/slow_food_evidence_ro_cn_us_v2.csv`.
- The active design registry is `data/slow_food_pairs_22_ro_cn_us_v2.csv`.
- Every claim includes a critical difference.
- CIaaS rows encode `identity=false` and `common_origin=not_inferred`.
- United States extension recipes used for SF-21 and SF-22 are modern technical
  comparators, not ancestral or universal equivalents.
- `provisionally_verified_sources` is not equivalent to `open_verified`.

## Known limitations

1. Several sources document the comparison node more strongly than the
   Romanian household node or vice versa.
2. Recipe variants within a named tradition may be wider than one benchmark row
   can represent.
3. English paraphrases can introduce translation and terminology bias.
4. Process-family overlap across records is intentional for representation
   learning but limits claims of independent held-out cultural generalization.
5. No culinary historian, food microbiologist or ethnographer has independently
   signed off on all 22 records.
6. Energy measurement on one Colab T4 run is not an independent replication.

## Reproducibility

Regenerate both arms:

```powershell
./tools/build_slow_food_paired_dataset.ps1
```

Run the local structural audit:

```powershell
./tools/audit_slow_food_dataset.ps1
```

After the final source and rights audit, run on an NVIDIA T4:

```bash
python paired_slow_food_benchmark.py
```

For a non-claiming pipeline run while evidence remains provisional:

```bash
python paired_slow_food_benchmark.py --allow-provisional
```

Results must report both held-out performance and energy. Raw Wh alone is not
evidence that one representation is more efficient.
