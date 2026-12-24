"""ALLP: every driver's race-by-race results.
{con:[constructor names], why:[retirement reasons], d:{name:[dob, dod, birthplace, lastCarNumber,
  [[year, round, conIdx, grid, finish, points, reasonIdx, classificationOrder, carNumber, timePenalty], ...]]}}
Usage: grpB_ALLP.py <data dir> <output json>"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common_grpB import *

NON_START = {'DNQ', 'DNPQ', 'DNS', 'DNP'}


def build(d):
    drivers = load_dir(d, 'drivers')
    cons = load_dir(d, 'constructors')
    countries = load_dir(d, 'countries')
    con_list, con_idx, why, why_idx = [], {}, [], {}
    per = {}
    last_round = {}
    for y in seasons(d):
        for rnd, rdir, race in races(d, y):
            res = load(os.path.join(rdir, 'race-results.yml')) or []
            if res:
                last_round[y] = rnd
            for i, r in enumerate(res):
                cid = r['constructorId']
                if cid not in con_idx:
                    con_idx[cid] = len(con_list); con_list.append(constructor_name(cons[cid]))
                rr = r.get('reasonRetired')
                if rr and rr not in why_idx:
                    why_idx[rr] = len(why); why.append(rr)
                p = r['position']
                tp = r.get('timePenalty')
                row = [y, rnd, con_idx[cid], g if isinstance(g := r.get('gridPosition'), int) else 0, p, num(r.get('points')),
                       why_idx[rr] if rr else -1, i,
                       '' if r.get('driverNumber') is None else str(r['driverNumber']),
                       '' if tp is None else str(tp)]
                per.setdefault(r['driverId'], []).append(row)   # shared cars give several rows
    out = {}
    for did in sorted(per):
        rows = per[did]
        if all(str(r[4]) in NON_START for r in rows):
            continue
        out[did] = rows
    dd = {}
    for did, rows in out.items():
        x = drivers[did]
        place = x.get('placeOfBirth') or ''
        c = countries.get(x.get('countryOfBirthCountryId'))
        bp = ', '.join(s for s in [place, c['name'] if c else ''] if s)
        dd[driver_name(x)] = [str(x.get('dateOfBirth') or ''), str(x.get('dateOfDeath') or ''), bp,
                              rows[-1][8] if rows else '', rows]
    # --- v2026.19.0 build overrides (hand edits in the original pipeline) ---
    if last_round.get(2026) == 19:
        if 'Ryo Hirakawa' in dd:       # was appended after the sorted list
            dd['Ryo Hirakawa'] = dd.pop('Ryo Hirakawa')
        if 'Rafael Câmara' not in dd:  # announced replacement, no F1DB driver file yet
            dd['Rafael Câmara'] = ['2005-05-05', '', 'Recife, Brazil', '', []]
    return {'con': con_list, 'why': why, 'd': dd}


if __name__ == '__main__':
    dump(build(sys.argv[1]), sys.argv[2])
