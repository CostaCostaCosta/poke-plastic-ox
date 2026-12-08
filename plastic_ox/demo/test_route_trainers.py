#!/usr/bin/env python3
"""Route tier pass: re-armed and newly armed route trainers battle as themselves
and their Pokemon fight at max friendship.

For each case this warps below the trainer, walks into or talks to them until
a trainer battle starts, then checks:
  * gTrainerBattleParameter names the expected trainer id;
  * the opponent's lead (gBattleMons[1]) has friendship 255, so Return hits at
    full power (src/battle_main.c defaults unset Happiness to MAX_FRIENDSHIP);
  * its level is at least the first Pokemon's in src/data/trainers.party
    (level scaling can lift an opening party to the player's level).

Run after building pokeemerald.gba:
  plastic_ox/bin/pox-mgba-python plastic_ox/demo/test_route_trainers.py
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(Path(__file__).resolve().parent))

from test_story import StoryGame  # noqa: E402
from walklib import K  # noqa: E402

# (map, object script, trainer id)
CASES = [
    ("Route44_hns", "PoxRouteTrainer_Route44", "TRAINER_PLASTIC_OX_ROUTE44"),
    ("Route24_hns", "PoxRouteTrainer_Route24", "TRAINER_PLASTIC_OX_ROUTE24"),
    ("Route35_hns", "PoxRouteTrainer_Route35Drew", "TRAINER_DREW"),
    ("Route35_hns", "PoxRouteTrainer_Route35Joey", "TRAINER_JOEY"),
    ("Route34_hns", "PoxRouteTrainer_Route34Larry", "TRAINER_LARRY"),
    ("Route34_hns", "PoxRouteTrainer_Route34Carol", "TRAINER_CAROL"),
    ("Route119", "Route119_EventScript_Catherine", "TRAINER_CATHERINE_1"),
    ("Route110", "Route110_EventScript_Jaclyn", "TRAINER_JACLYN"),
    ("Route115", "Route115_EventScript_Koichi", "TRAINER_KOICHI"),
    ("Route8_Frlg", "PoxIsles_TrainerJanice", "TRAINER_JANICE"),
    ("Route8_Frlg", "PoxIsles_TrainerWalter1", "TRAINER_WALTER_1"),
]
BATTLE_MON_SIZE = 140      # sizeof(struct BattlePokemon), arm-none-eabi-gcc
MOVES_OFFSET = 12          # offsetof(struct BattlePokemon, moves)
LEVEL_OFFSET = 44          # offsetof(struct BattlePokemon, level)
FRIENDSHIP_OFFSET = 45     # offsetof(struct BattlePokemon, friendship)
BADGES = ["FLAG_POX_STORY_STARTER", "FLAG_ADVENTURE_STARTED"] + [
    f"FLAG_BADGE0{i}_GET" for i in range(1, 9)] + [
    "FLAG_POX_STORY_FUJI", "FLAG_POX_STORY_SPACE_CENTER", "FLAG_POX_STORY_WEATHER"]


def lead_level(trainer: str) -> int:
    party = (ROOT / "src/data/trainers.party").read_text()
    block = re.search(rf"^=== {trainer} ===$(.*?)(?=^=== |\Z)", party, re.M | re.S)[1]
    return int(re.search(r"^Level: (\d+)", block, re.M)[1])


MOVE_IDS = {name: int(num) for name, num in re.findall(
    r"^\s*(MOVE_\w+) = (\d+),", (ROOT / "include/constants/moves.h").read_text(), re.M)}


def lead_moves(trainer: str) -> list[str]:
    """The lead's moves in src/data/trainers.party, as MOVE_ constants."""
    party = (ROOT / "src/data/trainers.party").read_text()
    block = re.search(rf"^=== {trainer} ===$(.*?)(?=^=== |\Z)", party, re.M | re.S)[1]
    lead = re.split(r"\n\s*\n", block.strip())
    lead = next(chunk for chunk in lead if re.search(r"^Level: ", chunk, re.M))
    return ["MOVE_" + re.sub(r"[^A-Z0-9]+", "_", m.upper()).strip("_")
            for m in re.findall(r"^- (.+)$", lead, re.M)]


def object_xy(mapname: str, script: str) -> tuple[int, int]:
    for o in json.loads((ROOT / f"data/maps/{mapname}/map.json").read_text())["object_events"]:
        if o["script"] == script:
            assert o.get("flag", "0") != "FLAG_POX_HIDE_UNUSED_ACTOR", (mapname, script)
            return o["x"], o["y"]
    raise AssertionError((mapname, script))


def main() -> None:
    failures = []
    for mapname, script, trainer in CASES:
        g = StoryGame()
        g.run("Pox_Treecko")
        for flag in BADGES:
            try:
                g.flag(flag, True)
            except Exception:
                pass
        x, y = object_xy(mapname, script)
        started = False
        # Approach from below first, then the other sides (some trainers
        # stand against a ledge or wall).
        for dx, dy, key in ((0, 1, K.KEY_UP), (0, -1, K.KEY_DOWN),
                            (-1, 0, K.KEY_RIGHT), (1, 0, K.KEY_LEFT)):
            g.warp(mapname, x + dx, y + dy)
            g.frame(30)
            g.hold(key, 2)
            g.frame(12)
            for _ in range(60):
                g.tap(K.KEY_A, hold=2, wait=10)
                if g.u32(g.syms["gBattleTypeFlags"]) & 8:
                    started = True
                    break
            if started:
                break
        if not started:
            g.shot(f"/tmp/pox_route_trainer_{trainer}_failed.png")
            failures.append(f"{trainer}: battle never started at {mapname} ({x},{y + 1})")
            continue
        g.frame(600)
        got = g.u16(g.syms["gTrainerBattleParameter"] + 2)
        want = g.const(trainer)
        mon = g.syms["gBattleMons"] + BATTLE_MON_SIZE
        level, friendship = g.u8(mon + LEVEL_OFFSET), g.u8(mon + FRIENDSHIP_OFFSET)
        if got != want:
            failures.append(f"{trainer}: battle loaded trainer id {got}, expected {want}")
        elif level < lead_level(trainer):
            # Level scaling may lift an early party to the player's level.
            failures.append(f"{trainer}: lead is Lv{level}, party file says Lv{lead_level(trainer)}")
        elif friendship != 255:
            failures.append(f"{trainer}: lead friendship {friendship}, expected 255")
        elif sorted(g.u16(mon + MOVES_OFFSET + 2 * i) for i in range(4)) != sorted(
                MOVE_IDS[m] for m in lead_moves(trainer)):
            failures.append(f"{trainer}: lead moves in battle differ from the party file "
                            f"{lead_moves(trainer)}")
        else:
            print(f"  ok  {mapname:14} {trainer} id {got} lead Lv{level} friendship {friendship}, "
                  f"moves {', '.join(m[5:] for m in lead_moves(trainer))}", flush=True)
        g.shot(f"/tmp/pox_route_trainer_{trainer}.png")
    # Route 101's Youngster is an ordinary NPC: talking to him never battles.
    g = StoryGame()
    g.run("Pox_Treecko")
    x, y = object_xy("Route101", "Route101_EventScript_Youngster")
    battled = talked = False
    idle = lambda: g.u8(g.syms["sGlobalScriptContextStatus"]) == 2
    for dx, dy, key in ((0, 1, K.KEY_UP), (0, -1, K.KEY_DOWN),
                        (-1, 0, K.KEY_RIGHT), (1, 0, K.KEY_LEFT)):
        g.warp("Route101", x + dx, y + dy)
        g.frame(30)
        g.hold(key, 2)
        g.frame(12)
        g.tap(K.KEY_A, hold=2, wait=20)
        if idle():
            continue
        talked = True
        for _ in range(40):
            battled |= bool(g.u32(g.syms["gBattleTypeFlags"]) & 8)
            if idle():
                break
            g.tap(K.KEY_A, hold=2, wait=10)
        break
    if not talked:
        failures.append("Route101 Youngster: could not start his dialogue")
    if battled:
        failures.append("Route101 Youngster started a battle; he should be an NPC")
    else:
        print("  ok  Route101       Youngster talks without battling", flush=True)
    if failures:
        print("\n".join("FAIL: " + f for f in failures))
        raise SystemExit(1)
    print(f"\nPASS: {len(CASES)} route trainers battle at the right level with max friendship")


if __name__ == "__main__":
    main()
