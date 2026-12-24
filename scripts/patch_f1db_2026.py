"""Local fix applied to the F1DB checkout before building.
F1DB lists Ryo Hirakawa as a test driver at the 2026 Mexico City GP (round 19) although he raced
there in place of Esteban Ocon. This makes Ocon rounds 1-18 and Hirakawa a race driver in round 19.
Usage: python3 scripts/patch_f1db_2026.py <f1db>/src/data"""
import sys
p = sys.argv[1] + '/seasons/2026/entrants.yml'
s = open(p).read()
a = "    - driverId: esteban-ocon\n      rounds: 1-19\n"
b = "    - driverId: ryo-hirakawa\n      rounds: 19\n      testDriver: true\n"
if a not in s and b not in s:
    print('already patched (or F1DB fixed it upstream)'); sys.exit()
assert a in s and b in s, 'unexpected entrants.yml layout'
s = s.replace(a, "    - driverId: esteban-ocon\n      rounds: 1-18\n").replace(b, "    - driverId: ryo-hirakawa\n      rounds: 19\n")
open(p, 'w').write(s); print('patched', p)
