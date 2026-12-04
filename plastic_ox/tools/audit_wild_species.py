#!/usr/bin/env python3
"""Fail if any wild encounter table offers a species outside the Gen 1-3 dex (#1-386).

Plastic Ox is Gen 3-legal: Gen 4+ evolutions and regional forms imported with
donor tables (e.g. HNS Mt. Silver) must be replaced with a Gen 3 species.
SPECIES_NONE placeholder slots are ignored.
"""
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]


def gen3_names() -> set[str]:
    text = (ROOT / "include/constants/pokedex.h").read_text()
    body = text[text.index("enum NationalDexOrder"):]
    names = [n for n in re.findall(r"\bNATIONAL_DEX_(\w+)", body) if n not in ("NONE", "COUNT")]
    assert names[385] == "DEOXYS", names[385]
    return {"SPECIES_" + n for n in names[:386]} | {"SPECIES_NONE"}


def main() -> int:
    ok = gen3_names()
    data = json.loads((ROOT / "src/data/wild_encounters.json").read_text())
    bad = []
    for group in data["wild_encounter_groups"]:
        for entry in group.get("encounters", []):
            for kind, table in entry.items():
                if isinstance(table, dict):
                    for i, mon in enumerate(table.get("mons", [])):
                        if mon["species"] not in ok:
                            bad.append(f"{entry['base_label']} {kind}[{i}]: {mon['species']}")
    for line in bad:
        print("NOT GEN 1-3:", line)
    print(f"audit_wild_species: {len(bad)} non-Gen-3 wild slot(s)")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
