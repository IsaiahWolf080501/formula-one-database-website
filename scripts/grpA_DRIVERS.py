"""DRIVERS: [name, nationality, firstSeason, lastSeason, starts, wins, podiums, titleYears, teams, poles]
for every driver with at least one championship race start.
Usage: python3 -I grpA_DRIVERS.py <data dir> <output json>"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common_grpA import open_db, is_start, dump, pole_entries


def build(db):
    st = {}
    def g(did):
        if did not in st:
            st[did] = dict(seasons=set(), starts=0, wins=0, podiums=0, poles=0, teams=[], races=set(), wonraces=set(), podraces=set())
        return st[did]
    for r in db.races:
        for res in r['results'] or []:
            if not is_start(res):
                continue
            s = g(res['driverId'])
            key = (r['year'], r['round'])
            first = key not in s['races']
            s['races'].add(key)
            s['seasons'].add(r['year'])
            if first:
                s['starts'] += 1
            pos = res['position']
            if isinstance(pos, int):
                if pos == 1 and key not in s['wonraces']:
                    s['wonraces'].add(key)
                    s['wins'] += 1
                if pos <= 3 and key not in s['podraces']:
                    s['podraces'].add(key)
                    s['podiums'] += 1
            cn = db.constructor_name(res['constructorId'])
            if cn not in s['teams']:
                s['teams'].append(cn)
        for q in pole_entries(r):
            if q['driverId'] in st:
                st[q['driverId']]['poles'] += 1
    champs = db.driver_champions()
    rows = []
    for did, s in st.items():
        d = db.drivers[did]
        titles = sorted(y for y, c in champs.items() if c == did)
        rows.append([db.driver_name(did), db.country_name(d['nationalityCountryId']), min(s['seasons']),
                     max(s['seasons']), s['starts'], s['wins'], s['podiums'], titles, s['teams'], s['poles']])
    # The old pipeline sorted before the manual champion credit was added, so manual titles don't
    # count for ordering (only matters for the v2026.19.0 build).
    sort_titles = {}
    for y, c in db.driver_champions(manual=False).items():
        sort_titles[db.driver_name(c)] = sort_titles.get(db.driver_name(c), 0) + 1
    rows.sort(key=lambda x: (-sort_titles.get(x[0], 0), -x[5], x[0]))
    return rows


if __name__ == '__main__':
    dump(build(open_db(sys.argv[1])), sys.argv[2])
