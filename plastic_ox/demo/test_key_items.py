#!/usr/bin/env python3
"""The key-items pocket holds 60 and old saves migrate into it.

The pocket moved from SaveBlock1 bag.keyItems (30 slots, kept as a legacy array so
SaveBlock1 does not shift) to SaveBlock3 poxKeyItems (60 slots). See src/item.c.

  capacity  a new game has the SaveBlock3 magic, and 45 distinct key items all fit
  migrate   a save from before the move (key items in SaveBlock1, no magic) is
            moved into SaveBlock3 on Continue, and can then take more than 30

Usage: pox-mgba-python plastic_ox/demo/test_key_items.py [capacity|migrate|all]
"""
import re
import struct
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from pox_fixtures import game, save_reload  # noqa: E402
from test_sudowoodo_v1 import POCKET_ITEMS, POCKET_KEY_ITEMS, bag, give_item, pocket  # noqa: E402
from walklib import POX_SB3_KEYITEMS_BYTES, POX_SB3_KEYITEMS_COUNT  # noqa: E402

ROOT = Path(__file__).resolve().parents[2]
MAGIC = 0x4B584F50  # "POXK"
LEGACY_SLOTS = 30


def key_item_ids():
    ids = {n: int(v) for n, v in re.findall(r'\b(ITEM_\w+)\s*=\s*(\d+)', (ROOT / 'include/constants/items.h').read_text())}
    src = (ROOT / 'src/data/items.h').read_text()
    out = []
    for chunk in src.split('\n    [')[1:]:
        name = chunk.split(']', 1)[0]
        pocket_line = re.search(r'\.pocket\s*=\s*(\w+)', chunk)
        if pocket_line and pocket_line[1] == 'POCKET_KEY_ITEMS' and name in ids and ids[name] not in out:
            out.append(ids[name])
    return out


def sb3_key_block(g):
    return g.u32(g.syms['gSaveBlock3Ptr']) + g.sizes['gSaveblock3'] - POX_SB3_KEYITEMS_BYTES


def legacy_slots(g):
    items_slots, items_cap = pocket(g, POCKET_ITEMS)  # bag.items is right before bag.keyItems
    return items_slots + 4 * items_cap


def held_ids(g):
    slots, cap = pocket(g, POCKET_KEY_ITEMS)
    return [g.u16(slots + 4 * i) for i in range(cap) if g.u16(slots + 4 * i)]


def suite_capacity():
    g = game()
    block = sb3_key_block(g)
    slots, cap = pocket(g, POCKET_KEY_ITEMS)
    assert g.u32(block) == MAGIC, hex(g.u32(block))
    assert (slots, cap) == (block + 4, POX_SB3_KEYITEMS_COUNT), (hex(slots), cap, hex(block))
    have = set(held_ids(g))
    want = [i for i in key_item_ids() if i not in have][:45 - len(have)]
    for item in want:
        give_item(g, item)
    for item in want:
        assert bag(g, item) == 1, item
    assert len(held_ids(g)) == 45, len(held_ids(g))
    print('ok  capacity: pocket is SaveBlock3, 60 slots, 45 key items held')


def suite_migrate():
    g = game()
    block = sb3_key_block(g)
    slots, _ = pocket(g, POCKET_KEY_ITEMS)
    have = set(held_ids(g))
    want = [i for i in key_item_ids() if i not in have][:LEGACY_SLOTS - len(have)]
    for item in want:
        give_item(g, item)
    before = held_ids(g)
    assert len(before) == LEGACY_SLOTS, len(before)
    # Rewind to the old layout: raw (still encrypted) slots back into SaveBlock1, no magic.
    raw = g.read(slots, 4 * LEGACY_SLOTS) if hasattr(g, 'read') else bytes(g.u8(slots + i) for i in range(4 * LEGACY_SLOTS))
    legacy = legacy_slots(g)
    for i, b in enumerate(raw):
        g.write(legacy + i, b)
    for i in range(POX_SB3_KEYITEMS_BYTES):
        g.write(block + i, 0)
    save_reload(g)
    block = sb3_key_block(g)
    assert g.u32(block) == MAGIC, 'migration did not run on Continue'
    assert held_ids(g) == before, (held_ids(g), before)
    for item in before:
        assert bag(g, item) == 1, ('quantity lost in migration', item)
    legacy = legacy_slots(g)
    assert all(g.u8(legacy + i) == 0 for i in range(4 * LEGACY_SLOTS)), 'legacy SaveBlock1 slots not cleared'
    extra = [i for i in key_item_ids() if i not in before][:10]
    for item in extra:
        give_item(g, item)
        assert bag(g, item) == 1, ('could not exceed 30 after migration', item)
    save_reload(g)
    assert len(held_ids(g)) == LEGACY_SLOTS + 10 and g.u32(sb3_key_block(g)) == MAGIC
    print('ok  migrate: 30 legacy key items moved to SaveBlock3 on Continue, 40 survive a second save')


SUITES = {'capacity': suite_capacity, 'migrate': suite_migrate}

if __name__ == '__main__':
    arg = sys.argv[1] if len(sys.argv) > 1 else 'all'
    for name, fn in SUITES.items():
        if arg in (name, 'all'):
            fn()
