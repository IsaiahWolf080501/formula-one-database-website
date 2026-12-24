"""SEASONS_DATA = {gp:[fullName], circ:[[fullName, placeName, country]], drv:[name], con:[name],
                 seasons:{year:[[round, date, gpIdx, circIdx, [winnerDrvIdx], [winnerConIdx], poleDrvIdx]]}}

Lookup tables are filled in order of first appearance (chronological). Winners = race-results rows with
position 1 (shared drives give several); pole = starting grid P1 (qualifying P1 on 2022 sprint weekends; -1 if the race has no results yet).
"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common_grpC import DB, dump


class Index:
    def __init__(self):
        self.items, self.pos = [], {}

    def __call__(self, key, value):
        if key not in self.pos:
            self.pos[key] = len(self.items)
            self.items.append(value)
        return self.pos[key]


def build(data_dir):
    db = DB(data_dir)
    gp, circ, drv, con = Index(), Index(), Index(), Index()
    seasons = {}
    for year in db.years():
        rows = []
        for race in db.races(year):
            g = db.grands_prix()[race['grandPrixId']]
            c = db.circuits()[race['circuitId']]
            gi = gp(g['id'], g['fullName'])
            ci = circ(c['id'], [c['fullName'], c['placeName'], db.country_name(c['countryId'])])
            rr = db.race_file(race, 'race-results.yml') or []
            wd, wc = [], []
            for r in rr:
                if r['position'] == 1:
                    i = drv(r['driverId'], db.driver_name(r['driverId']))
                    if i not in wd:
                        wd.append(i)
                    j = con(r['constructorId'], db.constructor_name(r['constructorId']))
                    if j not in wc:
                        wc.append(j)
            wd.sort()  # shared drives: ascending driver index (as in the original)
            pole = -1
            # Pole = starting-grid P1 (grid penalties move it, 2021 sprint winners get it), except on 2022 sprint
            # weekends, where the sprint set the grid but pole went to the fastest qualifier (Sao Paulo: Magnussen).
            # From 2023 the sprint no longer sets the grid. This matches the original output.
            src = 'starting-grid-positions.yml'
            if year == 2022 and db.race_file(race, 'sprint-race-results.yml'):
                src = 'qualifying-results.yml'
            for r in db.race_file(race, src) or []:
                if r['position'] == 1:
                    pole = drv(r['driverId'], db.driver_name(r['driverId']))
                    break
            rows.append([race['round'], str(race['date']), gi, ci, wd, wc, pole])
        seasons[str(year)] = rows
    return {'gp': gp.items, 'circ': circ.items, 'drv': drv.items, 'con': con.items, 'seasons': seasons}


if __name__ == '__main__':
    dump(build(sys.argv[1]), sys.argv[2])
