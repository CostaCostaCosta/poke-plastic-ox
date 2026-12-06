#include "global.h"
#include "event_data.h"
#include "item_menu.h"
#include "party_menu.h"
#include "pokemon.h"
#include "string_util.h"
#include "constants/items.h"
#include "constants/moves.h"
#include "constants/pokemon.h"
#include "constants/species.h"

// Postgame Deoxys questline (plastic_ox/alpha/postgame_deoxys.py).
// The Space Center's forme rig and the Birth Island encounter's moves.

static const u16 sDeoxysFormes[] =
{
    SPECIES_DEOXYS_NORMAL,
    SPECIES_DEOXYS_ATTACK,
    SPECIES_DEOXYS_DEFENSE,
    SPECIES_DEOXYS_SPEED,
};

static const u8 sText_Normal[] = _("NORMAL");
static const u8 sText_Attack[] = _("ATTACK");
static const u8 sText_Defense[] = _("DEFENSE");
static const u8 sText_Speed[] = _("SPEED");
static const u8 *const sDeoxysFormeNames[] = {sText_Normal, sText_Attack, sText_Defense, sText_Speed};

// Gen 3 level-up moves, one signature set across the four formes.
static const u16 sDeoxysWildMoves[MAX_MON_MOVES] =
{
    MOVE_PSYCHO_BOOST,
    MOVE_SUPERPOWER,
    MOVE_RECOVER,
    MOVE_EXTREME_SPEED,
};

static bool32 IsDeoxys(struct Pokemon *mon)
{
    u32 i;
    u32 species = GetMonData(mon, MON_DATA_SPECIES_OR_EGG);

    for (i = 0; i < ARRAY_COUNT(sDeoxysFormes); i++)
    {
        if (species == sDeoxysFormes[i])
            return TRUE;
    }
    return FALSE;
}

// VAR_RESULT: how many DEOXYS are in the party. VAR_0x8004: slot of the first.
u16 PoxDeoxys_CountInParty(void)
{
    u32 i, count = 0;

    gSpecialVar_0x8004 = PARTY_SIZE;
    for (i = 0; i < PARTY_SIZE; i++)
    {
        if (IsDeoxys(&gParties[B_TRAINER_PLAYER][i]))
        {
            if (count++ == 0)
                gSpecialVar_0x8004 = i;
        }
    }
    return count;
}

// VAR_0x8004: party slot (from ChoosePartyMon).
bool8 PoxDeoxys_IsSelectedDeoxys(void)
{
    return gSpecialVar_0x8004 < PARTY_SIZE && IsDeoxys(&gParties[B_TRAINER_PLAYER][gSpecialVar_0x8004]);
}

// VAR_0x8004: party slot. VAR_0x8005: forme index (sDeoxysFormes).
// Returns 0 when the slot is not a DEOXYS, 1 when it changed, 2 when it
// already had that forme. STR_VAR_1 gets the nickname, STR_VAR_2 the forme.
// The change itself is the engine's FORM_CHANGE_ITEM_USE / ITEM_METEORITE
// cycle (form_change_tables.h), stepped until the chosen forme is reached, so
// only the species and the recalculated stats differ afterwards.
u16 PoxDeoxys_ChangeForme(void)
{
    struct Pokemon *mon;
    u32 i, target;
    u16 itemId = gSpecialVar_ItemId;

    if (gSpecialVar_0x8004 >= PARTY_SIZE || gSpecialVar_0x8005 >= ARRAY_COUNT(sDeoxysFormes))
        return 0;
    mon = &gParties[B_TRAINER_PLAYER][gSpecialVar_0x8004];
    if (!IsDeoxys(mon))
        return 0;

    target = sDeoxysFormes[gSpecialVar_0x8005];
    GetMonNickname(mon, gStringVar1);
    StringCopy(gStringVar2, sDeoxysFormeNames[gSpecialVar_0x8005]);
    if (GetMonData(mon, MON_DATA_SPECIES) == target)
        return 2;

    gSpecialVar_ItemId = ITEM_METEORITE;
    for (i = 0; i < ARRAY_COUNT(sDeoxysFormes) && GetMonData(mon, MON_DATA_SPECIES) != target; i++)
    {
        if (!TryFormChange(mon, FORM_CHANGE_ITEM_USE, B_TRAINER_PLAYER))
            break;
    }
    gSpecialVar_ItemId = itemId;
    return GetMonData(mon, MON_DATA_SPECIES) == target ? 1 : 0;
}

// Straight after seteventmon: the Birth Island DEOXYS's moves.
void PoxDeoxys_SetWildMoves(void)
{
    u32 i;

    for (i = 0; i < MAX_MON_MOVES; i++)
        SetMonMoveSlot(&gParties[B_TRAINER_OPPONENT_A][0], sDeoxysWildMoves[i], i);
}
