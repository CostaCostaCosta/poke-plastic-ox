"""Route trainer pacing (route tier pass, 2026-12-07).

* Hides surplus trainers on long routes so none is a slog: Route 103 (9 -> 6),
Route 119 (17 -> 6), Route 110 (14 -> 6), Route 115 (10 -> 6).
  Hidden objects keep their slot (FLAG_POX_HIDE_UNUSED_ACTOR is set at new
  game), so local object ids do not shift.
* Gives near-empty routes a couple of talk-to battles by turning existing
  roadside NPCs into trainers: Route 101, Route 24, Route 34, Route 35.
  Their battle scripts live in data/scripts/plastic_ox_route_trainers.inc.

Parties belong to plastic_ox/tools/apply_trainer_teams_v2.py.
"""
import json

UNUSED = 'FLAG_POX_HIDE_UNUSED_ACTOR'

HIDE = {
    'Route103': ['Route103_EventScript_Andrew', 'Route103_EventScript_Rhett',
                 'Route103_EventScript_Pete'],
    'Route119': ['Route119_EventScript_Greg', 'Route119_EventScript_Donald',
                 'Route119_EventScript_Doug', 'Route119_EventScript_Kent',
                 'Route119_EventScript_Yasu', 'Route119_EventScript_Takashi',
                 'Route119_EventScript_Phil', 'Route119_EventScript_Chris',
                 'Route119_EventScript_Rachel', 'Route119_EventScript_Dayton',
                 'Route119_EventScript_Fabian'],
    'Route110': ['Route110_EventScript_Jasmine', 'Route110_EventScript_Anthony',
                 'Route110_EventScript_Abigail', 'Route110_EventScript_Benjamin',
                 'Route110_EventScript_Edwin', 'Route110_EventScript_Jacob',
                 'Route110_EventScript_Kaleb', 'Route110_EventScript_Alyssa'],
    'Route115': ['Route115_EventScript_Hector', 'Route115_EventScript_Jaiden',
                 'Route115_EventScript_Helene', 'Route115_EventScript_Alix'],
}

# map -> {old NPC script: new trainer script}
CONVERT = {
    'Route101': {'Route101_EventScript_Youngster': 'PoxRouteTrainer_Route101'},
    'Route24_hns': {'Route24_EventScript_Npc2': 'PoxRouteTrainer_Route24'},
    'Route34_hns': {'Route34_EventScript_Npc3': 'PoxRouteTrainer_Route34Larry',
                    'Route34_EventScript_Npc11': 'PoxRouteTrainer_Route34Carol'},
    'Route35_hns': {'Route35_EventScript_Npc4': 'PoxRouteTrainer_Route35Drew',
                    'Route35_EventScript_Npc12': 'PoxRouteTrainer_Route35Joey'},
}


def install(read, put):
    for name in sorted(set(HIDE) | set(CONVERT)):
        path = f'data/maps/{name}/map.json'
        data = json.loads(read(path))
        found = set()
        for obj in data['object_events']:
            script = obj.get('script')
            if script in HIDE.get(name, ()):
                obj['flag'] = UNUSED
                found.add(script)
            if script in CONVERT.get(name, {}):
                obj['script'] = CONVERT[name][script]
                found.add(script)
        missing = (set(HIDE.get(name, ())) | set(CONVERT.get(name, {}))) - found
        converted = set(CONVERT.get(name, {}).values())
        missing -= {s for s in missing if any(o.get('script') in converted for o in data['object_events'])}
        assert not missing, (name, sorted(missing))
        put(path, json.dumps(data, indent=2) + '\n')


if __name__ == '__main__':
    from pathlib import Path
    install(lambda p: Path(p).read_text(), lambda p, s: Path(p).write_text(s))
