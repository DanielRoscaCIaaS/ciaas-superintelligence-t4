from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent
OUT = ROOT / "data"

SOURCES = {
    "IAU": "https://www.iau.org/IAU/Astronomy-FAQs/Constellations.aspx",
    "NASA_FAQ": "https://science.nasa.gov/skywatching/faq/",
    "NASA_ORION": "https://science.nasa.gov/asset/hubble/the-true-shape-of-orion/",
    "HKSM": "https://hk.space.museum/en/web/spm/resources/teachers-corner/constellations-and-myths/glossary-of-chinese-star-regions-asterisms-and-star-names.html",
    "NAOC": "https://english.nao.cas.cn/research/telescopesprojects/researchprograms/202103/t20210321_265703.html",
}

# Small, inspectable methodology corpus. These statements are deliberately
# conservative: geometry and catalogue structure, not cultural equivalence.
FACTS = [
    ("SM-01", "orion", "train", "Orion is an IAU constellation and a bounded sky region.", "IAU", "P4,P5"),
    ("SM-02", "orion", "train", "Orion's familiar stick figure is a two-dimensional view from Earth.", "NASA_ORION", "P4,P5"),
    ("SM-03", "orion", "train", "The stars drawn together in Orion lie at different three-dimensional distances.", "NASA_ORION", "P4,P6"),
    ("SM-04", "orion", "train", "Apparent stellar brightness depends on intrinsic brightness and distance.", "NASA_ORION", "P6,P8"),
    ("SM-05", "orion", "train", "A change of viewpoint breaks Orion's familiar planar stick figure.", "NASA_ORION", "P5,P6"),
    ("SM-06", "orion", "train", "Orion can be used as a recognizable pattern for locating nearby sky features.", "NASA_FAQ", "P1,P6"),
    ("SM-07", "orion", "train", "Season changes when Orion is visible from a given location and time.", "NASA_FAQ", "P2,P6"),
    ("SM-08", "orion", "eval", "A constellation pattern is an observer-dependent projection, not one physical object.", "NASA_ORION", "P4,P5,P6"),
    ("SM-09", "cassiopeia", "train", "Cassiopeia is one of the 88 IAU constellation regions.", "IAU", "P4,P5"),
    ("SM-10", "cassiopeia", "train", "Cassiopeia has the official IAU abbreviation Cas.", "IAU", "P1,P5"),
    ("SM-11", "cassiopeia", "train", "Its named figure and its official sky boundary are different representations.", "IAU", "P4,P6"),
    ("SM-12", "cassiopeia", "train", "Asterisms are familiar star patterns and are not themselves official constellations.", "NASA_FAQ", "P4,P5"),
    ("SM-13", "cassiopeia", "train", "Constellation boundaries support repeatable identification of sky positions.", "IAU", "P1,P4"),
    ("SM-14", "cassiopeia", "eval", "A mythic figure and an astronomical region must remain separate evidence layers.", "IAU", "P4,P5"),
    ("SM-15", "cassiopeia", "test", "The same stars can support a pattern description while the boundary defines the region.", "IAU", "P1,P4,P5"),
    ("SM-16", "azure_dragon", "train", "Traditional Chinese star mapping uses Three Enclosures and Twenty-eight Mansions.", "HKSM", "P1,P4"),
    ("SM-17", "azure_dragon", "train", "Seven eastern mansions form the Azure Dragon of the East.", "HKSM", "P1,P3,P5"),
    ("SM-18", "azure_dragon", "train", "The seven mansions are Horn, Neck, Root, Room, Heart, Tail and Winnowing-basket.", "HKSM", "P1,P3"),
    ("SM-19", "azure_dragon", "train", "The Twenty-eight Mansions lie near the ecliptic and lunar path.", "HKSM", "P2,P4"),
    ("SM-20", "azure_dragon", "eval", "Chinese catalogues organize stars into asterisms and larger sky regions.", "HKSM", "P3,P4"),
    ("SM-21", "azure_dragon", "test", "Calendars and recorded celestial observations are major strands of ancient Chinese astronomy.", "NAOC", "P2,P6"),
    ("SM-22", "azure_dragon", "test", "The Azure Dragon grouping is a historical mapping system, not an IAU constellation identity.", "HKSM", "P4,P5,P6"),
]

PERMUTATION = {"P1":"P6", "P2":"P8", "P3":"P5", "P4":"P1", "P5":"P3", "P6":"P2", "P7":"P9", "P8":"P4", "P9":"P7"}


def record(record_id: str, system: str, split: str, fact: str, source: str, primitives: str, arm: str) -> dict:
    labels = primitives.split(",")
    if arm == "baseline_flat":
        text = f"System: {system}. Observation: {fact} Source class: public institutional astronomy reference."
    else:
        used = labels if arm == "ciaas_dsl" else [PERMUTATION[x] for x in labels]
        text = f"MAP=star_maps; SYSTEM={system}; PRIMITIVES=[{','.join(used)}]; EVIDENCE={fact}; RULE=projection_not_identity;"
    return {
        "record_id": record_id,
        "map": "star_maps",
        "system": system,
        "split": split,
        "arm": arm,
        "text": text,
        "fact": fact,
        "primitives": labels,
        "source_key": source,
        "source_url": SOURCES[source],
        "evidence_status": "open_verified",
        "claim_level": "exploratory_methodology",
    }


def main() -> None:
    OUT.mkdir(exist_ok=True)
    for arm in ("baseline_flat", "ciaas_dsl", "scrambled_prior"):
        path = OUT / f"star_maps_{arm}_22_v1.jsonl"
        rows = [record(*item, arm) for item in FACTS]
        path.write_text("\n".join(json.dumps(row, ensure_ascii=False) for row in rows) + "\n", encoding="utf-8")
        print(path, len(rows))


if __name__ == "__main__":
    main()

