# Budapest in 3D

![The Parliament from the Danube](images/parl_river.jpg)

All 23 districts of Budapest for Godot 4.8, built by Python and Blender scripts from OpenStreetMap: walk, ride a scooter or fly, by day and night, in every season, with traffic.
This repository is the recipe, not the finished city: a few commands build it on your computer.

| | |
|---|---|
| ![Fisherman's Bastion](images/castle_bastion.jpg) | ![Liberty Bridge at night](images/night_liberty.jpg) |
| ![Pest from the air](images/air_high_pest.jpg) | ![Vajdahunyad castle](images/park_castle_lake.jpg) |
| ![Andrássy út](images/eye_andrassy.jpg) | ![The Chain Bridge in the mist](images/wx_river_bridge.jpg) |

**[67 pictures in the gallery](GALLERY.md)**

## Build it
You need macOS (tested on Apple silicon; Linux should work but is untested), about 15 GB of free disk space, 16 GB of memory, a screen, and
[Godot 4.8](https://godotengine.org), [Blender 5.1](https://www.blender.org) and Python 3.12.

**With Claude Code:** clone the repository, run `claude` in it and say *build the city*. `CLAUDE.md` tells it how.

**By hand:** keep the repository in a folder of its own, because the sources are put beside it, in `../budapest_source`.
```
python3 tools/budapest/setup.py                                      # fetches the sources, about 500 MB
../budapest_source/venv/bin/python tools/budapest/rebuild.py         # everything; --core for the inner city only
godot --path .
```
Both go on where they stopped when they are run again.

**State of testing:** the steps up to the models (setup, map, ground, textures, Blender models) were run from an empty folder on a Mac with an M-series chip, 10 cores and 16 GB: about half a minute to fetch, then some 20 minutes. The later stages (photographs, timetable, the city itself) come from the project where they work every day, but were **not** tried from an empty folder. Expect a small stumble there, and please report it.

## Keys
V walk or fly, R scooter, F find a street or place, WASD and mouse, Shift faster, Q/E down and up, 1-9 landmarks, X XII district, N day or night, B season, C weather, arrow keys time and date, T time-lapse, M traffic, G quality, P photo mode, Tab map, O names, H hide text.

## What is true and what is not
- **Mapped:** outlines, streets, tracks, trees in parks, shops, street furniture, house numbers, and the storeys of one building in eleven. Where the map is wrong, so is the city.
- **Measured:** the ground (30 m grid, finer in the centre), 4.1 million trees, colours of large roofs.
- **Estimated:** storeys, ages and roof shapes that nobody mapped, learned from their mapped neighbours. Do not use heights for planning.
- **Modelled by hand after photographs:** the famous sights and some 300 other houses.
- **Invented:** most windows, colours and gardens, people, cars, lane lines, intervals of trains, the courses of boats.

Not fit for navigation, surveying or safety.

## Use the data without Godot
Trees, map, roof colours and crops are in the [release](https://github.com/kukasaut0/budapest-godot/releases). **[DATA.md](DATA.md) explains every file, column and unit**, with short examples.

## Licence
Code: MIT. Map data © OpenStreetMap contributors, ODbL. Models, pictures and other data: [DATA_LICENSES.md](DATA_LICENSES.md). Read it before you share a built city.
