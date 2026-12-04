# CIaaS T4 successive ablation — five-seed status

Run date: 2026-12-03  
Runtime: Google Colab, Tesla T4  
Model: `facebook/opt-125m`  
Seeds: 42, 137, 314, 2025, 8675309  
Order: ceramic 22×22 → Slow Food 22 → linguistic triads 22  
Arms: token-equalized flat baseline vs CIaaS DSL; three epochs per arm

## Result

The five-seed experiment does **not** support a universal CIaaS efficiency claim.

| Layer | Mean energy saving | 95% CI | Mean test-loss improvement | Joint pass rate | Conclusion |
|---|---:|---:|---:|---:|---|
| Ceramic 22×22 | 7.18% | −5.39% to 19.74% | −0.0119 | 0/5 | Failed |
| Slow Food 22 | 24.46% | 5.27% to 43.65% | +0.3959 | 5/5 | Passed this internal test |
| Linguistic triads 22 | 21.75% | 0.94% to 42.55% | +0.8043 | 4/5 | Promising, not directionally consistent |

Ceramic failed because test loss was slightly worse on average and the energy interval crosses zero. Slow Food was the only layer to pass the joint criterion in every seed. Linguistics improved loss in every seed, but one seed used more energy, so it did not meet the all-seed consistency rule.

## What this establishes

The pipeline can run a successive paired ablation on a T4, preserve unfavorable results, and distinguish layer-specific outcomes. It provides reproducible internal evidence for the frozen inputs and code.

## What this does not prove

It does not prove a 96% saving, universal superiority, independent validation, or a Superintelligence claim. The sample is deliberately small, CodeCarbon estimates are noisy at these short runtimes, and some source records remain provisional.

## Remaining release gates

1. Publish the frozen code, data tables, per-seed outputs, configuration, and notebook.
2. Close primary-source gates for Oracle Bone catalog IDs, Romanian lexical entries, Vinereanu page references, and provisional Slow Food equivalences.
3. Repeat from a clean public T4 runtime using the frozen release.
4. Obtain an independent reproduction by a person who did not prepare the dataset or code.

The scientifically defensible wording is: **“A five-seed internal T4 ablation found consistent gains for the Slow Food layer, mixed energy consistency for the linguistic layer, and no support for the ceramic layer under the current encoding.”**
