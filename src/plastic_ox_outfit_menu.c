#include "global.h"
#include "bg.h"
#include "data.h"
#include "event_object_movement.h"
#include "field_weather.h"
#include "gpu_regs.h"
#include "main.h"
#include "malloc.h"
#include "menu.h"
#include "menu_helpers.h"
#include "overworld.h"
#include "palette.h"
#include "plastic_ox_outfit.h"
#include "scanline_effect.h"
#include "script.h"
#include "sound.h"
#include "sprite.h"
#include "string_util.h"
#include "strings.h"
#include "task.h"
#include "text.h"
#include "text_window.h"
#include "trainer_pokemon_sprites.h"
#include "window.h"
#include "constants/event_object_movement.h"
#include "constants/event_objects.h"
#include "constants/rgb.h"
#include "constants/songs.h"

// The Outfit Box screen, also used as the new-game character creator.
// Screen flow adapted from mudskipper13's outfit menu; it is rebuilt on the
// standard window frame so it needs no art of its own, and gains the colour rows.
//
// Everything it allocates is freed in FreeOutfitMenu before the return callback runs.

enum
{
    WIN_ROWS,
    WIN_PREVIEW,
    WIN_INFO,
};

enum
{
    ROW_OUTFIT,
    ROW_SKIN,
    ROW_HAIR,
    ROW_PRIMARY,
    ROW_SECONDARY,
    ROW_COUNT,
};

#define ROW_TO_LAYER(row) ((row) - ROW_SKIN)

#define FRAME_BASE_TILE 0x214
#define FRAME_PALETTE   14
#define FRONT_PIC_PALETTE_SLOT 12

#define FRONT_PIC_X 178
#define FRONT_PIC_Y 48
#define OVERWORLD_X 222
#define OVERWORLD_Y 56

struct OutfitMenu
{
    MainCallback returnCallback;
    u8 list[OUTFIT_COUNT];
    u8 listCount;
    u8 listPos;
    u8 row;
    bool8 newGame;
    u8 frontSpriteId;
    u8 overworldSpriteId;
};

static EWRAM_DATA struct OutfitMenu *sMenu = NULL;

static void CB2_SetUpOutfitMenu(void);
static void CB2_OutfitMenu(void);
static void VBlankCB_OutfitMenu(void);
static void Task_OutfitMenuFadeIn(u8 taskId);
static void Task_OutfitMenuInput(u8 taskId);
static void Task_OutfitMenuFadeOut(u8 taskId);
static void DrawPreview(void);
static void LoadPreviewPalettes(void);
static void PrintRows(void);
static void PrintInfo(void);

static const struct BgTemplate sBgTemplates[] =
{
    {
        .bg = 0,
        .charBaseIndex = 0,
        .mapBaseIndex = 31,
        .priority = 0,
    },
};

static const struct WindowTemplate sWindowTemplates[] =
{
    [WIN_ROWS] =
    {
        .bg = 0,
        .tilemapLeft = 1,
        .tilemapTop = 1,
        .width = 15,
        .height = 10,
        .paletteNum = 15,
        .baseBlock = 1,
    },
    [WIN_PREVIEW] =
    {
        .bg = 0,
        .tilemapLeft = 18,
        .tilemapTop = 1,
        .width = 11,
        .height = 10,
        .paletteNum = 15,
        .baseBlock = 1 + 15 * 10,
    },
    [WIN_INFO] =
    {
        .bg = 0,
        .tilemapLeft = 1,
        .tilemapTop = 13,
        .width = 28,
        .height = 6,
        .paletteNum = 15,
        .baseBlock = 1 + 15 * 10 + 11 * 10,
    },
    DUMMY_WIN_TEMPLATE,
};

static const u8 sTextColor_Normal[] = {TEXT_COLOR_WHITE, TEXT_COLOR_DARK_GRAY, TEXT_COLOR_LIGHT_GRAY};
static const u8 sTextColor_Dim[]    = {TEXT_COLOR_WHITE, TEXT_COLOR_LIGHT_GRAY, TEXT_COLOR_WHITE};
static const u8 sTextColor_Accent[] = {TEXT_COLOR_WHITE, TEXT_COLOR_BLUE, TEXT_COLOR_LIGHT_BLUE};

static const u8 *const sRowLabels[ROW_COUNT] =
{
    [ROW_OUTFIT]    = COMPOUND_STRING("Outfit"),
    [ROW_SKIN]      = COMPOUND_STRING("Skin"),
    [ROW_HAIR]      = COMPOUND_STRING("Hair"),
    [ROW_PRIMARY]   = COMPOUND_STRING("Main"),
    [ROW_SECONDARY] = COMPOUND_STRING("Accent"),
};

static const u8 sText_Cursor[] = _("▶");
static const u8 sText_NoLayer[] = _("---");
static const u8 sText_LockedName[] = _("?????");
static const u8 sText_LockedHint[] = _("You don't own this outfit yet.");
static const u8 sText_Wearing[] = _("Wearing");
static const u8 sText_Locked[] = _("Locked");
static const u8 sText_PressAWear[] = _("{A_BUTTON} Wear");
static const u8 sText_PressAConfirm[] = _("{A_BUTTON} This is me!");

static void BuildOutfitList(void)
{
    u32 i;

    sMenu->listCount = 0;
    for (i = OUTFIT_NONE + 1; i < OUTFIT_COUNT; i++)
    {
        if (sMenu->newGame ? !gOutfits[i].starter : (gOutfits[i].hidden && !PoxOutfit_IsOwned(i)))
            continue;
        if (i == PoxOutfit_GetCurrent())
            sMenu->listPos = sMenu->listCount;
        sMenu->list[sMenu->listCount++] = i;
    }
}

static u32 PreviewedOutfit(void)
{
    return sMenu->list[sMenu->listPos];
}

static void StartOutfitMenu(MainCallback returnCallback, bool32 newGame)
{
    sMenu = AllocZeroed(sizeof(*sMenu));
    if (sMenu == NULL)
    {
        SetMainCallback2(returnCallback);
        return;
    }
    sMenu->returnCallback = returnCallback;
    sMenu->newGame = newGame;
    sMenu->frontSpriteId = SPRITE_NONE;
    sMenu->overworldSpriteId = SPRITE_NONE;
    BuildOutfitList();
    SetMainCallback2(CB2_SetUpOutfitMenu);
}

void OpenOutfitMenu(MainCallback returnCallback)
{
    StartOutfitMenu(returnCallback, FALSE);
}

// Lists the starter outfits only; A confirms instead of B leaving.
void OpenOutfitMenuForNewGame(MainCallback returnCallback)
{
    StartOutfitMenu(returnCallback, TRUE);
}

void Task_OpenOutfitMenuFromField(u8 taskId)
{
    if (!gPaletteFade.active)
    {
        CleanupOverworldWindowsAndTilemaps();
        OpenOutfitMenu(CB2_ReturnToField);
        DestroyTask(taskId);
    }
}

static void Task_OpenOutfitMenuFromScript(u8 taskId)
{
    if (!gPaletteFade.active)
    {
        CleanupOverworldWindowsAndTilemaps();
        OpenOutfitMenu(CB2_ReturnToFieldContinueScript);
        DestroyTask(taskId);
    }
}

// special OpenOutfitMenuFromScript (waitstate): wardrobes, clothing shop mirrors, ...
void OpenOutfitMenuFromScript(void)
{
    FadeScreen(FADE_TO_BLACK, 0);
    CreateTask(Task_OpenOutfitMenuFromScript, 0);
}

static void CB2_SetUpOutfitMenu(void)
{
    u32 i;

    switch (gMain.state)
    {
    case 0:
        SetVBlankHBlankCallbacksToNull();
        ClearScheduledBgCopiesToVram();
        ScanlineEffect_Stop();
        DmaClearLarge16(3, (void *)VRAM, VRAM_SIZE, 0x1000);
        DmaClear32(3, (void *)OAM, OAM_SIZE);
        gMain.state++;
        break;
    case 1:
        FreeAllSpritePalettes();
        ResetPaletteFade();
        ResetSpriteData();
        ResetTasks();
        gMain.state++;
        break;
    case 2:
        SetGpuReg(REG_OFFSET_DISPCNT, 0);
        ResetBgsAndClearDma3BusyFlags(0);
        ResetAllBgsCoordinates();
        InitBgsFromTemplates(0, sBgTemplates, ARRAY_COUNT(sBgTemplates));
        InitWindows(sWindowTemplates);
        DeactivateAllTextPrinters();
        gMain.state++;
        break;
    case 3:
        LoadUserWindowBorderGfx(WIN_ROWS, FRAME_BASE_TILE, BG_PLTT_ID(FRAME_PALETTE));
        LoadPalette(gStandardMenuPalette, BG_PLTT_ID(15), PLTT_SIZE_4BPP);
        gPlttBufferUnfaded[0] = gPlttBufferFaded[0] = RGB(9, 17, 23);
        for (i = WIN_ROWS; i <= WIN_INFO; i++)
        {
            FillWindowPixelBuffer(i, PIXEL_FILL(TEXT_COLOR_WHITE));
            PutWindowTilemap(i);
            DrawStdFrameWithCustomTileAndPalette(i, FALSE, FRAME_BASE_TILE, FRAME_PALETTE);
        }
        gMain.state++;
        break;
    case 4:
        PrintRows();
        PrintInfo();
        CopyWindowToVram(WIN_PREVIEW, COPYWIN_FULL);
        gMain.state++;
        break;
    case 5:
        DrawPreview();
        gMain.state++;
        break;
    case 6:
        SetGpuReg(REG_OFFSET_DISPCNT, DISPCNT_OBJ_ON | DISPCNT_OBJ_1D_MAP);
        ShowBg(0);
        BlendPalettes(PALETTES_ALL, 16, RGB_BLACK);
        BeginNormalPaletteFade(PALETTES_ALL, 0, 16, 0, RGB_BLACK);
        CreateTask(Task_OutfitMenuFadeIn, 0);
        SetVBlankCallback(VBlankCB_OutfitMenu);
        SetMainCallback2(CB2_OutfitMenu);
        break;
    }
}

static void CB2_OutfitMenu(void)
{
    RunTasks();
    AnimateSprites();
    BuildOamBuffer();
    DoScheduledBgTilemapCopiesToVram();
    UpdatePaletteFade();
}

static void VBlankCB_OutfitMenu(void)
{
    LoadOam();
    ProcessSpriteCopyRequests();
    TransferPlttBuffer();
}

static void Print(u32 windowId, u32 fontId, u32 x, u32 y, const u8 *color, const u8 *text)
{
    AddTextPrinterParameterized4(windowId, fontId, x, y, 0, 0, color, TEXT_SKIP_DRAW, text);
}

static void PrintRows(void)
{
    u32 row, outfitId = PreviewedOutfit();
    u8 *text;

    FillWindowPixelBuffer(WIN_ROWS, PIXEL_FILL(TEXT_COLOR_WHITE));
    for (row = 0; row < ROW_COUNT; row++)
    {
        u32 y = row * 16;
        const u8 *value;
        const u8 *color = sTextColor_Normal;

        if (row == sMenu->row)
            Print(WIN_ROWS, FONT_NORMAL, 0, y, sTextColor_Normal, sText_Cursor);
        if (row == ROW_OUTFIT)
        {
            text = ConvertIntToDecimalStringN(gStringVar4, sMenu->listPos + 1, STR_CONV_MODE_LEFT_ALIGN, 2);
            *text++ = CHAR_SLASH;
            ConvertIntToDecimalStringN(text, sMenu->listCount, STR_CONV_MODE_LEFT_ALIGN, 2);
            value = gStringVar4;
        }
        else if (!PoxOutfit_SupportsLayer(outfitId, ROW_TO_LAYER(row)))
        {
            value = sText_NoLayer;
            color = sTextColor_Dim;
        }
        else
        {
            value = PoxOutfit_GetColorName(ROW_TO_LAYER(row), PoxOutfit_GetColor(ROW_TO_LAYER(row)));
        }
        Print(WIN_ROWS, FONT_NORMAL, 9, y, row == sMenu->row ? sTextColor_Accent : sTextColor_Normal, sRowLabels[row]);
        Print(WIN_ROWS, FONT_NORMAL, 56, y, color, value);
    }
    CopyWindowToVram(WIN_ROWS, COPYWIN_FULL);
}

static void PrintInfo(void)
{
    u32 outfitId = PreviewedOutfit();
    bool32 owned = PoxOutfit_IsOwned(outfitId);
    const u8 *status;

    FillWindowPixelBuffer(WIN_INFO, PIXEL_FILL(TEXT_COLOR_WHITE));
    if (owned)
    {
        Print(WIN_INFO, FONT_NORMAL, 2, 0, sTextColor_Normal, gOutfits[outfitId].name);
        Print(WIN_INFO, FONT_SHORT, 2, 16, sTextColor_Normal, gOutfits[outfitId].desc);
    }
    else
    {
        Print(WIN_INFO, FONT_NORMAL, 2, 0, sTextColor_Normal, sText_LockedName);
        Print(WIN_INFO, FONT_SHORT, 2, 16, sTextColor_Normal, gOutfits[outfitId].hint != NULL ? gOutfits[outfitId].hint : sText_LockedHint);
    }

    if (sMenu->newGame)
        status = sText_PressAConfirm;
    else if (!owned)
        status = sText_Locked;
    else if (outfitId == PoxOutfit_GetCurrent())
        status = sText_Wearing;
    else
        status = sText_PressAWear;
    Print(WIN_INFO, FONT_NORMAL, 28 * 8 - 2 - GetStringWidth(FONT_NORMAL, status, 0), 0, sTextColor_Accent, status);
    CopyWindowToVram(WIN_INFO, COPYWIN_FULL);
}

static void LoadPreviewPalette(enum OutfitPaletteKind kind, u32 paletteOffset)
{
    u16 palette[16];
    u8 colors[OUTFIT_LAYER_COUNT];
    u32 i, outfitId = PreviewedOutfit();

    for (i = 0; i < OUTFIT_LAYER_COUNT; i++)
        colors[i] = PoxOutfit_GetColor(i);
    PoxOutfit_BuildPalette(palette, outfitId, kind, colors);
    if (!PoxOutfit_IsOwned(outfitId))
    {
        // Outfits the player does not own yet are shown as silhouettes.
        for (i = 1; i < 16; i++)
            palette[i] = RGB(5, 6, 8);
    }
    LoadPalette(palette, paletteOffset, PLTT_SIZE_4BPP);
}

static void LoadPreviewPalettes(void)
{
    if (sMenu->frontSpriteId != SPRITE_NONE)
        LoadPreviewPalette(OUTFIT_PAL_FRONT, OBJ_PLTT_ID(FRONT_PIC_PALETTE_SLOT));
    if (sMenu->overworldSpriteId != SPRITE_NONE)
        LoadPreviewPalette(OUTFIT_PAL_OVERWORLD, OBJ_PLTT_ID(gSprites[sMenu->overworldSpriteId].oam.paletteNum));
}

#define sTimer     data[0]
#define sDirection data[1]

// Walks on the spot, turning to show every side.
static void SpriteCB_PreviewOverworld(struct Sprite *sprite)
{
    static const u8 sAnims[] = {ANIM_STD_GO_SOUTH, ANIM_STD_GO_WEST, ANIM_STD_GO_NORTH, ANIM_STD_GO_EAST};

    if (++sprite->sTimer >= 96)
    {
        sprite->sTimer = 0;
        sprite->sDirection = (sprite->sDirection + 1) % ARRAY_COUNT(sAnims);
        StartSpriteAnim(sprite, sAnims[sprite->sDirection]);
    }
}

static void DrawPreview(void)
{
    u32 outfitId = PreviewedOutfit();

    if (sMenu->frontSpriteId != SPRITE_NONE)
        FreeAndDestroyTrainerPicSprite(sMenu->frontSpriteId);
    if (sMenu->overworldSpriteId != SPRITE_NONE)
        DestroySprite(&gSprites[sMenu->overworldSpriteId]);

    sMenu->frontSpriteId = CreateTrainerPicSprite(gOutfits[outfitId].trainerPic, TRUE, FRONT_PIC_X, FRONT_PIC_Y, FRONT_PIC_PALETTE_SLOT, TAG_NONE);
    if (sMenu->frontSpriteId == 0xFFFF || sMenu->frontSpriteId >= MAX_SPRITES)
        sMenu->frontSpriteId = SPRITE_NONE;

    sMenu->overworldSpriteId = CreateObjectGraphicsSprite(gOutfits[outfitId].avatarGfx[PLAYER_AVATAR_STATE_NORMAL], SpriteCB_PreviewOverworld, OVERWORLD_X, OVERWORLD_Y, 0);
    if (sMenu->overworldSpriteId >= MAX_SPRITES)
        sMenu->overworldSpriteId = SPRITE_NONE;
    else
    {
        gSprites[sMenu->overworldSpriteId].oam.priority = 0; // in front of the window it stands in
        StartSpriteAnim(&gSprites[sMenu->overworldSpriteId], ANIM_STD_GO_SOUTH);
    }

    LoadPreviewPalettes();
}

#undef sTimer
#undef sDirection

static void Task_OutfitMenuFadeIn(u8 taskId)
{
    if (!gPaletteFade.active)
        gTasks[taskId].func = Task_OutfitMenuInput;
}

static void CloseOutfitMenu(u8 taskId)
{
    BeginNormalPaletteFade(PALETTES_ALL, 0, 0, 16, RGB_BLACK);
    gTasks[taskId].func = Task_OutfitMenuFadeOut;
}

static void ChangeRowValue(s32 delta)
{
    u32 outfitId = PreviewedOutfit();

    if (sMenu->row == ROW_OUTFIT)
    {
        if (sMenu->listCount < 2)
            return;
        sMenu->listPos = (sMenu->listPos + sMenu->listCount + delta) % sMenu->listCount;
        // In the character creator every listed outfit is owned, and what you see is what you get.
        if (sMenu->newGame)
            PoxOutfit_Equip(PreviewedOutfit());
        PlaySE(SE_SELECT);
        DrawPreview();
        PrintRows();
        PrintInfo();
    }
    else
    {
        u32 layer = ROW_TO_LAYER(sMenu->row);
        u32 count = PoxOutfit_GetColorCount(layer);

        if (!PoxOutfit_SupportsLayer(outfitId, layer))
        {
            PlaySE(SE_FAILURE);
            return;
        }
        PoxOutfit_SetColor(layer, (PoxOutfit_GetColor(layer) + count + delta) % count);
        PlaySE(SE_SELECT);
        LoadPreviewPalettes();
        PrintRows();
    }
}

static void Task_OutfitMenuInput(u8 taskId)
{
    if (JOY_NEW(DPAD_UP))
    {
        sMenu->row = (sMenu->row + ROW_COUNT - 1) % ROW_COUNT;
        PlaySE(SE_SELECT);
        PrintRows();
    }
    else if (JOY_NEW(DPAD_DOWN))
    {
        sMenu->row = (sMenu->row + 1) % ROW_COUNT;
        PlaySE(SE_SELECT);
        PrintRows();
    }
    else if (JOY_REPEAT(DPAD_LEFT))
    {
        ChangeRowValue(-1);
    }
    else if (JOY_REPEAT(DPAD_RIGHT))
    {
        ChangeRowValue(1);
    }
    else if (JOY_NEW(SELECT_BUTTON))
    {
        PoxOutfit_ResetColors();
        PlaySE(SE_SELECT);
        LoadPreviewPalettes();
        PrintRows();
    }
    else if (JOY_NEW(A_BUTTON) || (sMenu->newGame && JOY_NEW(START_BUTTON)))
    {
        if (!PoxOutfit_Equip(PreviewedOutfit()))
        {
            PlaySE(SE_FAILURE);
        }
        else if (sMenu->newGame)
        {
            PlaySE(SE_SELECT);
            CloseOutfitMenu(taskId);
        }
        else
        {
            PlaySE(SE_SUCCESS);
            PrintInfo();
        }
    }
    else if (JOY_NEW(B_BUTTON | START_BUTTON) && !sMenu->newGame)
    {
        PlaySE(SE_SELECT);
        CloseOutfitMenu(taskId);
    }
}

static void FreeOutfitMenu(void)
{
    if (sMenu->frontSpriteId != SPRITE_NONE)
        FreeAndDestroyTrainerPicSprite(sMenu->frontSpriteId);
    ResetSpriteData();
    FreeAllSpritePalettes();
    FreeAllWindowBuffers();
    TRY_FREE_AND_SET_NULL(sMenu);
}

static void Task_OutfitMenuFadeOut(u8 taskId)
{
    if (!gPaletteFade.active)
    {
        MainCallback returnCallback = sMenu->returnCallback;

        DestroyTask(taskId);
        FreeOutfitMenu();
        SetMainCallback2(returnCallback);
    }
}
