"""POINTS_PROG: championship points after every step of each season.
{year:{r:[[gpAbbr, isSprint(0/1), round] ...], d:[[driverName,[pts after each step]] ...],
       c:[[constructorName,[pts after each step]] ...]}}
Race steps use F1DB's per-round official standings; a sprint step is the previous round's
standings plus that weekend's sprint points. Rows ordered as the final season standings.
Usage: grpB_POINTS_PROG.py <data dir> <output json>"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common_grpB import *


def build(d):
    drivers = load_dir(d, 'drivers')
    cons = load_dir(d, 'constructors')
    gps = load_dir(d, 'grands-prix')
    out = {}
    for y in seasons(d):
        steps = []          # (abbr, sprint, round, {driver:pts}, {con:pts})
        prev_d, prev_c = {}, {}
        for rnd, rdir, race in races(d, y):
            ds = load(os.path.join(rdir, 'driver-standings.yml'))
            if not ds:
                continue    # round not run yet
            cs = load(os.path.join(rdir, 'constructor-standings.yml')) or []
            abbr = gps[race['grandPrixId']]['abbreviation']
            sp = load(os.path.join(rdir, 'sprint-race-results.yml'))
            if sp:
                sd, sc = dict(prev_d), dict(prev_c)
                for r in sp:
                    p = r.get('points') or 0
                    if p:
                        sd[r['driverId']] = sd.get(r['driverId'], 0) + p
                        sc[r['constructorId']] = sc.get(r['constructorId'], 0) + p
                steps.append((abbr, 1, rnd, sd, sc))
            cur_d = {s['driverId']: s['points'] for s in ds}
            cur_c = {}
            for s in cs:
                cur_c[s['constructorId']] = s['points']
            steps.append((abbr, 0, rnd, cur_d, cur_c))
            prev_d, prev_c = cur_d, cur_c
        if not steps:
            continue
        fd = load(os.path.join(d, 'seasons', str(y), 'driver-standings.yml')) or []
        fc = load(os.path.join(d, 'seasons', str(y), 'constructor-standings.yml')) or []
        dl = [[driver_name(drivers[s['driverId']]), [num(st[3].get(s['driverId'], 0)) for st in steps]] for s in fd]
        # Keyed by constructorId as the original pipeline did: when a constructor appears with several
        # engines (pre-1966 e.g. Cooper-Climax/-Maserati/-Castellotti 1960) the later row overwrites the
        # earlier one. Kept as-is to match the original output.
        # Row order is that of each constructorId's LAST row in the final standings; rows without a
        # Constructors never present in any per-round standings (1984 Tyrrell, DSQ) are left out.
        seen = set().union(*(st[4] for st in steps))
        cids = [s['constructorId'] for s in fc if s['constructorId'] in seen]
        cids = list(reversed(list(dict.fromkeys(reversed(cids)))))
        cl = [[constructor_name(cons[c]), [num(st[4].get(c, 0)) for st in steps]] for c in cids]
        out[str(y)] = {'r': [[a, s, r] for a, s, r, _, _ in steps], 'd': dl, 'c': cl}
    return out


if __name__ == '__main__':
    dump(build(sys.argv[1]), sys.argv[2])
