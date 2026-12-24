"""STANDINGS: final championship standings per season.
{drv:[names], con:[constructor names], eng:[engine manufacturer names],
 seasons:{year:[[ [pos, drvIdx, points, [teamIdx...]] ...], [ [pos, conIdx, engineIdx, points] ...]]}}
Usage: grpB_STANDINGS.py <data dir> <output json>"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common_grpB import *


def build(d):
    drivers = load_dir(d, 'drivers')
    cons = load_dir(d, 'constructors')
    engs = load_dir(d, 'engine-manufacturers')
    con_list, con_idx = [], {}
    teams = {}  # (year, driverId) -> [conIdx] in order of first appearance
    for y in seasons(d):
        for rnd, rdir, race in races(d, y):
            for r in load(os.path.join(rdir, 'race-results.yml')) or []:
                cid = r['constructorId']
                if cid not in con_idx:
                    con_idx[cid] = len(con_list); con_list.append(constructor_name(cons[cid]))
                t = teams.setdefault((y, r['driverId']), [])
                if con_idx[cid] not in t:
                    t.append(con_idx[cid])
    drv_list, drv_idx, eng_list, eng_idx = [], {}, [], {}
    out = {}
    for y in seasons(d):
        ds = load(os.path.join(d, 'seasons', str(y), 'driver-standings.yml')) or []
        cs = load(os.path.join(d, 'seasons', str(y), 'constructor-standings.yml')) or []
        drows, crows = [], []
        for s in ds:
            did = s['driverId']
            if did not in drv_idx:
                drv_idx[did] = len(drv_list); drv_list.append(driver_name(drivers[did]))
            drows.append([s['position'], drv_idx[did], num(s['points']), teams.get((y, did), [])])
        for s in cs:
            eid = s['engineManufacturerId']
            if eid not in eng_idx:
                eng_idx[eid] = len(eng_list); eng_list.append(engs[eid]['name'])
            crows.append([s['position'], con_idx[s['constructorId']], eng_idx[eid], num(s['points'])])
        if drows or crows:
            out[str(y)] = [drows, crows]
    return {'drv': drv_list, 'con': con_list, 'eng': eng_list, 'seasons': out}


if __name__ == '__main__':
    dump(build(sys.argv[1]), sys.argv[2])
