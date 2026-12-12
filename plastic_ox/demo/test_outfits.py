#!/usr/bin/env python3
"""Player customisation, Phase 1 (plastic_ox/docs/customization.md).

Drives the real ROM and checks, for every registered outfit:
  intro     the new-game character creator sits between the gender question and the
            naming screen, and what is chosen there is what the player wakes up as
  api       the script commands (give / check / equip / get / count / buffer / award)
  states    on foot, both bikes, surfing and diving each resolve to that outfit's own
            sprite, survive a trip through the Outfit Box and keep the right palette
  motion    walking, running, cycling, bike tricks, the field-move pose and fishing all
            animate without the sprite leaving its frame table
  pics      the battle back pic and the Trainer Card front pic follow the outfit and colours
  box       the Outfit Box key item opens the screen, equips, recolours, and shows an
            unowned outfit as a locked silhouette that cannot be worn
  save      outfit, colours and ownership survive save + reset; a save from before the
            outfit system keeps its old look and is handed the Outfit Box

Usage: pox-mgba-python plastic_ox/demo/test_outfits.py [intro|api|states|motion|pics|box|save|all]
Screenshots: plastic_ox/demo/shots/outfit_*.png
"""
import re
import struct
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from walklib import GBA, K, POX_SB3_OUTFIT_BYTES, POX_SB3_KEYITEMS_BYTES  # noqa: E402

ROOT = Path(__file__).resolve().parents[2]
SHOTS = ROOT / 'plastic_ox/demo/shots'


def header_defines(path, prefix):
    return {n: int(v, 0) for n, v in re.findall(r'^#define (%s\w+)\s+(\d+|0x[0-9A-Fa-f]+)' % prefix,
                                                (ROOT / path).read_text(), re.M)}


OUTFITS = header_defines('include/constants/outfits.h', 'OUTFIT_')
OUTFIT_IDS = {n: v for n, v in OUTFITS.items() if n not in ('OUTFIT_NONE', 'OUTFIT_COUNT', 'OUTFIT_SAVE_CAPACITY')
              and not n.startswith('OUTFIT_LAYER')}
LAYER_SKIN, LAYER_HAIR, LAYER_PRIMARY, LAYER_SECONDARY = 0, 1, 2, 3
ITEM = lambda name: int(re.search(r'\b%s\s*=\s*(\d+)' % name, (ROOT / 'include/constants/items.h').read_text())[1])
ITEM_OUTFIT_BOX, ITEM_MACH_BIKE, ITEM_ACRO_BIKE, ITEM_OLD_ROD = (ITEM(n) for n in
    ('ITEM_OUTFIT_BOX', 'ITEM_MACH_BIKE', 'ITEM_ACRO_BIKE', 'ITEM_OLD_ROD'))

# enum PlayerAvatarState / PLAYER_AVATAR_FLAG_* (include/global.fieldmap.h)
STATES = ['NORMAL', 'MACH_BIKE', 'ACRO_BIKE', 'SURFING', 'UNDERWATER', 'FIELD_MOVE', 'FISHING', 'WATERING', 'VSSEEKER']
STATE_FLAG = {'NORMAL': 1 << 0, 'MACH_BIKE': 1 << 1, 'ACRO_BIKE': 1 << 2, 'SURFING': 1 << 3, 'UNDERWATER': 1 << 4}


def rgb(r, g, b):
    return r | g << 5 | b << 10


# The brightest entry of a recoloured layer is exactly the chosen colour (src/plastic_ox_outfit.c).
SKIN_DEEP = (7, rgb(14, 9, 6))
HAIR_PINK = (12, rgb(31, 18, 24))
CLOTH_TEAL = (6, rgb(7, 23, 23))
CLOTH_PURPLE = (9, rgb(20, 11, 27))


def shot(g, name):
    SHOTS.mkdir(exist_ok=True)
    g.fb.to_pil().convert('RGB').save(SHOTS / f'outfit_{name}.png')


def callback2(g):
    return g.u32(g.syms['gMain'] + 4) & ~1


def wait_callback(g, name, frames=900, mash=None):
    for _ in range(frames // 10):
        if callback2(g) == g.syms[name] & ~1:
            return
        if mash is None:
            g.frame(10)
        else:
            g.tap(mash, hold=1, wait=9)
    raise AssertionError(f'never reached {name}: {g.describe()}')


def task_active(g, name):
    fn = g.syms[name] & ~1
    return any(g.u8(g.syms['gTasks'] + i * 40 + 4) and g.u32(g.syms['gTasks'] + i * 40) & ~1 == fn for i in range(16))


# ------------------------------------------------------------------ save data

def outfit_block(g):
    """Address of struct PoxCustomization: the 16 bytes before the key-items block at the end of SaveBlock3."""
    return g.u32(g.syms['gSaveBlock3Ptr']) + g.sizes['gSaveblock3'] - POX_SB3_KEYITEMS_BYTES - 16


def outfit_state(g):
    a = outfit_block(g)
    owned = [i for i in range(64) if g.u8(a + i // 8) >> (i % 8) & 1]
    return dict(magic=g.u32(a - 4), owned=owned, outfit=g.u8(a + 8), colors=[g.u8(a + 9 + i) for i in range(4)])


def set_colors(g, colors):
    for i, c in enumerate(colors):
        g.write(outfit_block(g) + 9 + i, c)


def set_owned(g, outfit, owned):
    a = outfit_block(g) + outfit // 8
    g.write(a, (g.u8(a) & ~(1 << outfit % 8)) | (bool(owned) << outfit % 8))


# ------------------------------------------------------------------ player sprite

def player_object(g):
    return g.syms['gObjectEvents'] + g.u8(g.syms['gPlayerAvatar'] + 5) * (g.sizes['gObjectEvents'] // 16)


def player_gfx(g):
    return g.u16(player_object(g) + 4)          # struct ObjectEvent.graphicsId


def player_flags(g):
    return g.u8(g.syms['gPlayerAvatar'])


def player_sprite(g):
    return g.syms['gSprites'] + g.u8(g.syms['gPlayerAvatar'] + 4) * (g.sizes['gSprites'] // 65)


def obj_palette(g, slot, faded=False):
    base = g.syms['gPlttBufferFaded' if faded else 'gPlttBufferUnfaded'] + (256 + 16 * slot) * 2
    return [g.u16(base + 2 * i) for i in range(16)]


def player_palette(g):
    return obj_palette(g, g.u16(player_sprite(g) + 4) >> 12)


def obj_palettes(g):
    return [obj_palette(g, s) for s in range(16)]


def rom_palette(g, symbol):
    return [g.u16(g.syms[symbol] + 2 * i) for i in range(16)]


OW_PALETTE = {'OUTFIT_BRENDAN': 'gObjectEventPal_Brendan', 'OUTFIT_MAY': 'gObjectEventPal_May',
              'OUTFIT_RED': 'gObjectEventPal_PlayerFrlg', 'OUTFIT_LEAF': 'gObjectEventPal_PlayerFrlg',
              'OUTFIT_ETHAN': 'gObjectEventPal_Ethan', 'OUTFIT_KRIS': 'gObjectEventPal_Kris'}


# ------------------------------------------------------------------ scripts

def script(g, *parts, frames=240):
    from test_qol import opcode, begin_code
    code = b''.join(parts) + opcode(g, 'end')
    begin_code(g, code)
    for _ in range(frames // 5):
        g.frame(5)
        if g.u8(g.syms['sGlobalScriptContextStatus']) == 2:
            return
    raise AssertionError('script did not finish')


def native(g, name, *args):
    from test_qol import opcode
    return opcode(g, 'callnative') + struct.pack('<I', (g.syms[name] | 1) + 0x02000000) + b''.join(args)


def h(v):
    return struct.pack('<H', v)


def result(g):
    return g.u16(g.syms['gSpecialVar_Result'])


def cmd(g, name, *args):
    script(g, native(g, 'ScrCmd_' + name, *args))
    return result(g)


def outfit_gfx(g, state):
    """What the engine says the worn outfit's sprite for an avatar state is."""
    script(g, native(g, 'ScrCmd_setoutfitgfxvar', h(0x8005), bytes([STATES.index(state)])))
    return g.u16(g.syms['gSpecialVar_0x8005'])


def open_menu_from_script(g):
    from test_qol import opcode, begin_code
    # What 'special OpenOutfitMenuFromScript' (the openoutfitmenu macro) runs, reached by address.
    begin_code(g, opcode(g, 'callnative') + struct.pack('<I', g.syms['OpenOutfitMenuFromScript'] | 1)
               + opcode(g, 'waitstate') + opcode(g, 'end'))
    wait_callback(g, 'CB2_OutfitMenu')
    g.frame(40)


def close_menu(g):
    g.tap(K.KEY_B, hold=2, wait=10)
    wait_callback(g, 'CB2_Overworld')
    for _ in range(60):
        g.frame(5)
        if g.u8(g.syms['sGlobalScriptContextStatus']) == 2:
            break
    g.frame(40)


def field_game(spawn=('Route103', 10, 14)):
    from pox_fixtures import game
    g = game()
    g.warp(*spawn)
    g.frame(60)
    return g


# ------------------------------------------------------------------ suites

def suite_intro():
    """A real new game, as a girl who picks the last starter outfit and recolours it."""
    from test_story import StoryGame

    class Intro(StoryGame):
        def __init__(self):                 # symbols without the test boot fixture
            import test_story
            boot, check = test_story.boot_test_game, test_story.assert_test_player
            test_story.boot_test_game = test_story.assert_test_player = lambda g: None
            try:
                super().__init__()
            finally:
                test_story.boot_test_game, test_story.assert_test_player = boot, check

        def set_text_speed_fast(self):
            pass

    g = Intro()
    g.frame(600)
    chose = False
    for _ in range(600):
        if task_active(g, 'Task_NewGameBirchSpeech_ChooseGender') and not chose:
            g.tap(K.KEY_DOWN, wait=60)      # GIRL
            g.tap(K.KEY_A, wait=40)
            chose = True
        elif callback2(g) == g.syms['CB2_OutfitMenu'] & ~1:
            break
        else:
            assert callback2(g) != g.syms['CB2_NamingScreen'] & ~1, 'naming screen came before the character creator'
            g.tap(K.KEY_A, hold=1, wait=20)
    else:
        raise AssertionError('character creator never opened')
    assert chose
    g.frame(60)
    st = outfit_state(g)
    assert st['outfit'] == OUTFITS['OUTFIT_MAY'], st       # a girl starts from the female default
    assert st['owned'] == sorted(OUTFIT_IDS.values()), st
    shot(g, 'creator_default')

    # B must not leave the creator: there is nothing to go back to.
    g.tap(K.KEY_B, wait=40)
    assert callback2(g) == g.syms['CB2_OutfitMenu'] & ~1

    starters = sorted(OUTFIT_IDS.values())
    for _ in range(len(starters) - 1 - starters.index(OUTFITS['OUTFIT_MAY'])):
        g.tap(K.KEY_RIGHT, wait=30)
    assert outfit_state(g)['outfit'] == OUTFITS['OUTFIT_KRIS'], outfit_state(g)
    g.tap(K.KEY_RIGHT, wait=30)             # wraps to the first
    assert outfit_state(g)['outfit'] == starters[0]
    g.tap(K.KEY_LEFT, wait=30)
    assert outfit_state(g)['outfit'] == OUTFITS['OUTFIT_KRIS']
    for row, (index, _) in enumerate((SKIN_DEEP, HAIR_PINK, CLOTH_TEAL, CLOTH_PURPLE)):
        g.tap(K.KEY_DOWN, wait=10)
        for _ in range(index):
            g.tap(K.KEY_RIGHT, wait=8)
    want = [SKIN_DEEP[0], HAIR_PINK[0], CLOTH_TEAL[0], CLOTH_PURPLE[0]]
    assert outfit_state(g)['colors'] == want, outfit_state(g)
    g.frame(100)
    shot(g, 'creator_kris_recoloured')
    pals = obj_palettes(g)
    for name, (_, colour) in (('skin', SKIN_DEEP), ('hair', HAIR_PINK), ('main', CLOTH_TEAL), ('accent', CLOTH_PURPLE)):
        assert sum(colour in p for p in pals) >= 2, (name, 'not on both the trainer pic and the overworld sprite')

    g.tap(K.KEY_A, wait=20)
    wait_callback(g, 'CB2_NamingScreen', 600)
    g.frame(90)
    shot(g, 'naming_screen')
    g.tap(K.KEY_A, wait=90)
    g.tap(K.KEY_START, wait=60)
    g.tap(K.KEY_A, wait=100)
    seen_pic = False
    for _ in range(300):
        if callback2(g) == g.syms['CB2_Overworld'] & ~1:
            break
        if not seen_pic and task_active(g, 'Task_NewGameBirchSpeech_ProcessNameYesNoMenu'):
            shot(g, 'birch_confirm')
            assert any(SKIN_DEEP[1] in p for p in obj_palettes(g)), 'Birch speech does not show the customised trainer'
            seen_pic = True
        g.tap(K.KEY_A, hold=1, wait=20)
    else:
        raise AssertionError('registration did not reach the bedroom')
    assert seen_pic
    g.frame(240)
    for _ in range(120):
        g.tap(K.KEY_A, hold=1, wait=10)
    st = outfit_state(g)
    assert st['outfit'] == OUTFITS['OUTFIT_KRIS'] and st['colors'] == want, ('the new-game wipe lost the look', st)
    assert st['owned'] == starters, st
    assert g.u8(g.u32(g.syms['gSaveBlock2Ptr']) + 8) == 1, 'gender changed'
    pal = player_palette(g)
    for _, colour in (SKIN_DEEP, HAIR_PINK, CLOTH_TEAL, CLOTH_PURPLE):
        assert colour in pal, (hex(colour), [hex(c) for c in pal])
    from test_sudowoodo_v1 import bag
    assert bag(g, ITEM_OUTFIT_BOX) == 1, 'a new game should start with the Outfit Box'
    shot(g, 'bedroom_kris')
    print('ok  intro: gender -> character creator -> name; outfit, colours, gender and Outfit Box all reach the bedroom')


def suite_api():
    g = field_game()
    st = outfit_state(g)
    assert POX_SB3_OUTFIT_BYTES == 4 + 16 and st['magic'] == 0x4F584F50, st
    assert st['outfit'] == OUTFITS['OUTFIT_BRENDAN'] and st['colors'] == [0, 0, 0, 0], st
    assert st['owned'] == sorted(OUTFIT_IDS.values()), st
    assert cmd(g, 'getoutfit') == OUTFITS['OUTFIT_BRENDAN']
    assert cmd(g, 'countoutfits') == len(OUTFIT_IDS)
    for name, oid in OUTFIT_IDS.items():
        assert cmd(g, 'checkoutfit', h(oid)) == 1, name
    assert cmd(g, 'checkoutfit', h(0)) == 0 and cmd(g, 'checkoutfit', h(OUTFITS['OUTFIT_COUNT'])) == 0
    assert cmd(g, 'checkoutfit', h(63)) == 0 and cmd(g, 'giveoutfit', h(63)) == 0, 'unregistered ids must be inert'
    print('ok  api: a fresh save wears the default, owns the starters; out-of-range ids are refused')

    # Take one away to exercise the unlock path.
    kris = OUTFITS['OUTFIT_KRIS']
    set_owned(g, kris, False)
    assert cmd(g, 'checkoutfit', h(kris)) == 0 and cmd(g, 'countoutfits') == len(OUTFIT_IDS) - 1
    assert cmd(g, 'equipoutfit', h(kris)) == 0 and cmd(g, 'getoutfit') == OUTFITS['OUTFIT_BRENDAN'], 'equipped an unowned outfit'
    # The outfit id may come from a variable (VAR_0x8004 = 0x8004).
    g.write(g.syms['gSpecialVar_0x8004'], kris, 2)
    from test_qol import opcode, begin_code
    from test_sudowoodo_v1 import settle
    g.clear_text()
    begin_code(g, opcode(g, 'call') + struct.pack('<I', g.syms['PlasticOx_EventScript_AwardOutfit']) + opcode(g, 'end'))
    g.frame(60)
    assert 'Johto Crystal' in g.text(), g.text()
    shot(g, 'award_message')
    assert settle(g, 400)
    assert result(g) == 1 and cmd(g, 'checkoutfit', h(kris)) == 1
    # A reward script that runs again gives nothing and says nothing.
    g.clear_text()
    g.write(g.syms['gSpecialVar_0x8004'], kris, 2)
    script(g, opcode(g, 'call') + struct.pack('<I', g.syms['PlasticOx_EventScript_AwardOutfit']))
    assert result(g) == 0 and g.text() == '', (result(g), g.text())
    assert cmd(g, 'countoutfits') == len(OUTFIT_IDS)
    print('ok  api: awardoutfit unlocks once with a message, and is silent the second time')

    script(g, native(g, 'ScrCmd_bufferoutfitname', bytes([1]), h(OUTFITS['OUTFIT_RED'])))
    from test_sudowoodo_v1 import CHARMAP
    name = ''.join(CHARMAP.get(g.u8(g.syms['gStringVar2'] + i), '?') for i in range(13))
    assert name == 'Kanto Classic', name

    seen = set()
    for name, oid in OUTFIT_IDS.items():
        assert cmd(g, 'equipoutfit', h(oid)) == 1
        g.frame(20)
        assert cmd(g, 'getoutfit') == oid
        gfx = player_gfx(g)
        assert gfx == outfit_gfx(g, 'NORMAL'), (name, gfx)
        seen.add(gfx)
        assert player_palette(g) == rom_palette(g, OW_PALETTE[name]), (name, 'equipoutfit did not redraw the palette')
        shot(g, f'equip_{name[7:].lower()}')
    assert len(seen) == len(OUTFIT_IDS), 'two outfits share a walking sprite'
    print(f'ok  api: equipoutfit swaps sprite and palette on the spot for all {len(OUTFIT_IDS)} outfits')


def suite_states():
    g = field_game()
    count = 0
    for name, oid in OUTFIT_IDS.items():
        assert cmd(g, 'equipoutfit', h(oid)) == 1
        gfx = {s: outfit_gfx(g, s) for s in STATES}
        persistent = [gfx[s] for s in STATE_FLAG]
        assert len(set(persistent)) == len(persistent), (name, 'two avatar states share a sprite, so the state cannot be read back', gfx)
        for state, flag in STATE_FLAG.items():
            # Put the player in the state the way a reloaded field does: from the sprite alone.
            g.write(player_object(g) + 4, gfx[state], 2)
            open_menu_from_script(g)
            close_menu(g)
            assert player_gfx(g) == gfx[state], (name, state, player_gfx(g), gfx[state])
            assert player_flags(g) & 0x1F == flag, (name, state, bin(player_flags(g)))
            if state != 'UNDERWATER':       # diving uses the shared underwater palette
                assert player_palette(g) == rom_palette(g, OW_PALETTE[name]), (name, state)
            g.frame(20)
            shot(g, f'state_{name[7:].lower()}_{state.lower()}')
            count += 1
        g.write(player_object(g) + 4, gfx['NORMAL'], 2)
        open_menu_from_script(g)
        close_menu(g)
        assert player_flags(g) & 0x1F == 1
    print(f'ok  states: {count} outfit x avatar-state sprites reload into the right state with the outfit palette')

    # Colours follow the player through every state, and an NPC wearing the same clothes keeps its own.
    g.warp('Route103', 10, 7)               # four tiles south of MAY, outside her line of sight
    g.frame(60)
    assert cmd(g, 'equipoutfit', h(OUTFITS['OUTFIT_MAY'])) == 1
    set_colors(g, [SKIN_DEEP[0], HAIR_PINK[0], CLOTH_TEAL[0], CLOTH_PURPLE[0]])
    open_menu_from_script(g)
    close_menu(g)
    pal = player_palette(g)
    for _, colour in (SKIN_DEEP, HAIR_PINK, CLOTH_TEAL, CLOTH_PURPLE):
        assert colour in pal, hex(colour)
    assert rom_palette(g, 'gObjectEventPal_May') in obj_palettes(g), "Route 103's MAY lost her own palette"
    shot(g, 'route103_recoloured_may_beside_npc_may')
    print('ok  states: recoloured MAY outfit beside the Route 103 MAY trainer, who keeps the stock palette')


# ------------------------------------------------------------------ animation tables

def anim_tables(g):
    return {addr: (name, g.sizes.get(name, 0) // 4) for name, addr in g.syms.items() if name.startswith('sAnimTable_')}


def graphics_info(g, gfx):
    return g.u32(g.syms['gObjectEventGraphicsInfoPointers'] + 4 * gfx)


def sprite_anim(g):
    """(anim table name, table length, anim number the sprite is playing)."""
    spr = player_sprite(g)
    name, length = anim_tables(g).get(g.u32(spr + 8), ('?', 0))
    return name, length, g.u8(spr + 0x2A)


def watch(g, frames, keys=0, what=''):
    """Run frames (optionally holding keys) and fail if the player's sprite ever asks
    for an animation its table does not have. Returns the anim numbers seen."""
    seen = set()
    if keys:
        g.core.set_keys(*keys) if isinstance(keys, tuple) else g.core.set_keys(keys)
    for _ in range(frames):
        g.frame(1)
        name, length, num = sprite_anim(g)
        assert length and num < length, (what, 'anim', num, 'outside', name, length)
        seen.add(num)
    if keys:
        g.core.clear_keys(*keys) if isinstance(keys, tuple) else g.core.clear_keys(keys)
    g.frame(4)
    return seen


def register(g, item):
    g.write(int(g.state()['ptr'], 16) + 0x496, item, 2)      # SaveBlock1.registeredItem


def find_shore(g):
    body = (ROOT / 'include/constants/metatile_behaviors.h').read_text().split('{', 1)[1]
    names = re.findall(r'^\s*(MB_\w+)\s*,', body, re.M)
    fishable = {names.index(n) for n in ('MB_POND_WATER', 'MB_OCEAN_WATER', 'MB_DEEP_WATER')}
    info = g.mapheader_info()
    for y in range(2, info['h'] - 2):
        for x in range(2, info['w'] - 2):
            if g.collision_at(x, y) != (0, 3):
                continue
            for dx, dy, key in ((0, 1, K.KEY_DOWN), (0, -1, K.KEY_UP), (-1, 0, K.KEY_LEFT), (1, 0, K.KEY_RIGHT)):
                if g.behavior_at(x + dx, y + dy)[0] in fishable:
                    yield x, y, key


def suite_motion():
    g = field_game()
    from test_sudowoodo_v1 import give_item
    for item in (ITEM_MACH_BIKE, ITEM_ACRO_BIKE, ITEM_OLD_ROD):
        give_item(g, item)
    g.flag('FLAG_SYS_B_DASH', True)
    tables = anim_tables(g)
    length = lambda n: g.sizes[n] // 4

    # Static: no outfit sprite sheet may contain an empty frame (the donor Ethan/Kris sheets
    # shipped blank bike-trick frames; an empty frame is an invisible player).
    from PIL import Image
    people = ROOT / 'graphics/object_events/pics/people'
    sheets = 0
    for who in ('brendan', 'may', 'red', 'leaf', 'ethan', 'kris'):
        for png in sorted((people / who).glob('*.png')):
            im = Image.open(png)
            width = 16 if im.size[0] % 32 or png.stem in ('walking', 'running', 'decorating') or who in ('red', 'leaf') else 32
            if who in ('red', 'leaf') and ('bike' in png.stem or 'fish' in png.stem):
                width = 32
            for i in range(im.size[0] // width):
                frame = set(im.crop((i * width, 0, (i + 1) * width, im.size[1])).tobytes())
                assert len(frame) > 1, (str(png.relative_to(ROOT)), 'frame', i, 'is empty')
            sheets += 1
    print(f'ok  motion: {sheets} player sprite sheets have no empty frames')

    # Static: every sprite an outfit can show has a table long enough for the anims the
    # engine starts in that state (anim ids: include/constants/event_object_movement.h).
    need = {'NORMAL': length('sAnimTable_BrendanMayNormal'), 'MACH_BIKE': length('sAnimTable_Standard'),
            'ACRO_BIKE': length('sAnimTable_AcroBike'), 'SURFING': length('sAnimTable_Standard'),
            'UNDERWATER': length('sAnimTable_Standard'), 'FIELD_MOVE': 1, 'FISHING': length('sAnimTable_Fishing'),
            'WATERING': 4, 'VSSEEKER': 1}
    for name, oid in OUTFIT_IDS.items():
        assert cmd(g, 'equipoutfit', h(oid)) == 1
        for state in STATES:
            info = graphics_info(g, outfit_gfx(g, state))
            table = tables.get(g.u32(info + 0x18))
            assert table, (name, state, 'graphics info has no known anim table')
            assert table[1] >= need[state], (name, state, table, need[state])
    print(f'ok  motion: all {len(OUTFIT_IDS) * len(STATES)} outfit sprites carry an anim table that covers their state')

    shores = None
    dirs = (K.KEY_DOWN, K.KEY_LEFT, K.KEY_UP, K.KEY_RIGHT)
    for name, oid in OUTFIT_IDS.items():
        tag = name[7:].lower()
        g.warp('Route103', 10, 14)
        g.frame(60)
        assert cmd(g, 'equipoutfit', h(oid)) == 1
        gfx = {s: outfit_gfx(g, s) for s in STATES}
        walked, ran = set(), set()
        for key in dirs:
            walked |= watch(g, 24, key, (name, 'walk'))
            ran |= watch(g, 24, (key, K.KEY_B), (name, 'run'))
        assert len(walked) >= 4 and ran - walked, (name, 'never left the walk cycle while running', walked, ran)
        shot(g, f'motion_{tag}_run')

        for bike, state, flag in ((ITEM_MACH_BIKE, 'MACH_BIKE', 2), (ITEM_ACRO_BIKE, 'ACRO_BIKE', 4)):
            register(g, bike)
            g.frame(40)                     # finish the last step first
            g.tap(K.KEY_SELECT, hold=2, wait=30)
            assert player_flags(g) & flag and player_gfx(g) == gfx[state], (name, state, bin(player_flags(g)), player_gfx(g))
            seen = set()
            for key in dirs:
                seen |= watch(g, 40, key, (name, state))
            if state == 'ACRO_BIKE':
                seen |= watch(g, 90, K.KEY_B, (name, 'standing wheelie / bunny hop'))
                seen |= watch(g, 50, (K.KEY_B, K.KEY_UP), (name, 'moving wheelie'))
                assert max(seen) >= 20, (name, 'no trick animation started', seen)
                shot(g, f'motion_{tag}_wheelie')
            watch(g, 60, 0, (name, state, 'coast'))
            g.tap(K.KEY_SELECT, hold=2, wait=30)
            assert player_flags(g) & 1 and player_gfx(g) == gfx['NORMAL'], (name, 'did not get off the bike', player_gfx(g))

        # Field-move pose, through the task every field move uses (Cut, Rock Smash, ...):
        # pose, show the Pokémon, then return to the sprite for the current state.
        from test_qol import opcode, begin_code
        for i in (0, 3):
            g.write(g.syms['gFieldEffectArguments'] + 4 * i, 0, 4)
        begin_code(g, opcode(g, 'callnative') + struct.pack('<I', g.syms['CreateFieldMoveTask'] | 1) + opcode(g, 'end'))
        g.frame(1)
        steps = [g.syms[n] & ~1 for n in ('Task_DoFieldMove_Init', 'Task_DoFieldMove_ShowMonAfterPose',
                                           'Task_DoFieldMove_WaitForMon', 'Task_DoFieldMove_RunFunc')]
        def field_move_task():
            for i in range(16):
                t = g.syms['gTasks'] + i * 40
                if g.u8(t + 4) and g.u32(t) & ~1 in steps:
                    return t
        task = field_move_task()
        assert task, (name, 'field move task did not start')
        done = g.syms['UnlockPlayerFieldControls'] | 1       # what the move itself would do afterwards
        g.write(task + 8 + 2 * 8, done >> 16, 2)
        g.write(task + 8 + 2 * 9, done & 0xFFFF, 2)
        posed = False
        for frame in range(900):
            if not field_move_task():
                break
            g.frame(1)
            table, length_, num = sprite_anim(g)
            assert length_ and num < length_, (name, 'field move', num, table, length_)
            if player_gfx(g) == gfx['FIELD_MOVE'] and not posed:
                posed = True
                g.frame(8)
                shot(g, f'motion_{tag}_field_move')
        assert posed, (name, 'never took the field-move pose')
        g.frame(30)
        assert player_gfx(g) == gfx['NORMAL'], (name, 'field move did not hand the sprite back', player_gfx(g))

        # Fishing from the nearest shore.
        if shores is None:
            shores = list(find_shore(g))
            assert shores, 'Route 103 has no shore'
        cast = False
        for x, y, key in shores[:12]:
            g.warp('Route103', x, y)
            g.frame(60)
            g.tap(key, hold=2, wait=20)
            register(g, ITEM_OLD_ROD)
            g.tap(K.KEY_SELECT, hold=2, wait=10)
            if task_active(g, 'Task_Fishing'):
                cast = True
                break
        assert cast, (name, 'could not cast from any shore tile')
        assert player_gfx(g) == gfx['FISHING'], (name, player_gfx(g), gfx['FISHING'])
        watch(g, 50, 0, (name, 'fishing'))
        shot(g, f'motion_{tag}_fishing')
        for _ in range(900):
            if not task_active(g, 'Task_Fishing'):
                break
            name_, length_, num_ = sprite_anim(g)
            assert length_ and num_ < length_, (name, 'fishing', num_, name_)
            g.tap(K.KEY_A, hold=1, wait=3)
        from test_sudowoodo_v1 import in_battle, fight
        g.frame(120)
        if in_battle(g):
            fight(g, 'run')
        for _ in range(200):
            if callback2(g) == g.syms['CB2_Overworld'] & ~1 and g.u8(g.syms['sGlobalScriptContextStatus']) == 2:
                break
            g.tap(K.KEY_A, hold=1, wait=8)
        g.frame(60)
        assert player_gfx(g) == gfx['NORMAL'], (name, 'rod was not put away', player_gfx(g))
        print(f'ok  motion: {tag}: walk, run, Mach Bike, Acro Bike tricks, field-move pose and fishing stay inside their frame tables')


def start_menu(g, action):
    """Open the START menu and choose a MENU_ACTION_* (src/start_menu.c). The menu remembers its cursor."""
    g.tap(K.KEY_START, hold=2, wait=40)
    actions = [g.u8(g.syms['sCurrentStartMenuActions'] + i) for i in range(g.u8(g.syms['sNumStartMenuActions']))]
    for _ in range((actions.index(action) - g.u8(g.syms['sStartMenuCursorPos'])) % len(actions)):
        g.tap(K.KEY_DOWN, hold=2, wait=8)
    g.tap(K.KEY_A, hold=2, wait=10)


def suite_pics():
    from test_qol import opcode
    from test_sudowoodo_v1 import in_battle, fight, const
    g = field_game()
    species = const('SPECIES_ZIGZAGOON', 'species.h')
    colours = [SKIN_DEEP, HAIR_PINK, CLOTH_TEAL, CLOTH_PURPLE]
    for name, oid in OUTFIT_IDS.items():
        tag = name[7:].lower()
        g.warp('Route103', 10, 14)
        g.frame(60)
        assert cmd(g, 'equipoutfit', h(oid)) == 1
        set_colors(g, [c[0] for c in colours])
        # Skin is recolourable in every outfit's back pic; it is the colour to look for.
        from test_qol import begin_code
        begin_code(g, opcode(g, 'setwildbattle') + struct.pack('<HBHHBH', species, 3, 0, 0, 0, 0)
                   + opcode(g, 'dowildbattle') + opcode(g, 'end'))
        found = False
        for frame in range(900):
            g.frame(1)
            if in_battle(g) and any(SKIN_DEEP[1] in p for p in obj_palettes(g)):
                found = True
                break
        assert found, (name, 'battle never loaded a back pic with the chosen skin tone')
        g.frame(100)                        # past the transition, while the trainer is still on screen
        shot(g, f'battle_{tag}')
        fight(g, 'run')
        for _ in range(300):
            if callback2(g) == g.syms['CB2_Overworld'] & ~1 and g.u8(g.syms['sGlobalScriptContextStatus']) == 2:
                break
            g.tap(K.KEY_A, hold=1, wait=8)
        g.frame(60)
        pal = player_palette(g)
        assert SKIN_DEEP[1] in pal, (name, 'overworld palette lost the colours after a battle')

        # Trainer Card: START -> PLAYER.
        start_menu(g, 4)                                    # MENU_ACTION_PLAYER
        wait_callback(g, 'CB2_TrainerCard', 600)
        g.frame(150)
        everything = [g.u16(g.syms['gPlttBufferUnfaded'] + 2 * i) for i in range(512)]
        assert SKIN_DEEP[1] in everything, (name, 'Trainer Card does not show the chosen skin tone')
        shot(g, f'card_{tag}')
        g.tap(K.KEY_B, hold=2, wait=10)
        for _ in range(120):
            if callback2(g) == g.syms['CB2_Overworld'] & ~1:
                break
            g.tap(K.KEY_B, hold=2, wait=10)
        g.frame(60)
        g.tap(K.KEY_B, hold=2, wait=40)     # the card returns to the START menu; close that too
        print(f'ok  pics: {tag}: battle back pic and Trainer Card follow the outfit and its colours')
        set_colors(g, [0, 0, 0, 0])


def suite_box():
    from test_sudowoodo_v1 import bag
    g = field_game()
    assert bag(g, ITEM_OUTFIT_BOX) == 1
    ids = sorted(OUTFIT_IDS.values())
    kris, brendan, may = OUTFITS['OUTFIT_KRIS'], OUTFITS['OUTFIT_BRENDAN'], OUTFITS['OUTFIT_MAY']
    set_owned(g, kris, False)

    # Registered to SELECT.
    register(g, ITEM_OUTFIT_BOX)
    g.tap(K.KEY_SELECT, hold=2, wait=10)
    wait_callback(g, 'CB2_OutfitMenu')
    g.frame(60)
    shot(g, 'box_open')
    assert rom_palette(g, 'gObjectEventPal_Brendan') in obj_palettes(g), 'no overworld preview'
    assert rom_palette(g, 'gTrainerPalette_Brendan') in obj_palettes(g), 'no trainer pic preview'

    # Browsing previews; only A wears.
    g.tap(K.KEY_RIGHT, wait=30)
    assert outfit_state(g)['outfit'] == brendan, 'browsing changed the outfit'
    assert rom_palette(g, 'gObjectEventPal_May') in obj_palettes(g)
    shot(g, 'box_preview_other')
    g.tap(K.KEY_A, wait=30)
    assert outfit_state(g)['outfit'] == may
    shot(g, 'box_wearing')

    # Colours apply live and SELECT puts the stock colours back.
    g.tap(K.KEY_DOWN, wait=10)
    for _ in range(SKIN_DEEP[0]):
        g.tap(K.KEY_RIGHT, wait=8)
    assert outfit_state(g)['colors'] == [SKIN_DEEP[0], 0, 0, 0]
    assert sum(SKIN_DEEP[1] in p for p in obj_palettes(g)) >= 2
    g.tap(K.KEY_LEFT, wait=8)
    assert outfit_state(g)['colors'][0] == SKIN_DEEP[0] - 1
    g.tap(K.KEY_SELECT, wait=20)
    assert outfit_state(g)['colors'] == [0, 0, 0, 0]
    assert rom_palette(g, 'gObjectEventPal_May') in obj_palettes(g)

    # An outfit the player does not own is listed as a silhouette and cannot be worn.
    g.tap(K.KEY_UP, wait=10)
    for _ in range(ids.index(kris) - ids.index(may)):
        g.tap(K.KEY_RIGHT, wait=30)
    g.frame(30)
    shot(g, 'box_locked')
    dark = [p for p in obj_palettes(g) if len(set(p[1:])) == 1]
    assert len(dark) >= 2, 'locked outfit is not shown as a silhouette'
    assert rom_palette(g, 'gObjectEventPal_Kris') not in obj_palettes(g)
    g.tap(K.KEY_A, wait=30)
    assert outfit_state(g)['outfit'] == may and kris not in outfit_state(g)['owned'], 'wore a locked outfit'
    g.tap(K.KEY_DOWN, wait=10)
    g.tap(K.KEY_RIGHT, wait=10)
    assert outfit_state(g)['colors'][0] == 1, 'colours are the player\'s own and stay editable while browsing'
    g.tap(K.KEY_SELECT, wait=10)
    close_menu(g)
    script(g, native(g, 'ScrCmd_setoutfitgfxvar', h(0x8005), bytes([0])))
    assert player_gfx(g) == g.u16(g.syms['gSpecialVar_0x8005'])
    assert player_palette(g) == rom_palette(g, 'gObjectEventPal_May')
    shot(g, 'box_back_in_field')
    print('ok  box: SELECT opens the Outfit Box; preview, wear, recolour, reset, locked silhouette, back to the field')

    # From the bag: Key Items pocket -> Outfit Box -> USE, and back to the bag.
    register(g, 0)
    start_menu(g, 2)                                        # MENU_ACTION_BAG
    wait_callback(g, 'CB2_BagMenuRun', 600)
    g.frame(60)
    pocket = g.syms['gBagPockets'] + 4 * (g.sizes['gBagPockets'] // 5)
    keys = [g.u16(g.u32(pocket) + 4 * i) for i in range(g.u16(pocket + 4) & 0x3FF)]
    for _ in range(4):
        g.tap(K.KEY_RIGHT, hold=2, wait=40)
    for _ in range(keys.index(ITEM_OUTFIT_BOX)):
        g.tap(K.KEY_DOWN, hold=2, wait=12)
    g.frame(30)
    shot(g, 'box_in_bag')
    g.tap(K.KEY_A, hold=2, wait=30)
    g.tap(K.KEY_A, hold=2, wait=10)                         # USE
    wait_callback(g, 'CB2_OutfitMenu', 600)
    g.frame(40)
    for _ in range(ids.index(may) - ids.index(brendan)):
        g.tap(K.KEY_LEFT, wait=30)
    g.tap(K.KEY_A, wait=30)
    assert outfit_state(g)['outfit'] == brendan
    g.tap(K.KEY_B, hold=2, wait=10)
    wait_callback(g, 'CB2_BagMenuRun', 600)
    g.frame(40)
    for _ in range(40):
        if callback2(g) == g.syms['CB2_Overworld'] & ~1:
            break
        g.tap(K.KEY_B, hold=2, wait=20)
    g.frame(60)
    assert callback2(g) == g.syms['CB2_Overworld'] & ~1
    assert player_palette(g) == rom_palette(g, 'gObjectEventPal_Brendan')
    print('ok  box: used from the bag, the Outfit Box returns to the bag and the change shows in the field')


def suite_save():
    from pox_fixtures import save_reload
    from test_sudowoodo_v1 import bag
    from test_qol import opcode
    g = field_game()
    red, kris = OUTFITS['OUTFIT_RED'], OUTFITS['OUTFIT_KRIS']
    set_owned(g, kris, False)
    assert cmd(g, 'equipoutfit', h(red)) == 1
    colors = [SKIN_DEEP[0], HAIR_PINK[0], CLOTH_TEAL[0], CLOTH_PURPLE[0]]
    set_colors(g, colors)
    save_reload(g)
    st = outfit_state(g)
    assert st['outfit'] == red and st['colors'] == colors and kris not in st['owned'], st
    script(g, native(g, 'ScrCmd_setoutfitgfxvar', h(0x8005), bytes([0])))
    assert player_gfx(g) == g.u16(g.syms['gSpecialVar_0x8005'])
    pal = player_palette(g)
    for _, colour in (SKIN_DEEP, HAIR_PINK, CLOTH_TEAL, CLOTH_PURPLE):
        assert colour in pal, hex(colour)
    assert bag(g, ITEM_OUTFIT_BOX) == 1, 'continuing a current save must not hand out a second Outfit Box'
    shot(g, 'save_reloaded')
    print('ok  save: outfit, colours and ownership survive save + reset + Continue')

    # A save from before the outfit system: no magic, garbage where the block now is,
    # migration version 3, no Outfit Box, and the player standing there as Brendan/May.
    for gender, default, pal_symbol in ((0, 'OUTFIT_BRENDAN', 'gObjectEventPal_Brendan'), (1, 'OUTFIT_MAY', 'gObjectEventPal_May')):
        assert cmd(g, 'equipoutfit', h(OUTFITS[default])) == 1
        a = outfit_block(g)
        g.write(a - 4, 0, 4)
        for i in range(16):
            g.write(a + i, 0xA5)
        g.write(g.u32(g.syms['gSaveBlock2Ptr']) + 8, gender)
        g.setvar(0x40FC, 3)                                 # VAR_POX_SAVE_MIGRATION_VERSION
        script(g, opcode(g, 'removeitem') + struct.pack('<HH', ITEM_OUTFIT_BOX, 1))
        assert bag(g, ITEM_OUTFIT_BOX) == 0
        save_reload(g)
        st = outfit_state(g)
        assert st['magic'] == 0x4F584F50 and st['outfit'] == OUTFITS[default], st
        assert st['colors'] == [0, 0, 0, 0] and st['owned'] == sorted(OUTFIT_IDS.values()), st
        assert g.var(0x40FC) == 4
        assert bag(g, ITEM_OUTFIT_BOX) == 1, 'old save was not given the Outfit Box'
        assert player_palette(g) == rom_palette(g, pal_symbol)
        save_reload(g)
        assert bag(g, ITEM_OUTFIT_BOX) == 1 and outfit_state(g)['outfit'] == OUTFITS[default]
    print('ok  save: a pre-outfit save keeps its look (Brendan / May by gender), owns the starters and gains one Outfit Box')


SUITES = dict(intro=suite_intro, api=suite_api, states=suite_states, motion=suite_motion, pics=suite_pics,
              box=suite_box, save=suite_save)

if __name__ == '__main__':
    which = sys.argv[1] if len(sys.argv) > 1 else 'all'
    for name, fn in SUITES.items():
        if which in ('all', name):
            fn()
    print('PASS')
