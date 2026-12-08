#include "global.h"
#include "data.h"
#include "event_data.h"
#include "event_object_movement.h"
#include "field_player_avatar.h"
#include "field_weather.h"
#include "item.h"
#include "palette.h"
#include "plastic_ox_outfit.h"
#include "script.h"
#include "string_util.h"
#include "constants/event_objects.h"
#include "constants/flags.h"
#include "constants/items.h"
#include "constants/rgb.h"
#include "constants/trainers.h"

// Plastic Ox player customisation: outfit ownership, the equipped outfit, the
// per-layer colour choices, and the palettes built from them.
//
// Architecture follows mudskipper13's outfit system (a registry of complete
// sprite sets, an ownership bitfield, an Outfit Box key item and script
// commands). The layer recolouring follows the idea in Pokabbie's Emerald
// Rogue: scale the chosen colour by each palette entry's brightness relative
// to the brightest entry of its layer. See plastic_ox/docs/customization.md.

#define POX_OUTFIT_MAGIC 0x4F584F50 // "POXO"

extern const u16 gObjectEventPal_Brendan[];
extern const u16 gObjectEventPal_May[];
extern const u16 gObjectEventPal_PlayerFrlg[];
extern const u16 gObjectEventPal_Ethan[];
extern const u16 gObjectEventPal_Kris[];
extern const u16 gTrainerPalette_Brendan[];
extern const u16 gTrainerPalette_May[];
extern const u16 gTrainerPalette_Red[];
extern const u16 gTrainerPalette_Leaf[];
extern const u16 gTrainerPalette_Ethan[];
extern const u16 gTrainerPalette_Kris[];
extern const u16 gTrainerBackPicPalette_Red[];
extern const u16 gTrainerBackPicPalette_Leaf[];
extern const u16 gTrainerBackPicPalette_Ethan[];
extern const u16 gTrainerBackPicPalette_Kris[];

#include "data/plastic_ox_outfits.h"

struct OutfitColor
{
    u16 color;
    u8 name[11];
};

// Index 0 of every list is "keep the outfit's own colours".
static const struct OutfitColor sSkinColors[] =
{
    {0,                  _("Default")},
    {RGB(31, 28, 25),    _("Porcelain")},
    {RGB(31, 25, 19),    _("Fair")},
    {RGB(30, 22, 15),    _("Warm")},
    {RGB(27, 19, 12),    _("Tan")},
    {RGB(23, 15, 9),     _("Bronze")},
    {RGB(19, 12, 8),     _("Brown")},
    {RGB(14, 9, 6),      _("Deep")},
};

static const struct OutfitColor sHairColors[] =
{
    {0,                  _("Default")},
    {RGB(9, 9, 11),      _("Black")},
    {RGB(15, 10, 7),     _("Dark Brown")},
    {RGB(21, 14, 8),     _("Brown")},
    {RGB(28, 19, 9),     _("Auburn")},
    {RGB(31, 27, 14),    _("Blonde")},
    {RGB(29, 11, 7),     _("Red")},
    {RGB(24, 25, 27),    _("Silver")},
    {RGB(31, 31, 31),    _("White")},
    {RGB(10, 16, 29),    _("Blue")},
    {RGB(9, 23, 23),     _("Teal")},
    {RGB(12, 24, 11),    _("Green")},
    {RGB(31, 18, 24),    _("Pink")},
    {RGB(20, 12, 27),    _("Purple")},
};

static const struct OutfitColor sClothingColors[] =
{
    {0,                  _("Default")},
    {RGB(31, 12, 11),    _("Red")},
    {RGB(31, 19, 6),     _("Orange")},
    {RGB(31, 27, 9),     _("Yellow")},
    {RGB(17, 27, 10),    _("Lime")},
    {RGB(8, 21, 10),     _("Green")},
    {RGB(7, 23, 23),     _("Teal")},
    {RGB(13, 21, 31),    _("Sky")},
    {RGB(8, 10, 27),     _("Blue")},
    {RGB(20, 11, 27),    _("Purple")},
    {RGB(31, 17, 24),    _("Pink")},
    {RGB(21, 14, 8),     _("Brown")},
    {RGB(30, 30, 31),    _("White")},
    {RGB(18, 18, 20),    _("Gray")},
    {RGB(9, 9, 11),      _("Black")},
};

static const struct
{
    const struct OutfitColor *colors;
    u8 count;
} sLayerColors[OUTFIT_LAYER_COUNT] =
{
    [OUTFIT_LAYER_SKIN]      = {sSkinColors,     ARRAY_COUNT(sSkinColors)},
    [OUTFIT_LAYER_HAIR]      = {sHairColors,     ARRAY_COUNT(sHairColors)},
    [OUTFIT_LAYER_PRIMARY]   = {sClothingColors, ARRAY_COUNT(sClothingColors)},
    [OUTFIT_LAYER_SECONDARY] = {sClothingColors, ARRAY_COUNT(sClothingColors)},
};

// Scratch palettes handed to the palette loaders. Each is consumed (copied into
// the palette buffer) before the next request, so one of each is enough.
static EWRAM_DATA u16 sOverworldPalette[16] = {0};
static EWRAM_DATA u16 sTrainerPalette[16] = {0};

STATIC_ASSERT(OUTFIT_COUNT <= OUTFIT_SAVE_CAPACITY, OutfitOwnershipBitsFitInSave);

static u32 DefaultOutfitForGender(enum Gender gender)
{
    u32 i;

    for (i = OUTFIT_NONE + 1; i < OUTFIT_COUNT; i++)
    {
        if (gOutfits[i].defaultForGender == gender)
            return i;
    }
    return OUTFIT_NONE + 1;
}

static void GiveStarterOutfits(struct PoxCustomization *save)
{
    u32 i;

    for (i = OUTFIT_NONE + 1; i < OUTFIT_COUNT; i++)
    {
        if (gOutfits[i].starter)
            save->owned[i / 8] |= 1 << (i % 8);
    }
}

static void InitSave(struct PoxCustomization *save, enum Gender gender)
{
    memset(save, 0, sizeof(*save));
    GiveStarterOutfits(save);
    save->outfitId = DefaultOutfitForGender(gender);
    gSaveBlock3Ptr->poxOutfitMagic = POX_OUTFIT_MAGIC;
}

// Saves from before the outfit system have no magic: they start in the look
// they always had (Brendan or May by gender) and own the starter outfits.
static struct PoxCustomization *GetSave(void)
{
    struct PoxCustomization *save = &gSaveBlock3Ptr->poxOutfit;
    u32 i;

    if (gSaveBlock3Ptr->poxOutfitMagic != POX_OUTFIT_MAGIC)
        InitSave(save, gSaveBlock2Ptr->playerGender);
    if (save->outfitId == OUTFIT_NONE || save->outfitId >= OUTFIT_COUNT)
        save->outfitId = DefaultOutfitForGender(gSaveBlock2Ptr->playerGender);
    for (i = 0; i < OUTFIT_LAYER_COUNT; i++)
    {
        if (save->colors[i] >= sLayerColors[i].count)
            save->colors[i] = 0;
    }
    return save;
}

void PoxOutfit_ResetForNewGame(enum Gender gender)
{
    InitSave(&gSaveBlock3Ptr->poxOutfit, gender);
}

// Called when a save is continued. grantOutfitBox is set the first time a save
// from before the outfit system is loaded.
void PoxOutfit_OnLoadSave(bool32 grantOutfitBox)
{
    GetSave();
    if (grantOutfitBox && !CheckBagHasItem(ITEM_OUTFIT_BOX, 1))
        AddBagItem(ITEM_OUTFIT_BOX, 1);
    PoxOutfit_SyncUnlocks();
}

u32 PoxOutfit_GetCurrent(void)
{
    return GetSave()->outfitId;
}

bool32 PoxOutfit_IsOwned(u32 outfitId)
{
    if (outfitId == OUTFIT_NONE || outfitId >= OUTFIT_COUNT)
        return FALSE;
    return (GetSave()->owned[outfitId / 8] >> (outfitId % 8)) & 1;
}

bool32 PoxOutfit_Give(u32 outfitId)
{
    if (outfitId == OUTFIT_NONE || outfitId >= OUTFIT_COUNT || PoxOutfit_IsOwned(outfitId))
        return FALSE;
    GetSave()->owned[outfitId / 8] |= 1 << (outfitId % 8);
    return TRUE;
}

bool32 PoxOutfit_Equip(u32 outfitId)
{
    if (!PoxOutfit_IsOwned(outfitId))
        return FALSE;
    GetSave()->outfitId = outfitId;
    PoxOutfit_RefreshPlayerObject();
    return TRUE;
}

u32 PoxOutfit_CountOwned(void)
{
    u32 i, count = 0;

    for (i = OUTFIT_NONE + 1; i < OUTFIT_COUNT; i++)
    {
        if (PoxOutfit_IsOwned(i))
            count++;
    }
    return count;
}

u32 PoxOutfit_SyncUnlocks(void)
{
    u32 i, granted = OUTFIT_NONE;

    for (i = OUTFIT_NONE + 1; i < OUTFIT_COUNT; i++)
    {
        if (gOutfits[i].unlockFlag != 0 && FlagGet(gOutfits[i].unlockFlag) && PoxOutfit_Give(i))
            granted = i;
    }
    return granted;
}

u32 PoxOutfit_GetColor(u32 layer)
{
    return GetSave()->colors[layer];
}

void PoxOutfit_SetColor(u32 layer, u32 colorId)
{
    if (layer < OUTFIT_LAYER_COUNT && colorId < sLayerColors[layer].count)
        GetSave()->colors[layer] = colorId;
}

void PoxOutfit_ResetColors(void)
{
    memset(GetSave()->colors, 0, sizeof(GetSave()->colors));
}

u32 PoxOutfit_GetColorCount(u32 layer)
{
    return sLayerColors[layer].count;
}

const u8 *PoxOutfit_GetColorName(u32 layer, u32 colorId)
{
    return sLayerColors[layer].colors[colorId].name;
}

bool32 PoxOutfit_SupportsLayer(u32 outfitId, u32 layer)
{
    u32 kind;

    for (kind = 0; kind < OUTFIT_PAL_KIND_COUNT; kind++)
    {
        if (gOutfits[outfitId].layers[kind][layer] != 0)
            return TRUE;
    }
    return FALSE;
}

u16 PoxOutfit_GetAvatarGfx(u32 state)
{
    if (state >= OUTFIT_AVATAR_STATE_COUNT)
        state = PLAYER_AVATAR_STATE_NORMAL;
    return gOutfits[PoxOutfit_GetCurrent()].avatarGfx[state];
}

u16 PoxOutfit_GetDecoratingGfx(void)
{
    return gOutfits[PoxOutfit_GetCurrent()].decoratingGfx;
}

enum TrainerPicID PoxOutfit_GetTrainerPicId(void)
{
    return gOutfits[PoxOutfit_GetCurrent()].trainerPic;
}

static u32 Brightness(u32 color)
{
    u32 r = GET_R(color), g = GET_G(color), b = GET_B(color);

    return max(r, max(g, b));
}

void PoxOutfit_BuildPalette(u16 *dest, u32 outfitId, enum OutfitPaletteKind kind, const u8 *colors)
{
    const struct Outfit *outfit = &gOutfits[outfitId];
    const u16 *base = outfit->palettes[kind];
    u32 layer, i;

    for (i = 0; i < 16; i++)
        dest[i] = base[i];

    for (layer = 0; layer < OUTFIT_LAYER_COUNT; layer++)
    {
        u32 mask = outfit->layers[kind][layer];
        u32 chosen, white = 0;

        if (mask == 0 || colors[layer] == 0 || colors[layer] >= sLayerColors[layer].count)
            continue;
        chosen = sLayerColors[layer].colors[colors[layer]].color;
        for (i = 1; i < 16; i++)
        {
            if ((mask & (1 << i)) && Brightness(base[i]) > white)
                white = Brightness(base[i]);
        }
        if (white == 0)
            continue;
        for (i = 1; i < 16; i++)
        {
            if (mask & (1 << i))
            {
                u32 shade = Brightness(base[i]);
                dest[i] = RGB(GET_R(chosen) * shade / white, GET_G(chosen) * shade / white, GET_B(chosen) * shade / white);
            }
        }
    }
}

const u16 *PoxOutfit_GetOverworldPalette(void)
{
    struct PoxCustomization *save = GetSave();

    PoxOutfit_BuildPalette(sOverworldPalette, save->outfitId, OUTFIT_PAL_OVERWORLD, save->colors);
    return sOverworldPalette;
}

const u16 *PoxOutfit_GetTrainerPalette(bool32 back)
{
    struct PoxCustomization *save = GetSave();

    PoxOutfit_BuildPalette(sTrainerPalette, save->outfitId, back ? OUTFIT_PAL_BACK : OUTFIT_PAL_FRONT, save->colors);
    return sTrainerPalette;
}

// The player's object event stores its graphics id, and that survives a trip
// through a menu, so point it at the new outfit. The sprite itself is rebuilt
// when the field reloads.
void PoxOutfit_RefreshPlayerObject(void)
{
    struct ObjectEvent *player = &gObjectEvents[gPlayerAvatar.objectEventId];

    if (gPlayerAvatar.objectEventId < OBJECT_EVENTS_COUNT && player->active && player->isPlayer)
        player->graphicsId = GetPlayerAvatarGraphicsIdByCurrentState();
}

// Script commands (asm/macros/plastic_ox_outfit.inc)

static u8 *const sStringVars[] = {gStringVar1, gStringVar2, gStringVar3};

void ScrCmd_giveoutfit(struct ScriptContext *ctx)
{
    u32 outfitId = VarGet(ScriptReadHalfword(ctx));

    Script_RequestEffects(SCREFF_V1 | SCREFF_SAVE);
    gSpecialVar_Result = PoxOutfit_Give(outfitId);
}

void ScrCmd_checkoutfit(struct ScriptContext *ctx)
{
    u32 outfitId = VarGet(ScriptReadHalfword(ctx));

    Script_RequestEffects(SCREFF_V1);
    gSpecialVar_Result = PoxOutfit_IsOwned(outfitId);
}

void ScrCmd_equipoutfit(struct ScriptContext *ctx)
{
    u32 outfitId = VarGet(ScriptReadHalfword(ctx));

    Script_RequestEffects(SCREFF_V1 | SCREFF_SAVE);
    gSpecialVar_Result = PoxOutfit_Equip(outfitId);
    if (gSpecialVar_Result)
    {
        // The script runs on the field with the player's sprite alive: redraw it now.
        u32 paletteNum = IndexOfSpritePaletteTag(OBJ_EVENT_PAL_TAG_PLAYER_OUTFIT);

        ObjectEventSetGraphicsId(&gObjectEvents[gPlayerAvatar.objectEventId], GetPlayerAvatarGraphicsIdByCurrentState());
        if (paletteNum != 0xFF)
        {
            LoadPalette(PoxOutfit_GetOverworldPalette(), OBJ_PLTT_ID(paletteNum), PLTT_SIZE_4BPP);
            UpdateSpritePaletteWithWeather(paletteNum, FALSE);
        }
    }
}

void ScrCmd_getoutfit(struct ScriptContext *ctx)
{
    Script_RequestEffects(SCREFF_V1);
    gSpecialVar_Result = PoxOutfit_GetCurrent();
}

void ScrCmd_countoutfits(struct ScriptContext *ctx)
{
    Script_RequestEffects(SCREFF_V1);
    gSpecialVar_Result = PoxOutfit_CountOwned();
}

void ScrCmd_bufferoutfitname(struct ScriptContext *ctx)
{
    u32 stringVarId = ScriptReadByte(ctx);
    u32 outfitId = VarGet(ScriptReadHalfword(ctx));

    Script_RequestEffects(SCREFF_V1);
    if (outfitId >= OUTFIT_COUNT)
        outfitId = OUTFIT_NONE;
    StringCopy(sStringVars[stringVarId % ARRAY_COUNT(sStringVars)], gOutfits[outfitId].name);
}

// Grants every outfit whose unlock flag is now set. VAR_RESULT is the newest
// one (its name is in STR_VAR_1), or OUTFIT_NONE when nothing was earned.
void ScrCmd_syncoutfitunlocks(struct ScriptContext *ctx)
{
    Script_RequestEffects(SCREFF_V1 | SCREFF_SAVE);
    gSpecialVar_Result = PoxOutfit_SyncUnlocks();
    if (gSpecialVar_Result != OUTFIT_NONE)
        StringCopy(gStringVar1, gOutfits[gSpecialVar_Result].name);
}

// Writes the equipped outfit's graphics id for an avatar state into a variable,
// for scripts that stand an object in for the player.
void ScrCmd_setoutfitgfxvar(struct ScriptContext *ctx)
{
    u32 varId = ScriptReadHalfword(ctx);
    u32 state = ScriptReadByte(ctx);

    Script_RequestEffects(SCREFF_V1);
    VarSet(varId, PoxOutfit_GetAvatarGfx(state));
}
