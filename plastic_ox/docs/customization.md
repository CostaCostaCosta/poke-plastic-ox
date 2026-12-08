# Player customisation and secret base progression

Technical plan for the feature, and the reference for what Phase 1 shipped.
Status: **Phase 1 (avatar customisation foundation) is implemented and tested.**
Phases 2-5 are planned here and not started.

## Phase 1: what is in the game now

- **Character creator in the intro.** After the boy/girl question, the Birch speech opens
  the creator, then the naming screen. Six starter outfits, plus skin, hair, main and
  accent colours, with a live trainer pic and a walking overworld sprite.
- **Outfit Box** key item, in the bag from a new game. It opens the same screen: browse,
  preview, wear, recolour, SELECT to put the stock colours back. Outfits the player does
  not own show as silhouettes with a hint.
- **Gender is separate.** `playerGender` is whatever the intro question set and is never
  read for graphics. Any outfit can be worn by any player.
- **Six outfits**, all starters: Hoenn Runner (Brendan), Hoenn Breeze (May), Kanto Classic
  (Red), Kanto Sunhat (Leaf), Johto Trailhead (Ethan), Johto Crystal (Kris).
- **Script commands** for giving, checking, equipping and awarding outfits.
- **Old saves** keep their look (Brendan or May by gender), own the starters and are
  handed one Outfit Box the first time they are continued.

### Files

| What | Where |
|---|---|
| Outfit ids, layer ids | `include/constants/outfits.h` |
| Outfit registry (sprites, pics, palettes, layer masks, unlock flag, price) | `src/data/plastic_ox_outfits.h` |
| Save data, recolouring, graphics lookups, script commands | `src/plastic_ox_outfit.c`, `include/plastic_ox_outfit.h` |
| Outfit Box / character creator screen | `src/plastic_ox_outfit_menu.c` |
| Script macros | `asm/macros/plastic_ox_outfit.inc` |
| Shared scripts (`awardoutfit`) | `data/scripts/plastic_ox_outfit.inc` |
| Emulator harness | `plastic_ox/demo/test_outfits.py` |

### Adding an outfit

1. Add `OUTFIT_<NAME>` to `include/constants/outfits.h` (append; ids are save data) and
   bump `OUTFIT_COUNT`.
2. Add one entry to `gOutfits` in `src/data/plastic_ox_outfits.h`: name, description,
   hint, the three palettes, the layer masks, the graphics id for each avatar state, the
   trainer pic, and either `.unlockFlag`, `.price` or neither.
3. Every sprite's `ObjectEventGraphicsInfo` must use `OBJ_EVENT_PAL_TAG_PLAYER_OUTFIT`,
   and its five persistent states (on foot, Mach Bike, Acro Bike, surfing, diving) must
   have five different graphics ids, because the engine reads the state back from the id.
4. `make pox-check-emu TESTS=test_outfits`. The harness walks every registered outfit
   through every state without being told about it.

An outfit needs a complete set: walk + run, bike, surf, field move, fishing, a front pic
and a back pic. A sheet may fall back to standing or riding frames for states it lacks
(see `sAnimTable_AcroBikeNoTricks` and the `*_WATERING` infos), but it may not be missing.

### Script commands

```
giveoutfit OUTFIT_X          @ VAR_RESULT TRUE if new
checkoutfit OUTFIT_X         @ VAR_RESULT TRUE if owned
equipoutfit OUTFIT_X         @ wear it now; VAR_RESULT FALSE if not owned
getoutfit                    @ VAR_RESULT = worn outfit
countoutfits                 @ VAR_RESULT = how many are owned
bufferoutfitname STR_VAR_1, OUTFIT_X
awardoutfit OUTFIT_X         @ fanfare + message; silent if already owned; VAR_RESULT TRUE if new
syncoutfitunlocks            @ grant every outfit whose .unlockFlag is now set
call PlasticOx_EventScript_AwardEarnedOutfits   @ the same, with fanfare and message
setoutfitgfxvar VAR_OBJ_GFX_ID_F   @ for an object that stands in for the player
openoutfitmenu               @ wardrobes, shop mirrors
goto_if_outfit_owned / goto_if_outfit_missing OUTFIT_X, label
```

Every outfit argument also takes a variable. Unlocks are permanent: nothing in the game
clears an ownership bit.

Achievement outfits should set `.unlockFlag` in the registry (for example
`FLAG_BADGE08_GET`, `FLAG_SYS_GAME_CLEAR`) and let `syncoutfitunlocks` hand them out,
so the condition lives in one place. `PoxOutfit_OnLoadSave` also runs the sync, so an
outfit added later reaches saves that already met its condition.

### How it works

**Sprites.** `GetPlayerAvatarGraphicsIdByStateId` returns the worn outfit's graphics id
for the state. The reverse lookups (state from graphics id, on field reload) search the
worn outfit's table instead of a per-gender table.

**Overworld palette.** Every player sprite uses one palette tag,
`OBJ_EVENT_PAL_TAG_PLAYER_OUTFIT`. `GetObjectEventSpritePalette` in
`event_object_movement.c` swaps that tag's data for a palette built at load time. NPCs
that look like a protagonist (rival Brendan/May, RED, LEAF) keep their own tags, so
recolouring the player never recolours them. Reflections are derived from the loaded
palette by the engine and follow automatically.

**Trainer pics.** `TRAINER_PIC_PLAYER_OUTFIT` is a virtual pic id. The accessors in
`include/data.h` resolve it to the worn outfit's pic and return the recoloured palette.
Battle (back pic, ball throw, front pic in tag battles), the Trainer Card, the Hall of
Fame, the Pokédex size screen, the Battle Dome card and the VS mugshot all ask for it.

**Recolouring.** Each outfit lists, per palette, which indices belong to the skin, hair,
main and accent layers. A chosen colour is scaled by each entry's brightness relative to
the brightest entry of its layer, so shading survives. Colour 0 on any layer keeps the
outfit's own colours. This is the Emerald Rogue technique with the layer data stored as
bitmasks instead of a second "layer palette" image.

### Known limits

- **Layers are approximate.** The sprites were not drawn for recolouring. An index shared
  by two materials is left out of the layer. Concretely: Red's and Leaf's front pics do
  not recolour hair (it shares an index with the skin outline), Brendan's "hair" is his
  hat, and Ethan's hair layer also tints the dark parts of his cap. Fixing these needs
  the pics re-indexed, which is art work.
- **Ethan and Kris have no bike-trick or watering frames** in the donor sheets (the trick
  frames were blank or left-over May art). Acro Bike tricks show the plain riding pose
  and watering shows the standing pose, the same fallback Red and Leaf use.
- **Head icons** on the region map and Frontier Pass are still the Brendan/May heads by
  gender. There are no head icons for the other four.
- **Contests** store the contestant sprite in a `u8`, which cannot hold the new ids, so
  the contest hall still shows Brendan/May by gender.
- **Link play** sends gender only. Other players see Brendan or May.
- The ORAS dowsing overlay is Brendan/May art; it is disabled in this build
  (`I_ORAS_DOWSING_FLAG` is 0).

### Verification

`plastic_ox/bin/pox-mgba-python plastic_ox/demo/test_outfits.py all` covers: the new-game
flow end to end; the script commands, including a reward script run twice; all 30
outfit x persistent-state sprites through a field reload, with palette checks; walking,
running, both bikes with tricks, the field-move pose and fishing for every outfit, with a
check that no animation leaves its table; battle back pics and Trainer Cards for every
outfit with custom colours; the Outfit Box from SELECT and from the bag, including a
locked outfit; save + reset; and migration of a pre-outfit save for both genders.

## The plan

### 1. What Plastic Ox already had

- **Player graphics:** Brendan/May only, picked by `playerGender`. Complete FRLG Red/Leaf
  sets were in the tree (from the expansion's FRLG support) but unused.
- **Secret bases:** the vanilla Emerald system intact: 24 interiors, entrances on Hoenn
  routes 110-127, `DECOR_MAX_SECRET_BASE` 16, record-mixing structures still in
  SaveBlock1. A boy on Route 111 gives the **Secret Base Key**, which opens entrances
  without Secret Power. No entrances on Kanto or Johto maps.
- **Decorations:** vanilla set. The Frontier already sells decorations for BP (story bible:
  "SECRET BASE decorations bought with Battle Points").
- **Existing content to hook into:** Goldenrod Dept. Store, Bug-Catching Contest
  (`src/plastic_ox_contest.c`), underground tournament, Weather Institute, Route 110
  cycling, New Mauville, Silph Co., League, Frontier.
- **Save migration:** `VAR_POX_SAVE_MIGRATION_VERSION`, stepped when a save is continued (`src/overworld.c`).
- **No Aarune** sprite or script anywhere.

### 2. Reference implementations

| Project | Finding | Use |
|---|---|---|
| mudskipper13 `feature/outfits-system-rhh` | Clean and small: `gOutfits` registry, ownership bitfield, Outfit Box item, four script commands, outfit shop, menu with trainer pic and overworld preview. Indexed by gender, no recolouring. Its menu needs its own grid-menu module and art. | **Architecture adopted.** Menu flow adapted; rebuilt on stock window frames. |
| Emerald Rogue (`expansion`) | `rogue_player_customisation.c` (1.8k lines) + UI (1.5k) + `rogue_hub.c` (3.5k). Layered palettes: a base palette plus a "layer" palette marking skin/hair/primary/secondary, multiplied at runtime. Depends on Rogue's own redrawn sprites, two-state avatar model, multiplayer and hub code. No licence file. | **Recolouring technique adopted**, re-implemented in about 40 lines. Code and sprites not imported. Its hub decoration system is a different engine and is not a fit for vanilla secret bases. |
| Emerald Legacy Enhanced | Fly to secret base: stores `secretBaseWarp` in SaveBlock1 when the base is made, `VAR_SECRET_BASE_MAP`, and a `MAPSEC_SECRET_BASE` case in the region map's fly handling. README asks for credit to feature authors. | Phase 3 model for fast travel. |
| Emerald Gift (voloved) | `DECOR_MAX_SECRET_BASE` 16 -> 36, paid for by cutting record-mixed bases 20 -> 16. | Phase 3 model for capacity. Plastic Ox has no record mixing, so the other 19 base slots can fund it. |
| Epsilon Emerald | No public source found. | Design reference only: ranks, Secret Pals, functional furniture. |
| Unbound, Crystal Clear | Closed or different engine. | Design references for distribution and customisation shops. |
| Team Aqua's Asset Repo | Audited by file listing. Complete playable sets exist only for restyled Brendan/May. Trainer classes (hyo, spilledpizza, Galaxeeh) are walking sheets only. **Coffee Cup's kit** (`Trainer Back Sprites/Coffee Cup`) is a paper-doll set: 8 base bodies, hair, hats, tops, bottoms, bags, for overworld walk/run/bike and trainer front/back pics; no surf, fishing or field-move frames. Its thread (pokecommunity t=421381) could not be fetched, so its terms are unread. | Candidate base for a piece-based wardrobe in Phase 2. |

### 3. Compatibility

mudskipper13's branch targets an older expansion; its hooks (`gTrainerBacksprites`,
`gOutfits[..][gender]`) do not apply to 1.16.3, where trainer pics go through
`gTrainerPicInfo` accessors. Hooking those accessors turned out smaller than porting.
The HnS donor's Gold/Kris sheets have the same frame layout as Brendan/May, so they
reuse the Emerald pic tables and animation tables unchanged.

### 4. Save data

Appended to `SaveBlock3`, behind its own magic like the other Plastic Ox blocks:

```c
u32 poxOutfitMagic;               // "POXO"
struct PoxCustomization {         // 16 bytes
    u8 owned[8];                  // 64 outfit bits
    u8 outfitId;
    u8 colors[4];                 // skin, hair, main, accent
    u8 reserved[3];
};
```

`SaveBlock3` is now 236 of 1624 bytes. Old saves load unchanged: the block is past the
end of what they wrote, the magic is missing, and `GetSave` initialises it. Migration
version 3 -> 4 grants the Outfit Box. Later phases need roughly: guild rank and counters
(4 bytes), NPC base clears (4), functional-decoration state such as planter berries and
jukebox track (about 24), reward flags from the `POX_EXT_FLAGS` pool. All of it fits in
SaveBlock3 with room to spare; nothing needs to move.

### 5. Complete character sprite sets available

| Set | Source | Walk/run | Bikes | Surf | Fish | Field move | Front/back pic |
|---|---|---|---|---|---|---|---|
| Brendan, May | in tree | yes | both, tricks | yes | yes | yes | yes |
| Red, Leaf | in tree (FRLG) | yes | one, no tricks | yes | yes | yes | yes |
| Ethan, Kris | pokehns-expansion | yes | riding only | yes | yes | yes | yes |
| RS Brendan, RS May | in tree | walk/run only | no | no | no | no | yes |
| Trainer classes (Hiker, Bug Catcher, ...) | in tree | walk only | no | no | no | no | front only |

Only the first three rows are usable today. Every outfit in the reward table of the
design brief (Bug Catcher, Hiker, Scientist, Team Rocket, ...) needs bike, surf, fishing,
field-move and back-pic art before it can ship. That is the main blocker for Phase 2.

### 6. Decoration assets

Vanilla decorations and their tiles are all present. No new decoration art has been
sourced. Functional decorations in Phase 3 should reuse existing pieces (a bed, the PC,
a TV as the jukebox, a cushion or pot as the planter) so that no tileset work is needed.

### 7. Architecture

Registries, one per concern, each a const table keyed by an id from
`include/constants/`:

- `gOutfits` (done): assets, layers, unlock flag, price.
- Colour presets per layer (done, in `plastic_ox_outfit.c`).
- `gDecorationFunctions` (Phase 3): decoration id -> script, run from the secret base
  interaction hook when the decoration is placed in the player's own base.
- `gGuildRanks` (Phase 4): thresholds and rewards per rank.
- `gNpcSecretBases` (Phase 4): entrance, interior, decorations, trainer, reward, rematch tier.
- Reward mapping: outfits by `.unlockFlag`; decorations by a matching table.

### 8. Maps and NPCs to integrate

- Goldenrod Dept. Store: clothing counter (outfit shop).
- National Park contest judge, Route 110 cycling, Weather Institute, Silph Co.,
  underground tournament, League: award scripts next to the existing rewards.
- Rustboro: Aarune and the Secret Base Key moved earlier (the key is handed out on
  Route 111 today, later than the brief's "before the second Gym" target).
- Fortree: an existing house as the Guild.
- Secret spots: Hoenn has them; Kanto and Johto maps need entrances added with
  `MB_SECRET_BASE_SPOT_*` tiles from compatible tilesets. HnS maps need the
  `plastic-ox-map-port` skill's care.

### 9. Milestones

1. **Avatar foundation** (done).
2. **Outfit progression.** Depends on art (section 5). Shop command, Dept. Store counter,
   award hooks, achievement flags.
3. **Secret base foundation.** Early key, secret spots outside Hoenn, starter furniture,
   fly to base (ELE), capacity (Gift), functional-decoration hook with bed, PC, wardrobe.
4. **Guild.** Aarune, ranks, NPC bases, rematches.
5. **Training Terminal** and advanced furniture. Depends on 3. Needs a no-reward,
   state-restoring battle mode; the Frontier's party save/restore is the model.

### 10. Hardware cost of Phase 1

| | Before | After | Change |
|---|---|---|---|
| ROM | 29,181,768 | 29,260,080 | +78,312 (mostly Ethan/Kris sprites) |
| EWRAM | 226,892 | 226,988 | +96 |
| IWRAM | 29,028 | 29,028 | 0 |
| SaveBlock3 | 216 | 236 | +20 |

The screen allocates a 20-byte struct, one BG tilemap and three window buffers, and frees
all of it before its return callback runs. Nothing stays allocated while playing. Two
16-colour scratch palettes (64 bytes) are permanent. Palettes are rebuilt only when a
player palette is loaded. No extra OBJ palette slot is used: the player still takes one.

### 11. Testing strategy

One mGBA harness per phase, written against the registry so new entries are covered
automatically. Static checks stay in `pox-check-static`. Phase 5 must assert party HP,
status, held items, money and experience are byte-identical before and after a practice
battle.

### 12. Open decisions and blockers

1. **Art for non-protagonist outfits** (section 5). A search of the community repos found
   no complete trainer-class set. Options: draw or generate the missing frames, switch to
   a piece-based wardrobe on Coffee Cup's kit, or cut the reward table down.
2. **Outfit names.** The starters have descriptive names rather than character names,
   because RED and others are people in the story. Easy to change in the registry.
3. **Redistribution terms** of the Ethan/Kris sprites (see `plastic_ox/CREDITS.md`).
4. **Layer accuracy** (known limits above): accept, or re-index the affected pics.
5. **Where Aarune stands** and which Fortree house becomes the Guild: story decisions
   for the v7 bible before Phase 4.
6. **Head icons** for the four non-Hoenn outfits.
