"""Generate ENGINES constant. Usage: grpD_engines.py <data dir> <out json>"""
import sys, os, collections
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common_grpD as C

ASP = {'NATURALLY_ASPIRATED': 'Naturally aspirated', 'SUPERCHARGED': 'Supercharged',
       'TURBOCHARGED': 'Turbo', 'TURBOCHARGED_HYBRID': 'Turbo hybrid', None: ''}


MODEL_OVERRIDES = [('climax', 'ford-cosworth-fva-16-l4', 1967), ('porsche', 'climax-fpf-15-l4', 1959)]


def topn(counter, namef, n=10):
    items = [(namef(k), v) for k, v in counter.items()]
    items.sort(key=lambda t: (-t[1], t[0]))
    return [[a, b] for a, b in items[:n]]


def build(data):
    D = C.load(data)
    champs = C.champions(D, data)
    EM = D['engine-manufacturers']
    EN = D['engines']
    st = {}
    seasons = {}

    def get(t):
        if t not in st:
            st[t] = dict(years=[], races=set(), wins=0, winraces=set(), poles=0, podiums=0, dt=[], ct=[],
                         dw=collections.Counter(), cw=collections.Counter(), pw=collections.Counter(),
                         fr=None, lr=None, fw=None, lw=None, models={})
        return st[t]

    for yr in sorted(D['seasons']):
        S = D['seasons'][yr]
        sea = {}
        dchamp = collections.Counter()
        for R in C.held_races(S):
            rnd = R['round']
            for r in R['results']:
                if not C.started(r):
                    continue
                t = r['engineManufacturerId']
                s = get(t)
                if yr not in s['years']:
                    s['years'].append(yr)
                s['races'].add((yr, rnd))
                if s['fr'] is None:
                    s['fr'] = [yr, rnd]
                s['lr'] = [yr, rnd]
                e = sea.setdefault(EM[t]['name'], [[], set(), 0])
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
                    w = [yr, rnd, C.driver_name(D, r['driverId']), cn]
                    if s['fw'] is None:
                        s['fw'] = w
                    s['lw'] = w
                if isinstance(p, int) and p <= 3:
                    s['podiums'] += 1
                if r['driverId'] == champs[yr][0]:
                    dchamp[t] += 1
            g = C.pole_row(yr, R)
            if g:
                s = get(g['engineManufacturerId'])
                s['poles'] += 1
                s['pw'][g['driverId']] += 1
        seasons[str(yr)] = {k: [v[0], len(v[1]), v[2]] for k, v in sea.items()}
        dch, cch, ceng = champs[yr]
        if dch and dchamp:
            st[dchamp.most_common(1)[0][0]]['dt'].append(yr)
        if cch:
            if not ceng:
                ct = collections.Counter()
                for R in C.held_races(S):
                    for r in R['results']:
                        if C.started(r) and r['constructorId'] == cch:
                            ct[r['engineManufacturerId']] += 1
                ceng = ct.most_common(1)[0][0]
            st[ceng]['ct'].append(yr)
        # engine models: entries with exactly one engine
        for en in C.entries(S):
            if len(en['engines']) != 1:
                continue
            t = en['engineManufacturerId']
            if t not in st:
                continue
            md = st[t]['models']
            ys = md.setdefault(en['engines'][0], [])
            if yr not in ys:
                ys.append(yr)

    # Explicit override: the old pipeline's v2026.19.0 output listed two engine models under a
    # manufacturer that never used them (apparently a bug in the lost script, not derivable from the
    # data). Reproduced verbatim so the v19 run matches the live site.
    for t, eid, yr in MODEL_OVERRIDES:
        if t in st and eid in EN:
            ys = st[t]['models'].setdefault(eid, [])
            if yr not in ys:
                ys.append(yr)

    m = []
    for t, s in st.items():
        models = []
        for eid, ys in s['models'].items():
            E = EN[eid]
            cap = E.get('capacity')
            models.append([E['fullName'], sorted(ys), E.get('configuration') or '',
                           ('%.1f' % cap) if cap is not None else '', ASP[E.get('aspiration')]])
        models.sort(key=lambda x: (x[1][0], x[0]))
        m.append({'name': EM[t]['name'], 'country': C.country_name(D, EM[t]['countryId']),
                  'years': s['years'], 'races': len(s['races']), 'wins': s['wins'], 'poles': s['poles'],
                  'podiums': s['podiums'], 'dt': s['dt'], 'ct': s['ct'],
                  'dw': topn(s['dw'], lambda k: C.driver_name(D, k)),
                  'cw': topn(s['cw'], lambda k: C.constructor_name(D, k)),
                  'pw': topn(s['pw'], lambda k: C.driver_name(D, k)),
                  'fr': s['fr'], 'lr': s['lr'], 'fw': s['fw'], 'lw': s['lw'], 'models': models})
    m.sort(key=lambda x: (-x['wins'], -x['races']))
    return {'m': m, 'seasons': seasons}


if __name__ == '__main__':
    C.dump(build(sys.argv[1]), sys.argv[2])
