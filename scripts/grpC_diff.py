import json, sys
a = json.load(open(sys.argv[1])); b = json.load(open(sys.argv[2]))
n = [0]
def diff(x, y, path):
    if n[0] > int(sys.argv[3] if len(sys.argv) > 3 else 40): return
    if type(x) != type(y):
        n[0] += 1; print(path, 'TYPE', repr(x)[:200], '|', repr(y)[:200]); return
    if isinstance(x, dict):
        if list(x) != list(y):
            ks = set(x) ^ set(y)
            n[0] += 1; print(path, 'KEYS', sorted(ks)[:20] if ks else 'order differs')
        for k in x:
            if k in y: diff(x[k], y[k], path + '/' + str(k))
    elif isinstance(x, list):
        if len(x) != len(y):
            n[0] += 1; print(path, 'LEN', len(x), len(y), json.dumps(x, ensure_ascii=False)[:300], '|', json.dumps(y, ensure_ascii=False)[:300]); return
        for i, (p, q) in enumerate(zip(x, y)): diff(p, q, path + '/' + str(i))
    elif x != y:
        n[0] += 1; print(path, repr(x), '|', repr(y))
diff(a, b, '')
print('diffs:', n[0])
