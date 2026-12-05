#!/usr/bin/env python3
"""Switching off mid-battle counts as a loss (src/plastic_ox_reset_loss.c).

    plastic_ox/bin/pox-mgba-python plastic_ox/demo/test_reset_loss.py

* Gym leader (CLAIR): the game saves as the battle starts; a reset and
  Continue lands back in the Gym with one more whiteout on the trainer card.
* Battle Frontier (BATTLE TOWER): the save is made before the party is lent
  level 100; a reset and Continue ends the streak, adds a FRONTIER PASS loss,
  leaves the trainer card alone and the party at its own levels.
* A battle that finishes normally clears the marker.
* Static: Giovanni, the MT. MOON and POKeMON TOWER Rockets and every Leader are
  guarded; ordinary trainers are not.
"""
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from pox_fixtures import ROOT, at, finish_trainer, game, shot  # noqa: E402
from test_frontier import (champion, const_var, drive, idle, in_battle, party_levels,  # noqa: E402
                           stand_at_desk, whiteouts)
from walklib import K  # noqa: E402

PENDING = const_var('VAR_POX_PENDING_BATTLE')
GYM, GYM_VAR, CLAIR_FRONT = 'PlasticOx_ClairGym', 0x4091, (20, 6)


def static_checks():
    src = (ROOT / 'src/plastic_ox_reset_loss.c').read_text()
    for t in ('GIOVANNI', 'MOON_TEAM_ROCKET_GRUNT', 'MOON_TEAM_ROCKET_GRUNT_2', 'MOON_TEAM_ROCKET_GRUNT_3',
              'MOON_TEAM_ROCKET_GRUNT_4', 'TOWERGRUNT1', 'TOWERGRUNT2', 'TOWERGRUNT3'):
        assert f'TRAINER_PLASTIC_OX_{t},' in src, t
    assert 'TRAINER_CLASS_LEADER' in src
    inc = (ROOT / 'data/scripts/plastic_ox_frontier.inc').read_text()
    assert inc.count('special PoxFrontier_SaveBeforeBattle') == 7 and inc.count('special PoxFrontier_SaveAfterBattle') == 14
    print('ok  static: guarded story trainers and Frontier save points', flush=True)


def reset_continue(g):
    g.core.reset()
    g.frame(400)
    g.tap(K.KEY_START, wait=100)
    g.tap(K.KEY_A, wait=500)
    assert g.u32(g.syms['gMain'] + 4) & ~1 == g.syms['CB2_Overworld'] & ~1, g.describe()


def start_battle(g):
    for _ in range(200):
        g.tap(K.KEY_A, hold=2, wait=10)
        if in_battle(g):
            return
    shot(g, 'reset_loss_no_battle')
    raise AssertionError('battle never started')


def gym():
    g = game()
    g.test_water = False
    g.flag('FLAG_POX_STORY_SPACE_CENTER', True)
    g.setvar(GYM_VAR, 4)
    g.warp(GYM, *CLAIR_FRONT)
    g.frame(60)
    before = whiteouts(g)
    assert before < 100, before
    g.hold(K.KEY_UP, 2)
    start_battle(g)
    clair = g.var(PENDING)
    assert clair != 0, 'no pending marker as the leader battle started'
    reset_continue(g)
    assert at(g, GYM), g.describe()
    assert whiteouts(g) == before + 1, ('reset not counted', before, whiteouts(g))
    assert g.var(PENDING) == 0
    print(f'ok  gym leader: reset mid-battle -> Continue in the Gym, whiteouts {before} -> {before + 1}', flush=True)

    # Finishing the battle clears the marker (in RAM; a later save keeps it clear).
    g.hold(K.KEY_UP, 2)
    start_battle(g)
    finish_trainer(g, True)
    drive(g, idle, taps=600)
    assert g.var(PENDING) == 0, g.var(PENDING)
    print('ok  gym leader: a finished battle clears the marker', flush=True)


def frontier():
    g = champion()
    streak, losses = const_var('VAR_POX_FRONTIER_STREAK_OU'), const_var('VAR_POX_FRONTIER_LOSSES')
    g.setvar(streak, 12)
    own = party_levels(g)
    before = whiteouts(g)
    stand_at_desk(g, 'OU')
    drive(g, in_battle, taps=600)
    reset_continue(g)
    assert at(g, 'BattleFrontier_BattleTowerLobby'), g.describe()
    assert g.var(streak) == 0 and g.var(losses) == 1, (g.var(streak), g.var(losses))
    assert whiteouts(g) == before, (before, whiteouts(g))
    assert party_levels(g) == own, (party_levels(g), own)
    print('ok  Frontier: reset mid-battle ends the streak and adds a PASS loss; levels are the party\'s own', flush=True)

    # A finished challenge saves again with the marker cleared: a reset afterwards costs nothing.
    g.setvar(streak, 3)
    g.clear_text()
    g.tap(K.KEY_UP, hold=2, wait=8)
    drive(g, in_battle, taps=600)
    finish_trainer(g, True)
    drive(g, idle, taps=300)
    reset_continue(g)
    assert g.var(streak) == 4 and g.var(losses) == 1, (g.var(streak), g.var(losses))
    print('ok  Frontier: a won challenge is saved; resetting afterwards keeps the streak', flush=True)


if __name__ == '__main__':
    static_checks()
    gym()
    frontier()
    print('PASS: reset counts as a loss', flush=True)
