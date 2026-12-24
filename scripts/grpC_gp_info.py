"""GP_INFO = {fullName: [name, shortName, countryName]} in grands-prix file order."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common_grpC import DB, dump

def build(data_dir):
    db = DB(data_dir)
    return {g['fullName']: [g['name'], g['shortName'], db.country_name(g.get('countryId'))]
            for g in db.grands_prix().values()}

if __name__ == '__main__':
    dump(build(sys.argv[1]), sys.argv[2])
