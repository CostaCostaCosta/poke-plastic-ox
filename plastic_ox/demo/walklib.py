
"""Reusable headless mGBA Pokémon Emerald playthrough helpers (Plastic Ox demo)."""
import os, hashlib, re
from pathlib import Path
_venv = os.environ.get('POX_MGBA_VENV', os.path.expanduser('~/.venvs/mgba311'))
os.environ.setdefault('LD_LIBRARY_PATH', f'{_venv}/lib:{_venv}/lib64')  # prefer plastic_ox/bin/pox-mgba-python
import mgba.core, mgba.image, mgba.gba, mgba.log
mgba.log.silence()

REPO = Path(__file__).resolve().parents[2]
ROM = str(REPO / "pokeemerald.gba")
LINKER_MAP = Path(ROM).with_suffix(".map")
K = mgba.gba.GBA
DIRKEY = {'UP': K.KEY_UP, 'DOWN': K.KEY_DOWN, 'LEFT': K.KEY_LEFT, 'RIGHT': K.KEY_RIGHT}
MAP_NAMES = {(38,1): "PALLET_2F", (38,0): "PALLET_1F", (75,0): "PALLET_TOWN",
             (38,3): "OAK_LAB", (0,16): "ROUTE101", (0,10): "OLDALE"}

class GBA:
    def __init__(self, rom=ROM, linker_map=None):
        # linker_map defaults to the map file beside the selected ROM.
        self._symbol_addresses = None
        self.linker_map = Path(linker_map) if linker_map else Path(rom).with_suffix(".map")
        self.core = mgba.core.load_path(rom)
        self.fb = mgba.image.Image(*self.core.desired_video_dimensions())
        self.core.set_video_buffer(self.fb)
        self.core.reset()
        self.fb = mgba.image.Image(*self.core.desired_video_dimensions())
        self.core.set_video_buffer(self.fb)
    # ---- basics ----
    def frame(self, n=1):
        for _ in range(n):
            self.core.run_frame()
    def tap(self, key, hold=2, wait=8):
        self.core.set_keys(key); self.frame(hold); self.core.clear_keys(key); self.frame(wait)
    def hold(self, key, n):
        self.core.set_keys(key); self.frame(n); self.core.clear_keys(key)
    def hash(self):
        return hashlib.md5(self.fb.to_pil().convert("RGB").tobytes()).hexdigest()
    # ---- game state ----
    def state(self):
        save_ptr_addr = self.symbol_address("gSaveBlock1Ptr")
        s1 = self.core.memory.iwram.u32[save_ptr_addr - 0x03000000]
        if not (0x02000000 <= s1 < 0x02040000):
            return None
        base = s1 - 0x02000000
        save2_ptr_addr = self.symbol_address("gSaveBlock2Ptr")
        s2 = self.core.memory.iwram.u32[save2_ptr_addr - 0x03000000]
        textspeed = None
        if 0x02000000 <= s2 < 0x02040000:
            textspeed = self.core.memory.wram.u16[s2 - 0x02000000 + 0x14] & 7
        return dict(ptr=hex(s1), group=self.core.memory.wram.s8[base+4],
                    num=self.core.memory.wram.s8[base+5],
                    x=self.core.memory.wram.s16[base+0],
                    y=self.core.memory.wram.s16[base+2],
                    textspeed=textspeed)
    def describe(self):
        st = self.state()
        if st is None: return "no-saveblock"
        mn = MAP_NAMES.get((st['group'], st['num']), f"({st['group']},{st['num']})")
        return f"{mn} ({st['group']},{st['num']}) at ({st['x']},{st['y']})"
    def party_species(self, idx=0):
        return self.u16(0x02031c08 + idx*0x64)   # gParties[B_TRAINER_PLAYER][idx].species
    def var(self, vid):
        """Read a VAR_* value from SaveBlock1 (vars array @ 0x139C)."""
        st = self.state()
        if st is None: return None
        base = int(st['ptr'], 16)
        idx = vid - 0x4000
        if not (0 <= idx < 1024): return None
        return self.core.memory.wram.u16[base - 0x02000000 + 0x139C + idx*2]
    def setvar(self, vid, val):
        st = self.state()
        if st is None: return False
        base = int(st['ptr'], 16)
        idx = vid - 0x4000
        if not (0 <= idx < 1024): return False
        self.core.memory.wram.u16[base - 0x02000000 + 0x139C + idx*2] = val
        return True
    def set_text_speed_fast(self):
        save_ptr_addr = self.symbol_address("gSaveBlock2Ptr")
        save_ptr = self.core.memory.iwram.u32[save_ptr_addr - 0x03000000]
        if not (0x02000000 <= save_ptr < 0x02040000): return False
        base = save_ptr - 0x02000000
        self.core.memory.wram.u16[base+0x14] = (self.core.memory.wram.u16[base+0x14] & ~7) | 2
        return True
    # ---- memory paging ----
    def _seg(self, addr):
        m = self.core.memory
        if 0x02000000 <= addr < 0x02040000: return m.wram, addr-0x02000000
        if 0x03000000 <= addr < 0x03008000: return m.iwram, addr-0x03000000
        if 0x08000000 <= addr < 0x0A000000: return m.rom, addr-0x08000000
        if 0x0A000000 <= addr < 0x0C000000: return m.cart1, addr-0x0A000000
        if 0x0C000000 <= addr < 0x0E000000: return m.cart2, addr-0x0C000000
        return None, 0
    def u8(self, a): seg, o = self._seg(a); return seg.u8[o]
    def s8(self, a): seg, o = self._seg(a); return seg.s8[o]
    def u16(self, a): seg, o = self._seg(a); return seg.u16[o]
    def s16(self, a): seg, o = self._seg(a); return seg.s16[o]
    def u32(self, a): seg, o = self._seg(a); return seg.u32[o]
    def s32(self, a): seg, o = self._seg(a); return seg.s32[o]
    def symbol_address(self, name):
        """Resolve a linked symbol without hard-coding build-dependent RAM addresses."""
        if self._symbol_addresses is None:
            self._symbol_addresses = {}
            pattern = re.compile(r"^\s*(0x[0-9a-fA-F]+)\s+([A-Za-z_][A-Za-z0-9_]*)\s*$")
            with self.linker_map.open(encoding="utf-8", errors="replace") as linker_map:
                for line in linker_map:
                    match = pattern.match(line)
                    if match:
                        self._symbol_addresses[match.group(2)] = int(match.group(1), 16)
        if name in self._symbol_addresses:
            return self._symbol_addresses[name]
        raise KeyError(f"symbol not found in {self.linker_map}: {name}")
    # ---- map introspection ----
    def mapheader_info(self):
        mh = self.symbol_address("gMapHeader")
        w = self.core.memory.wram
        layout = w.u32[mh-0x02000000]
        events = w.u32[(mh-0x02000000)+4]
        if layout == 0 or events == 0: return None
        width = self.s32(layout); height = self.s32(layout+4)
        warp_count = self.u8(events+1)
        warps_ptr = self.u32(events+8)
        warps = []
        for i in range(warp_count):
            woff = warps_ptr + i*8
            warps.append((self.s16(woff), self.s16(woff+2), self.u8(woff+4), self.u8(woff+5), self.u8(woff+6), self.u8(woff+7)))
        return dict(w=width, h=height, warps=warps)
    def mapgrid_info(self):
        base = self.symbol_address("gBackupMapLayout")
        iw = self.core.memory.iwram
        off = base - 0x03000000
        width = iw.s32[off]; height = iw.s32[off+4]
        map_ptr = self.u32(base+8)
        return dict(width=width, height=height, map_ptr=map_ptr)
    def metatile_at(self, mx, my):
        g = self.mapgrid_info()
        if g['map_ptr'] == 0: return None
        idx = (mx + 7) + g['width']*(my + 7)
        block = self.u16(g['map_ptr'] + idx*2)
        return block & 0x03FF, block
    def behavior_at(self, mx, my):
        mt, block = self.metatile_at(mx, my)
        mh = self.symbol_address("gMapHeader")
        layout = self.core.memory.wram.u32[mh-0x02000000]
        layout_version = self.u8(layout+0x18)
        primary_count = 640 if layout_version in (1, 2) else 512
        if mt < primary_count:
            tileset = self.u32(layout+0x10)
            attr_index = mt
        else:
            tileset = self.u32(layout+0x14)
            attr_index = mt - primary_count
        attrs = self.u32(tileset+0x10)
        # HNS shares FRLG's 640-entry primary partition, but its attributes
        # remain Emerald-format u16 values. Treating layout version 2 as a
        # boolean FRLG flag invents behaviors and breaks the headless BFS.
        if layout_version == 1:
            behavior = self.u32(attrs + attr_index*4) & 0x1FF
        else:
            behavior = self.u16(attrs + attr_index*2) & 0xFF
        return behavior, mt, block
    def set_block_metatile(self, mx, my, metatile):
        """Rewrite the live map-grid block at map-local (mx,my) to a metatile id
        (preserving collision/elevation bits)."""
        g = self.mapgrid_info()
        if g['map_ptr'] == 0: return False
        idx = (mx + 7) + g['width']*(my + 7)
        block = self.u16(g['map_ptr'] + idx*2)
        newblock = (block & ~0x03FF) | (metatile & 0x03FF)
        self.core.memory.wram.u16[g['map_ptr'] - 0x02000000 + idx*2] = newblock
        return True
    def collision_at(self, mx, my):
        mt, block = self.metatile_at(mx, my)
        # Engine masks (include/global.fieldmap.h): collision = bits 10-11,
        # elevation = bits 12-15. Callers unpack (collision, elev).
        return (block & 0x0C00) >> 10, (block & 0xF000) >> 12
    # ---- movement ----
    def walk(self, direction, target=None, timeout=4000, expect_map=None, mash_text=True):
        """Hold a direction until the player crosses target (or map changes).

        Crossing detection (>= x for RIGHT, <= x for LEFT, >= y for DOWN,
        <= y for UP) prevents overshooting past the target tile.
        If mash_text is True and a dialog box is visible, taps A while walking.
        """
        key = DIRKEY[direction]
        self.core.set_keys(key)
        frames = 0
        tx, ty = (target if target is not None else (None, None))
        while frames < timeout:
            st = self.state()
            if st is not None:
                if expect_map is not None and (st['group'], st['num']) == expect_map:
                    break
                if target is not None:
                    x, y = st['x'], st['y']
                    if direction == 'RIGHT' and x >= tx: break
                    if direction == 'LEFT' and x <= tx: break
                    if direction == 'DOWN' and y >= ty: break
                    if direction == 'UP' and y <= ty: break
            self.frame(6)
            frames += 6
        self.core.clear_keys(key)
        self.frame(8)
        return self.describe()
    def bottom_whiteness(self):
        im = self.fb.to_pil().convert("RGB")
        w, h = im.size
        crop = im.crop((0, h-40, w, h))
        hist = crop.convert("L").histogram()
        return sum(hist[201:]) / (w * 40)
    def shot(self, name):
        if not os.path.splitext(name)[1]:
            name += ".png"
        shots = REPO / "plastic_ox/demo/shots"
        shots.mkdir(parents=True, exist_ok=True)
        path = str(shots / name)
        self.fb.to_pil().convert("RGB").save(path)
        return path
    def wait_grid_ready(self, x, y, timeout=900):
        """Wait until the backup grid at map-local (x, y) holds real data.

        Portal/warp transitions update the saveblock location ~200 frames
        BEFORE InitMapLayoutData fills the grid; during that window tiles
        read MAPGRID_UNDEFINED (1023) and the engine refuses movement.
        Never act on grid reads before this passes."""
        for _ in range(timeout):
            self.frame(1)
            mt, _ = self.metatile_at(x, y)
            if mt is not None and mt != 1023:
                return True
    def wait_warp_complete(self, expected, timeout=900):
        """Wait until a warp has FULLY finished: the saveblock says `expected`
        AND the backup grid width matches the destination map's layout.

        Warps update the saveblock location early (ApplyCurrentWarp); the
        grid is only filled by InitMapLayoutData at the end of the
        transition. Acting between those points reads the previous map."""
        import json, glob, re
        if not hasattr(GBA, "_layout_widths"):
            repo = str(REPO)
            lay = {l["id"]: l for l in json.load(
                open(repo + "/data/layouts/layouts.json"))["layouts"]}
            consts = open(repo + "/include/constants/map_groups.h").read()
            widths = {}
            for mf in glob.glob(repo + "/data/maps/*/map.json"):
                try:
                    d = json.load(open(mf))
                    cm = re.search(r"\b" + d["id"] + r"\s*=\s*\((\d+) \| (\d+) << 8\)", consts)
                    if cm and d["layout"] in lay:
                        widths[(int(cm.group(2)), int(cm.group(1)))] = \
                            lay[d["layout"]]["width"] + 15
                except Exception:
                    continue
            GBA._layout_widths = widths
        want = GBA._layout_widths.get((expected[0], expected[1]))
        bl = self.symbol_address("gBackupMapLayout")
        ir = self.core.memory.iwram
        for _ in range(timeout):
            self.frame(1)
            st = self.state()
            if st and (st["group"], st["num"]) == expected:
                if want is None:
                    return True
                if ir.s32[bl - 0x03000000] == want:
                    return True
        return False


    def wait_for(self, pred, timeout_frames, step=30, label=""):
        for i in range(timeout_frames // step):
            self.frame(step)
            if pred():
                return i*step
        return None

def boot_test_game(g, timeout=3600):
    """Initialize the deterministic fresh-game fixture and enter the overworld.

    Plastic Ox now boots through its title screen so players can continue a
    save.  Headless tests should not drive that UI or depend on a save file, so
    they select the game's normal new-game callback once the boot callback has
    installed the save-block pointers.  This is emulator-only setup; map and
    story behavior after it still runs through the real engine.
    """
    g.frame(120)
    # This fixture bypasses registration, so supply its identity explicitly.
    save2 = g.u32(g.symbol_address("gSaveBlock2Ptr"))
    seg, off = g._seg(save2)
    seg.u8[off] = 0xCA  # P
    seg.u8[off + 1] = 0xFF
    seg.u8[off + 8] = 0  # boy
    main = g.symbol_address("gMain")
    callback = g.symbol_address("CB2_NewGame")
    overworld = g.symbol_address("CB2_Overworld") & ~1
    # gMain.callback2 and gMain.state.  Clear state because title initialization
    # may have advanced it before the fixture replaces callback2.
    g.core.memory.iwram.u32[main - 0x03000000 + 4] = callback | 1
    g.core.memory.iwram.u8[main - 0x03000000 + 0x438] = 0
    for _ in range(timeout // 10):
        g.frame(10)
        active = g.core.memory.iwram.u32[main - 0x03000000 + 4] & ~1
        if active == overworld:
            # Let the new-game tremor finish and dismiss its opening dialogue.
            g.frame(420)
            for _ in range(80):
                g.tap(K.KEY_A, hold=1, wait=20)
            return
    raise RuntimeError("test new-game fixture never reached the overworld")


def assert_test_player(g, check_name=True):
    """Check the identity supplied by this fixture and the new-game options.

    check_name=False is for fixtures that boot through the plain new-game
    path (pox_fixtures.game()), where the player name is not set to P.
    """
    party_counts = g.symbol_address("gPartiesCount")
    assert g.u8(party_counts) == 0, "test fixture should wait for Oak to issue P's team"
    save2 = g.u32(g.symbol_address("gSaveBlock2Ptr"))
    if check_name:
        assert g.u8(save2) == 0xCA and g.u8(save2 + 1) == 0xFF, "test player name is not P"
    options = g.u16(save2 + 0x14)
    assert ((options >> 9) & 1) == 1, "test battle style is not Set"


def boot_to_bedroom(g):
    """Compatibility fixture: start a fresh game in the Pallet 2F bedroom."""
    boot_test_game(g)
    st = g.state()
    if st is None or (st['group'], st['num']) != (38, 1):
        raise RuntimeError(f"test new game did not start in bedroom: {g.describe()}")
    assert_test_player(g)

# SaveBlock3 ends with: poxEventFlags[16] (0xB00..0xB7F), poxExtFlagsMagic,
# poxExtFlags[128] (0xB80..0xF7F). See include/global.h.
POX_EXT_FLAGS_BYTES = 128


# Bytes appended to struct SaveBlock3 after poxExtFlags: poxRoamersMagic (4)
# + poxRoamers[ROAMER_COUNT - ROAMER_COUNT_SB1] (one 0x1C-byte struct Roamer).
# test_eon_duo.py checks this against the ROM.
# After the roamers comes the outfit block: poxOutfitMagic (4) + struct PoxCustomization
# (16: owned[8], outfitId, colors[4], reserved[3]). test_outfits.py checks it against the ROM.
POX_SB3_ROAMER_BYTES = 4 + 0x1C
POX_SB3_OUTFIT_BYTES = 4 + 16
# After the outfit block: poxKeyItemsMagic (4) + poxKeyItems[BAG_KEYITEMS_COUNT] (60 x 4-byte
# struct ItemSlot). test_key_items.py checks it against the ROM.
POX_SB3_KEYITEMS_COUNT = 60
POX_SB3_KEYITEMS_BYTES = 4 + 4 * POX_SB3_KEYITEMS_COUNT
POX_SB3_TAIL_BYTES = POX_SB3_ROAMER_BYTES + POX_SB3_OUTFIT_BYTES + POX_SB3_KEYITEMS_BYTES


def pox_virtual_flag_addr(sb3_ptr, sb3_size, flag):
    end = sb3_ptr + sb3_size - POX_SB3_TAIL_BYTES
    if 0xB80 <= flag < 0xB80 + POX_EXT_FLAGS_BYTES * 8:
        return end - POX_EXT_FLAGS_BYTES + (flag - 0xB80) // 8
    if 0xB00 <= flag < 0xB80:
        return end - POX_EXT_FLAGS_BYTES - 4 - 16 + (flag - 0xB00) // 8
    return None
