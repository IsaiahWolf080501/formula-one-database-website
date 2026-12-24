"""Shared loader helpers for group D generators (TYRES, ENGINES, CHASSIS_DATA)."""
import os, sys, glob, pickle, hashlib
import yaml
try:
    _L = yaml.CSafeLoader
except AttributeError:  # pure-python fallback (slow)
    _L = yaml.SafeLoader

NONSTART = {'DNQ', 'DNPQ', 'DNS', 'DNP'}  # note: EX rows count as starts in the old pipeline


def y(path):
    if not os.path.exists(path):
        return None
    with open(path, encoding='utf-8') as f:
        return yaml.load(f, Loader=_L)


def load_dir(d):
    out = {}
    for f in sorted(glob.glob(os.path.join(d, '*.yml'))):
        o = y(f)
        out[o['id']] = o
    return out


def load(data):
    """Load everything we need. Set GRPD_CACHE=1 to cache a pickle next to the scripts dir."""
    data = os.path.abspath(data)
    key = hashlib.md5(data.encode()).hexdigest()[:10]
    cache = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'cache_grpD_%s.pkl' % key)
    use_cache = os.environ.get('GRPD_CACHE') == '1'
    if use_cache and os.path.exists(cache):
        with open(cache, 'rb') as f:
            return pickle.load(f)
    D = {}
    for k in ['drivers', 'constructors', 'countries', 'engine-manufacturers', 'engines',
              'tyre-manufacturers', 'chassis', 'entrants']:
        D[k] = load_dir(os.path.join(data, k))
    seasons = {}
    for sd in sorted(glob.glob(os.path.join(data, 'seasons', '*'))):
        yr = int(os.path.basename(sd))
        S = {'entrants': y(os.path.join(sd, 'entrants.yml')) or [],
             'ds': y(os.path.join(sd, 'driver-standings.yml')) or [],
             'cs': y(os.path.join(sd, 'constructor-standings.yml')) or [],
             'races': []}
        for rd in sorted(glob.glob(os.path.join(sd, 'races', '*'))):
            R = y(os.path.join(rd, 'race.yml'))
            R['results'] = y(os.path.join(rd, 'race-results.yml'))
            R['grid'] = y(os.path.join(rd, 'starting-grid-positions.yml'))
            R['quali'] = y(os.path.join(rd, 'qualifying-results.yml'))
            R['sprint'] = y(os.path.join(rd, 'sprint-race-results.yml'))
            S['races'].append(R)
        S['races'].sort(key=lambda r: r['round'])
        seasons[yr] = S
    D['seasons'] = seasons
    if use_cache:
        with open(cache, 'wb') as f:
            pickle.dump(D, f)
    return D


def driver_name(D, did):
    n = D['drivers'][did]['name']
    if n == 'Ryō Hirakawa':
        n = 'Ryo Hirakawa'
    return n


CONSTRUCTOR_RENAME = {'lotus-f1': 'Lotus F1', 'ats-wheels': 'ATS Wheels'}


def constructor_name(D, cid):
    return CONSTRUCTOR_RENAME.get(cid) or D['constructors'][cid]['name']


def country_name(D, cid):
    return D['countries'][cid]['name']


def started(r):
    return r.get('position') not in NONSTART


def season_complete(S):
    return bool(S['races']) and all(R['results'] for R in S['races'])


def held_races(S):
    return [R for R in S['races'] if R['results']]


def champions(D, data):
    """{year: (driverId or None, constructorId or None, constructorEngineMfr or None)} for decided titles.
    A title counts when the season is complete. Manual override: in the v2026.19.0 build Antonelli was
    credited as 2026 drivers' champion (clinched in Mexico, round 19)."""
    out = {}
    for yr, S in D['seasons'].items():
        dch = cch = ceng = None
        if season_complete(S):
            for s in S['ds']:
                if s.get('position') == 1:
                    dch = s['driverId']; break
            if yr >= 1958:
                for s in S['cs']:
                    if s.get('position') == 1:
                        cch = s['constructorId']; ceng = s.get('engineManufacturerId'); break
        elif yr == 2026 and len(held_races(S)) == 19:
            dch = 'kimi-antonelli'
        out[yr] = (dch, cch, ceng)
    return out


def dump(obj, path):
    import json
    with open(path, 'w', encoding='utf-8') as f:
        json.dump(obj, f, ensure_ascii=False, separators=(',', ':'))


def pole_row(yr, R):
    """Pole sitter row: starting-grid P1, except for 2022+ sprint-race weekends where the
    pole is the (Friday) qualifying P1 (e.g. Magnussen, Brazil 2022)."""
    rows = R['grid'] or []
    if yr >= 2022 and R.get('qualifyingFormat') == 'SPRINT_RACE':
        rows = R['quali'] or []
    for g in rows:
        if g.get('position') == 1:
            return g
    return None


def parse_rounds(s):
    """'1-3,5' -> [1,2,3,5]; int -> [int]; None/'' -> []"""
    if s is None or s == '':
        return []
    if isinstance(s, int):
        return [s]
    out = []
    for part in str(s).split(','):
        part = part.strip()
        if '-' in part:
            a, b = part.split('-')
            out.extend(range(int(a), int(b) + 1))
        elif part:
            out.append(int(part))
    return out


def _lst(e, single, plural, sub):
    if e.get(single) is not None:
        return [e[single]]
    return [x[sub] for x in (e.get(plural) or [])]


def entries(S):
    """Expand a season's entrants.yml into flat entries (one per entrant x constructor block)."""
    out = []
    for i, ent in enumerate(S['entrants']):
        blocks = ent['constructors'] if 'constructors' in ent else [ent]
        for j, b in enumerate(blocks):
            if 'drivers' in b:
                drv = [(d['driverId'], parse_rounds(d.get('rounds')), bool(d.get('testDriver'))) for d in b['drivers'] or []]
            elif 'driverId' in b:
                drv = [(b['driverId'], parse_rounds(b.get('rounds')), bool(b.get('testDriver')))]
            else:
                drv = []
            out.append(dict(entrantId=ent['entrantId'], idx=(i, j), constructorId=b['constructorId'],
                            engineManufacturerId=b['engineManufacturerId'],
                            chassis=_lst(b, 'chassisId', 'chassis', 'chassisId'),
                            engines=_lst(b, 'engineId', 'engines', 'engineId'),
                            tyres=_lst(b, 'tyreManufacturerId', 'tyreManufacturers', 'tyreManufacturerId'),
                            drivers=drv))
    return out
