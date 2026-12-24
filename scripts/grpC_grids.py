"""GRIDS = {year: [[constructor, [engines], [[driver, [carNumbers], starts], ...]], ...]}

Every constructor/driver with at least one race start (race-results row that is not DNS/DNQ) in a season.
Constructors ordered by Constructors' Championship position (the LAST standings row of the constructor, since
standings are per constructor+engine; this quirk is what the original output shows);
constructors not in the standings (and all pre-1958 seasons) follow, ordered by best classified finish,
then number of starts (desc), then name. Ties in the standings use the same tiebreak.
Drivers ordered by starts for the team (desc), ties by first appearance. Engines and numbers by first use.
"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common_grpC import DB, dump

NON_START = {'DNS', 'DNQ', 'DNPQ', 'DNP'}  # EX (excluded) rows count as starts, as in the original


def build(data_dir):
    db = DB(data_dir)
    out = {}
    for year in db.years():
        teams = {}  # cid -> dict
        order = []
        for race in db.races(year):
            rr = db.race_file(race, 'race-results.yml')
            if not rr:
                continue
            for row in rr:
                if str(row['position']) in NON_START:
                    continue
                cid = row['constructorId']
                t = teams.get(cid)
                if t is None:
                    t = teams[cid] = {'eng': [], 'drv': {}, 'pos': {}, 'first': len(order)}
                    order.append(cid)
                e = db.engine_name(row['engineManufacturerId'])
                if e not in t['eng']:
                    t['eng'].append(e)
                did = row['driverId']
                d = t['drv'].get(did)
                if d is None:
                    d = t['drv'][did] = {'nums': [], 'starts': 0, 'first': len(t['drv'])}
                num = row.get('driverNumber')
                num = '' if num is None else str(num)
                if num not in d['nums']:
                    d['nums'].append(num)
                d['starts'] += 1
                p = row['position']
                if isinstance(p, int):
                    t['pos'][p] = t['pos'].get(p, 0) + 1
        if not teams:
            continue
        stand = db.season_file(year, 'constructor-standings.yml') or []
        spos = {}
        for s in stand:
            # last row wins (e.g. Cooper-Maserati 1960) - matches original; non-numeric rows (Tyrrell 1984 DSQ,
            # Force India 2018 EX) are ignored
            if isinstance(s['position'], int):
                spos[s['constructorId']] = s['position']

        def key(cid):
            t = teams[cid]
            best = min(t['pos']) if t['pos'] else 999
            starts = sum(d['starts'] for d in t['drv'].values())
            tail = (best, -starts, db.constructor_name(cid))
            return ((0, spos[cid]) if cid in spos else (1, 0)) + tail
        cids = sorted(order, key=key)
        lst = []
        for cid in cids:
            t = teams[cid]
            drv = sorted(t['drv'].items(), key=lambda kv: (-kv[1]['starts'], kv[1]['first']))
            lst.append([db.constructor_name(cid), t['eng'],
                        [[db.driver_name(did), d['nums'], d['starts']] for did, d in drv]])
        out[str(year)] = lst
    return out


if __name__ == '__main__':
    dump(build(sys.argv[1]), sys.argv[2])
