#include "global.h"
#include "main.h"
#include "event_data.h"
#include "overworld.h"
#include "palette.h"
#include "pokedex.h"
#include "scanline_effect.h"
#include "script.h"
#include "sprite.h"
#include "task.h"
#include "trainer_pokemon_sprites.h"
#include "plastic_ox_dex_preview.h"

// Plastic Ox: opens the Pokédex entry page (the one shown after a catch) from
// the overworld for gSpecialVar_0x8004, then resumes the calling script.
// Script usage: setvar VAR_0x8004, SPECIES_X; fadescreen FADE_TO_BLACK;
// special PoxShowDexPage; waitstate.

EWRAM_DATA bool8 gPoxDexPreviewActive = FALSE;
EWRAM_DATA u16 gPoxDexPreviewSpriteId = 0;
static EWRAM_DATA u8 sTaskId = 0;

static void VBlankCB_PoxDexPreview(void)
{
    LoadOam();
    ProcessSpriteCopyRequests();
    TransferPlttBuffer();
}

static void CB2_PoxDexPreview(void)
{
    RunTasks();
    AnimateSprites();
    BuildOamBuffer();
    UpdatePaletteFade();
    if (!gTasks[sTaskId].isActive && !gPaletteFade.active)
    {
        FreeAndDestroyMonPicSprite(gPoxDexPreviewSpriteId);
        gPoxDexPreviewActive = FALSE;
        SetMainCallback2(CB2_ReturnToFieldContinueScriptPlayMapMusic);
    }
}

static void CB2_PoxDexPreviewInit(void)
{
    SetVBlankCallback(NULL);
    ScanlineEffect_Stop();
    ResetTasks();
    ResetSpriteData();
    FreeAllSpritePalettes();
    ResetPaletteFade();
    SetVBlankCallback(VBlankCB_PoxDexPreview);
    gPoxDexPreviewActive = TRUE;
    sTaskId = DisplayCaughtMonDexPage(gSpecialVar_0x8004, FALSE, 0);
    SetMainCallback2(CB2_PoxDexPreview);
}

void PoxShowDexPage(void)
{
    SetMainCallback2(CB2_PoxDexPreviewInit);
}
