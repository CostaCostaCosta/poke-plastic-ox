// Plastic Ox: revealed-Leftovers indicator. Once a battler's Leftovers has healed
// it, a small Leftovers glyph sits beside that Pokemon's healthbox for the rest of
// the battle (tracked per party slot, so it comes back after switching) and is
// hidden again if the item is lost.
#include "global.h"
#include "battle.h"
#include "battle_interface.h"
#include "item.h"
#include "sprite.h"
#include "palette.h"
#include "constants/hold_effects.h"
#include "constants/items.h"
#include "constants/rgb.h"

#define TAG_ITEM_INDICATOR 0xD7A0

static const u32 sItemIndicatorGfx[] =
{
    0x00040000, 0x00141000, 0x01233110, 0x12222331, 0x12222231, 0x12222221, 0x01222210, 0x00111100,
};

static const u16 sItemIndicatorPal[16] =
{
    RGB(0, 0, 0), RGB(4, 6, 3), RGB(9, 22, 6), RGB(20, 29, 12), RGB(16, 9, 3),
};

static const struct SpriteSheet sSpriteSheet_ItemIndicator = {sItemIndicatorGfx, sizeof(sItemIndicatorGfx), TAG_ITEM_INDICATOR};
static const struct SpritePalette sSpritePalette_ItemIndicator = {sItemIndicatorPal, TAG_ITEM_INDICATOR};

static const struct OamData sOamData_ItemIndicator =
{
    .shape = SPRITE_SHAPE(8x8),
    .size = SPRITE_SIZE(8x8),
    .priority = 1,
};

static void SpriteCb_ItemIndicator(struct Sprite *sprite);

static const struct SpriteTemplate sSpriteTemplate_ItemIndicator =
{
    .tileTag = TAG_ITEM_INDICATOR,
    .paletteTag = TAG_NONE,
    .oam = &sOamData_ItemIndicator,
    .anims = gDummySpriteAnimTable,
    .images = NULL,
    .affineAnims = gDummySpriteAffineAnimTable,
    .callback = SpriteCb_ItemIndicator,
};

#define tBattler data[0]
#define tPosX    data[1]
#define tPosY    data[2]

// Offsets from the healthbox's left sprite (its x is that sprite's centre):
// just outside the box's left edge, level with the name row.
#define ITEM_INDICATOR_X (-37)
#define ITEM_INDICATOR_Y (-9)

void PoxRecordLeftoversRevealed(enum BattlerId battler)
{
    gBattleStruct->leftoversRevealed[GetBattlerSide(battler)] |= 1u << gBattlerPartyIndexes[battler];
}

static bool32 ShouldShowItemIndicator(enum BattlerId battler)
{
    if (!(gBattleStruct->leftoversRevealed[GetBattlerSide(battler)] & (1u << gBattlerPartyIndexes[battler])))
        return FALSE;
    if (gBattleMons[battler].hp == 0 || gBattleMons[battler].item == ITEM_NONE)
        return FALSE;
    return GetItemHoldEffect(gBattleMons[battler].item) == HOLD_EFFECT_LEFTOVERS;
}

static void SpriteCb_ItemIndicator(struct Sprite *sprite)
{
    enum BattlerId battler = sprite->tBattler;
    struct Sprite *healthbox = &gSprites[gHealthboxSpriteIds[battler]];

    sprite->x = healthbox->x + sprite->tPosX;
    sprite->y = sprite->tPosY;
    sprite->x2 = healthbox->x2;
    sprite->y2 = healthbox->y2;
    sprite->oam.priority = healthbox->oam.priority;
    sprite->invisible = healthbox->invisible || !ShouldShowItemIndicator(battler);
    if (!sprite->invisible)
    {
        // The battle frees and reloads sprite palettes after healthboxes are
        // created (battle start, reshow after the bag/party), so look the slot up
        // each time the icon is drawn instead of trusting the one from creation.
        u32 paletteNum = IndexOfSpritePaletteTag(TAG_ITEM_INDICATOR);
        if (paletteNum == 0xFF)
            paletteNum = LoadSpritePalette(&sSpritePalette_ItemIndicator);
        sprite->oam.paletteNum = paletteNum;
    }
}

void PoxCreateItemIndicatorSprite(enum BattlerId battler)
{
    s16 x, y;
    u32 spriteId;

    if (!B_SHOW_ITEM_INDICATOR)
        return;

    if (GetSpriteTileStartByTag(TAG_ITEM_INDICATOR) == 0xFFFF)
        LoadSpriteSheet(&sSpriteSheet_ItemIndicator);

    GetBattlerHealthboxCoords(battler, &x, &y);
    // No palette yet (see SpriteCb_ItemIndicator); the template's tag would load one now only to be freed.
    spriteId = CreateSprite(&sSpriteTemplate_ItemIndicator, 0, y + ITEM_INDICATOR_Y, 0);
    if (spriteId == MAX_SPRITES)
        return;
    gSprites[spriteId].tBattler = battler;
    gSprites[spriteId].tPosX = ITEM_INDICATOR_X;
    gSprites[spriteId].tPosY = y + ITEM_INDICATOR_Y;
    gSprites[spriteId].invisible = TRUE;
}
