# CIaaS Superintelligence — minimal scientific loop, T4 release candidate

Project context: [CIaaS Superintelligence — Civilizational Infrastructure as a Service for Superintelligence Future](https://europegenesys.com/superintelligence/)

## Exploratory scope

This release is a **small-data exploratory methodology study**. The number 22 is a deliberately fixed pilot unit: 22 ceramic examples per culture, 22 Slow Food records, and 22 linguistic triads. It was chosen to keep the baseline and structured arms inspectable, token-equalized, inexpensive to rerun, and suitable for testing the successive-ablation procedure on a public T4.

The study tests whether the proposed experimental method can encode, compare, measure, reject, and reproduce layer-specific hypotheses. It is not designed to estimate population-level cultural relationships, establish historical contact, validate every semantic equivalence, or support general claims about all civilizations. The small sample increases uncertainty and makes source quality, duplicate control, provenance, and independent replication especially important.

## Frozen experiment

- Runtime: Google Colab, Tesla T4
- Model: `facebook/opt-125m`
- Successive layers: ceramic 22×22 → Slow Food 22 → linguistic triads 22
- Comparison: token-equalized flat baseline vs CIaaS DSL
- Seeds: `42, 137, 314, 2025, 8675309`
- Training: three epochs per arm
- Energy instrumentation: CodeCarbon

Run the complete experiment with:

```bash
pip install -r requirements.txt
python run_multiseed_ablation.py
```

## Frozen outcome

| Layer | Energy saving, mean (95% CI) | Test-loss improvement, mean | Joint passes |
|---|---:|---:|---:|
| Ceramic 22×22 | 7.18% (−5.39%, 19.74%) | −0.0119 | 0/5 |
| Slow Food 22 | 24.46% (5.27%, 43.65%) | +0.3959 | 5/5 |
| Linguistic triads 22 | 21.75% (0.94%, 42.55%) | +0.8043 | 4/5 |

This is internal multi-seed evidence, not independent validation. It does not support a universal efficiency claim or a 96% saving. Short-run energy measurements have high variance. Ceramic failed the current criterion; Slow Food passed consistently; linguistic encoding improved loss consistently but had one unfavorable energy seed.

## Files reviewers should inspect first

- `outputs/multiseed_ablation/all_seed_results.csv`
- `outputs/multiseed_ablation/aggregate_statistics.csv`
- `outputs/multiseed_ablation/manifest.json`
- `outputs/t4_run_2026-12-03/SCIENTIFIC_STATUS.md`
- `run_multiseed_ablation.py`
- `run_successive_ablation.py`
- `CIaaS_T4_Colab.ipynb`
- dataset cards, evidence registers, and attribution records

## Open evidence gates

Oracle Bone catalog IDs, exact Romanian lexical/Vinereanu references, and provisional Slow Food equivalences must be closed before making stronger domain claims. Independent reproduction must use a clean public T4 runtime and the frozen release.
