# CIaaS Experiment Decision Log

This document records the material decisions made during the working discussion.
It is a concise audit trail, not a verbatim transcript.

## Initial technical claim review

- The reported `0.04 Wh` was identified as approximately GPU-only energy
  (`0.036 Wh`) from the earlier log, while CodeCarbon reported approximately
  `0.091 Wh` for the tracked system total.
- The existing six-step run was classified as pipeline validation, not evidence
  of a 96% or 10× efficiency improvement.
- Independent replication was distinguished from self-publishing a Colab run.

## Benchmark architecture

- The experiment was expanded from a ceramic-only demonstration into a transfer
  path across CIaaS maps.
- Current path: ceramics → core CIaaS → language → Slow Food → cosmic.
- The language layer contains separate Navajo, Shang oracle-bone and Mihai
  Vinereanu subcorpora. A shared evidence schema does not imply linguistic
  kinship.
- Embassy, diplomatic outreach and governance-map content were removed from the
  benchmark. Source license and provenance remain mandatory technical metadata.

## Modality decision

- OPT-125m was recognized as a text-only model and cannot consume ceramic images
  directly.
- The required future path is: image → visual features/annotations → CIaaS DSL
  P1–P8 → text/graph benchmark.
- The conceptual map rows currently in the repository are smoke-test material,
  not scientific training evidence.

## Dataset scale decision

- 10–20 images per culture were rejected as scientifically insufficient except
  for schema testing.
- The working target became 200–500 distinct vessels per culture.
- Distinct artifacts, not crops or repeated photographs, are the counting unit.

## Open-image discovery

- Wikimedia Commons was chosen as the first source because file-level licenses
  and provenance can be collected through its official API.
- Initial API inventory: 157 unique Cucuteni-category files and 316 unique
  Yangshao-category files after SHA-1 deduplication.
- A metadata keyword filter produced 50 Cucuteni and 285 Yangshao ceramic/vessel
  candidates. These are candidates, not validated artifact counts.
- Wikimedia alone is unlikely to supply 200 distinct, validated Cucuteni vessels;
  additional open museum collections may be required.

## External-review attempt

- A DeepSeek review workflow was tested on a 25-row batch.
- DeepSeek returned 18 includes, 6 excludes and 1 manual-review result, but stated
  that its decisions were based on text rather than visual inspection.
- The DeepSeek result is retained only as a documentary trial and is not accepted
  as independent visual validation. The workflow was discontinued at the user's
  request.

## Current validation rule

- Rights validation and visual/content validation are separate.
- Only files with explicit CC0, Public Domain, CC BY or CC BY-SA status can enter
  the review pool.
- Only documented, non-modern ceramic vessels enter the core dataset after
  artifact-level deduplication.

## Balanced pilot decision

- After validation produced 22 Cucuteni core images and 230 Yangshao core
  images, the user selected a balanced first experiment of 22 images per culture.
- All 22 validated Cucuteni images were retained.
- Twenty-two Yangshao images were selected deterministically across five source
  categories: 10 general Yangshao pottery, 5 Dahecun, 5 Shaanxi History Museum,
  1 Henan Museum and 1 Sanmenxia Museum.
- Each culture uses 16 train, 3 validation and 3 test images.
- The remaining 208 validated Yangshao images are kept as a reserve and are not
  used in the balanced pilot.
- Numeric balance does not make the pilot morphologically or archaeologically
  equivalent; expert annotation is still required.

## Ceramic annotation v1

- The final 22×22 contact sheets exposed one Yangshao selection that depicted
  pottery spinning wheels rather than a vessel. It was removed, the Yangshao
  validation table was corrected and the deterministic selection was rebuilt.
- All 44 selected images received provisional observable labels for profile,
  opening, base, visible handles, symmetry, motif, repetition, figurative content
  and visible restoration.
- P2, P6 and P7 were not inferred from static photographs. P8 is marked uncertain
  where modern restoration is visible; restoration does not prove an ancient
  cultural rebuild cycle.
- The annotations are contact-sheet observations with a provisional confidence
  of 65 and still require archaeological expert review.
- Two paired text corpora were generated from the same 44 records: a flat neutral
  description and a CIaaS DSL representation. They share identical item IDs and
  splits.

## 2026-12-03 — Slow Food SF-01 correction

- The user selected Slow Food as the second experimental layer and requested that the network begin with the Europe Genesys `Ròu Jiàng and Sloi` article.
- The article was treated as hypothesis provenance, not as independent verification.
- Slow Food Foundation documentation confirmed Romanian `sloi`: mutton cooked with sheep tallow, transferred into a traditional vessel, fully covered by fat and kept cool.
- Chinese lexical and historical sources showed that `ròu jiàng` normally denotes minced-meat paste, meat sauce or fermented meat paste. It is not a defensible technical equivalent for sloi.
- Research identified `Hanyuan Tánzi Ròu` as the closer documented Chinese comparison: a Sichuan pork product processed and preserved in a jar, with technical descriptions documenting storage beneath lard.
- Decision: preserve `Ròu Jiàng` as the idea that initiated the audit; use `Sloiu ↔ Hanyuan Tánzi Ròu` as provisional benchmark pair SF-01.
- Claim boundary: close functional and technical parallel only; no common origin, direct contact or identical cultural meaning is asserted.

## 2026-12-03 — Slow Food SF-02 to SF-04 audit

- SF-02 retained as `Bujuneala ↔ La Rou`, classified as a functional cured-meat analogy. Slow Food documents the distinctive Romanian sewn form, two-week brining, drying and indirect cold smoking. The Chinese national terminology standard defines La Rou as a broader cured-meat category involving curing, drying/dehydration and optional smoking.
- SF-03 retained as `Branza in barbanta ↔ Motal`, classified as a vessel-aging analogy. Both products connect pastoral cheese with a traditional storage vessel, but the Romanian wooden barrel, sheep milk and fat/beeswax seal differ from Armenian goat cheese, herbs and terracotta.
- SF-04 narrowed to `Telemea de Ibanesti ↔ Feta PDO`, classified as membership in a shared brined-cheese family. It is not labelled a close technical equivalent because the protected products use different milk systems, brines and maturation requirements.
- All three pairs are `provisionally_validated`: their core process claims have authoritative support, but image-rights selection and record-level benchmark text remain unfinished.

## 2026-12-03 — Slow Food SF-05 to SF-08 audit

- SF-05 retained as `Urda ↔ Ricotta`, but classified as membership in a shared whey-cheese family rather than identity. Peer-reviewed reviews support the common recovery mechanism: heating and acidification denature remaining whey proteins, which are collected and drained.
- SF-06 was not validated. `Cas afumat` is too broad and regionally variable to compare rigorously with the narrowly protected Oscypek PDO. The Polish node is well documented; the Romanian node requires selection of a specific regional product with a stable production specification.
- SF-07 retained as `Paine in tast ↔ Tandir Nan`, classified as a clay-oven functional analogy. Both use a clay heat structure, but the Romanian heated dome covers bread on a hearth while tandir bread adheres to the inner wall of a fixed oven.
- SF-08 corrected from the overly broad `Turta pe plita ↔ Roti` to `Turta pe plita ↔ Yufka or Saj Flatbread`. The corrected pair aligns the actual cooking interface: rapid baking on a heated metal surface. Romanian ethnographic documentation and the UNESCO multinational flatbread file support the two nodes.
- No article changes were made. From this point, research updates are confined to technical experiment files; the public article will receive only the final reproducibility link after publication.

## 2026-12-03 — Slow Food network completed at 22 pairs

- The user instructed the project to finish the pair registry autonomously and to stop editing the intermediate blog article. This boundary was preserved.
- All 22 candidate pairs were reviewed against external evidence and assigned a bounded claim type. `Provisionally validated` means that the stated process relationship is documented; it does not mean identical recipes, common origin or proof of a universal civilizational grammar.
- SF-06 was replaced. The generic `Cas afumat ↔ Oscypek PDO` comparison lacked a stable Romanian product specification. The defensible pair is now `Cascaval de Saveni PGI ↔ Caciocavallo Silano PDO`, classified only as membership in the stretched-curd cheese family and supported by official EU specifications.
- SF-09 through SF-15 were validated as fermentation or preserve families with explicit differences retained. Braga and boza form a regional cereal-ferment family; bors and kvass remain a functional comparison; Romanian brined pickles and paocai share brine-driven lactic fermentation; sauerkraut and kimchi are not treated as identical products.
- SF-16 is classified as a historically connected cured-meat family. The similarity between pastrama and bastirma is not presented as independent convergence.
- SF-17 distinguishes smoked or raw-dried-and-smoked Carnati de Plescoi PGI from fermented dried sucuk.
- SF-18 is retained as a technical parallel based on cooking meat and isolating it beneath rendered fat, with pork household preservation kept distinct from French duck or goose confit.
- SF-19 was corrected from `Jumari ↔ Chicharron` to `Jumari ↔ Cvarci`. The corrected pair describes the same narrower lard-rendering and pork-crackling process within a documented Southeastern and Central European regional family.
- SF-20 and SF-22 are explicitly historically connected ritual or culinary families, not evidence of independent invention. SF-21 is only a festive enriched-bread analogy; cozonac and panettone retain different starters, structures, fillings and production schedules.
- The completed network is the design registry for the next experiment stage. Before GPU execution, each node still requires benchmark records with licensed media or text provenance, paired neutral and CIaaS representations, stable train/validation/test splits and leakage checks.

## 2026-12-03 — Geographic scope correction for the recipe layer

- The user rejected the international recipe network and restricted the active layer to Romania and China, with the United States permitted only as a limited secondary comparator.
- The earlier 22-pair international registry is preserved only as an audit artifact; it is not an active benchmark input.
- A new 22-row scope-locked registry was created: 14 Romania–China comparisons and 8 Romania–United States comparisons.
- Existing evidence was carried forward only where it directly supports the new scoped node. No former Italy, France, Korea, Armenia, Turkey/Balkans or other international node is permitted in the active recipe experiment.
- Scientific status was reset where necessary. A completed list of 22 design rows is not the same as 22 validated cultural equivalences. Rows without two adequate sources remain explicitly marked `source_validation_required`; the weakest proposed Chinese terrine comparison is marked `manual_review_required` and cannot enter training unchanged.

## 2026-12-03 — First validation pass on the scoped Romania–China–USA registry

- SF-04 `Varza murata ↔ Dongbei Suancai` passed provisional process validation. Peer-reviewed research documents northeastern Chinese cabbage undergoing cool spontaneous lactic fermentation. The benchmark must retain differences in cabbage variety, salt concentration, compression and fermentation time.
- SF-05 `Paine in tast ↔ Xinjiang Nang` passed provisional functional validation. Both depend on clay and stored heat, but the Romanian movable dome covers bread on a hearth whereas Uyghur nang is attached to a fixed tonur wall.
- SF-08 `Taitei de casa ↔ Lamian` passed provisional method comparison. The shared output is a wheat noodle; the contrast between rolling/cutting and repeated pulling/folding is the feature to be learned, not erased.
- SF-09 `Piftie ↔ Zhurou Pidong` passed provisional natural-gelatin validation. Both extract gelatin from collagen-rich pork material and set on cooling, while ingredients, retained solids, seasoning and ritual context remain distinct.
- SF-12 `Braga ↔ Jiuniang` passed only as a fermented-grain functional analogy. Braga is a drink based on millet or mixed cereal fermentation; Jiuniang is a semi-solid fermented glutinous-rice food made with a mold-rich starter.
- SF-14 was replaced. The vague `Toba ↔ Chinese pressed pork terrine` node lacked a precise documented Chinese tradition. The new pair is `Mucenici ↔ Tangyuan/Yuanxiao`, classified as an annual calendar-food analogy: both encode collective continuity in shaped cereal food, but they use different grains, forms, religions, festivals and meanings.
- A separate evidence register was created for the geographically restricted experiment. Sources from the archived international registry are not inherited unless they support an active Romania–China–USA node directly.

## 2026-12-03 — USA-node validation pass

- SF-15 `Mamaliga ↔ Stone-ground Grits` passed as a maize-porridge family comparison. The registry now encodes the major texture and milling differences rather than treating the foods as interchangeable.
- SF-16 `Magiun de prune ↔ Apple Butter` passed as a reduced-fruit preserve family. The protected Romanian product uses plums without added sugar; the tested US preservation formula uses apples, cider, sugar and spices.
- SF-17 `Pastrama ↔ Pastrami` passed as a historically connected but contested migration family. The evidence does not justify a simplistic claim that one recipe directly became the other; the uncertainty is an explicit benchmark feature.
- SF-19 `Muraturi de castraveti ↔ Fermented Dill Pickles` passed at the physical-process level. The US source is a modern tested preservation formula and must not be mislabelled as the singular American folk recipe.
- SF-20 was narrowed from generic apple jelly to `Peltea de gutui ↔ Quince Jelly`, aligning the fruit substrate as well as the pectin-gel process. The Romanian household tradition remains distinct from the standardized US canning formulation.

## 2026-12-03 — Completion of the 22-pair scoped source pass

- SF-06 and SF-07 passed as bounded structural comparisons: hot-plate cereal cooking for `Turta pe plita ↔ Jianbing`, and filling enclosed by wheat dough for `Coltunasi ↔ Jiaozi`. Ritual meaning and specific preparation remain separate features.
- SF-10 passed as a blood-sausage family comparison supported by Romanian ethnographic fieldwork and a Chinese cultural account of the northeastern pig-slaughter feast.
- SF-11 passed as a smoked fatty-pork family comparison. It does not conflate Romanian back fat with Hunan pork belly or leg.
- SF-13 was renamed from the ambiguous `Yumi Zhou` to `Yumi Hu`. A Chinese local gazetteer directly documents cornmeal stirred into boiling water as a soft gruel. Density and serving form distinguish it from Romanian mamaliga.
- SF-21 and SF-22 passed only with an asymmetric label. The US extension recipes for roasted pepper spread and pressure-canned baked beans are modern technical comparators, not asserted ancestral American equivalents.
- With these decisions, every one of the 22 scoped rows has at least one accepted external evidence path and a bounded claim type. Provisional validation authorizes dataset construction; it does not establish common origin, direct cultural contact, identical meaning or a universal food grammar.

## 2026-12-03 — Slow Food paired dataset v2 constructed

- Two aligned JSONL corpora were generated from the same 22-row registry: `slow_food_baseline_22_v2.jsonl` and `slow_food_ciaas_22_v2.jsonl`.
- The corpora share record IDs, pair IDs, cultural nodes, country labels, claim boundaries and deterministic split assignment. Only the representation changes: neutral prose versus CIaaS DSL.
- Each arm contains 16 train, 3 evaluation and 3 held-out test records. Country composition is identical: 14 China comparisons and 8 United States comparisons.
- Every CIaaS record explicitly encodes `identity=false` and `common_origin=not_inferred`; the structured representation cannot silently transform a functional analogy into an origin claim.
- Source status remains `provisionally_verified_sources`, not `open_verified`. Study-mode T4 execution still requires the final provenance, rights, content-hash and leakage audit.
- The deterministic builder is `tools/build_slow_food_paired_dataset.ps1`; regeneration fails unless the registry contains exactly 22 provisionally validated rows.

## 2026-12-03 — Linguistic layer changed from pairs to triads

- The user requested a three-dimensional comparison across Romania, China and the United States/Navajo system instead of separate Romania–China and Romania–USA pairs.
- The experimental unit is now a semantic triad: Romanian lexeme + Chinese graph/oracle-bone form + Navajo lexeme.
- Twenty-two conservative core concepts were selected because they are plausible candidates for both early Chinese attestation and basic-vocabulary documentation: celestial bodies, natural elements, landscape, animals, the human person and body parts.
- The Chinese graphs in the v0 registry are modern anchors only. Every oracle-bone attestation remains `candidate_attestation` until a catalogue record and paleographic source are attached.
- Navajo cells are deliberately empty until dictionary entries are verified. Guessing from memory is prohibited.
- Mihai Vinereanu's analysis will be recorded with exact edition and page as an attributed proposal and compared with DELR or other Romanian Academy sources. It will not be treated automatically as consensus etymology.
- A Chinese graph's ancient origin documents internal Chinese history. It does not show that Romanian or Navajo vocabulary originated in China. Cross-language origin requires independent evidence of borrowing or genealogical relationship.

## 2026-12-03 — Navajo lexical checkpoint

- The project verified 22 Navajo anchors directly in the interactive *Diné Bizaad — Navajo Dictionary*.
- Ambiguities were not silently flattened: `sǫ'` was isolated from substring noise in “star”; `yá'ąąsh` was preferred to homographic `yá`; `Diné` remains a culturally specific autonym; and body-part forms requiring morphological review are flagged.
- This completes lexical population of the Navajo axis, not final validation of the whole triad. Chinese oracle-bone records and Romanian DELR/Vinereanu citations remain mandatory before T4 release.

## 2026-12-03 — Chinese secondary paleography checkpoint

- All 22 Chinese graph anchors were connected to individual glyph-origin pages that display Shang/oracle-bone forms.
- The evidence register distinguishes this secondary visual confirmation from the still-missing primary catalogue identifier for an inscribed object.
- `星` is explicitly treated as a historically layered graph rather than a naive picture of a star. `羊` preserves its sheep/goat semantic breadth, and `口` is held for specialist interpretation review.
- No Chinese graphical continuity is used as evidence that the Romanian or Navajo word originated in China.

## 2026-12-03 — Grok ablation criterion adopted

- The external critique correctly separates the cultural analogy from the computational claim: the latter requires controlled ablation against an unstructured baseline.
- The linguistic layer therefore receives two aligned representations of the same 22 triads: neutral flat prose and CIaaS DSL. IDs, concepts, lexical nodes, evidence boundaries and splits are identical; only representation changes.
- Token exposure must be equalized after tokenization, and both arms must restart from the same pretrained checkpoint with the same seed, optimizer, steps and T4 measurement procedure.
- A reduction in energy without equivalent or improved held-out performance will not count as success. Cultural parallelism alone cannot validate the efficiency claim.

## 2026-12-03 — Romanian academic-source checkpoint

- DELR currently covers A–E, so it cannot serve as the direct source for all 22 Romanian nodes.
- Five entries were verified directly in DELR: `apă`, `arbore`, `cal`, `câine`, `cer`; all five are treated there as Latin inheritances.
- The remaining 17 nodes are assigned to DA/DLR through CLRE and remain pending individual extraction.
- Vinereanu volume assignment is known from the 2023 two-volume structure, but exact pages are unavailable in the accessible previews. No page number was guessed.

