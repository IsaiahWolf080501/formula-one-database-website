import json, sys
a = json.load(open(sys.argv[1])); b = json.load(open(sys.argv[2]))
print('identical' if json.dumps(a, ensure_ascii=False) == json.dumps(b, ensure_ascii=False) else 'DIFF', len(a), len(b))
if isinstance(a, list):
    ka = {json.dumps(x[0], ensure_ascii=False): x for x in a}; kb = {json.dumps(x[0], ensure_ascii=False): x for x in b}
    print('only orig', [k for k in ka if k not in kb][:20]); print('only new', [k for k in kb if k not in ka][:20])
    n = 0
    for k in ka:
        if k in kb and ka[k] != kb[k]:
            n += 1
            if n <= 15:
                print(k, [(i, ka[k][i], kb[k][i]) for i in range(len(ka[k])) if ka[k][i] != kb[k][i]])
    print('rowdiffs', n)
    print('order same', [x[0] for x in a] == [x[0] for x in b])
else:
    print('only orig', [(k, a[k]) for k in a if k not in b][:20]); print('only new', [(k, b[k]) for k in b if k not in a][:20])
    print('valdiff', [(k, a[k], b[k]) for k in a if k in b and a[k] != b[k]][:20]); print('order same', list(a) == list(b))
