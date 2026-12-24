"""Shared helpers for grpB generators (ALLP, STANDINGS, POINTS_PROG)."""
import os, sys, glob, json
try:
    import yaml
    _L = yaml.CSafeLoader
except AttributeError:
    # python3 -I hides the user site-packages that has libyaml; try it explicitly
    _p = os.path.expanduser('~/.local/lib/python%d.%d/site-packages' % sys.version_info[:2])
    if os.path.isdir(_p):
        sys.path.insert(0, _p)
        for m in [k for k in sys.modules if k == 'yaml' or k.startswith('yaml.')]:
            del sys.modules[m]
        import yaml
    _L = getattr(yaml, 'CSafeLoader', yaml.SafeLoader)

DRIVER_RENAME = {'Ryō Hirakawa': 'Ryo Hirakawa'}
CONSTRUCTOR_RENAME = {'lotus-f1': 'Lotus F1', 'ats-wheels': 'ATS Wheels'}


def load(path):
    if not os.path.exists(path):
        return None
    with open(path, encoding='utf-8') as f:
        return yaml.load(f, Loader=_L)


def load_dir(d, sub):
    out = {}
    for f in sorted(glob.glob(os.path.join(d, sub, '*.yml'))):
        x = load(f)
        out[x['id']] = x
    return out


def driver_name(drv):
    return DRIVER_RENAME.get(drv['name'], drv['name'])


def constructor_name(con):
    return CONSTRUCTOR_RENAME.get(con['id'], con['name'])


def seasons(d):
    return sorted(int(x) for x in os.listdir(os.path.join(d, 'seasons')) if x.isdigit())


def races(d, year):
    """List of (round, racedir, race.yml dict) sorted by round."""
    out = []
    for rd in sorted(glob.glob(os.path.join(d, 'seasons', str(year), 'races', '*'))):
        r = load(os.path.join(rd, 'race.yml'))
        out.append((r['round'], rd, r))
    out.sort(key=lambda t: t[0])
    return out


def num(x):
    """Points: int when integral, else float."""
    if x is None:
        return 0
    if isinstance(x, float) and x.is_integer():
        return int(x)
    return x


def dump(obj, path):
    with open(path, 'w', encoding='utf-8') as f:
        json.dump(obj, f, ensure_ascii=False, separators=(',', ':'))
