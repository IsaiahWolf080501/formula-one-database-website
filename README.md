# F1 Reference

A single-page Formula One database website: every season, race, driver, constructor, team principal,
circuit (with layout drawings), Grand Prix, chassis, engine, tyre and fuel supplier from 1950 to the
end of the 2026 season, plus championship points charts, an interactive world map and a history of
the rules.

The whole site is one file, `index.html`. Open it in a browser; it needs no server or build step.

## Data

- Race data comes from [F1DB](https://github.com/f1db/f1db) (CC BY 4.0). The current build uses
  release `v2026.23.0` (final 2026 results).
- Team principals and fuel partners come from Wikipedia; driver heights and weights from Wikidata (CC0);
  the world map from Natural Earth (public domain).
- Team logos are trademarks of their owners and are shown only to identify the teams.

The data is embedded in `index.html` as JavaScript constants. The Python scripts in `scripts/`
regenerate them from an F1DB checkout:

```bash
git clone --depth 1 --branch v2026.23.0 https://github.com/f1db/f1db.git f1db
pip install pyyaml
scripts/build.sh f1db
```

`build.sh` applies one local data fix (`scripts/patch_f1db_2026.py`: Ryo Hirakawa raced the 2026
Mexico City GP for Haas in place of Esteban Ocon), writes the generated JSON to `build/`, and embeds
it into `index.html` with `scripts/embed.py`. The `*_cmp.py` / `*_diff.py` scripts compare two
generated JSON files.

Hand-written content (season stories, the 2026 line-ups, rules history, fuel history and principal
biographies) lives directly in `index.html`.
