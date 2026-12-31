# Budapest in 3D: notes for Claude Code

A Godot 4.8 project. Git holds code and hand-made models; `data/`, `city/` and the `.res` files are built. Sources lie **beside** the repository in `../budapest_source` (scripts expect exactly that place).

Questions about the data itself (trees, map, roofs, crops): `DATA.md`.

## "Build the city"
1. Check: `python3 --version` (3.12 or newer), Godot 4.8, Blender 5.1, 15 GB free (`df -h .`). Do not install programs without asking. If they are not where `rebuild.py` looks, set `GODOT` and `BLENDER` to the programs' paths. Two of the stages open a Godot window: a machine without a screen cannot build it.
2. `ls ..`: a `budapest_source` that is not from this project must not be overwritten; ask.
3. `python3 tools/budapest/setup.py`. It says that BKK's timetable has BKK's own terms: pass that on to the user. `--no-timetable` leaves it out.
4. `../budapest_source/venv/bin/python tools/budapest/rebuild.py --core` first, then the same without `--core`. Run it in the background; it prints one line per stage. The stages up to `models` take about 20 minutes on a 10-core Mac (`ground` alone 12, silent meanwhile) and were tested from an empty folder; `sights` and everything after it were not. If one stops, read its log, look for a file that only a later step writes, and mend the order in `rebuild.py`.
5. Check, below. Then `godot --path .` for the user.

Both scripts go on after a stop. `--list` shows the stages, `--from <stage>` repeats from one. Full output: `data/rebuild/<stage>.log`.

| Stage | Makes | Good when |
|---|---|---|
| maps | `../budapest_source/city/osm/*.json` from the map file | `b.json` is about 150 MB |
| ground | streets, bridges, heights, estimated storeys; two rounds, as they need each other | `data/city_height.npz`, `fly.json` over 1 MB |
| pictures | textures, clouds | `data/tex`, `assets/budapest/sky_high.res` |
| models | `tools/budapest/models/*.npz`, `assets/budapest/blender.bin` | no "not made" |
| sights | photographs on famous sights | those that failed are named and keep plain walls: no fault |
| timetable | `../budapest_source/gtfs/day.pkl` | a date, or "no timetable" |
| core | `city/core` | `up to date` when `build.py` runs again |
| outer | 147 blocks, `city/+*` | "147 of 147 blocks" |
| last | traffic and lamps of all blocks | `city/traffic.json` |

## Checking (`P=../budapest_source/venv/bin/python`)
- `$P tools/budapest/check.py`, `$P tools/budapest/check_blocks.py`: faults against stored numbers. Your own estimates of storeys differ a little from the author's, so small rises are normal; many more sunk or floating things are not.
- `godot --path . -s scripts/budapest/load_test.gd`: the exit code is the number of broken files.
- `godot --path . -s scripts/budapest/shots.gd -- test air_parliament quick`: a picture in `shots/test`. Look at it.

## Changing something
- `$P tools/budapest/build.py` rebuilds the core, `$P tools/budapest/blocks.py --bake` the rest; both only what a change touches. `--list` and `--why` say what and why. Never edit files in `data/` or `city/`.
- The head of each script says what is mapped, measured, guessed. Keep that honest.
- Places: x metres east, z metres south of 47.4975 N 19.0550 E, y up (0 is the Danube, 97 m above the sea). `blocks.proj(lat, lon)`.
- A house of its own: `tools/blender/facade.py` and `tools/blender/measures/`, placed by `tools/budapest/fronts/<map id>.json` and `front.py`. Photographs on models: `tools/hybrid/README.md`.
- Another map snapshot: put a newer `.osm.pbf` into `../budapest_source/city` and use `rebuild.py --from maps`. Hand-made places go by building numbers of the old map and may be lost.

## Do not
- commit `data/`, `city/`, `../budapest_source`, `day.pkl`, `traffic.json` or `signs.png` of `city/`, or photographs
- add material without a licence that allows changing and commercial use; write the source into `DATA_LICENSES.md`
- take shop names, logos or portraits from photographs

## Known
- "input missing" from `build.py`: `setup.py` or an earlier stage did not finish.
- `only ... GB free on the disk`: `data/.memo` may be deleted at any time.
- A failed download: run `setup.py` again; finished files stay.
- Godot returns 0 even after a script error: read the log.
