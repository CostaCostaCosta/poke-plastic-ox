"""Install the Underground tournament and reward hooks after region regeneration.

Authored scripts/parties live alongside this module. Existing routes, puzzles,
field requirements and normal encounter tables remain owned by their modules.
"""
import json
import re
from pathlib import Path

BASE = Path(__file__).with_suffix('')
TRAINERS = ['TOURNAMENT_1', 'TOURNAMENT_2', 'TOURNAMENT_3', 'TOURNAMENT_4',
            'RAIKOU_SAGE', 'REGIROCK_SAGE', 'REGICE_SAGE', 'REGISTEEL_SAGE']
# The PU/NU/RU opening rounds came later. Their ids sit in the Kanto
# trainer-flag window (975+), so TRAINER_FLAG() gives them persistent wins.
LATE_TRAINERS = {'TOURNAMENT_PU': 996, 'TOURNAMENT_NU': 997, 'TOURNAMENT_RU': 998}
HALL = 'GoldenrodCity_UndergroundSwitches_hns'
FLAG_BLOCK = '''// Goldenrod Underground: switch puzzle solved (3 -> 2 -> 1), so the shutters to
// the tournament hall stay open. Set by PoxGoldenrod_Switches_Panel1.
#define FLAG_POX_GOLDENROD_SWITCHES_DONE (POX_EXT_FLAGS_START + 47)
// Goldenrod Underground tournament: PU, NU and RU round prizes received.
#define FLAG_POX_TOURNAMENT_REWARD_PU (POX_EXT_FLAGS_START + 48)
#define FLAG_POX_TOURNAMENT_REWARD_NU (POX_EXT_FLAGS_START + 49)
#define FLAG_POX_TOURNAMENT_REWARD_RU (POX_EXT_FLAGS_START + 50)
// Goldenrod Underground switch hall: hidden RARE CANDY picked up.
#define FLAG_POX_HIDDEN_GOLDENROD_UNDERGROUND_CANDY (POX_EXT_FLAGS_START + 51)
'''
OLD_HALL = 'UndergroundPath_EastWestTunnel_Frlg'


def install(read, put):
    def edit(path, fn):
        put(path, fn(read(path)))

    def actors(name, objects):
        path = f'data/maps/{name}/map.json'
        data = json.loads(read(path))
        ids = {o['local_id'] for o in objects}
        data['object_events'] = [o for o in data['object_events'] if o.get('local_id') not in ids] + objects
        put(path, json.dumps(data, indent=2) + '\n')

    def npc(id, gfx, x, y, script, flag='0', elevation=3):
        return dict(local_id='LOCALID_POX_' + id, graphics_id='OBJ_EVENT_GFX_' + gfx,
                    x=x, y=y, elevation=elevation, movement_type='MOVEMENT_TYPE_FACE_DOWN',
                    movement_range_x=0, movement_range_y=0, trainer_type='TRAINER_TYPE_NONE',
                    trainer_sight_or_berry_tree_id='0', script=script, flag=flag)

    # The tournament moved from the Saffron Underground Path to the hall
    # behind the Goldenrod Underground shutter puzzle (goldenrod.py owns the
    # puzzle). Challengers stand in tier order along the south-east corridor,
    # facing the walkway; x 14-16 stay clear for the shutter-5 passage.
    path = f'data/maps/{OLD_HALL}/map.json'
    data = json.loads(read(path))
    data['object_events'] = [o for o in data['object_events']
                             if not o.get('local_id', '').startswith('LOCALID_POX_TOURNAMENT_')]
    put(path, json.dumps(data, indent=2) + '\n')
    actors(HALL, [
        npc('TOURNAMENT_HOST', 'OLD_MAN', 17, 13, 'PoxTournament_Host', elevation=0),
        npc('TOURNAMENT_PU', 'CAMPER', 18, 13, 'PoxTournament_RoundPU', elevation=0),
        npc('TOURNAMENT_NU', 'PICNICKER', 19, 13, 'PoxTournament_RoundNU', elevation=0),
        npc('TOURNAMENT_RU', 'PSYCHIC_M', 21, 13, 'PoxTournament_RoundRU', elevation=0),
        npc('TOURNAMENT_1', 'COOLTRAINER_F', 22, 13, 'PoxTournament_Round1', elevation=0),
        npc('TOURNAMENT_2', 'GENTLEMAN', 23, 13, 'PoxTournament_Round2', elevation=0),
        npc('TOURNAMENT_3', 'COOLTRAINER_M', 24, 13, 'PoxTournament_Round3', elevation=0)])
    actors('NewMauville_Inside', [
        npc('RAIKOU_SAGE', 'SAGE_HNS', 31, 6, 'PoxTournament_Raikou', 'FLAG_POX_BEAT_RAIKOU_SAGE'),
        npc('RAIKOU', 'RAIKOU', 31, 7, 'PoxTournament_Raikou', 'FLAG_POX_CAUGHT_RAIKOU')])
    actors('RustboroCity_DevonCorp_3F', [
        npc('STONE', 'OLD_MAN', 8, 3, 'PoxEon_Stone')])  # plastic_ox_eon.inc; falls through to PoxTournament_Stone

    # Old saves with an open vanilla door must still own the tournament key.
    path = 'data/maps/NewMauville_Entrance/scripts.inc'
    s = read(path).replace('ITEM_BASEMENT_KEY', 'ITEM_NEW_MAUVILLE_KEY').replace('BASEMENT KEY', 'NEW MAUVILLE KEY')
    start = 'NewMauville_Entrance_OnLoad:\n'
    if 'PoxTournament_ResetMauvilleDoor' not in s:
        s = s.replace(start, start + '\tcheckitem ITEM_NEW_MAUVILLE_KEY\n\tgoto_if_eq VAR_RESULT, FALSE, PoxTournament_ResetMauvilleDoor\n\tgoto_if_unset FLAG_BADGE06_GET, PoxTournament_ResetMauvilleDoor\n')
        s += '\nPoxTournament_ResetMauvilleDoor::\n\tsetvar VAR_NEW_MAUVILLE_STATE, 0\n\tcall NewMauville_Entrance_EventScript_CloseDoor\n\tend\n'
        s = s.replace('\tcheckitem ITEM_NEW_MAUVILLE_KEY\n\tgoto_if_eq VAR_RESULT, FALSE, NewMauville_Entrance_EventScript_DontOpenDoor', '\tgoto_if_unset FLAG_BADGE06_GET, NewMauville_Entrance_EventScript_DontOpenDoor\n\tcheckitem ITEM_NEW_MAUVILLE_KEY\n\tgoto_if_eq VAR_RESULT, FALSE, NewMauville_Entrance_EventScript_DontOpenDoor')
    put(path, s)

    # The original Wailord/Relicanth ordering and all three local puzzles remain.
    path = 'data/maps/SealedChamber_InnerRoom/scripts.inc'
    s = read(path)
    if 'ITEM_ANCIENT_BRAILLE_TABLET' not in s:
        s = s.replace('SealedChamber_InnerRoom_EventScript_BrailleBackWall::\n\tlockall',
                      'SealedChamber_InnerRoom_EventScript_BrailleBackWall::\n\tlockall\n\tcheckitem ITEM_ANCIENT_BRAILLE_TABLET\n\tgoto_if_eq VAR_RESULT, FALSE, PoxTournament_LegendLocked\n\tgoto_if_unset FLAG_BADGE05_GET, PoxTournament_LegendLocked')
    put(path, s)
    # The Regis and their sages moved to the Ruins of Alph chambers
    # (ruins_of_alph.py places them; their scripts are still in events.inc).
    # The Route 127 caves stay as empty side areas: no Regi, no sage.
    for species, name in [('Regirock', 'DesertRuins'), ('Regice', 'IslandCave'), ('Registeel', 'AncientTomb')]:
        gone = {'OBJ_EVENT_GFX_' + species.upper(), 'OBJ_EVENT_GFX_SAGE_HNS'}
        path = f'data/maps/{name}/map.json'
        d = json.loads(read(path))
        d['object_events'] = [o for o in d['object_events'] if o['graphics_id'] not in gone]
        put(path, json.dumps(d, indent=2) + '\n')

    # The Goldenrod hall's own flags: the shutter puzzle that gates it (scripted
    # in goldenrod/GoldenrodCity_UndergroundSwitches_hns.inc), the PU/NU/RU
    # prizes and the hall's hidden item. Extended SaveBlock3 range.
    path = 'include/constants/plastic_ox_flags.h'
    s = read(path)
    if FLAG_BLOCK not in s:
        anchor = '// End Battle Frontier flags.\n'
        s = s.replace(anchor, anchor + '\n' + FLAG_BLOCK) if anchor in s else \
            s.replace('#endif // GUARD_CONSTANTS_PLASTIC_OX_FLAGS_H', FLAG_BLOCK + '\n#endif // GUARD_CONSTANTS_PLASTIC_OX_FLAGS_H')
    put(path, s)

    put('data/scripts/plastic_ox_tournament.inc', (BASE / 'events.inc').read_text())
    line = '\t.include "data/scripts/plastic_ox_tournament.inc"\n'
    edit('data/event_scripts.s', lambda s: s if line in s else s + '\n' + line)
    path = 'include/constants/opponents.h'
    s = read(path)
    for i, trainer in enumerate(TRAINERS, 945):
        define = f'#define TRAINER_PLASTIC_OX_{trainer} {i}\n'
        if define not in s:
            s = s.replace('// End Plastic Ox story trainers.', define + '// End Plastic Ox story trainers.')
    for trainer, i in LATE_TRAINERS.items():
        define = f'#define TRAINER_PLASTIC_OX_{trainer} {i}\n'
        if define not in s:
            s = s.replace('// End Plastic Ox story trainers.', define + '// End Plastic Ox story trainers.')
    top = max(LATE_TRAINERS.values()) + 1
    for c in ['TRAINERS_COUNT_EMERALD', 'MAX_TRAINERS_COUNT_EMERALD']:
        s = re.sub(r'(#define ' + c + r'\s+)(\d+)', lambda m: m[1] + str(max(top, int(m[2]))), s)
    put(path, s)
    # Replace each party where it already stands, so trainers that later
    # generators append after ours keep their place and a re-run changes nothing.
    s = read('src/data/trainers.party')
    block = r'=== TRAINER_PLASTIC_OX_%s ===\n.*?(?=\n=== |\Z)'
    parties = TRAINERS + list(LATE_TRAINERS)
    ours = (BASE / 'trainers.party').read_text()
    missing = []
    for trainer in parties:
        new = re.search(block % trainer, ours, flags=re.S)[0].rstrip()
        if re.search(block % trainer, s, flags=re.S):
            s = re.sub(block % trainer, lambda m: new + re.search(r'\n*\Z', m[0])[0], s, flags=re.S)
        else:
            missing.append(new)
    if missing:
        s = s.rstrip() + '\n\n' + '\n\n'.join(missing) + '\n'
    put('src/data/trainers.party', s)


if __name__ == '__main__':
    install(lambda p: Path(p).read_text(), lambda p, s: Path(p).write_text(s))
