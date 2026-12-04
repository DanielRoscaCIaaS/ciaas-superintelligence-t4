# Linguistic 22 — Romania–China–Navajo Triadic Protocol

## Research unit

Each record is a three-dimensional semantic alignment:

1. a Romanian lexical item;
2. a Chinese graph with a separately verified oracle-bone attestation;
3. a Navajo lexical item from a documented dictionary or community source.

The shared unit is a narrowly defined concept such as water, fire or hand. It
is not an asserted cognate set.

## Required evidence per triad

- a Fudan or Yin Qi Wen Yuan oracle-bone record, catalogue identifier and image
  or trace reference;
- the deciphered modern Chinese graph and a paleographic source;
- a Navajo headword, spelling, part of speech and source entry;
- the Romanian headword in DELR or another Romanian Academy lexicographic
  source;
- the exact volume and page for Mihai Vinereanu's interpretation, recorded as a
  separately attributed proposal rather than the default academic consensus;
- explicit counterevidence where etymological sources disagree.

## Relationship labels

- `semantic_alignment`: the forms denote a comparable concept;
- `internal_graphic_continuity`: an oracle-bone graph has a documented lineage
  toward a later Chinese character;
- `migration_link`: a historical borrowing or transmission is evidenced;
- `proposed_cognate`: a named scholarly source proposes a cognate relation;
- `origin_unresolved`: sources disagree or evidence is insufficient;
- `independent_systems`: no genealogical connection is asserted.

`semantic_alignment` never implies `proposed_cognate`. Visual resemblance,
English translation identity and accidental phonetic similarity are not proof
of common origin.

## Chinese-origin rule

The field `chinese_origin_evidence` may describe the history of the Chinese
graph or word. It may be extended to another language only when a source
documents borrowing or transmission. The existence of an ancient oracle-bone
form cannot by itself establish that the Romanian or Navajo form originated in
China.

## Vinereanu boundary

Vinereanu's dictionary is a copyrighted and debated lexicographic work. The
dataset may record short attributed summaries, bibliographic references and
page numbers. It must not reproduce full entries. DELR and Romanian Academy
sources provide the comparison baseline; disagreements remain visible in the
record.

## Release gate

A triad enters the T4 corpus only after all three lexical forms and the oracle
bone catalogue reference are verified. Until then it remains
`source_validation_required`. Generated or guessed Navajo words are forbidden.

## Navajo verification checkpoint — 2026-12-03

All 22 Navajo nodes were checked interactively in the English→Navajo index of *Diné Bizaad — Navajo Dictionary*, which identifies its lexical base as the 1958 Wall & Morgan dictionary. Exact displayed headwords and minimal gloss evidence are stored in `data/linguistic_navajo_evidence_v0.csv`.

This verifies lexical attestation, not unrestricted reuse rights and not a historical relationship with Romanian or Chinese. The benchmark stores short headwords, minimal gloss evidence and source attribution; it does not reproduce dictionary entries at scale. `Diné`, `'ala'` and `'ajéí` remain explicitly marked for contextual or morphological specialist review.

The Chinese axis still requires oracle-bone attestation for each graph, and the Romanian axis still requires DELR evidence plus exact Vinereanu volume/page references. Until those checks are finished, the dataset remains a research draft and cannot support an origin claim.

## Chinese secondary paleography checkpoint — 2026-12-03

All 22 modern graph anchors now have a traceable secondary page showing a Shang/oracle-bone form and a glyph-origin section. The results are stored in `data/linguistic_chinese_paleography_evidence_v0.csv`. This establishes a reproducible screening layer, not the final primary-source layer.

Every row remains `primary_catalog_id_pending`. Release still requires a Fudan Sifang Huitong or equivalent scholarly catalogue identifier linked to an inscribed object or accepted graph form. A secondary character-history page cannot be promoted to independent archaeological replication.

## Romanian evidence checkpoint — 2026-12-03

The current DELR web edition covers A–E. Five pilot lexemes were verified directly: `apă` ← Latin `aqua`, `arbore` ← Latin `arbor, -em`, `cal` ← Latin `caballus`, `câine` ← Latin `canis`, and `cer` ← Latin `caelum`. The other 17 rows are routed to DA/DLR through the Romanian Academy CLRE corpus and remain lookup-pending.

Vinereanu's 2023 second edition is bibliographically verified as two volumes (A–I and J–Z), but exact entry pages are not available in the accessible online previews. Volume routing is recorded; page fields remain empty and are release-blocking. Page numbers must not be estimated from alphabetical position.
