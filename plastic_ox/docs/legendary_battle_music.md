# Legendary battle music

Every legendary has one battle theme, set in one place:
`GetLegendaryBattleMusic(species)` in `src/plastic_ox_battle_music.c`. Its wild
encounter, its Sage (guardian) battle and its reward battle all read that table, so
a theme changes in one line. Forms share their base species' theme (all Deoxys forms,
Primal Groudon/Kyogre, Mega Rayquaza).

Sages are tied to their legendary explicitly in `GetTrainerLegendarySpecies(trainerId)`,
never through their party. **RED is Mewtwo's Sage**: `TRAINER_PLASTIC_OX_RED` maps to
`SPECIES_MEWTWO`, so his final battle plays Mewtwo's FRLG theme from the first frame,
whatever he sends out, instead of a Champion theme.

## How the music is chosen

| Battle | Path |
|---|---|
| Sage and RED trainer battles | `GetBattleBGM` (`src/pokemon.c`): `GetTrainerLegendarySpecies` → `GetLegendaryBattleMusic`, before the League overrides and trainer-class music. Frontier battles are excluded. |
| Sage and Mewtwo reward battles | `BattleSetup_StartLegendaryRewardBattle` now sets `BATTLE_TYPE_LEGENDARY` *before* the battle start task picks the song. Before this change reward battles played the plain wild theme. |
| Scripted legendaries | `BattleSetup_StartLegendaryBattle`, `StartRegiBattle` and `BattleSetup_StartLatiBattle` pass song 0, so `GetBattleBGM` picks the species' theme. Their switches only choose the screen transition. |
| Anything else | Unchanged. Ordinary trainers keep their class music even when they carry legendaries; a legendary not in the table (e.g. Regigigas) falls back to the engine default. |

No battle code changes the BGM mid-battle, so the theme plays from the first frame
until the victory or capture fanfare.

## Mapping

| Species | Song constant | Theme | Source |
|---|---|---|---|
| Articuno, Zapdos, Moltres | `MUS_RG_VS_LEGEND` | Legendary Pokémon Battle | FRLG (upstream) |
| Mewtwo (and RED) | `MUS_RG_VS_LEGEND` | Legendary Pokémon Battle | FRLG (upstream) |
| Raikou | `MUS_HG_VS_RAIKOU` (614) | Battle! Raikou | HGSS (imported) |
| Entei | `MUS_HG_VS_ENTEI` (613) | Battle! Entei | HGSS (imported) |
| Suicune | `MUS_HG_VS_SUICUNE` (615) | Battle! Suicune | HGSS (imported) |
| Regirock, Regice, Registeel | `MUS_VS_REGI` | Battle! Regi Trio | Emerald (upstream) |
| Celebi | `MUS_C_VS_LEGEND_BEAST` | Legendary Beasts Battle (thematic substitute) | Crystal arrangement shipped unused in Emerald |
| Jirachi | `MUS_VS_MEW` | Battle! Mew (thematic substitute) | Emerald (upstream) |
| Mew | `MUS_VS_MEW` | Battle! Mew | Emerald (upstream) |
| Latios, Latias | `MUS_VS_KYOGRE_GROUDON` | **Fallback** for BW "Battle! Legendary Pokémon" | Emerald (upstream) |
| Groudon, Kyogre | `MUS_VS_KYOGRE_GROUDON` | Battle! Super-Ancient Pokémon | Emerald (upstream) |
| Rayquaza | `MUS_HG_VS_KYOGRE_GROUDON` (618) | Battle! Super-Ancient Pokémon | HGSS (imported) |
| Ho-Oh | `MUS_HG_VS_HO_OH` (616) | Battle! Ho-Oh | HGSS (imported) |
| Lugia | `MUS_HG_VS_LUGIA` (617) | Battle! Lugia | HGSS (imported) |
| Deoxys (all forms) | `MUS_RG_VS_DEOXYS` | Battle! Deoxys | FRLG (upstream) |

### Fallback used

- **Latios/Latias, BW "Battle! Legendary Pokémon" → `MUS_VS_KYOGRE_GROUDON`.** No decomp-ready,
  licensed GBA port was found. The HnS donor and CyanSMP64's `dppt_hgss_music` set cover DPPt/HGSS only;
  the BW/B2W2 GBA music patch and the NDS Music Expansion are binary patches or Discord-only
  branches built on a custom voice bank and ipatix's mixer (the same reasons the B2W2 PWT theme
  was rejected for Lance). Latios and Latias still share one theme. Swap the two `case`s
  when a port appears.

No other fallback was needed: every HGSS theme the plan names is imported.

## Imported HGSS songs

`mus_hg_vs_entei`, `mus_hg_vs_raikou`, `mus_hg_vs_suicune`, `mus_hg_vs_ho_oh`,
`mus_hg_vs_lugia` and `mus_hg_vs_kyogre_groudon` come from the HnS donor
(PokemonHnS-Development/pokehns-expansion, commit `7be16745f7` "Ported HGSS music engine-wide",
by dylanfalzone1), MIDIs and mid2agb volumes unchanged. Their sample names and the voicegroup229
layout match CyanSMP64/pokeemerald@`dppt_hgss_music`, the source credited for Lance's
`MUS_HG_VS_CHAMPION`. Neither repository has a licence file, and the compositions belong to
Nintendo/Game Freak: check the terms with the porters before a public release.

The donor plays them through its 128-voice `voicegroup229`. `plastic_ox/tools/port_hgss_songs.py`
reads the MIDIs, follows the donor's memory order (programs past the end of voicegroup229, and
drum notes past the end of a drumset, read the next voicegroup) and emits one shared trimmed
voicegroup, `hg_legend`, with only the instruments, key-split samples and drum notes these six
songs play. Unused slots are silent square placeholders.

- 80 new samples (`sound/direct_sound_samples/{hg,dp}_*.wav`, copied as-is); 38 more were
  already in the ROM from Lance's theme or upstream.
- 12-14 tracks per song, within `NUM_TRACKS_BGM` (16). The harness checks every track is
  live at the start and still live after 200 s of battle, so every theme loops.
- ROM: +332,812 bytes over master (samples 268,756 bytes; the rest is the six sequences,
  voicegroup/key-split tables and about 400 bytes of code). ROM use is 86.8 % of 32 MB.

## Encounters covered

- Sages: Articuno, Zapdos, Moltres, Raikou, Entei, Suicune (Morty), Regirock, Regice,
  Registeel, Celebi, Jirachi, and RED (Mewtwo). Their reward battles too.
- Wild/scripted: Mewtwo (Mt. Silver reward), Rayquaza (Dragon's Den), postgame Groudon,
  Kyogre, Lugia, Ho-Oh, Mew and Deoxys, through `BattleSetup_StartLegendaryBattle`.
- Not yet in Plastic Ox: **Latios and Latias** have no encounter (only the unused upstream
  Southern Island map). Use `BattleSetup_StartLatiBattle` or `BattleSetup_StartLegendaryBattle`
  and the theme follows.

## Test

`plastic_ox/bin/pox-mgba-python plastic_ox/demo/test_legendary_music.py`
