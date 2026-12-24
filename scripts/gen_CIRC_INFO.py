#!/usr/bin/env python3
"""Generate CIRC_INFO: circuits (ordered by first race) with layouts, years, race counts, lap records, SVG outlines.
Usage: gen_CIRC_INFO.py <f1db data dir> <output json>"""
import sys, os, json, glob, re, yaml

L = getattr(yaml, 'CSafeLoader', yaml.SafeLoader)
DATA = sys.argv[1]
OUT = sys.argv[2]
ASSETS = os.path.join(os.path.dirname(os.path.abspath(DATA.rstrip('/'))), 'assets', 'circuits', 'white-outline')

def load(p):
    with open(p, encoding='utf-8') as f:
        return yaml.load(f, Loader=L)

DRV_RENAME = {'Ryō Hirakawa': 'Ryo Hirakawa'}
CON_RENAME = {'lotus-f1': 'Lotus F1', 'ats-wheels': 'ATS Wheels'}

drivers = {}
for p in glob.glob(os.path.join(DATA, 'drivers', '*.yml')):
    d = load(p); n = d['name']; drivers[d['id']] = DRV_RENAME.get(n, n)
constructors = {}
for p in glob.glob(os.path.join(DATA, 'constructors', '*.yml')):
    d = load(p); constructors[d['id']] = CON_RENAME.get(d['id'], d['name'])
circuits = {}
for p in glob.glob(os.path.join(DATA, 'circuits', '*.yml')):
    d = load(p); circuits[d['id']] = d

def tms(t):
    parts = str(t).split(':'); s = 0.0
    for x in parts: s = s * 60 + float(x)
    return s

races = []
for rdir in glob.glob(os.path.join(DATA, 'seasons', '*', 'races', '*')):
    r = load(os.path.join(rdir, 'race.yml'))
    year = int(os.path.basename(os.path.dirname(os.path.dirname(rdir))))
    fl = os.path.join(rdir, 'fastest-laps.yml')
    r['_year'] = year
    r['_fl'] = load(fl) or [] if os.path.exists(fl) else []
    races.append(r)
races.sort(key=lambda r: (str(r['date']), r['round']))

def ranges(ys):
    ys = sorted(set(ys)); out = []
    for y in ys:
        if out and out[-1][1] == y - 1: out[-1][1] = y
        else: out.append([y, y])
    return out

def svg_d(lid):
    p = os.path.join(ASSETS, lid + '.svg')
    if not os.path.exists(p): return None
    m = re.search(r'<path[^>]*\sd="([^"]*)"', open(p, encoding='utf-8').read())
    return m.group(1) if m else None

order = []
by_circ = {}
for r in races:
    if r['circuitId'] not in by_circ:
        order.append(r['circuitId']); by_circ[r['circuitId']] = []
    by_circ[r['circuitId']].append(r)

out = []
for cid in order:
    c = circuits[cid]; rs = by_circ[cid]
    lays = []; recs = {}
    for lay in c['layouts']:
        lid = lay['id']; lr = [r for r in rs if r['circuitLayoutId'] == lid]
        if not lr: continue
        best = None
        for r in lr:
            for f in r['_fl']:
                if not f.get('time'): continue
                t = tms(f['time'])
                if best is None or t < best[0]:
                    best = (t, [f['time'], drivers[f['driverId']], constructors[f['constructorId']], r['_year']])
        rec = best[1] if best else None
        recs[lid] = (rec, min(r['_year'] for r in lr))
        lays.append({'id': lid, 'len': lay['length'], 'turns': lay['turns'],
                     'years': ranges(r['_year'] for r in lr), 'races': len(lr), 'rec': rec, 'd': svg_d(lid)})
    eff = next((l['id'] for l in c['layouts'] if l.get('effective')), None) or lays[-1]['id']
    last = rs[-1]
    out.append({'lays': lays, 'full': c['fullName'], 'name': c['name'], 'prev': c.get('previousNames') or [],
                'type': c['type'], 'dir': c['direction'], 'lat': c['latitude'], 'lon': c['longitude'],
                'len': last['courseLength'], 'turns': last['turns'], 'laps': last['laps'], 'dist': last['distance'],
                'layouts': len(lays), 'rec': recs[eff][0], 'recSince': recs[eff][1]})

with open(OUT, 'w', encoding='utf-8') as f:
    json.dump(out, f, ensure_ascii=False, separators=(',', ':'))
