// Plastic Ox Battle Frontier challenges. See include/plastic_ox_frontier.h.
#include "global.h"
#include "battle_main.h"
#include "event_data.h"
#include "script_pokemon_util.h"
#include "item.h"
#include "load_save.h"
#include "overworld.h"
#include "plastic_ox_frontier.h"
#include "plastic_ox_reset_loss.h"
#include "pokemon.h"
#include "random.h"
#include "string_util.h"
#include "constants/abilities.h"
#include "constants/battle_frontier.h"
#include "constants/decorations.h"
#include "constants/field_specials.h"
#include "constants/items.h"
#include "constants/map_groups.h"
#include "constants/moves.h"
#include "constants/opponents.h"
#include "constants/species.h"
#include "constants/vars.h"

struct PoxFrontierSet
{
    u16 species;
    u16 item;
    u16 ability;
    u8 nature;
    u8 evs[NUM_STATS];   // HP, Atk, Def, SpA, SpD, Spe (Showdown order)
    u8 ivs[NUM_STATS];
    u16 moves[MAX_MON_MOVES];
};

struct PoxFrontierPool
{
    const u16 (*teams)[PARTY_SIZE];
    u16 count;
};

#include "data/plastic_ox_frontier_teams.h"

// Showdown stat order mapped onto the box data fields.
static const u8 sEvFields[NUM_STATS] = {
    MON_DATA_HP_EV, MON_DATA_ATK_EV, MON_DATA_DEF_EV,
    MON_DATA_SPATK_EV, MON_DATA_SPDEF_EV, MON_DATA_SPEED_EV,
};
static const u8 sIvFields[NUM_STATS] = {
    MON_DATA_HP_IV, MON_DATA_ATK_IV, MON_DATA_DEF_IV,
    MON_DATA_SPATK_IV, MON_DATA_SPDEF_IV, MON_DATA_SPEED_IV,
};

static const u8 sTierName_LC[] = _("LITTLE CUP");
static const u8 sTierName_PU[] = _("PU");
static const u8 sTierName_NU[] = _("NU");
static const u8 sTierName_RU[] = _("RU");
static const u8 sTierName_UU[] = _("UU");
static const u8 sTierName_Ubers[] = _("UBERS");
static const u8 sTierName_OU[] = _("OU");
static const u8 *const sTierNames[POX_FRONTIER_TIER_COUNT] = {
    [POX_FRONTIER_TIER_LC] = sTierName_LC,
    [POX_FRONTIER_TIER_PU] = sTierName_PU,
    [POX_FRONTIER_TIER_NU] = sTierName_NU,
    [POX_FRONTIER_TIER_RU] = sTierName_RU,
    [POX_FRONTIER_TIER_UU] = sTierName_UU,
    [POX_FRONTIER_TIER_UBERS] = sTierName_Ubers,
    [POX_FRONTIER_TIER_OU] = sTierName_OU,
};

// Round state. Lives in RAM only: a round runs inside one attendant script, and
// the player cannot save until that script ends.
static EWRAM_DATA bool8 sActive = FALSE;
static EWRAM_DATA u8 sTier = 0;
static EWRAM_DATA u16 sTeam = 0;
// The party's real experience while the house has it at its fixed level.
static EWRAM_DATA u32 sSavedExp[PARTY_SIZE] = {0};
static EWRAM_DATA u32 sSavedPersonality[PARTY_SIZE] = {0};
static EWRAM_DATA bool8 sSavedValid[PARTY_SIZE] = {0};

// Win streaks, one per house, kept in save vars (include/constants/vars.h).
static const u16 sStreakVars[POX_FRONTIER_TIER_COUNT] = {
    [POX_FRONTIER_TIER_LC] = VAR_POX_FRONTIER_STREAK_LC,
    [POX_FRONTIER_TIER_PU] = VAR_POX_FRONTIER_STREAK_PU,
    [POX_FRONTIER_TIER_NU] = VAR_POX_FRONTIER_STREAK_NU,
    [POX_FRONTIER_TIER_RU] = VAR_POX_FRONTIER_STREAK_RU,
    [POX_FRONTIER_TIER_UU] = VAR_POX_FRONTIER_STREAK_UU,
    [POX_FRONTIER_TIER_UBERS] = VAR_POX_FRONTIER_STREAK_UBERS,
    [POX_FRONTIER_TIER_OU] = VAR_POX_FRONTIER_STREAK_OU,
};

// Each house wears the symbols of the Emerald facility whose building it uses,
// so the FRONTIER PASS shows them in that facility's slot.
static const u8 sTierFacility[POX_FRONTIER_TIER_COUNT] = {
    [POX_FRONTIER_TIER_LC] = FRONTIER_FACILITY_PYRAMID,
    [POX_FRONTIER_TIER_PU] = FRONTIER_FACILITY_PIKE,
    [POX_FRONTIER_TIER_NU] = FRONTIER_FACILITY_FACTORY,
    [POX_FRONTIER_TIER_RU] = FRONTIER_FACILITY_ARENA,
    [POX_FRONTIER_TIER_UU] = FRONTIER_FACILITY_PALACE,
    [POX_FRONTIER_TIER_UBERS] = FRONTIER_FACILITY_DOME,
    [POX_FRONTIER_TIER_OU] = FRONTIER_FACILITY_TOWER,
};

u16 CheckRustboroGymLittleCupRules(void);
u16 CheckGoldenrodGymPURules(void);
u16 CheckEcruteakGymNURules(void);
u16 CheckFortreeGymRURules(void);
u16 CheckCinnabarGymUURules(void);
u16 CheckSaffronGymOURules(void);
u16 CheckFrontierUbersRules(void);

static u8 ScriptTier(void)
{
    return gSpecialVar_0x8004 < POX_FRONTIER_TIER_COUNT ? gSpecialVar_0x8004 : POX_FRONTIER_TIER_OU;
}

static u8 TierLevel(u8 tier)
{
    return tier == POX_FRONTIER_TIER_LC ? POX_FRONTIER_LC_LEVEL : POX_FRONTIER_LEVEL;
}

bool32 PoxFrontier_IsActive(void)
{
    return sActive;
}

bool32 PoxFrontier_IsTrainer(u16 trainerNum)
{
    return trainerNum >= TRAINER_PLASTIC_OX_FRONTIER_LC && trainerNum < TRAINER_PLASTIC_OX_FRONTIER_LC + POX_FRONTIER_TIER_COUNT;
}

// Special: the house's party rules for the tier in VAR_0x8004, with the gym codes
// (0 legal; 1 move, 2 item, 3 species, 4 duplicate, 5 ability, 6/7 Baton Pass).
u16 PoxFrontier_CheckRules(void)
{
    switch (ScriptTier())
    {
    case POX_FRONTIER_TIER_LC:   return CheckRustboroGymLittleCupRules();
    case POX_FRONTIER_TIER_PU:   return CheckGoldenrodGymPURules();
    case POX_FRONTIER_TIER_NU:   return CheckEcruteakGymNURules();
    case POX_FRONTIER_TIER_RU:   return CheckFortreeGymRURules();
    case POX_FRONTIER_TIER_UU:   return CheckCinnabarGymUURules();
    case POX_FRONTIER_TIER_UBERS: return CheckFrontierUbersRules();
    default:                     return CheckSaffronGymOURules();  // OU
    }
}

// Special: gStringVar3 = the name of the tier in VAR_0x8004.
void PoxFrontier_BufferTierName(void)
{
    StringCopy(gStringVar3, sTierNames[ScriptTier()]);
}

// Special: gStringVar1 = the win streak in the tier in VAR_0x8004.
void PoxFrontier_BufferStreak(void)
{
    ConvertIntToDecimalStringN(gStringVar1, VarGet(sStreakVars[ScriptTier()]), STR_CONV_MODE_LEFT_ALIGN, 4);
}

// Puts every party POKeMON at the house's level for the battle, remembering its
// real experience. Eggs are left alone.
static void SetPartyToHouseLevel(u8 level)
{
    u32 i;

    for (i = 0; i < PARTY_SIZE; i++)
    {
        struct Pokemon *mon = &gParties[B_TRAINER_PLAYER][i];
        u32 species = GetMonData(mon, MON_DATA_SPECIES_OR_EGG);
        u32 exp;

        sSavedValid[i] = FALSE;
        if (species == SPECIES_NONE || species == SPECIES_EGG)
            continue;
        sSavedExp[i] = GetMonData(mon, MON_DATA_EXP);
        sSavedPersonality[i] = GetMonData(mon, MON_DATA_PERSONALITY);
        sSavedValid[i] = TRUE;
        exp = gExperienceTables[gSpeciesInfo[species].growthRate][level];
        SetMonData(mon, MON_DATA_EXP, &exp);
        CalculateMonStats(mon);
    }
    HealPlayerParty();
}

// Gives every POKeMON back its real experience (matched by personality, in case
// the party was reordered) and recalculates its stats.
static void RestorePartyLevels(void)
{
    u32 i, j;

    for (i = 0; i < PARTY_SIZE; i++)
    {
        struct Pokemon *mon = &gParties[B_TRAINER_PLAYER][i];
        u32 species = GetMonData(mon, MON_DATA_SPECIES_OR_EGG);
        u32 personality;

        if (species == SPECIES_NONE || species == SPECIES_EGG)
            continue;
        personality = GetMonData(mon, MON_DATA_PERSONALITY);
        for (j = 0; j < PARTY_SIZE; j++)
        {
            if (sSavedValid[j] && sSavedPersonality[j] == personality)
            {
                SetMonData(mon, MON_DATA_EXP, &sSavedExp[j]);
                CalculateMonStats(mon);
                sSavedValid[j] = FALSE;
                break;
            }
        }
    }
    HealPlayerParty();
}

// Special: start a challenge in the tier in VAR_0x8004. The party goes to level
// 100 (5 in LITTLE CUP) until PoxFrontier_End. gStringVar1 = the current streak.
void PoxFrontier_Begin(void)
{
    sTier = ScriptTier();
    sTeam = 0;
    sActive = TRUE;
    SetPartyToHouseLevel(TierLevel(sTier));
    PoxFrontier_BufferStreak();
}

// Special: pick this battle's team, never the one met last time if the pool
// allows it.
void PoxFrontier_NextOpponent(void)
{
    const struct PoxFrontierPool *pool = &sPoxFrontierPools[sTier];
    u32 team;

    do
    {
        team = Random() % pool->count;
    } while (team == sTeam && pool->count > 1);
    sTeam = team;
}

// The house's BP for a win, with a bonus for each symbol the win earns.
static u16 AwardBattlePoints(u8 symbol)
{
    u16 points = POX_FRONTIER_WIN_BP;

    if (symbol == POX_FRONTIER_SYMBOL_SILVER)
        points += POX_FRONTIER_SILVER_BONUS_BP;
    else if (symbol == POX_FRONTIER_SYMBOL_GOLD)
        points += POX_FRONTIER_GOLD_BONUS_BP;
    if (gSaveBlock2Ptr->frontier.battlePoints + points > MAX_BATTLE_FRONTIER_POINTS)
        gSaveBlock2Ptr->frontier.battlePoints = MAX_BATTLE_FRONTIER_POINTS;
    else
        gSaveBlock2Ptr->frontier.battlePoints += points;
    return points;
}

// Special: count a win. The streak grows; reaching 35 earns the house's silver
// symbol and 70 its gold one. Returns the POX_FRONTIER_SYMBOL_* just earned.
// gStringVar1 = the streak, gStringVar2 = the BP earned.
u16 PoxFrontier_RecordWin(void)
{
    u16 var = sStreakVars[sTier];
    u16 streak = VarGet(var);
    u32 silver = FLAG_SYS_TOWER_SILVER + sTierFacility[sTier] * 2;
    u32 gold = FLAG_SYS_TOWER_GOLD + sTierFacility[sTier] * 2;
    u8 symbol = POX_FRONTIER_SYMBOL_NONE;

    if (streak < POX_FRONTIER_MAX_STREAK)
        streak++;
    VarSet(var, streak);
    if (streak >= POX_FRONTIER_GOLD_STREAK && !FlagGet(gold))
    {
        FlagSet(silver);
        FlagSet(gold);
        symbol = POX_FRONTIER_SYMBOL_GOLD;
    }
    else if (streak >= POX_FRONTIER_SILVER_STREAK && !FlagGet(silver))
    {
        FlagSet(silver);
        symbol = POX_FRONTIER_SYMBOL_SILVER;
    }
    ConvertIntToDecimalStringN(gStringVar1, streak, STR_CONV_MODE_LEFT_ALIGN, 4);
    ConvertIntToDecimalStringN(gStringVar2, AwardBattlePoints(symbol), STR_CONV_MODE_LEFT_ALIGN, 3);
    return symbol;
}

// Special: count a loss. The house's streak ends; the loss goes on the
// FRONTIER PASS, not the trainer card's whiteouts.
void PoxFrontier_RecordLoss(void)
{
    u16 losses = VarGet(VAR_POX_FRONTIER_LOSSES);

    VarSet(sStreakVars[sTier], 0);
    if (losses < POX_FRONTIER_MAX_STREAK)
        VarSet(VAR_POX_FRONTIER_LOSSES, losses + 1);
}

// A challenge the save started but never finished (the player switched off
// mid-battle): the house's streak ends and the loss goes on the FRONTIER PASS.
void PoxFrontier_CountAbandonedLoss(u8 tier)
{
    u16 losses = VarGet(VAR_POX_FRONTIER_LOSSES);

    if (tier < POX_FRONTIER_TIER_COUNT)
        VarSet(sStreakVars[tier], 0);
    if (losses < POX_FRONTIER_MAX_STREAK)
        VarSet(VAR_POX_FRONTIER_LOSSES, losses + 1);
}

// Special: record the game before the battle (the party still at its own
// levels), marked as a pending loss for the tier in VAR_0x8004.
void PoxFrontier_SaveBeforeBattle(void)
{
    PoxResetLoss_Save(POX_PENDING_FRONTIER | ScriptTier());
}

// Special: record the game after the battle, with the result counted.
void PoxFrontier_SaveAfterBattle(void)
{
    PoxResetLoss_Save(0);
}

// Special: the challenge is over. The party goes back to its own levels, healed.
void PoxFrontier_End(void)
{
    if (sActive)
        RestorePartyLevels();
    sActive = FALSE;
}

// The opponent fields its standard ADV sets at the house's level.
u8 PoxFrontier_CreateParty(struct Pokemon *party)
{
    const u16 *team = sPoxFrontierPools[sTier].teams[sTeam];
    u8 level = TierLevel(sTier);
    u32 i, j;

    ZeroPartyMons(party);
    for (i = 0; i < PARTY_SIZE; i++)
    {
        const struct PoxFrontierSet *set = &sPoxFrontierSets[team[i]];
        const struct SpeciesInfo *info = &gSpeciesInfo[set->species];
        u32 personality = Random32();
        u32 abilityNum = 0;
        u16 item = set->item;

        ModifyPersonalityForNature(&personality, set->nature);
        CreateMon(&party[i], set->species, level, personality, OTID_STRUCT_RANDOM_NO_SHINY);
        SetMonData(&party[i], MON_DATA_HELD_ITEM, &item);
        for (j = 0; j < MAX_MON_MOVES; j++)
            SetMonMoveSlot(&party[i], set->moves[j], j);
        for (j = 0; j < NUM_STATS; j++)
        {
            u32 ev = set->evs[j], iv = set->ivs[j];
            SetMonData(&party[i], sEvFields[j], &ev);
            SetMonData(&party[i], sIvFields[j], &iv);
        }
        for (j = 0; j < ARRAY_COUNT(info->abilities); j++)
        {
            if (info->abilities[j] == set->ability)
            {
                abilityNum = j;
                break;
            }
        }
        SetMonData(&party[i], MON_DATA_ABILITY_NUM, &abilityNum);
        CalculateMonStats(&party[i]);
    }
    return PARTY_SIZE;
}

// BP prizes sold by the Lounge 7 salesmen. The menu text with the same names and
// prices is in src/field_specials.c (sScrollableMultichoiceOptions);
// test_frontier.py checks that the two agree.
struct PoxFrontierPrize
{
    u16 decor;
    u16 price;
};

static const struct PoxFrontierPrize sSecretBaseFurniture[] = {
    {DECOR_SMALL_DESK, 16},
    {DECOR_POKEMON_DESK, 24},
    {DECOR_CAMP_DESK, 24},
    {DECOR_HEAVY_DESK, 32},
    {DECOR_BRICK_DESK, 32},
    {DECOR_SMALL_CHAIR, 8},
    {DECOR_POKEMON_CHAIR, 12},
    {DECOR_HEAVY_CHAIR, 16},
    {DECOR_SLIDE, 48},
    {DECOR_RED_TENT, 64},
    {DECOR_BLUE_TENT, 64},
};

static const struct PoxFrontierPrize sSecretBaseGarden[] = {
    {DECOR_RED_PLANT, 8},
    {DECOR_TROPICAL_PLANT, 12},
    {DECOR_PRETTY_FLOWERS, 12},
    {DECOR_COLORFUL_PLANT, 16},
    {DECOR_BIG_PLANT, 24},
    {DECOR_GORGEOUS_PLANT, 32},
    {DECOR_SURF_MAT, 16},
    {DECOR_THUNDER_MAT, 16},
    {DECOR_GLITTER_MAT, 24},
    {DECOR_SPIN_MAT, 24},
    {DECOR_SAND_ORNAMENT, 16},
    {DECOR_TIRE, 12},
};

static const struct PoxFrontierPrize *GetPrizeList(u32 menu, u32 *count)
{
    if (menu == SCROLL_MULTI_BF_SECRET_BASE_GARDEN)
    {
        *count = ARRAY_COUNT(sSecretBaseGarden);
        return sSecretBaseGarden;
    }
    *count = ARRAY_COUNT(sSecretBaseFurniture);
    return sSecretBaseFurniture;
}

u16 PoxFrontier_DecorAt(u32 menu, u32 selection)
{
    u32 count;
    const struct PoxFrontierPrize *list = GetPrizeList(menu, &count);

    return selection < count ? list[selection].decor : DECOR_NONE;
}

const u8 *PoxFrontier_DecorDescription(u32 menu)
{
    if (menu == SCROLL_MULTI_BF_SECRET_BASE_GARDEN)
        return COMPOUND_STRING("Plants and mats for a SECRET BASE.\nWe send it to your PC.");
    return COMPOUND_STRING("Furniture for a SECRET BASE.\nWe send it to your PC.");
}

// Special: the prize picked in salesman menu VAR_0x8004 (selection in VAR_RESULT).
// VAR_0x8009 = the decoration, VAR_0x8008 = its BP price; returns FALSE for EXIT.
bool8 PoxFrontier_PickDecorPrize(void)
{
    u32 count;
    const struct PoxFrontierPrize *list = GetPrizeList(gSpecialVar_0x8004, &count);

    if (gSpecialVar_Result >= count)
        return FALSE;
    gSpecialVar_0x8009 = list[gSpecialVar_Result].decor;
    gSpecialVar_0x8008 = list[gSpecialVar_Result].price;
    return TRUE;
}

// The item id OAK's FRONTIER INVITE had before the S.S. TICKET replaced it.
// Only saves older than migration version 3 can hold it.
#define LEGACY_ITEM_FRONTIER_INVITE 893
// Where a save made in the old indoor terminal resumes: on the pier's stem.
#define HARBOR_PIER_X 14
#define HARBOR_PIER_Y 9

void PoxFerry_MigrateSave(void)
{
    struct BagPocket *pocket = &gBagPockets[POCKET_KEY_ITEMS];
    u32 i;

    for (i = 0; i < pocket->capacity; i++)
    {
        if (BagPocket_GetSlotData(pocket, i).itemId == LEGACY_ITEM_FRONTIER_INVITE)
            BagPocket_SetSlotItemIdAndCount(pocket, i, ITEM_NONE, 0);
    }
    CompactItemsInBagPocket(POCKET_KEY_ITEMS);
    if (FlagGet(FLAG_POX_SS_TICKET) && !CheckBagHasItem(ITEM_SS_TICKET, 1))
        AddBagItem(ITEM_SS_TICKET, 1);

    // PlasticOx_Harbor kept its map number but not its layout; the old room's
    // coordinates are open water now.
    if (gSaveBlock1Ptr->location.mapGroup == MAP_GROUP(MAP_PLASTIC_OX_HARBOR)
     && gSaveBlock1Ptr->location.mapNum == MAP_NUM(MAP_PLASTIC_OX_HARBOR))
    {
        SetContinueGameWarp(MAP_GROUP(MAP_PLASTIC_OX_HARBOR), MAP_NUM(MAP_PLASTIC_OX_HARBOR), WARP_ID_NONE, HARBOR_PIER_X, HARBOR_PIER_Y);
        SetContinueGameWarpStatus();
    }
}
