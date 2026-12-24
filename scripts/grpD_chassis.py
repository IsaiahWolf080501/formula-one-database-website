"""Generate CHASSIS_DATA constant. Usage: grpD_chassis.py <data dir> <out json>

[fullName, name, [[year, constructor, [engine mfrs], [[driver, starts]], [sharedWith], stats|null]]]
stats = [races, starts, wins, poles, podiums, best] or null when an entry listed several chassis
(per-race attribution impossible)."""
import sys, os, re, collections
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common_grpD as C


def raw_name(data, cid):
    # read the name verbatim: YAML would turn e.g. "010" into the int 8
    with open(os.path.join(data, 'chassis', cid + '.yml'), encoding='utf-8') as f:
        m = re.search(r'^name:\s*(.*?)\s*$', f.read(), re.M)
    return m.group(1)


def build(data):
    D = C.load(data)
    CH = D['chassis']
    EM = D['engine-manufacturers']
    per = collections.defaultdict(dict)  # chassisId -> year -> row
    for yr in sorted(D['seasons']):
        S = D['seasons'][yr]
        races = C.held_races(S)
        E = C.entries(S)
        for cid in sorted({c for en in E for c in en['chassis']}):
            ens = [en for en in E if cid in en['chassis']]
            # Starts are counted per entry x driver x listed round (as the old pipeline did): a driver
            # listed by several entrants for the same round is counted once per entrant.
            byround = {R['round']: R for R in races}
            rows = []
            starts = collections.Counter()
            order = []
            for en in ens:
                for did, rounds, test in en['drivers']:
                    if test:  # testDriver lines are ignored (even if F1DB gives them rounds)
                        continue
                    if did not in order:
                        order.append(did)
                    for rnd in rounds:
                        R = byround.get(rnd)
                        if not R:
                            continue
                        rr = [r for r in R['results'] if r['driverId'] == did and C.started(r)
                              and r['constructorId'] == en['constructorId']]
                        if rr:
                            starts[did] += 1
                            rows.append((R, rr))
            if not rows:
                continue
            drivers = [[C.driver_name(D, d), starts[d]] for d in order if starts[d] > 0]
            drivers.sort(key=lambda x: -x[1])
            shared = sorted({CH[c]['fullName'] for en in ens for c in en['chassis'] if c != cid})
            engines = sorted({EM[en['engineManufacturerId']]['name'] for en in ens})
            cons = C.constructor_name(D, ens[0]['constructorId'])
            if any(len(en['chassis']) > 1 for en in ens):
                stats = None
            else:
                rset = {R['round'] for R, rr in rows}
                pos = [r['position'] for R, rr in rows for r in rr if isinstance(r['position'], int)]
                poles = 0
                for R, rr in rows:
                    g = C.pole_row(yr, R)
                    if g and g['driverId'] == rr[0]['driverId']:
                        poles += 1
                stats = [len(rset), sum(starts.values()), sum(1 for p in pos if p == 1), poles,
                         sum(1 for p in pos if p <= 3), min(pos) if pos else None]
            per[cid][yr] = [yr, cons, engines, drivers, shared, stats]
    out = []
    for cid, ys in per.items():
        out.append([CH[cid]['fullName'], raw_name(data, cid), [ys[y] for y in sorted(ys)]])
    out.sort(key=lambda c: (c[2][0][0], c[0]))
    return out


if __name__ == '__main__':
    C.dump(build(sys.argv[1]), sys.argv[2])
