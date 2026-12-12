#!/usr/bin/env python3
"""Post-game Eon duo: Dragon's Den door scene, LATIAS/LATIOS roamers, SOUL DEW.

Static part: flags are distinct ext ids; RAYQUAZA only resolves on a catch or
a knockout; the roamer location table is current and every set has 3+ maps;
MR. STONE stands only on Devon 3F; the SOUL DEW is given only by the OLDALE
footprint researcher (the vanilla Southern Island Lati events are unreachable).

Emulator part (mGBA, one Champion save):
  1. no scene and no roamers before RAYQUAZA is resolved;
  2. stepping out of the Den door after it plays the scene once: CLAIR, the
     elder, both Lati with cries; both start roaming at Lv.60, seen in the
     Pokedex; CLAIR is gone and the shore is free; it never replays;
  3. a roamer met on a route keeps its personality and HP after the battle
     and across a save/reload; catching LATIAS leaves LATIOS roaming;
  4. knocking LATIOS out stops it; the Hall of Fame respawn brings it back,
     never the caught LATIAS; a second respawn adds no duplicate;
  5. the OLDALE footprint researcher gives nothing for two caught roamers
     that are not in the party, and exactly one SOUL DEW when both are
     (test_groudon_souldew_quests.py covers the rest of his dialogue).

  plastic_ox/bin/pox-mgba-python plastic_ox/demo/test_eon_duo.py [--static]
"""
from __future__ import annotations

import json
import re
import struct
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(Path(__file__).resolve().parent))

TOWN, ENTRANCE, CAVERN = "BlackthornCity_hns", "DragonsDen_Entrance_hns", "DragonsDen_Cavern_hns"
DEVON1, DEVON3 = "RustboroCity_DevonCorp_1F", "RustboroCity_DevonCorp_3F"
ROUTE = "Route29_hns"
EON_FLAGS = ["FLAG_POX_RAYQUAZA_RESOLVED", "FLAG_POX_EON_DUO_RELEASED", "FLAG_POX_CAUGHT_LATIAS",
             "FLAG_POX_CAUGHT_LATIOS", "FLAG_POX_GOT_SOUL_DEW"]
ROAMER_SIZE = 0x1C
ROAMERS_MAGIC = 0x504F5852


def load_map(name):
    return json.loads((ROOT / "data/maps" / name / "map.json").read_text())


def static_checks() -> None:
    flags = (ROOT / "include/constants/plastic_ox_flags.h").read_text()
    ids = [int(re.search(rf"^#define {f} \(POX_EXT_FLAGS_START \+ (\d+)\)", flags, re.M)[1]) for f in EON_FLAGS]
    assert len(set(ids)) == len(ids), ids
    den = (ROOT / "data/maps" / CAVERN / "scripts.inc").read_text()
    sets = [m.start() for m in re.finditer("setflag FLAG_POX_RAYQUAZA_RESOLVED", den)]
    assert len(sets) == 2, sets
    for pos in sets:
        label = den.rfind("\nPoxDragonsDen_", 0, pos)
        assert den[label + 1:].startswith(("PoxDragonsDen_RayquazaCaught:", "PoxDragonsDen_RayquazaFainted:")), den[label:pos]
    print("  ok  five distinct ext flags; RAYQUAZA resolves only on a catch or a knockout")

    r = subprocess.run([sys.executable, str(ROOT / "plastic_ox/tools/gen_roamer_locations.py"), "--check"])
    assert r.returncode == 0, "roamer table is stale"
    table = (ROOT / "src/data/pox_roamer_locations.h").read_text()
    rows = [re.findall(r"MAP_\w+", row) for row in re.findall(r"\{ (MAP_[^}]*) \}", table)]
    rows = [[m for m in row if m != "MAP_UNDEFINED"] for row in rows if any(m != "MAP_UNDEFINED" for m in row)]
    assert len(rows) >= 10 and len({r[0] for r in rows}) == len(rows)
    assert all(len(set(r)) >= 3 for r in rows), [r for r in rows if len(set(r)) < 3]
    starts = {r[0] for r in rows}
    assert all(m in starts for r in rows for m in r), "a reachable map with no location set"
    print(f"  ok  roamer table current: {len(rows)} sets, every set 3+ maps, every map starts a set")

    one, three = load_map(DEVON1), load_map(DEVON3)
    assert not any("MrStone" in o["script"] for o in one["object_events"])
    stones = [o for o in three["object_events"] if o.get("local_id") == "LOCALID_POX_STONE"]
    assert len(stones) == 1 and stones[0]["script"] == "PoxTournament_Stone" and stones[0]["flag"] == "0"
    hits = [str(p.relative_to(ROOT)) for d in ("data/maps", "data/scripts") for p in (ROOT / d).rglob("*.inc")
            if "ITEM_SOUL_DEW" in p.read_text(errors="replace")]
    assert sorted(hits) == ["data/maps/SouthernIsland_Interior/scripts.inc", "data/scripts/plastic_ox_eon.inc"], hits
    live = json.loads(subprocess.run([sys.executable, str(ROOT / "plastic_ox/tools/audit_cleanup_artifacts.py")],
                                     capture_output=True, text=True, check=True).stdout)["protected"]
    assert "SouthernIsland_Interior" not in live and "SouthernIsland_Exterior" not in live
    assert (ROOT / "data/scripts/plastic_ox_eon.inc").read_text().count("giveitem ITEM_SOUL_DEW") == 1
    print("  ok  MR. STONE only on Devon 3F; SOUL DEW only from the OLDALE researcher (Southern Island unreachable)")


def emulator_checks() -> None:
    from pox_fixtures import game, at, shot, save_reload
    from test_sudowoodo_v1 import (talk, settle, in_overworld, in_battle, wait_for_battle, battle_mon,
                                   throw_ball, give_item, run_code, opcode, const, script_running,
                                   fight, return_to_field, pocket, bag, POCKET_ITEMS, POCKET_BALLS)
    from test_dragons_den import grid
    from walklib import K, POX_SB3_ROAMER_BYTES, POX_SB3_OUTFIT_BYTES, POX_SB3_KEYITEMS_BYTES

    g = game()
    latias, latios = const("SPECIES_LATIAS", "species.h"), const("SPECIES_LATIOS", "species.h")
    soul_dew = const("ITEM_SOUL_DEW", "items.h")
    g.flag("FLAG_SYS_GAME_CLEAR", True)

    # Roamer slots: 0 in SaveBlock1 (found by content), 1 appended to SaveBlock3.
    assert POX_SB3_ROAMER_BYTES == 4 + ROAMER_SIZE
    sb3_end = lambda: g.u32(g.syms["gSaveBlock3Ptr"]) + g.sizes["gSaveblock3"]

    def slot1():
        return sb3_end() - POX_SB3_KEYITEMS_BYTES - POX_SB3_OUTFIT_BYTES - ROAMER_SIZE  # outfit + key items follow

    def read_roamer(a):
        return dict(addr=a, personality=g.u32(a + 4), species=g.u16(a + 8), hp=g.u16(a + 10),
                    level=g.u8(a + 12), active=g.u8(a + 19))

    def roamers():
        sb1 = g.u32(g.syms["gSaveBlock1Ptr"])
        found = [read_roamer(slot1())]
        for off in range(0x2800, 0x3800, 4):
            r = read_roamer(sb1 + off)
            if r["species"] in (latias, latios) and r["level"] == 60 and r["active"] in (0, 1) and r["personality"]:
                found.append(r)
                break
        return [r for r in found if r["species"] in (latias, latios)]

    def active(species):
        return [r for r in roamers() if r["species"] == species and r["active"]]

    # roamer.o's .sbss (17 bytes, ending in gEncounteredRoamerIndex) holds
    # sRoamerLocation (u8 [2][2]) then sLocationHistory (u8 [2][3][2]); after
    # any warp both roamers' newest history entry is the current map.
    loc_addr = g.syms["gEncounteredRoamerIndex"] - 16

    def check_loc_layout():
        s = g.state()
        hist = [g.u8(loc_addr + 4 + i) for i in range(12)]
        assert hist[0:2] == [s["group"], s["num"]] and hist[6:8] == [s["group"], s["num"]], hist

    def pos():
        s = g.state()
        return s["x"], s["y"]

    def step(key, n=1):
        for _ in range(n):
            start = (g.state()["group"], g.state()["num"], pos())
            for _ in range(3):
                g.hold(key, 4)
                g.frame(20)
                if (g.state()["group"], g.state()["num"], pos()) != start:
                    break

    def drive_scene(limit=6000):
        seen = []
        for frames in range(0, limit, 10):
            g.frame(10)
            t = g.text()
            if t and (not seen or seen[-1] != t):
                seen.append(t)
            if frames > 120 and g.u8(g.syms["sGlobalScriptContextStatus"]) == 2 and in_overworld(g):
                return seen, frames
            if frames % 60 == 0:
                shot(g, f"eon_scene_{frames // 60:02d}")
            if frames % 30 == 0:
                g.tap(K.KEY_A, hold=1, wait=1)
        shot(g, "eon_scene_stuck")
        raise AssertionError(("scene never ended", seen[-3:]))

    def out_of_the_den():
        g.warp(TOWN, 27, 14)          # below the elder, who stands aside at (27,13)
        g.frame(60)
        step(K.KEY_LEFT)              # (26,14)
        step(K.KEY_UP)                # (26,13)
        step(K.KEY_UP)                # door
        g.frame(120)
        assert at(g, ENTRANCE), g.describe()
        for _ in range(3):
            if at(g, TOWN):
                break
            step(K.KEY_DOWN)
            g.frame(30)
        assert at(g, TOWN), g.describe()

    # 1. Nothing before RAYQUAZA is resolved.
    out_of_the_den()
    g.frame(120)
    assert not script_running(g) and not g.flag("FLAG_POX_EON_DUO_RELEASED") and not roamers()
    print("  ok  no scene and no roamers before RAYQUAZA is resolved")

    # 2. The scene.
    g.flag("FLAG_POX_RAYQUAZA_RESOLVED", True)
    out_of_the_den()
    seen, frames = drive_scene()
    text = " ".join(seen)
    for words in ("CLAIR: So you", "ELDER: Long ago", "CLAIR: LATIAS and LATIOS", "researcher down in OLDALE"):
        assert words in text, (words, seen)
    assert frames > 600, frames
    shot(g, "eon_after_scene")
    assert g.flag("FLAG_POX_EON_DUO_RELEASED")
    rs = roamers()
    assert sorted(r["species"] for r in rs if r["active"]) == sorted([latias, latios]), rs
    assert all(r["level"] == 60 and r["hp"] > 0 for r in rs), rs
    for sp in ("LATIAS", "LATIOS"):
        # getseenmon: callnative Scrcmd_getsetpokedexflag, species, FLAG_GET_SEEN (0)
        assert run_code(g, opcode(g, "callnative") + struct.pack("<IHH", g.syms["Scrcmd_getsetpokedexflag"] | 1,
                                                                    const(f"SPECIES_{sp}", "species.h"), 0))
        assert g.u16(g.syms["gSpecialVar_Result"]) == 1, sp
    assert at(g, TOWN) and pos() == (26, 13), pos()
    step(K.KEY_DOWN)
    assert pos() == (26, 14), ("CLAIR still in the way", pos())
    print(f"  ok  scene plays once ({frames} frames): both roam at Lv.60, seen in the dex, shore clear")
    first = {r["species"]: r["personality"] for r in rs}
    out_of_the_den()
    g.frame(120)
    assert not script_running(g) and len(roamers()) == 2, "scene replayed or roamers duplicated"
    print("  ok  stepping out again plays nothing")

    # The OLDALE researcher before either is caught: he asks for both, no item.
    g.warp("OldaleTown", 9, 9)
    g.frame(60)
    r = talk(g, K.KEY_LEFT, max_taps=400)
    assert "unusual gemstone" in " ".join(r["text"]) and "One is red" in " ".join(r["text"]), r["text"]
    settle(g)
    assert not g.flag("FLAG_POX_GOT_SOUL_DEW") and bag(g, soul_dew, POCKET_ITEMS) == 0
    print("  ok  the OLDALE researcher asks for the red one and the blue one; no item yet")

    # 3. Meet LATIAS on a route: forced to the current map, walk in grass.
    _, _, walk, _ = grid(ROUTE)
    data = load_map(ROUTE)
    layout = next(l for l in json.loads((ROOT / "data/layouts/layouts.json").read_text())["layouts"]
                  if l.get("id") == data["layout"])
    names = re.findall(r"^\s*(MB_\w+),", (ROOT / "include/constants/metatile_behaviors.h").read_text(), re.M)
    hdr = (ROOT / "src/data/tilesets/metatiles.h").read_text()
    attrs = lambda ts: struct.unpack("<%dH" % (len(raw := (ROOT / re.search(r'gMetatileAttributes_%s\[\] = INCBIN_U16\("([^"]+)"\)' % ts[9:], hdr)[1]).read_bytes()) // 2), raw)
    prim, sec = attrs(layout["primary_tileset"]), attrs(layout["secondary_tileset"])
    w = layout["width"]
    blocks = struct.unpack("<%dH" % (w * layout["height"]), (ROOT / layout["blockdata_filepath"]).read_bytes())
    grass = {(i % w, i // w) for i, b in enumerate(blocks)
             if "TALL_GRASS" in names[(prim[b & 0x3FF] if (b & 0x3FF) < 640 else sec[(b & 0x3FF) - 640]) & 0xFF]
             and (i % w, i // w) in walk}
    from test_dragons_den import reach
    # Grass reachable from the route's east connection edge (well inside the map).
    start = max(walk, key=lambda t: (t[0], -abs(t[1] - layout["height"] // 2)))
    main = reach(start, walk)
    a, b2 = next(((x, y), (x + 1, y)) for x, y in sorted(grass, key=lambda t: -t[0])
                 if (x + 1, y) in grass and (x, y) in main and 3 < x < w - 4 and 3 < y < layout["height"] - 4)

    def meet(species, mode):
        """Walk in grass with the roamer pinned here until it appears; returns battle mon."""
        s1 = read_roamer(slot1())
        idx = 1 if s1["species"] == species and s1["active"] else 0
        nonlocal_wild = [0]
        met = []
        g.warp(ROUTE, *a)
        g.frame(60)
        g.write(g.syms["sWildEncountersDisabled"], 0)   # the fixture turns them off
        check_loc_layout()
        for tries in range(1500):
            s = g.state()
            if (s["x"], s["y"]) not in (a, b2):
                g.warp(ROUTE, *a)
                g.frame(30)
                s = g.state()
            g.write(loc_addr + 2 * idx, s["group"])
            g.write(loc_addr + 2 * idx + 1, s["num"])
            key = K.KEY_RIGHT if (s["x"], s["y"]) == a else K.KEY_LEFT
            g.tap(key, hold=2, wait=2)
            g.hold(key, 14)
            g.frame(10)
            if in_battle(g):
                assert wait_for_battle(g), "no action menu"
                foe = battle_mon(g, 1)
                if foe["species"] == species:
                    g.write(g.syms["sWildEncountersDisabled"], 1)
                    return foe
                nonlocal_wild[0] += 1
                met.append(foe["species"])
                fight(g, "run")
                return_to_field(g)
                g.frame(60)
        wild = nonlocal_wild[0]
        shot(g, "eon_meet_stuck")
        raise AssertionError((f"never met {species}", "grass", a, b2, "pos", pos(), "loc",
                              [g.u8(loc_addr + i) for i in range(4)], "state", g.state()["group"], g.state()["num"],
                              "wild battles", wild, sorted(set(met)), "roamers", roamers(), "idx", idx, "script", script_running(g), "overworld", in_overworld(g), g.text()))

    foe = meet(latias, "run")
    assert foe["level"] == 60, foe
    rec = active(latias)[0]
    # Knock some HP off, then run: the roamer keeps that HP.
    lay = [g.u32(g.syms["gMetamonTestLayout"] + i * 4) for i in range(16)]
    stride = g.sizes["gParties"] // 24

    def set_foe_hp(value):
        """The battler and gParties[B_TRAINER_OPPONENT_A][0], which the roamer saves from."""
        g.write(g.syms["gBattleMons"] + lay[6] + lay[10], value, 2)
        g.write(g.syms["gParties"] + 6 * stride + stride - 14, value, 2)
    set_foe_hp(foe["maxhp"] // 2)
    fight(g, "run")
    return_to_field(g)
    g.frame(60)
    after = active(latias)
    assert after and after[0]["personality"] == rec["personality"] and after[0]["hp"] == foe["maxhp"] // 2, (rec, after)
    save_reload(g)
    again = active(latias)
    assert again and again[0]["personality"] == rec["personality"] and again[0]["hp"] == foe["maxhp"] // 2, again
    assert g.flag("FLAG_POX_EON_DUO_RELEASED") and active(latios)
    print("  ok  LATIAS keeps its personality and HP after running, and across a save/reload")

    poke_ball, master_ball = const("ITEM_POKE_BALL", "items.h"), const("ITEM_MASTER_BALL", "items.h")
    run_code(g, opcode(g, "removeitem") + struct.pack("<HH", poke_ball, 20))
    give_item(g, master_ball, 1)
    foe = meet(latias, "ball")
    assert throw_ball(g) == 1
    for _ in range(3000):
        if in_overworld(g) and g.u8(g.syms["sGlobalScriptContextStatus"]) == 2:
            break
        g.tap(K.KEY_B, hold=1, wait=6)
    assert g.flag("FLAG_POX_CAUGHT_LATIAS") and not active(latias), "LATIAS not caught"
    assert active(latios) and not g.flag("FLAG_POX_CAUGHT_LATIOS")
    print("  ok  LATIAS caught (flag set, slot inactive); LATIOS still roams")

    # 4. Knock LATIOS out; the Hall of Fame respawn brings it back, not LATIAS.
    foe = meet(latios, "attack")
    set_foe_hp(1)
    fight(g, "attack")
    return_to_field(g)
    g.frame(60)
    assert not active(latios) and not g.flag("FLAG_POX_CAUGHT_LATIOS"), roamers()
    run_code(g, opcode(g, "call") + struct.pack("<I", g.syms["PoxPostgame_Respawn"]))
    assert len(active(latios)) == 1 and not active(latias), roamers()
    run_code(g, opcode(g, "call") + struct.pack("<I", g.syms["PoxPostgame_Respawn"]))
    assert len(active(latios)) == 1 and len([r for r in roamers() if r["active"]]) == 1, roamers()
    print("  ok  knocked-out LATIOS respawns at the Hall of Fame; caught LATIAS never does; no duplicates")

    give_item(g, master_ball, 1)
    foe = meet(latios, "ball")
    assert throw_ball(g) == 1
    for _ in range(3000):
        if in_overworld(g) and g.u8(g.syms["sGlobalScriptContextStatus"]) == 2:
            break
        g.tap(K.KEY_B, hold=1, wait=6)
    assert g.flag("FLAG_POX_CAUGHT_LATIOS") and not any(r["active"] for r in roamers()), roamers()
    print("  ok  LATIOS caught; no roamer left")

    # 5. The OLDALE researcher. Both are caught and still in the party.
    def soul_dews():
        n = 0
        for qty in (1, 2):
            assert run_code(g, opcode(g, "checkitem") + struct.pack("<HH", soul_dew, qty))
            n += g.u16(g.syms["gSpecialVar_Result"])
        return n

    g.warp(DEVON3, 8, 4)
    g.frame(60)
    r = talk(g, K.KEY_UP, max_taps=400)
    assert "SOUL DEW" not in " ".join(r["text"]) and "EON" not in " ".join(r["text"]), r["text"]
    settle(g)
    assert soul_dews() == 0 and not g.flag("FLAG_POX_GOT_SOUL_DEW")
    g.warp("OldaleTown", 9, 9)
    g.frame(60)
    # Caught is not enough: he asks until both are in the party.
    from test_postgame_deoxys import party
    machop = const("SPECIES_MACHOP", "species.h")
    party(g, [(machop, 20)])
    r = talk(g, K.KEY_LEFT, max_taps=400)
    assert "One is red" in " ".join(r["text"]), r["text"]
    settle(g)
    assert soul_dews() == 0 and not g.flag("FLAG_POX_GOT_SOUL_DEW")
    party(g, [(machop, 20), (latios, 60), (latias, 60)])
    r = talk(g, K.KEY_LEFT, max_taps=600)
    text = " ".join(r["text"])
    assert "red one AND the blue one" in text and "These must be LATIOS and LATIAS" in text, r["text"]
    settle(g)
    assert g.flag("FLAG_POX_GOT_SOUL_DEW") and soul_dews() == 1
    r = talk(g, K.KEY_LEFT, max_taps=400)
    assert "set of footprints" in " ".join(r["text"]), r["text"]
    settle(g)
    assert soul_dews() == 1
    shot(g, "eon_researcher_after")
    print("  ok  MR. STONE has no SOUL DEW; the researcher gives exactly one for both roamers in the party, once")
    print("\nPASS: Eon duo")


if __name__ == "__main__":
    static_checks()
    if "--static" not in sys.argv:
        emulator_checks()
