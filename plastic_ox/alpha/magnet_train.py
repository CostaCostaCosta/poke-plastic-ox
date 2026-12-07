"""Install the Magnet Train line: the NEW MAUVILLE generator, RAIKOU and ZAPDOS,
the GOLDENROD police cordon and the train between SAFFRON and GOLDENROD.

The chain (story bible, "Raikou" and "Zapdos" sections):

1. SAFFRON has power but its trains don't. The STATIONMASTER in the new
   SaffronCity_TrainStation_hns (the city's north station door at (17,14))
   gives the NEW MAUVILLE KEY.
2. NewMauville_Inside: the generator has been cold for years. RAIKOU and ZAPDOS
   stand by it; their charge runs the region's mains. The RAIKOU sage battle
   (tournament.py) earns RAIKOU's trust; only then does the red switch restart
   the generator (VAR_NEW_MAUVILLE_STATE 3), and ZAPDOS flies off to the
   GOLDENROD RADIO TOWER.
3. While ZAPDOS is on the tower (state 3, its sage unbeaten, ZAPDOS uncaught),
   four officers close the tower plaza, which holds the RADIO TOWER and the
   train station, and the plaza residents stay indoors.
4. Back in SAFFRON the STATIONMASTER gives the RAIL PASS. Either station's gate
   attendant rides the train; GOLDENROD's platform lets out inside the cordon.
   The 4F guards open the stairs (FLAG_POX_RADIO_TOP_OPEN) and ZAPDOS waits on
   5F with its sage (clear_bell.py). Beating the sage lifts the cordon for good;
   a ZAPDOS that was knocked out waits on 5F again with no cordon.

VAR_NEW_MAUVILLE_STATE: 0 sealed, 1 door open, 2 generator cold (set on entry),
3 generator running. PoxTrain_Phase reads it: 0 before, 1 cordon, 2 after.

Runs after goldenrod.py, tournament.py, clear_bell.py and saffron.py.
"""
import json
from pathlib import Path

BASE = Path(__file__).with_suffix('')
STATION = 'SaffronCity_TrainStation_hns'
STATION_ID = 'MAP_SAFFRON_CITY_TRAIN_STATION_HNS'
SAFFRON = 'SaffronCity_hns'
SAFFRON_DOOR = (17, 14)
GOLDENROD = 'GoldenrodCity_hns'
GOLD_STATION = 'GoldenrodCity_TrainStation_hns'
MAUVILLE = 'NewMauville_Inside'
RADIO_4F = 'GoldenrodCity_RadioTower_4F_hns'
GROUP = 'gMapGroup_PlasticOxInteriors'

# The cordon closes the plaza west of x=27 (rows 22-25 are its only opening);
# it holds the RADIO TOWER door (16,22) and the station door (24,21).
OFFICERS = [(27, 22), (27, 23), (27, 24), (27, 25)]
# Residents who stay indoors while the plaza is closed.
PLAZA_RESIDENTS = ['GoldenrodCity_EventScript_Npc21', 'GoldenrodCity_EventScript_Npc9',
                   'GoldenrodCity_EventScript_Npc12']
# Residents outside the line who talk about it; others keep their one line.
STREET_TALK = {'GoldenrodCity_EventScript_Npc8': 'PoxTrain_Street8',
               'GoldenrodCity_EventScript_Npc7': 'PoxTrain_Street7',
               'GoldenrodCity_EventScript_Npc19': 'PoxTrain_Street19',
               'GoldenrodCity_EventScript_Npc4': 'PoxTrain_Street4',
               'GoldenrodCity_EventScript_Npc21': 'PoxTrain_Street21'}


def npc(local_id, gfx, x, y, script, flag='0', movement='MOVEMENT_TYPE_FACE_DOWN', elevation=0):
    obj = dict(graphics_id='OBJ_EVENT_GFX_' + gfx, x=x, y=y, elevation=elevation,
               movement_type=movement, movement_range_x=0, movement_range_y=0,
               trainer_type='TRAINER_TYPE_NONE', trainer_sight_or_berry_tree_id='0',
               script=script, flag=flag)
    if local_id:
        obj = dict(local_id='LOCALID_POX_' + local_id, **obj)
    return obj


def install(read, put):
    def load(name):
        return json.loads(read(f'data/maps/{name}/map.json'))

    def save(name, data):
        put(f'data/maps/{name}/map.json', json.dumps(data, indent=2) + '\n')

    def actors(data, objects):
        ids = {o['local_id'] for o in objects}
        data['object_events'] = [o for o in data['object_events'] if o.get('local_id') not in ids] + objects

    def header(name, old, new):
        path = f'data/maps/{name}/scripts.inc'
        text = read(path)
        if new in text:
            return
        if old not in text:
            raise SystemExit(f'{name}: unexpected map script header')
        put(path, text.replace(old, new, 1))

    # ---- SAFFRON: the station door and the new station hall ----
    city = load(SAFFRON)
    door = next((i for i, w in enumerate(city['warp_events']) if (w['x'], w['y']) == SAFFRON_DOOR), None)
    if door is None:
        door = len(city['warp_events'])
        city['warp_events'].append(dict(x=SAFFRON_DOOR[0], y=SAFFRON_DOOR[1], elevation=0,
                                        dest_map=STATION_ID, dest_warp_id='0'))
    save(SAFFRON, city)

    # The hall reuses GOLDENROD's station layout: same Magnet Train design.
    station = dict(
        id=STATION_ID, name=STATION, layout='LAYOUT_GOLDENROD_CITY_TRAIN_STATION_HNS',
        music='MUS_RG_CELADON', region_map_section='MAPSEC_SAFFRON_CITY', requires_flash=False,
        weather='WEATHER_NONE', map_type='MAP_TYPE_INDOOR', allow_cycling=False, allow_escaping=False,
        allow_running=True, show_map_name=False, battle_scene='MAP_BATTLE_SCENE_NORMAL', connections=[],
        object_events=[
            npc('SAFFRON_GATE', 'MAN_3', 16, 20, 'PoxTrain_SaffronGate'),
            npc('STATIONMASTER', 'GENTLEMAN', 21, 23, 'PoxTrain_Stationmaster',
                movement='MOVEMENT_TYPE_FACE_LEFT'),
            npc(None, 'OLD_WOMAN', 10, 23, 'PoxTrain_SaffronGrandmother', movement='MOVEMENT_TYPE_FACE_RIGHT'),
            npc(None, 'MAN_1', 9, 21, 'PoxTrain_SaffronCommuter', movement='MOVEMENT_TYPE_FACE_RIGHT'),
        ],
        warp_events=[dict(x=16, y=26, elevation=0, dest_map='MAP_SAFFRON_CITY_HNS', dest_warp_id=str(door))],
        coord_events=[], bg_events=[], region='REGION_HOENN')
    save(STATION, station)
    put(f'data/maps/{STATION}/scripts.inc', f'{STATION}_MapScripts::\n\t.byte 0\n')
    groups = json.loads(read('data/maps/map_groups.json'))
    if STATION not in groups[GROUP]:
        groups[GROUP].append(STATION)
    put('data/maps/map_groups.json', json.dumps(groups, indent=2) + '\n')

    # ---- GOLDENROD: the gate attendant rides the train ----
    gst = load(GOLD_STATION)
    for obj in gst['object_events']:
        if obj.get('local_id') == 'LOCALID_GOLDENROD_CITY_TRAIN_STATION_ATTENDANT':
            obj['script'] = 'PoxTrain_GoldenrodGate'
    save(GOLD_STATION, gst)

    # ---- GOLDENROD: the police cordon ----
    gold = load(GOLDENROD)
    actors(gold, [npc(f'CORDON_{i}', 'POLICEMAN', x, y, f'PoxTrain_Officer{i}', 'FLAG_TEMP_6',
                      movement='MOVEMENT_TYPE_FACE_RIGHT')
                  for i, (x, y) in enumerate(OFFICERS, 1)])
    for obj in gold['object_events']:
        script = obj['script']
        if script in PLAZA_RESIDENTS:
            obj['flag'] = 'FLAG_TEMP_7'
        if script in STREET_TALK:
            obj['script'] = STREET_TALK[script]
    save(GOLDENROD, gold)
    header(GOLDENROD, 'map_script MAP_SCRIPT_ON_TRANSITION, PoxRegion_Arrival_GoldenrodCity_hns\n',
           'map_script MAP_SCRIPT_ON_TRANSITION, PoxTrain_GoldenrodOnTransition\n')

    # ---- RADIO TOWER 4F: the stair guards step aside for the cordon ----
    tower = load(RADIO_4F)
    for obj in tower['object_events']:
        if obj['script'] == 'PoxGoldenrod_RadioTower_4F_StudioGuard':
            obj['local_id'] = 'LOCALID_POX_RADIO_STUDIO_GUARD'
        if obj['script'] == 'PoxGoldenrod_RadioTower_4F_AerialGuard':
            obj['local_id'] = 'LOCALID_POX_RADIO_AERIAL_GUARD'
    save(RADIO_4F, tower)

    # ---- NEW MAUVILLE: a cold generator, ZAPDOS beside RAIKOU ----
    plant = load(MAUVILLE)
    actors(plant, [npc('MAUVILLE_ZAPDOS', 'ZAPDOS', 35, 6, 'PoxTrain_MauvilleZapdos', 'FLAG_TEMP_3',
                       movement='MOVEMENT_TYPE_FACE_LEFT', elevation=3)])
    for event in plant['bg_events']:
        if event['script'] == 'NewMauville_Inside_EventScript_Generator':
            event['script'] = 'PoxTrain_Generator'
    for event in plant['coord_events']:
        if event['script'] in ('NewMauville_Inside_EventScript_RedButton', 'PoxTrain_RedSwitch'):
            event.update(var='VAR_NEW_MAUVILLE_STATE', var_value='2', script='PoxTrain_RedSwitch')
    save(MAUVILLE, plant)
    header(MAUVILLE, 'map_script MAP_SCRIPT_ON_TRANSITION, NewMauville_Inside_OnTransition\n',
           'map_script MAP_SCRIPT_ON_TRANSITION, PoxTrain_MauvilleOnTransition\n')
    header(MAUVILLE, 'map_script MAP_SCRIPT_ON_LOAD, NewMauville_Inside_OnLoad\n',
           'map_script MAP_SCRIPT_ON_LOAD, PoxTrain_MauvilleOnLoad\n')

    put('data/scripts/plastic_ox_magnet_train.inc', (BASE / 'events.inc').read_text())
    text = read('data/event_scripts.s')
    for line in [f'\t.include "data/maps/{STATION}/scripts.inc"\n',
                 '\t.include "data/scripts/plastic_ox_magnet_train.inc"\n']:
        if line not in text:
            text += '\n' + line
    put('data/event_scripts.s', text)


if __name__ == '__main__':
    root = Path(__file__).resolve().parents[2]

    def put(p, s):
        (root / p).parent.mkdir(parents=True, exist_ok=True)
        (root / p).write_text(s)
    install(lambda p: (root / p).read_text(), put)
