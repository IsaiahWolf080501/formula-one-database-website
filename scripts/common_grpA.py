"""Shared helpers for group A generators (DRIVERS, FULL_NAMES, CONSTRUCTORS)."""
import os, json, yaml, pickle, hashlib

L = getattr(yaml, "CSafeLoader", yaml.SafeLoader)


def load(path):
    if not os.path.exists(path):
        return None
    with open(path, encoding='utf-8') as f:
        return yaml.load(f, Loader=L)


def load_dir(d):
    out = {}
    for fn in sorted(os.listdir(d)):
        if fn.endswith('.yml'):
            x = load(os.path.join(d, fn))
            out[x['id']] = x
    return out


DRIVER_RENAMES = {'Ryō Hirakawa': 'Ryo Hirakawa'}
CONSTRUCTOR_RENAMES = {'lotus-f1': 'Lotus F1', 'ats-wheels': 'ATS Wheels'}
NON_STARTS = {'DNQ', 'DNPQ', 'DNS', 'DNP'}

# In the v2026.19.0 build Antonelli was credited manually as 2026 champion (clinched in Mexico,
# season not finished). Applied only while the season is incomplete.
MANUAL_DRIVER_CHAMPIONS = {2026: 'kimi-antonelli'}


def open_db(data):
    """Load (with a pickle cache in scratchpad/cache_grpA, keyed by the data dir path)."""
    data = os.path.abspath(data)
    cdir = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'cache_grpA')
    cp = os.path.join(cdir, hashlib.md5(data.encode()).hexdigest() + '.pkl')
    if os.path.exists(cp):
        with open(cp, 'rb') as f:
            return pickle.load(f)
    db = F1DB(data)
    try:
        os.makedirs(cdir, exist_ok=True)
        with open(cp, 'wb') as f:
            pickle.dump(db, f)
    except OSError:
        pass
    return db


class F1DB:
    def __init__(self, data):
        self.data = data
        self.drivers = load_dir(os.path.join(data, 'drivers'))
        self.constructors = load_dir(os.path.join(data, 'constructors'))
        self.countries = load_dir(os.path.join(data, 'countries'))
        self.engine_manufacturers = load_dir(os.path.join(data, 'engine-manufacturers'))
        self.races = []  # list of dicts: year, round, slug, race, results, quali, grid
        self.seasons = {}
        sd = os.path.join(data, 'seasons')
        for y in sorted(os.listdir(sd), key=int):
            year = int(y)
            rd = os.path.join(sd, y, 'races')
            rounds = []
            for slug in sorted(os.listdir(rd)):
                p = os.path.join(rd, slug)
                r = dict(year=year, slug=slug, race=load(os.path.join(p, 'race.yml')),
                         results=load(os.path.join(p, 'race-results.yml')),
                         quali=load(os.path.join(p, 'qualifying-results.yml')),
                         grid=load(os.path.join(p, 'starting-grid-positions.yml')))
                r['round'] = r['race']['round']
                rounds.append(r)
            rounds.sort(key=lambda r: r['round'])
            self.races.extend(rounds)
            self.seasons[year] = dict(
                rounds=rounds,
                complete=all(r['results'] is not None for r in rounds),
                driver_standings=load(os.path.join(sd, y, 'driver-standings.yml')) or [],
                constructor_standings=load(os.path.join(sd, y, 'constructor-standings.yml')) or [],
            )

    def driver_name(self, did):
        n = self.drivers[did]['name']
        return DRIVER_RENAMES.get(n, n)

    def constructor_name(self, cid):
        return CONSTRUCTOR_RENAMES.get(cid, self.constructors[cid]['name'])

    def country_name(self, cid):
        return self.countries[cid]['name'] if cid else None

    def engine_name(self, eid):
        return self.engine_manufacturers[eid]['name']

    def driver_champions(self, manual=True):
        """{year: driverId} of World Drivers' Champions (complete seasons from final standings;
        manual=True adds MANUAL_DRIVER_CHAMPIONS for still-incomplete seasons)."""
        out = {}
        for y, s in self.seasons.items():
            if s['complete'] and s['driver_standings']:
                st = [x for x in s['driver_standings'] if x['position'] == 1]
                out[y] = st[0]['driverId']
            elif manual and y in MANUAL_DRIVER_CHAMPIONS:
                out[y] = MANUAL_DRIVER_CHAMPIONS[y]
        return out

    def constructor_champions(self):
        out = {}
        for y, s in self.seasons.items():
            if s['complete'] and s['constructor_standings']:
                st = [x for x in s['constructor_standings'] if x['position'] == 1]
                out[y] = st[0]['constructorId']
        return out


def is_start(res):
    return str(res['position']) not in NON_STARTS


def dump(obj, path):
    with open(path, 'w', encoding='utf-8') as f:
        json.dump(obj, f, ensure_ascii=False, separators=(',', ':'))


def pole_entries(r):
    """Pole sitter entries of a race: starting-grid P1, except 2022 sprint weekends, where the
    pole was officially credited to the fastest qualifier (sprint set the grid)."""
    src = r['grid']
    if r['year'] == 2022 and r['race'].get('sprintRaceLaps'):
        src = r['quali']
    return [x for x in src or [] if x['position'] == 1]
