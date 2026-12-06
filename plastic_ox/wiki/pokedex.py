"""Pokédex page for the Plastic Ox wiki: where each species is obtained, and its tier.

Every source is the ROM data the progression checker already reads
(plastic_ox/tools/pox_progression.py): gPox wild tables, the reachable Headbutt
trees, the scripted gifts/trades in SPECIALS, the evolution data and
src/data/pokemon/evolution_tier_gates.h. A species with no wild or scripted
source is listed as "Evolve X" (a pre-evolution is obtainable) or "Breed X"
(an evolution is obtainable, so the egg hatches it).
"""

from __future__ import annotations

import html
import re
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
import sys  # noqa: E402
sys.path.insert(0, str(ROOT / "plastic_ox/tools"))
import pox_progression as prog  # noqa: E402

TIER_ORDER = prog.TIER_ORDER
FIELD_NAMES = {"land_mons": "Walking", "water_mons": "Surfing", "rock_smash_mons": "Rock Smash",
               "fishing_mons": "Fishing", "hidden_mons": "Hidden"}

# Where each scripted acquisition in pox_progression.SPECIALS happens.
SPECIAL_WHERE = {
    "SPECIES_BULBASAUR": "Starter choice", "SPECIES_CHARMANDER": "Starter choice",
    "SPECIES_SQUIRTLE": "Starter choice", "SPECIES_CHIKORITA": "Starter choice",
    "SPECIES_CYNDAQUIL": "Starter choice", "SPECIES_TOTODILE": "Starter choice",
    "SPECIES_TREECKO": "Starter choice", "SPECIES_TORCHIC": "Starter choice",
    "SPECIES_MUDKIP": "Starter choice",
    "SPECIES_KABUTO": "Fossil (Sea Cottage, Route 25)", "SPECIES_ANORITH": "Fossil (Sea Cottage, Route 25)",
    "SPECIES_LILEEP": "Fossil (Sea Cottage, Route 25)",
    "SPECIES_EEVEE": "Gift from Bill's family (Goldenrod)", "SPECIES_BELDUM": "Devon trade (Goldenrod)",
    "SPECIES_CASTFORM": "Gift (Goldenrod)", "SPECIES_LUVDISC": "Gift (Goldenrod)",
    "SPECIES_DELIBIRD": "Mail gift (Goldenrod)",
    "SPECIES_SCYTHER": "Bug-Catching Contest (National Park, Thursdays, 4 badges)",
    "SPECIES_PINSIR": "Bug-Catching Contest (National Park, Thursdays, 4 badges)",
    "SPECIES_KANGASKHAN": "Bug-Catching Contest winner's prize",
    "SPECIES_SUDOWOODO": "Odd tree on Route 36",
    "SPECIES_RELICANTH": "Trade for Clamperl (Ecruteak)",
}


# Scripted encounters, trades and the contest table, which live outside the
# gPox wild tables and pox_progression.SPECIALS.
EXTRA_WHERE = {
    "SPECIES_ENTEI": "Legendary: Cinnabar Island (Lv 45)",
    "SPECIES_ARTICUNO": "Legendary: Seafoam Islands (Lv 50)",
    "SPECIES_ZAPDOS": "Legendary: Goldenrod Radio Tower 5F (Lv 55)",
    "SPECIES_MOLTRES": "Legendary: Tin Tower roof (Lv 55)",
    "SPECIES_SUICUNE": "Legendary: Burned Tower B1F (Lv 55)",
    "SPECIES_JIRACHI": "Legendary: Meteor Falls B1F 2R (Lv 55)",
    "SPECIES_CELEBI": "Legendary: Ilex Forest shrine (Lv 55)",
    "SPECIES_RAIKOU": "Legendary: Tournament prize battle (Lv 55)",
    "SPECIES_REGIROCK": "Legendary: Tournament prize battle (Lv 50)",
    "SPECIES_REGICE": "Legendary: Tournament prize battle (Lv 50)",
    "SPECIES_REGISTEEL": "Legendary: Tournament prize battle (Lv 55)",
    "SPECIES_AERODACTYL": "Old Amber fossil (Sea Cottage, Route 25: show Bill's grandpa a Feebas)",
    "SPECIES_FEEBAS": "Route 119 Old Rod, Lv 20–25",
    "SPECIES_SNORLAX": "Sleeping Snorlax on the ferry route (Lv 50)",
    "SPECIES_VOLBEAT": "Bug-Catching Contest (National Park)",
    "SPECIES_ILLUMISE": "Bug-Catching Contest (National Park)",
    "SPECIES_MR_MIME": "Trade a Stantler (Route 2 house)",
    "SPECIES_SMEARGLE": "Trade a Zangoose (Cinnabar Pokémon Lab)",
    "SPECIES_PLUSLE": "Trade a Volbeat (Fortree City house)",
    "SPECIES_ELECTRODE": "Trade a Raichu (Cinnabar Pokémon Lab)",
    "SPECIES_TANGELA": "Trade a Venonat (Cinnabar Pokémon Lab)",
}
# Wild tables on maps the player cannot reach.
UNREACHABLE_MAPS = {"MAP_CERULEAN_CITY"}


def pretty(species: str) -> str:
    return species.removeprefix("SPECIES_").replace("_", " ").title()


def national_dex() -> list[tuple[int, str]]:
    text = (ROOT / "include/constants/species.h").read_text()
    out = [(int(n), "SPECIES_" + s) for s, n in re.findall(r"^\s*SPECIES_(\w+) = (\d+),", text, re.M)]
    return sorted((n, s.removesuffix("_NORMAL")) for n, s in out if 1 <= n <= 386)


def headbutt_sources() -> dict[str, set[str]]:
    """SPECIES_X -> set of MAP_ ids whose Headbutt trees hold it."""
    tables = prog.load_headbutt()
    out: dict[str, set[str]] = defaultdict(set)
    for map_id, symbol in prog.HEADBUTT_SYMBOLS.items():
        for part in ("Day", "Night"):
            for s in tables.get(symbol + part, set()):
                out[s].add(map_id)
    return out


def wild_sources(encounters: dict[str, list[dict]]) -> dict[str, dict[tuple[str, str], list[int]]]:
    """SPECIES_X -> {(map id, method): [min level, max level]}."""
    out: dict[str, dict[tuple[str, str], list[int]]] = defaultdict(dict)
    for map_id, records in encounters.items():
        if map_id in UNREACHABLE_MAPS:
            continue
        for record in records:
            for field, method in FIELD_NAMES.items():
                for mon in record.get(field, {}).get("mons", []):
                    key = (map_id, method)
                    span = out[mon["species"]].setdefault(key, [mon["min_level"], mon["max_level"]])
                    span[0] = min(span[0], mon["min_level"])
                    span[1] = max(span[1], mon["max_level"])
    return out


def evolution_hint(source: str, method: str, level: int, spec: str) -> str:
    if method == "EVO_LEVEL" and level:
        return f"Evolve {pretty(source)} (Lv {level})"
    if "IF_MIN_FRIENDSHIP" in spec:
        time = (" day" if "IF_NOT_TIME, TIME_NIGHT" in spec or "IF_TIME, TIME_DAY" in spec
                else " night" if "IF_TIME, TIME_NIGHT" in spec else "")
        return f"Evolve {pretty(source)} (friendship{time})"
    move = re.search(r"IF_KNOWS_MOVE, MOVE_(\w+)", spec)
    if move:
        return f"Evolve {pretty(source)} (knowing {move.group(1).replace('_', ' ').title()})"
    if method == "EVO_SPLIT_FROM_EVO":
        return f"Evolve {pretty(source)} (spare slot + Poké Ball)"
    item = re.search(r"ITEM_(\w+)", spec)
    detail = {"EVO_TRADE": "trade", "EVO_FRIENDSHIP": "friendship",
              "EVO_FRIENDSHIP_DAY": "friendship, day", "EVO_FRIENDSHIP_NIGHT": "friendship, night",
              "EVO_ITEM": "item", "EVO_TRADE_ITEM": "trade holding item"}.get(method, method.removeprefix("EVO_").replace("_", " ").lower())
    if item:
        detail = (item.group(1).replace("_", " ").title()
                  + (", trade" if "TRADE" in method else ""))
    return f"Evolve {pretty(source)} ({detail})"


def render_body(encounters: dict[str, list[dict]], map_titles: dict[str, tuple[str, str | None]]) -> tuple[str, int]:
    tiers = prog.load_tiers()
    evolutions = prog.load_evolutions()          # target -> [(source, method, level, spec)]
    children: dict[str, list[str]] = defaultdict(list)
    for target, sources in evolutions.items():
        for source, *_ in sources:
            children[source].append(target)
    wild = wild_sources(encounters)
    headbutt = headbutt_sources()
    specials = {s for group in prog.SPECIALS.values() for s in group}

    def place(map_id: str) -> str:
        title, page = map_titles.get(map_id, (map_id.removeprefix("MAP_").replace("_", " ").title(), None))
        return f'<a href="{html.escape(page)}.html">{html.escape(title)}</a>' if page else html.escape(title)

    direct = set(wild) | set(headbutt) | specials | set(EXTRA_WHERE)

    # Obtainable through evolution: closure over the evolution graph from direct sources.
    via_evo: dict[str, tuple] = {}
    have = set(direct)
    changed = True
    while changed:
        changed = False
        for target, sources in evolutions.items():
            if target in have:
                continue
            for src in sources:
                if src[0] in have:
                    via_evo[target] = src
                    have.add(target)
                    changed = True
                    break

    def descendants(species: str) -> list[str]:
        out, todo = [], list(children.get(species, []))
        while todo:
            s = todo.pop(0)
            out.append(s)
            todo += children.get(s, [])
        return out

    rows = []
    obtainable = 0
    for num, species in national_dex():
        how: list[str] = []
        for (map_id, method), (lo, hi) in sorted(wild.get(species, {}).items(), key=lambda kv: (map_titles.get(kv[0][0], (kv[0][0],))[0], kv[0][1])):
            level = f"Lv {lo}" if lo == hi else f"Lv {lo}–{hi}"
            how.append(f"{place(map_id)} <span class=\"meta\">{method}, {level}</span>")
        how = list({re.sub(r"<[^>]+>", "", h): h for h in reversed(how)}.values())[::-1]
        for map_id in sorted(headbutt.get(species, ())):
            how.append(f"{place(map_id)} <span class=\"meta\">Headbutt</span>")
        if species in specials:
            how.append(html.escape(SPECIAL_WHERE.get(species, "Scripted gift")))
        if species in EXTRA_WHERE:
            how.append(html.escape(EXTRA_WHERE[species]))
        if not how and species in via_evo:
            how.append(html.escape(evolution_hint(*via_evo[species])))
        if not how:
            parent = next((d for d in descendants(species) if d in have), None)
            if parent:
                how.append(html.escape(f"Breed {pretty(parent)}"))
        if how:
            obtainable += 1
        tier = tiers.get(species, "—")
        cell = "<br>".join(how) if how else '<span class="empty">Not obtainable</span>'
        search = f"{pretty(species)} {tier} " + re.sub(r"<[^>]+>", " ", cell)
        rows.append(f'<tr data-search-item data-search="{html.escape(search)}"><td>#{num:03d}</td>'
                    f'<td>{html.escape(pretty(species))}</td><td><span class="tag">{tier}</span></td><td>{cell}</td></tr>')

    tier_help = ", ".join(f"{t}" for t in TIER_ORDER)
    body = f'''<h1>Pokédex: where to catch</h1>
<p class="lede">Every Gen 1–3 species, where to get it in Plastic Ox, and its competitive tier.</p>
<div class="source-note">{obtainable} of 386 species are obtainable. Tiers unlock with badges in the order {tier_help};
an evolution into a locked tier waits until that tier opens. "—" means untiered (legendaries and Ubers, held back until the Elite Four).
Wild data comes from the gPox encounter tables and reachable Headbutt trees; species with no wild source are listed as "Evolve" or "Breed".</div>
<input class="search" type="search" data-search placeholder="Search species, tier, or location…" aria-label="Search Pokédex">
<p class="empty" data-search-empty hidden>No species matches that search.</p>
<table><thead><tr><th>No.</th><th>Pokémon</th><th>Tier</th><th>Where to get it</th></tr></thead><tbody>{"".join(rows)}</tbody></table>'''
    return body, obtainable
