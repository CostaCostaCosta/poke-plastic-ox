#!/usr/bin/env python3
"""Battle moves that once hung the game, played in mGBA.

* Charge: the player's POKeMON and a wild POKeMON (every move slot Charge)
  both use Charge for several turns; the battle must keep returning to the
  action menu (no hang in the effect script or the animation).
* Weather indicator: after Sandstorm, the action menu shows the weather
  indicator (B_SHOW_WEATHER_INDICATOR) instead of a per-turn weather line.
* Item indicator: both sides hold Leftovers; no icon shows before the first
  heal, and once Leftovers has healed, each healthbox shows the Leftovers
  icon (B_SHOW_ITEM_INDICATOR).
"""
import struct
import sys

from pox_fixtures import game, shot
from test_sudowoodo_v1 import const, opcode, begin_code, in_overworld
from walklib import K


def start_wild(g, species, level):
    begin_code(g, opcode(g, 'setwildbattle') + struct.pack('<HBHHBH', species, level, 0, 0, 0, 0)
               + opcode(g, 'dowildbattle') + opcode(g, 'releaseall') + opcode(g, 'end'))
    for _ in range(600):
        g.frame(10)
        if g.u32(g.syms['gBattleTypeFlags']):
            return
    raise AssertionError('wild battle did not start')


def use_move_turns(g, move, turns, foe_move=None, timeout=6000):
    lay = [g.u32(g.syms['gMetamonTestLayout'] + i * 4) for i in range(16)]
    base = g.syms['gBattleMons']
    done, frames, waiting = 0, 0, True
    while done < turns:
        if frames > timeout:
            shot(g, 'battle_moves_hang')
            raise AssertionError(f'battle hung using move {move} (turn {done + 1})')
        if g.controller('HandleInputChooseAction'):
            for b, m in ((0, move), (1, foe_move or move)):
                mon = base + b * lay[6]
                for slot in range(4):
                    g.write(mon + lay[7] + slot * 2, m, 2)
                    g.write(mon + lay[12] + slot, 30)
                g.write(mon + lay[10], 500, 2)
                g.write(mon + lay[11], 500, 2)
            if not waiting:
                done += 1
                frames = 0
                if done >= turns:
                    break
            waiting = False
            g.write(g.syms['gActionSelectionCursor'], 0)
            g.tap(K.KEY_A, hold=1, wait=4)
        elif g.controller('HandleInputChooseMove'):
            g.write(g.syms['gMoveSelectionCursor'], 0)
            g.tap(K.KEY_A, hold=1, wait=4)
        else:
            g.tap(K.KEY_A, hold=1, wait=4)
        frames += 5
    return done


def weather_indicator_active(g):
    func = g.syms['Task_WeatherIndicatorHandler'] | 1
    for t in range(16):
        task = g.syms['gTasks'] + t * 40
        if g.u8(task + 4) and (g.u32(task) | 1) == func:
            return True
    return False


def item_indicators(g):
    """(visible, total) item-indicator sprites in use."""
    func = g.syms['SpriteCb_ItemIndicator'] | 1
    visible = total = 0
    for i in range(64):
        spr = g.syms['gSprites'] + i * 0x44
        if not g.u8(spr + 0x3E) & 1 or (g.u32(spr + 0x1C) | 1) != func:
            continue
        total += 1
        visible += not g.u8(spr + 0x3E) & 4
    return visible, total


def leftovers_turn(g, setup):
    """Advance to the next action menu; on the first, give both battlers
    Leftovers and leave them below max HP."""
    lay = [g.u32(g.syms['gMetamonTestLayout'] + i * 4) for i in range(16)]
    base = g.syms['gBattleMons']
    for _ in range(1500):
        if g.controller('HandleInputChooseAction'):
            if setup:
                for b in (0, 1):
                    mon = base + b * lay[6]
                    g.write(mon + lay[8], const('ITEM_LEFTOVERS', 'items.h'), 2)
                    g.write(mon + lay[11], 500, 2)
                    g.write(mon + lay[10], 300, 2)
                    for slot in range(4):
                        g.write(mon + lay[7] + slot * 2, const('MOVE_SPLASH', 'moves.h'), 2)
                        g.write(mon + lay[12] + slot, 30)
            return
        if g.controller('HandleInputChooseMove'):
            g.write(g.syms['gMoveSelectionCursor'], 0)
        g.tap(K.KEY_A, hold=1, wait=4)
    shot(g, 'battle_item_indicator_hang')
    raise AssertionError('never reached the action menu')


def main():
    g = game()
    charge = const('MOVE_CHARGE', 'moves.h')
    start_wild(g, const('SPECIES_PIKACHU', 'species.h'), 30)
    turns = use_move_turns(g, charge, 4)
    print(f'PASS Charge used by player and wild foe for {turns} turns without hanging', flush=True)

    g = game()
    start_wild(g, const('SPECIES_PIKACHU', 'species.h'), 30)
    use_move_turns(g, const('MOVE_SANDSTORM', 'moves.h'), 2, foe_move=charge)
    assert g.u32(g.syms['gBattleWeather']), 'Sandstorm did not set battle weather'
    g.frame(40)  # let the indicator slide in
    shot(g, 'battle_weather_indicator')
    assert weather_indicator_active(g), 'no weather indicator on the action menu during Sandstorm'
    print('PASS weather indicator shown on the action menu during Sandstorm', flush=True)

    g = game()
    start_wild(g, const('SPECIES_PIKACHU', 'species.h'), 30)
    leftovers_turn(g, setup=True)
    g.frame(10)
    visible, total = item_indicators(g)
    assert total == 2, f'expected an item indicator sprite per battler, found {total}'
    assert visible == 0, 'item indicator shown before Leftovers was revealed'
    g.write(g.syms['gActionSelectionCursor'], 0)
    g.tap(K.KEY_A, hold=1, wait=4)  # Fight; leftovers_turn picks Splash
    for _ in range(20):
        if not g.controller('HandleInputChooseAction'):
            break
        g.frame(4)
    leftovers_turn(g, setup=False)
    g.frame(10)
    shot(g, 'battle_item_indicator')
    visible, total = item_indicators(g)
    assert visible == 2, f'Leftovers healed but {visible}/2 item indicators are visible'
    print('PASS Leftovers icon appears on both healthboxes once Leftovers has healed', flush=True)


if __name__ == '__main__':
    sys.exit(main())
