# CIaaS Ceramic Dataset Validation Protocol

## Scope

Build a balanced, auditable image dataset of distinct Cucuteni–Trypillia and
Yangshao ceramic vessels for an exploratory CIaaS benchmark. The target is
200–500 distinct vessels per culture, subject to availability of legally
reusable and sufficiently documented images.

## Two independent validation layers

### 1. Rights and provenance validation

An image is eligible only when its source page explicitly provides one of:

- CC0;
- Public Domain / Public Domain Mark;
- CC BY;
- CC BY-SA.

GFDL-only, missing, ambiguous, non-commercial and no-derivatives licenses are
excluded. A license applies to the photograph or digital reproduction; the age
of the depicted artifact alone does not make the photograph public domain.

Required evidence per file:

- Wikimedia file-page URL;
- original image URL;
- author/creator;
- license name and license URL;
- SHA-1 supplied by Wikimedia;
- retrieval timestamp;
- source category and description.

CC BY and CC BY-SA files retain attribution. Adapted CC BY-SA images must be
distributed under compatible terms. Dataset documentation must not imply that
the photographer, museum or Wikimedia endorses CIaaS.

### 2. Content validation

Every eligible image is assigned one of:

- `complete_vessel`;
- `vessel_fragment`;
- `multiple_vessels`;
- `figurine`;
- `architectural_model`;
- `tool_or_other_object`;
- `reconstruction_or_replica`;
- `uncertain`.

The core benchmark accepts `complete_vessel`. Fragments and multi-object images
are retained in auxiliary pools, not counted as distinct complete vessels.
Modern inspired objects, reconstructions and uncertain attributions are not used
for the core benchmark.

Culture must be explicitly supported by the source page or a named museum
record. Similar appearance is not sufficient evidence.

## Deduplication

SHA-1 removes identical files but not different photographs of the same vessel.
Artifact-level deduplication uses accession number where available, followed by
museum, title, physical form and motif comparison. Multiple views of one object
share one `artifact_id` and must remain in the same train/evaluation split.

## Split safety

Splits are made by `artifact_id`, preferably also by museum/site for a harder
generalization test. Crops, alternate views and edited versions of an artifact
must never cross splits.

## Claim boundary

Dataset inclusion confirms only reusable image rights and documented artifact
classification. It does not validate cultural relationships, CIaaS primitives,
energy savings, linguistic ancestry or AGI claims.

