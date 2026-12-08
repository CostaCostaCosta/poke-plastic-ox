#ifndef GUARD_PLASTIC_OX_OUTFIT_H
#define GUARD_PLASTIC_OX_OUTFIT_H

#include "main.h"
#include "global.fieldmap.h"
#include "constants/outfits.h"

// Plastic Ox player customisation. The player's look is an outfit (a complete
// sprite set) plus one colour choice per layer. playerGender stays whatever the
// player picked in the intro and is never read for graphics.
//
// Adding an outfit: add its id to include/constants/outfits.h and one entry to
// gOutfits in src/data/plastic_ox_outfits.h. Nothing else needs to change.

enum OutfitPaletteKind
{
    OUTFIT_PAL_OVERWORLD,
    OUTFIT_PAL_FRONT,
    OUTFIT_PAL_BACK,
    OUTFIT_PAL_KIND_COUNT,
};

#define OUTFIT_AVATAR_STATE_COUNT (PLAYER_AVATAR_STATE_VSSEEKER + 1)

struct Outfit
{
    const u8 *name;
    const u8 *desc;
    const u8 *hint;          // shown while locked; NULL for a generic line
    const u16 *palettes[OUTFIT_PAL_KIND_COUNT];
    // Which palette indices belong to each layer, as a bitmask, per palette.
    u16 layers[OUTFIT_PAL_KIND_COUNT][OUTFIT_LAYER_COUNT];
    u16 avatarGfx[OUTFIT_AVATAR_STATE_COUNT];
    u16 decoratingGfx;
    u16 trainerPic;          // TRAINER_PIC_* with both a front and a back pic
    u16 unlockFlag;          // owned automatically once this flag is set; 0 for none
    u16 price;               // Pokédollars at a clothing shop; 0 if not sold
    u8 starter:1;            // offered in the new-game character creator
    u8 hidden:1;             // not listed at all until owned
    u8 defaultForGender:2;   // MALE/FEMALE: the look a fresh save of that gender starts in; GENDER_COUNT otherwise
};

extern const struct Outfit gOutfits[OUTFIT_COUNT];

// Save data
void PoxOutfit_ResetForNewGame(enum Gender gender);
void PoxOutfit_OnLoadSave(bool32 grantOutfitBox);
u32 PoxOutfit_GetCurrent(void);
bool32 PoxOutfit_IsOwned(u32 outfitId);
bool32 PoxOutfit_Give(u32 outfitId);      // TRUE if it was newly unlocked
bool32 PoxOutfit_Equip(u32 outfitId);     // FALSE if not owned
u32 PoxOutfit_CountOwned(void);
u32 PoxOutfit_SyncUnlocks(void);          // grants every outfit whose unlockFlag is set; returns the last one granted or OUTFIT_NONE
u32 PoxOutfit_GetColor(u32 layer);
void PoxOutfit_SetColor(u32 layer, u32 colorId);
void PoxOutfit_ResetColors(void);
u32 PoxOutfit_GetColorCount(u32 layer);
const u8 *PoxOutfit_GetColorName(u32 layer, u32 colorId);
bool32 PoxOutfit_SupportsLayer(u32 outfitId, u32 layer);

// Graphics
u16 PoxOutfit_GetAvatarGfx(u32 state);
u16 PoxOutfit_GetDecoratingGfx(void);
enum TrainerPicID PoxOutfit_GetTrainerPicId(void);
const u16 *PoxOutfit_GetOverworldPalette(void);
const u16 *PoxOutfit_GetTrainerPalette(bool32 back);
void PoxOutfit_BuildPalette(u16 *dest, u32 outfitId, enum OutfitPaletteKind kind, const u8 *colors);
void PoxOutfit_RefreshPlayerObject(void);

// Menu (src/plastic_ox_outfit_menu.c)
void OpenOutfitMenu(MainCallback returnCallback);
void OpenOutfitMenuForNewGame(MainCallback returnCallback);
void Task_OpenOutfitMenuFromField(u8 taskId);

#endif // GUARD_PLASTIC_OX_OUTFIT_H
