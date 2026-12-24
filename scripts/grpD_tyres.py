"""Generate TYRES constant. Usage: grpD_tyres.py <data dir> <out json>"""
import sys, os, collections
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common_grpD as C


def topn(counter, D, namef, n=10):
    items = [(namef(k), v) for k, v in counter.items()]
    items.sort(key=lambda t: (-t[1], t[0]))
    return [[a, b] for a, b in items[:n]]


def build(data):
    D = C.load(data)
    champs = C.champions(D, data)
    TM = D['tyre-manufacturers']
    st = {}
    seasons = {}

    def get(t):
        if t not in st:
            st[t] = dict(years=[], races=set(), wins=0, poles=0, podiums=0, dt=[], ct=[],
                         dw=collections.Counter(), cw=collections.Counter(), pw=collections.Counter(),
                         fr=None, lr=None, fw=None, lw=None, winraces=set())
        return st[t]

    for yr in sorted(D['seasons']):
        S = D['seasons'][yr]
        sea = {}
        dchamp_t = collections.Counter()
        for R in C.held_races(S):
            rnd = R['round']
            for r in R['results']:
                if not C.started(r):
                    continue
                t = r['tyreManufacturerId']
                s = get(t)
                if yr not in s['years']:
                    s['years'].append(yr)
                s['races'].add((yr, rnd))
                if s['fr'] is None:
                    s['fr'] = [yr, rnd]
                s['lr'] = [yr, rnd]
                tn = TM[t]['name']
                e = sea.setdefault(tn, [[], set(), 0])
                cn = C.constructor_name(D, r['constructorId'])
                if cn not in e[0]:
                    e[0].append(cn)
                e[1].add(rnd)
                p = r.get('position')
                if p == 1:
                    if (yr, rnd) not in s['winraces']:
                        s['winraces'].add((yr, rnd)); s['wins'] += 1
                    e[2] += 1
                    s['dw'][r['driverId']] += 1
                    s['cw'][r['constructorId']] += 1
                    if s['fw'] is None:
                        s['fw'] = [yr, rnd, C.driver_name(D, r['driverId'])]
                    s['lw'] = [yr, rnd, C.driver_name(D, r['driverId'])]
                if isinstance(p, int) and p <= 3:
                    s['podiums'] += 1
                if r['driverId'] == champs[yr][0]:
                    dchamp_t[t] += 1
            g = C.pole_row(yr, R)
            if g:
                s = get(g['tyreManufacturerId'])
                s['poles'] += 1
                s['pw'][g['driverId']] += 1
        seasons[str(yr)] = {k: [v[0], len(v[1]), v[2]] for k, v in sea.items()}
        dch, cch, ceng = champs[yr]
        if dch and dchamp_t:
            st[dchamp_t.most_common(1)[0][0]]['dt'].append(yr)
        if cch:
            ct = collections.Counter()
            for R in C.held_races(S):
                for r in R['results']:
                    if C.started(r) and r['constructorId'] == cch:
                        ct[r['tyreManufacturerId']] += 1
            st[ct.most_common(1)[0][0]]['ct'].append(yr)

    m = []
    for t, s in st.items():
        m.append({'id': t, 'name': TM[t]['name'], 'country': C.country_name(D, TM[t]['countryId']),
                  'first': s['years'][0], 'last': s['years'][-1], 'years': s['years'],
                  'races': len(s['races']), 'wins': s['wins'], 'poles': s['poles'], 'podiums': s['podiums'],
                  'dt': s['dt'], 'ct': s['ct'],
                  'dw': topn(s['dw'], D, lambda k: C.driver_name(D, k)),
                  'cw': topn(s['cw'], D, lambda k: C.constructor_name(D, k)),
                  'pw': topn(s['pw'], D, lambda k: C.driver_name(D, k)),
                  'firstRace': s['fr'], 'lastRace': s['lr'], 'firstWin': s['fw'], 'lastWin': s['lw']})
    m.sort(key=lambda x: -x['wins'])
    return {'m': m, 'seasons': seasons}


if __name__ == '__main__':
    C.dump(build(sys.argv[1]), sys.argv[2])
