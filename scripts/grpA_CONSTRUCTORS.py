"""CONSTRUCTORS: [name, fullName, country, first, last, races, wins, poles, podiums, oneTwos,
constructorsTitleYears, driversTitleYears, engines, [[driver, starts, wins, first, last]], lineage,
{season: engines}] for every constructor with at least one championship race start.
Usage: python3 -I grpA_CONSTRUCTORS.py <data dir> <output json>"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common_grpA import open_db, is_start, dump, pole_entries


def build(db):
    st = {}
    def g(cid):
        if cid not in st:
            st[cid] = dict(seasons=set(), races=set(), wins=set(), poles=0, podiums=0, onetwos=0,
                           engines=[], season_engines={}, drivers={})
        return st[cid]
    # driverId -> {year: [constructorId,...]} (for drivers' title credit)
    drv_year_cons = {}
    entered = {}
    for r in db.races:
        key = (r['year'], r['round'])
        pos_cons = {}
        for res in r['results'] or []:
            # first season counts every race-results entry (incl. DNQ/DNPQ/DNS); last season only starts
            entered.setdefault(res['constructorId'], set()).add(r['year'])
        for res in r['results'] or []:
            if not is_start(res):
                continue
            cid = res['constructorId']
            s = g(cid)
            s['seasons'].add(r['year'])
            s['races'].add(key)
            pos = res['position']
            if isinstance(pos, int):
                pos_cons.setdefault(pos, []).append(cid)
                if pos == 1:
                    s['wins'].add(key)
                if pos <= 3:
                    s['podiums'] += 1
            en = db.engine_name(res['engineManufacturerId'])
            if en not in s['engines']:
                s['engines'].append(en)
            se = s['season_engines'].setdefault(str(r['year']), [])
            if en not in se:
                se.append(en)
            did = res['driverId']
            d = s['drivers'].setdefault(did, dict(starts=0, wins=set(), seasons=set()))
            d['starts'] += 1  # per result row (shared cars count once per car)
            d['seasons'].add(r['year'])
            if pos == 1:
                d['wins'].add(key)
            yc = drv_year_cons.setdefault(did, {}).setdefault(r['year'], {})
            yc[cid] = yc.get(cid, 0) + 1
        for cid in set(pos_cons.get(1, [])):
            if cid in pos_cons.get(2, []):
                st[cid]['onetwos'] += 1
        for p in pole_entries(r):
            if p['constructorId'] in st:
                st[p['constructorId']]['poles'] += 1
    cchamps = db.constructor_champions()
    dchamps = db.driver_champions()
    dtitles = {}
    for y, did in dchamps.items():
        # credited to the champion's main team that season (most starts; e.g. Fangio 1954 -> Mercedes only)
        yc = drv_year_cons.get(did, {}).get(y)
        if yc:
            cid = max(yc, key=lambda c: yc[c])
            dtitles.setdefault(cid, []).append(y)
    rows = []
    for cid, s in st.items():
        c = db.constructors[cid]
        drivers = []
        for did, d in s['drivers'].items():
            drivers.append([db.driver_name(did), d['starts'], len(d['wins']), min(d['seasons']), max(d['seasons'])])
        drivers.sort(key=lambda x: (-x[2], -x[1], x[0]))
        lineage = [[db.constructor_name(ch['constructorId']), str(ch['yearFrom']),
                    '' if ch.get('yearTo') is None else str(ch['yearTo'])] for ch in c.get('chronology') or []]
        rows.append([db.constructor_name(cid), c['fullName'], db.country_name(c['countryId']),
                     min(entered[cid]), max(s['seasons']), len(s['races']), len(s['wins']), s['poles'],
                     s['podiums'], s['onetwos'], sorted(y for y, x in cchamps.items() if x == cid),
                     sorted(dtitles.get(cid, [])), s['engines'], drivers, lineage, s['season_engines']])
    rows.sort(key=lambda x: (-len(x[10]), -x[6], x[0]))
    return rows


if __name__ == '__main__':
    dump(build(open_db(sys.argv[1])), sys.argv[2])
