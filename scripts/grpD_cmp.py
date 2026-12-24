import json, sys
a = json.load(open(sys.argv[1])); b = json.load(open(sys.argv[2]))
n = [0]
def cmp(x, y, p):
    if n[0] > int(sys.argv[3] if len(sys.argv) > 3 else 40): return
    if type(x) != type(y):
        n[0] += 1; print(p, 'TYPE', json.dumps(x, ensure_ascii=False)[:300], '|', json.dumps(y, ensure_ascii=False)[:300]); return
    if isinstance(x, dict):
        if list(x) != list(y):
            n[0] += 1; print(p, 'KEYS', [k for k in x if k not in y][:10], [k for k in y if k not in x][:10], list(x)[:12], list(y)[:12])
        for k in x:
            if k in y: cmp(x[k], y[k], p + '.' + str(k))
    elif isinstance(x, list):
        if len(x) != len(y):
            n[0] += 1; print(p, 'LEN', len(x), len(y), json.dumps(x, ensure_ascii=False)[:400], '|', json.dumps(y, ensure_ascii=False)[:400]); return
        for i, (u, v) in enumerate(zip(x, y)): cmp(u, v, p + '[%d]' % i)
    elif x != y:
        n[0] += 1; print(p, json.dumps(x, ensure_ascii=False), '|', json.dumps(y, ensure_ascii=False))
cmp(a, b, '')
print('DIFFS', n[0], 'IDENTICAL' if a == b and json.dumps(a) == json.dumps(b) else '')
