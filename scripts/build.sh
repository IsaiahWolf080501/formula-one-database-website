#!/usr/bin/env bash
# Rebuild the site's data from an F1DB release.
# Usage: scripts/build.sh <path to f1db checkout>   (e.g. git clone --depth 1 --branch v2026.23.0 https://github.com/f1db/f1db.git)
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
DATA="$(cd "$1" && pwd)/src/data"
OUT="$ROOT/build"; mkdir -p "$OUT"
PY="python3 -P"
$PY "$ROOT/scripts/patch_f1db_2026.py" "$DATA"
cd "$ROOT/scripts"
$PY grpA_DRIVERS.py       "$DATA" "$OUT/DRIVERS.json"
$PY grpA_FULL_NAMES.py    "$DATA" "$OUT/FULL_NAMES.json"
$PY grpA_CONSTRUCTORS.py  "$DATA" "$OUT/CONSTRUCTORS.json"
$PY grpB_ALLP.py          "$DATA" "$OUT/ALLP.json"
$PY grpB_STANDINGS.py     "$DATA" "$OUT/STANDINGS.json"
$PY grpB_POINTS_PROG.py   "$DATA" "$OUT/POINTS_PROG.json"
$PY grpC_seasons_data.py  "$DATA" "$OUT/SEASONS_DATA.json"
$PY grpC_grids.py         "$DATA" "$OUT/GRIDS.json"
$PY grpC_gp_info.py       "$DATA" "$OUT/GP_INFO.json"
$PY grpD_tyres.py         "$DATA" "$OUT/TYRES.json"
$PY grpD_engines.py       "$DATA" "$OUT/ENGINES.json"
$PY grpD_chassis.py       "$DATA" "$OUT/CHASSIS_DATA.json"
$PY gen_CIRC_INFO.py      "$DATA" "$OUT/CIRC_INFO.json"
$PY "$ROOT/scripts/embed.py" "$OUT"
