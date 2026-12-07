#!/usr/bin/env python3
"""Gym Leader battle music follows the gym's region, in the real ROM.

Hoenn gyms (Rustboro, Fortree, Mossdeep) play RSE's Gym Leader theme, Kanto gyms
(Cinnabar, Saffron) FRLG's, and Johto gyms (Goldenrod, Ecruteak, Blackthorn)
HGSS's Johto Gym Leader theme (MUS_HG_VS_GYM_LEADER, ported from the HnS donor).
Each battle starts from the leader's own gym map; the new HGSS theme must keep every
track playing past its loop point, and the gym music must return after the battle.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from pox_fixtures import game
from test_legendary_music import (assert_theme, back_on_field, drive, song_name,
                                  playing, trainer, visit)

# (leader script on the gym map, trainer id, required theme)
GYMS = [
    ('Pox_Roxanne', 'ROXANNE', 'MUS_VS_GYM_LEADER'),        # Rustboro   (Hoenn)
    ('Pox_Whitney', 'WHITNEY', 'MUS_HG_VS_GYM_LEADER'),     # Goldenrod  (Johto)
    ('Pox_Morty', 'MORTY', 'MUS_HG_VS_GYM_LEADER'),         # Ecruteak   (Johto)
    ('Pox_Winona', 'WINONA', 'MUS_VS_GYM_LEADER'),          # Fortree    (Hoenn)
    ('Pox_Blaine', 'BLAINE', 'MUS_RG_VS_GYM_LEADER'),       # Cinnabar   (Kanto)
    ('Pox_TateLiza', 'TATELIZA', 'MUS_VS_GYM_LEADER'),      # Mossdeep   (Hoenn)
    ('Pox_Bruno', 'BRUNO', 'MUS_RG_VS_GYM_LEADER'),         # Saffron    (Kanto)
    ('Pox_Clair', 'CLAIR', 'MUS_HG_VS_GYM_LEADER'),         # Blackthorn (Johto)
]


def main():
    g = game()
    for script, name, want in GYMS:
        field = visit(g, script)
        trainer(g, 'TRAINER_PLASTIC_OX_' + name)
        assert_theme(g, want, name, long=(want == 'MUS_HG_VS_GYM_LEADER'))
        _, after, _ = drive(g, True, want)    # the theme holds until the victory fanfare
        assert any(s.startswith('MUS_VICTORY') for s in after), (name, after)
        back_on_field(g, field, name + ' after battle')
        print('ok  %-8s plays %s; gym music %s back' % (name, want, song_name(g, field)), flush=True)
    print('ok  all 8 gym leaders play their region\'s battle theme', flush=True)


if __name__ == '__main__':
    main()
