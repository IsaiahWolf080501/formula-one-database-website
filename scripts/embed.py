"""Embed regenerated data constants into index.html.
Usage: python3 scripts/embed.py <build dir with NAME.json files>"""
import json, os, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BUILD = sys.argv[1] if len(sys.argv) > 1 else os.path.join(ROOT, 'build')
p = os.path.join(ROOT, 'index.html')
lines = open(p, encoding='utf-8').read().split('\n')
NAMES = ['DRIVERS','CIRC_INFO','SEASONS_DATA','ALLP','STANDINGS','CONSTRUCTORS','GRIDS','GP_INFO',
         'TYRES','ENGINES','CHASSIS_DATA','POINTS_PROG','FULL_NAMES']
for n in NAMES:
    new = json.dumps(json.load(open(os.path.join(BUILD, n + '.json'), encoding='utf-8')),
                     ensure_ascii=False, separators=(',', ':'))
    hits = [i for i, l in enumerate(lines) if l.startswith(f'const {n} = ')]
    assert len(hits) == 1, n
    i = hits[0]; pre = f'const {n} = '; body = lines[i][len(pre):]
    _, end = json.JSONDecoder().raw_decode(body)
    lines[i] = pre + new + body[end:]
    print(n, 'changed' if body[:end] != new else 'same')
open(p, 'w', encoding='utf-8').write('\n'.join(lines))
