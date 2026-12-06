#!/usr/bin/env python3
"""Candy Bag level picker in the real ROM.

The Candy Bag opens a quantity picker ("Raise X by how many levels?") on the
party menu instead of giving one level per use. This harness drives the real
party menu with D-pad/A/B input and proves:

  * the picker opens for the chosen Pokémon and starts at x01;
  * UP raises the count and A applies exactly that many levels;
  * B cancels without changing the level or consuming anything;
  * DOWN from x01 wraps to the maximum, which stops at the level cap;
  * at the cap the bag has no effect and no picker opens.

    plastic_ox/bin/pox-mgba-python plastic_ox/demo/test_candy_bag.py

Setup writes emulator RAM only (party, badge flags); never ROM or saves.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from test_sudowoodo_v1 import SudoGame, const
from test_daycare import give_mon, party_mon, stride
from walklib import K

SPECIES_MAGIKARP = const('SPECIES_MAGIKARP', 'species.h')  # no level-up moves 5..14, no evolution below 20
ITEM_CANDY_BAG = const('ITEM_CANDY_BAG', 'items.h')
CAP_NO_BADGES = 13


def level(g):
    return g.u8(party_mon(g, 0) + stride(g) - 20 + 4)


def in_overworld(g):
    main = g.syms['gMain']
    return g.u32(main + 4) & ~1 == g.syms['CB2_Overworld'] & ~1


def open_party(g):
    main = g.syms['gMain']
    g.write(g.syms['gSpecialVar_ItemId'], ITEM_CANDY_BAG, 2)
    g.write(g.syms['gItemUseCB'], g.syms['ItemUseCB_RareCandy'] | 1, 4)
    g.write(main + 8, g.syms['CB2_ReturnToField'] | 1, 4)
    g.write(main + 0x438, 0)
    g.write(main + 4, g.syms['CB2_ShowPartyMenuForItemUse'] | 1, 4)
    g.frame(150)


def picker_open(g):
    return g.u32(g.syms['gTasks']) and any(
        g.u32(g.syms['gTasks'] + i * 40) & ~1 == g.syms['Task_CandyBagChooseLevels'] & ~1 for i in range(16))


def back_to_field(g, key=K.KEY_B, limit=80):
    """Clear the level-up messages until the party menu hands back control."""
    main = g.syms['gMain']
    for _ in range(limit):
        if g.u32(main + 4) & ~1 != g.syms['CB2_UpdatePartyMenu'] & ~1:
            g.frame(60)
            return
        g.tap(key, hold=2, wait=20)
    raise AssertionError('party menu never closed')


def use(g, presses, shot=None):
    """Open the bag on slot 0, press A, then the given picker keys."""
    open_party(g)
    g.tap(K.KEY_A, hold=2, wait=60)          # choose the lead Pokémon
    opened = picker_open(g)
    if opened:
        assert g.u16(g.syms['sCandyBagQuantity']) == 1, 'picker must start at x01'
        for key in presses:
            g.tap(key, hold=2, wait=12)
        if shot:
            g.shot(shot)
        chosen = g.u16(g.syms['sCandyBagQuantity'])
        g.tap(K.KEY_A if presses[-1:] != [K.KEY_B] else K.KEY_B, hold=2, wait=40)
    else:
        chosen = None
    back_to_field(g)
    return opened, chosen


if __name__ == '__main__':
    g = SudoGame()
    for i in range(8):
        g.flag('FLAG_BADGE%02d_GET' % (i + 1), False)
    assert g.count() == 0, g.count()
    give_mon(g, SPECIES_MAGIKARP, 5)
    assert level(g) == 5, level(g)

    opened, chosen = use(g, [K.KEY_UP] * 3, shot='candy_bag_picker.png')
    assert opened and chosen == 4 and level(g) == 9, (opened, chosen, level(g))
    print('ok  picker opens at x01; UP x3 -> x04 gives exactly four levels (5 -> 9)')

    opened, chosen = use(g, [K.KEY_UP, K.KEY_B])
    assert opened and level(g) == 9, (opened, level(g))
    print('ok  B cancels the picker; level unchanged')

    opened, chosen = use(g, [K.KEY_DOWN])
    assert opened and chosen == CAP_NO_BADGES - 9 and level(g) == CAP_NO_BADGES, (opened, chosen, level(g))
    print('ok  DOWN from x01 wraps to the maximum, which stops at the level cap (13)')

    opened, chosen = use(g, [])
    assert not opened and level(g) == CAP_NO_BADGES, (opened, level(g))
    print('ok  at the level cap the Candy Bag has no effect and no picker opens')
    print('all candy bag checks passed')
