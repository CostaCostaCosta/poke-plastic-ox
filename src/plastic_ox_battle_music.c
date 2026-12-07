#include "global.h"
#include "pokemon.h"
#include "plastic_ox_battle_music.h"
#include "constants/opponents.h"
#include "constants/songs.h"
#include "constants/species.h"

// Plastic Ox: the battle theme of every legendary, by base species (all Deoxys,
// Primal and Mega forms share their base species' theme). MUS_NONE means "not a
// Plastic Ox legendary": callers fall back to the engine's default music.
// Change a theme here and the wild encounter, the Sage battle and RED follow.
// Sources and fallbacks: plastic_ox/docs/legendary_battle_music.md.
u16 GetLegendaryBattleMusic(u16 species)
{
    switch (GET_BASE_SPECIES_ID(species))
    {
    case SPECIES_ARTICUNO:
    case SPECIES_ZAPDOS:
    case SPECIES_MOLTRES:
    case SPECIES_MEWTWO:
        return MUS_RG_VS_LEGEND;            // FRLG Legendary Pokémon Battle
    case SPECIES_RAIKOU:
        return MUS_HG_VS_RAIKOU;            // HGSS Battle! Raikou
    case SPECIES_ENTEI:
        return MUS_HG_VS_ENTEI;             // HGSS Battle! Entei
    case SPECIES_SUICUNE:
        return MUS_HG_VS_SUICUNE;           // HGSS Battle! Suicune
    case SPECIES_REGIROCK:
    case SPECIES_REGICE:
    case SPECIES_REGISTEEL:
        return MUS_VS_REGI;                 // Emerald Battle! Regi Trio
    case SPECIES_CELEBI:
        return MUS_C_VS_LEGEND_BEAST;       // Crystal Legendary Beasts (thematic substitute)
    case SPECIES_JIRACHI:                   // thematic substitute
    case SPECIES_MEW:
        return MUS_VS_MEW;                  // Emerald Battle! Mew
    case SPECIES_LATIOS:
    case SPECIES_LATIAS:
        return MUS_VS_KYOGRE_GROUDON;       // fallback for BW Battle! Legendary Pokémon (no GBA port)
    case SPECIES_GROUDON:
    case SPECIES_KYOGRE:
        return MUS_VS_KYOGRE_GROUDON;       // Emerald Battle! Super-Ancient Pokémon
    case SPECIES_RAYQUAZA:
        return MUS_HG_VS_KYOGRE_GROUDON;    // HGSS Battle! Super-Ancient Pokémon
    case SPECIES_HO_OH:
        return MUS_HG_VS_HO_OH;             // HGSS Battle! Ho-Oh
    case SPECIES_LUGIA:
        return MUS_HG_VS_LUGIA;             // HGSS Battle! Lugia
    case SPECIES_DEOXYS:
        return MUS_RG_VS_DEOXYS;            // FRLG Battle! Deoxys
    default:
        return MUS_NONE;
    }
}

// The legendary each Sage guards. Set explicitly per trainer, never read from
// the party, so a Sage's music doesn't depend on its lead or last Pokémon.
// RED is Mewtwo's Sage: the final battle plays Mewtwo's theme from the start.
// DR. FUJI is Mew's guardian on Faraway Island and plays Mew's theme.
u16 GetTrainerLegendarySpecies(u16 trainerId)
{
    switch (trainerId)
    {
    case TRAINER_PLASTIC_OX_ARTICUNO_SAGE:  return SPECIES_ARTICUNO;
    case TRAINER_PLASTIC_OX_ZAPDOS_SAGE:    return SPECIES_ZAPDOS;
    case TRAINER_PLASTIC_OX_MOLTRES_SAGE:   return SPECIES_MOLTRES;
    case TRAINER_PLASTIC_OX_RAIKOU_SAGE:    return SPECIES_RAIKOU;
    case TRAINER_PLASTIC_OX_ENTEI_SAGE:     return SPECIES_ENTEI;
    case TRAINER_PLASTIC_OX_SUICUNE_SAGE:   return SPECIES_SUICUNE;
    case TRAINER_PLASTIC_OX_REGIROCK_SAGE:  return SPECIES_REGIROCK;
    case TRAINER_PLASTIC_OX_REGICE_SAGE:    return SPECIES_REGICE;
    case TRAINER_PLASTIC_OX_REGISTEEL_SAGE: return SPECIES_REGISTEEL;
    case TRAINER_PLASTIC_OX_CELEBI_SAGE:    return SPECIES_CELEBI;
    case TRAINER_PLASTIC_OX_JIRACHI_SAGE:   return SPECIES_JIRACHI;
    case TRAINER_PLASTIC_OX_RED:            return SPECIES_MEWTWO;
    case TRAINER_PLASTIC_OX_DR_FUJI:        return SPECIES_MEW;
    default:                                return SPECIES_NONE;
    }
}
