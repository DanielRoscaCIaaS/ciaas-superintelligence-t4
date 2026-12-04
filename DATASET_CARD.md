# CIaaS Ceramic Image Dataset — Validation Card v1

## Status

**Provisional and unbalanced. Not ready for the comparative T4 experiment.**

An explicitly balanced pilot subset is now available as
`data/ceramic_balanced_22x22_v1.csv`: 22 Cucuteni–Trypillia and 22 Yangshao
images, with identical 16/3/3 train/validation/test counts per culture. This
subset is suitable for pipeline and transfer-design experiments, but its small
size does not support broad archaeological or efficiency conclusions.

Validated core pool as of 2026-12-03:

| Culture | Core single-vessel images | Auxiliary | Excluded | Manual review |
|---|---:|---:|---:|---:|
| Cucuteni–Trypillia | 22 | 14 | 12 | 2 |
| Yangshao | 230 | 34 | 17 | 4 |

The requested medium-scale target is at least 200 distinct vessels per culture.
Yangshao reaches the provisional image target; Cucuteni has a deficit of at
least 178 validated vessels. Image count is not yet a guaranteed distinct
artifact count because museum accession identifiers are frequently missing.

## Source

Wikimedia Commons file categories and subcategories were queried through the
official MediaWiki API. Initial SHA-1-deduplicated inventory:

- 157 Cucuteni-category files;
- 316 Yangshao-category files.

A metadata keyword queue produced 50 Cucuteni and 285 Yangshao candidates.
Every candidate used in v1 was re-queried from the API to capture current file
page revision, author, license, license URL, original URL and SHA-1.

## Rights policy

Accepted: CC0, Public Domain, CC BY and CC BY-SA. Attribution is retained in
`IMAGE_ATTRIBUTIONS.md`. GFDL-only, missing, ambiguous, NC and ND licenses are
not accepted. The validation concerns the digital image rights represented on
the Wikimedia file page and does not provide legal advice or a warranty.

## Visual review

640-pixel review copies were placed in 5×5 contact sheets. Each file was visually
classified. The core pool includes only images judged to show one ceramic vessel
with a usable profile. Fragments, multiple-object frames, figurines, masks,
architectural models, diagrams, excavation views and uncertain objects were
separated or excluded.

An average-hash duplicate screen found one exact Yangshao visual duplicate,
which was excluded. Near-match results were not automatically removed because
similar museum backgrounds and vessel silhouettes create false positives.

## Files

- `data/ceramic_core_manifest_v1.csv`: current core image manifest;
- `data/ceramic_balanced_22x22_v1.csv`: balanced pilot manifest;
- `data/yangshao_core_reserve_v1.csv`: validated Yangshao images not selected
  for the balanced pilot;
- `data/inventory/rights_validated_manifest.csv`: rights and provenance record;
- `data/inventory/cucuteni_visual_review_v1.csv`: all Cucuteni decisions;
- `data/inventory/yangshao_visual_review_v1.csv`: all Yangshao decisions;
- `IMAGE_ATTRIBUTIONS.md`: attribution register;
- `DATASET_VALIDATION_PROTOCOL.md`: selection rules;
- `EXPERIMENT_DISCUSSION_LOG.md`: chronological decision record.

## Known limitations

1. Archaeological classification relies on the source-page/museum description
   and has not yet been reviewed by a domain archaeologist.
2. Contact-sheet review can classify visible content but cannot prove artifact
   authenticity or museum accession identity.
3. Different photographs of the same physical vessel may remain when no
   accession number or unmistakable visual match is available.
4. The current Cucuteni pool is too small for a balanced comparison.
5. These images cannot be fed directly to text-only OPT-125m. A documented
   visual-feature or expert-annotation layer is still required.

## Release boundary

Version v1 is a provenance-validated review dataset, not a scientific benchmark
release. A balanced v2 requires additional open Cucuteni museum sources,
artifact-level deduplication and expert archaeological review.

