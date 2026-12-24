"""Shared helpers for grpC generators (SEASONS_DATA, GRIDS, GP_INFO)."""
import os, json, yaml
from functools import lru_cache

Loader = getattr(yaml, 'CSafeLoader', yaml.SafeLoader)

DRIVER_RENAMES = {"Ryō Hirakawa": "Ryo Hirakawa"}
CONSTRUCTOR_RENAMES = {"lotus-f1": "Lotus F1", "ats-wheels": "ATS Wheels"}


def load(path):
    with open(path, encoding='utf-8') as f:
        return yaml.load(f, Loader=Loader)


class DB:
    def __init__(self, data_dir):
        self.dir = data_dir
        self._cache = {}

    def _entity(self, kind):
        if kind not in self._cache:
            d = {}
            p = os.path.join(self.dir, kind)
            for fn in sorted(os.listdir(p)):
                if fn.endswith('.yml'):
                    o = load(os.path.join(p, fn))
                    d[o['id']] = o
            self._cache[kind] = d
        return self._cache[kind]

    def drivers(self): return self._entity('drivers')
    def constructors(self): return self._entity('constructors')
    def circuits(self): return self._entity('circuits')
    def grands_prix(self): return self._entity('grands-prix')
    def countries(self): return self._entity('countries')
    def engine_manufacturers(self): return self._entity('engine-manufacturers')

    def driver_name(self, did):
        n = self.drivers()[did]['name']
        return DRIVER_RENAMES.get(n, n)

    def constructor_name(self, cid):
        return CONSTRUCTOR_RENAMES.get(cid, self.constructors()[cid]['name'])

    def engine_name(self, eid):
        return self.engine_manufacturers()[eid]['name']

    def country_name(self, cid):
        return self.countries()[cid]['name'] if cid else ""

    def years(self):
        return sorted(int(y) for y in os.listdir(os.path.join(self.dir, 'seasons')) if y.isdigit())

    def season_file(self, year, name):
        p = os.path.join(self.dir, 'seasons', str(year), name)
        return load(p) if os.path.exists(p) else None

    def races(self, year):
        """List of dicts: race.yml content + '_dir' + lazily loaded files via race_file()."""
        key = ('races', year)
        if key not in self._cache:
            base = os.path.join(self.dir, 'seasons', str(year), 'races')
            out = []
            for rd in sorted(os.listdir(base)):
                r = load(os.path.join(base, rd, 'race.yml'))
                r['_dir'] = os.path.join(base, rd)
                out.append(r)
            out.sort(key=lambda r: r['round'])
            self._cache[key] = out
        return self._cache[key]

    def race_file(self, race, name):
        key = ('rf', race['_dir'], name)
        if key not in self._cache:
            p = os.path.join(race['_dir'], name)
            self._cache[key] = (load(p) or []) if os.path.exists(p) else None
        return self._cache[key]


def dump(obj, path):
    with open(path, 'w', encoding='utf-8') as f:
        json.dump(obj, f, ensure_ascii=False, separators=(',', ':'))
