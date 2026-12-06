#!/usr/bin/env python3
"""Secret Base Key and the PokéNav cleanup.

* The Route 111 secret-base kid hands over ITEM_SECRET_BASE_KEY on the first
  talk (no yes/no) and sets FLAG_RECEIVED_SECRET_POWER.
* With the key and no Secret Power mon, a Route 111 rock-wall indent opens and
  the player enters a secret base; without the key it is only an indent.
* A former Match Call trainer (Route 102 CALVIN) still battles, and neither the
  win nor the rematch-less talk afterwards mentions the PokéNav or registering.

    plastic_ox/bin/pox-mgba-python plastic_ox/demo/test_secret_base_key.py

Setup writes emulator RAM only (flags, items, position); never ROM or saves.
"""
import sys

from pox_fixtures import game, finish_trainer
from test_sudowoodo_v1 import K, talk, const, give_item, bag, wait_for_battle, settle

KEY = const('ITEM_SECRET_BASE_KEY', 'items.h')


def text_of(r):
    return ' '.join(r['text']).replace('\n', ' ')


def no_pokenav(s):
    low = s.lower()
    return 'pokénav' not in low and 'pokenav' not in low and 'register' not in low


def test_kid_gives_key():
    g = game()
    g.warp('Route111', 13, 21)
    g.frame(120)
    assert bag(g, KEY) == 0
    r = talk(g, K.KEY_UP)
    t = text_of(r)
    assert 'spare key' in t and 'Secret Base Key' in t.replace('SECRET BASE KEY', 'Secret Base Key'), r
    assert bag(g, KEY) == 1, bag(g, KEY)
    assert g.flag('FLAG_RECEIVED_SECRET_POWER'), 'secret power flag not set'
    print('ok  Route 111 kid gives the Secret Base Key on the first talk', flush=True)


def test_key_opens_base():
    g = game()
    g.warp('Route111', 24, 37)
    g.frame(120)
    r = talk(g, K.KEY_UP)
    t = text_of(r)
    assert 'indent' in t and 'Use the' not in t, r
    start = (g.state()['group'], g.state()['num'])
    give_item(g, KEY)
    r = talk(g, K.KEY_UP, max_taps=400)
    t = text_of(r)
    assert 'Use the Secret Base Key' in t and 'used the Secret Base Key' in t and 'small cavern' in t, r
    g.frame(240)
    d = g.describe()
    here = (g.state()['group'], g.state()['num'])
    assert sorted(here) == [9, 25] and here != start, (start, here, d)      # MAP_SECRET_BASE_YELLOW_CAVE2
    print('ok  key opens a Route 111 indent without Secret Power; player enters', d, flush=True)


def test_trainer_no_pokenav():
    g = game()
    g.warp('Route102', 33, 15)
    g.frame(120)
    r = talk(g, K.KEY_UP)
    assert r['battle'] and wait_for_battle(g), r
    assert no_pokenav(text_of(r)), r
    g.clear_text()
    finish_trainer(g, True)
    settle(g)
    assert no_pokenav(g.text()), g.text()
    r = talk(g, K.KEY_UP)
    assert r['dialogue'] and not r['battle'] and no_pokenav(text_of(r)), r
    print('ok  CALVIN battles; no PokéNav/registration lines after the win or on re-talk', flush=True)


if __name__ == '__main__':
    failed = 0
    for fn in (test_kid_gives_key, test_key_opens_base, test_trainer_no_pokenav):
        try:
            fn()
        except AssertionError as e:
            failed += 1
            print('FAIL', fn.__name__, e, flush=True)
    sys.exit(1 if failed else 0)
