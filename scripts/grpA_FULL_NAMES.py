"""FULL_NAMES: {racing name: full name} where they differ.
Usage: python3 -I grpA_FULL_NAMES.py <data dir> <output json>"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common_grpA import open_db, is_start, dump

# Rafael Câmara (2026 Haas test/reserve driver) was not in F1DB v2026.19.0; his full name was taken
# from Wikipedia and appended at the end. Kept as an override used only when F1DB lacks him.
OVERRIDES = {'Rafael Câmara': 'Rafael Chaves Câmara'}


def build(db):
    started = set()
    for r in db.races:
        for res in r['results'] or []:
            if is_start(res):
                started.add(res['driverId'])
    out = {}
    for did in sorted(started):  # F1DB id order
        d = db.drivers[did]
        n = db.driver_name(did)
        # compare with F1DB's own name (so 'Ryō Hirakawa' == fullName is not listed after the rename)
        if d.get('fullName') and d['fullName'] != d['name']:
            out[n] = d['fullName']
    for k, v in OVERRIDES.items():
        if k not in out:
            out[k] = v
    return out


if __name__ == '__main__':
    dump(build(open_db(sys.argv[1])), sys.argv[2])
