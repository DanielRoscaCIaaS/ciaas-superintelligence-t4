# CIaaS Superintelligence — Test 2: Can Structured Star Maps Beat Flat Text?

This second exploratory benchmark continues the methodology introduced in [CIaaS Superintelligence](https://europegenesys.com/superintelligence/). It does not claim that Orion, Cassiopeia and the Azure Dragon are the same system, nor that cultural narratives are interchangeable. It asks a narrower, testable question: when the same public astronomical facts are encoded as a structured grammar, does a small language model learn them more efficiently than from flat text or from an equally long but semantically scrambled grammar?

## The 22-record Star Maps corpus

The small methodology corpus contains 22 records: eight for Orion, seven for Cassiopeia and seven for the Azure Dragon. The statements are conservative and source-tracked to public institutional references from the International Astronomical Union, NASA, the Hong Kong Space Museum and the National Astronomical Observatories of China. The dataset distinguishes official constellation regions, observer-dependent two-dimensional projections, Chinese asterisms and historical sky-organization systems. It does not infer a direct historical relationship between them.

This is an exploratory method test, not a population-scale dataset and not independent replication.

## Three controlled arms

Every record was rendered in three forms:

1. `baseline_flat`: an ordinary prose observation;
2. `ciaas_dsl`: the same fact encoded with the proposed CIaaS primitives and an explicit projection-not-identity rule;
3. `scrambled_prior`: the same structured template, but with primitive labels systematically permuted.

The OPT-125m tokenizer was applied before training. For each corresponding record, all three arms were truncated to the same minimum token count. The comparison therefore controls token length after tokenization, not merely character or word count.

## Hardware and measurement

The benchmark used OPT-125m with 4-bit QLoRA on a public Google Colab Tesla T4. Five fixed seeds were run: 42, 137, 314, 2025 and 8675309. CodeCarbon recorded energy for every arm. Energy is reported explicitly in both Wh and kWh; the correct unit is kWh, not kW/h. Training loss was logged at every step to produce steps-to-target curves.

## Result

Across five seeds, mean test loss was 5.400704 for flat text, 4.265458 for the CIaaS grammar and 4.373744 for the scrambled grammar. The structured CIaaS arm improved test loss against flat text by 1.135245 (95% CI 1.127034 to 1.143457) and against the scrambled control by 0.108285 (95% CI 0.104929 to 0.111642).

Mean measured energy was 0.019753 Wh (0.000019753 kWh) for flat text, 0.014509 Wh (0.000014509 kWh) for CIaaS and 0.015766 Wh (0.000015766 kWh) for the scrambled control.

Against flat text, CIaaS showed a mean energy reduction of 22.786%, but the 95% confidence interval crossed zero (-1.803% to 47.376%). Against the scrambled control, the mean reduction was 6.130%, with an even wider interval (-15.130% to 27.390%) and joint energy-plus-loss success in only two of five seeds.

The honest conclusion is therefore split:

- The learning-quality signal is strong and directionally consistent: meaningful primitive assignment outperformed both flat text and the scrambled-prior control on test loss.
- The energy signal is not yet statistically stable. Runtime-scale measurements in hundredths of a Wh are noisy, and five seeds do not establish an energy-saving claim.

## Steps to target

Flat text reached training loss 5.5 only after five to seven logged steps and never reached 5.0. CIaaS reached 5.5 after one or two steps in every seed and reached 5.0 after two to five steps. This supports a faster-convergence observation on this small corpus, while remaining distinct from a proven infrastructure-scale energy reduction.

## What this test closes — and what remains open

Test 2 closes three methodological gaps raised after the first experiment: exact post-tokenization length matching, a scrambled-prior control and steps-to-target curves. It also makes Wh and kWh explicit in the public results.

It does not close the larger scientific loop. The next replication should use a larger openly licensed corpus, repeated runs on independently controlled T4 hardware, randomized arm order, a longer measurement window and a preregistered primary endpoint. The present result is evidence that structured meaning improved learning on this 22-record Star Maps task. It is not proof of superintelligence, universal grammar or infrastructure-scale energy savings.

