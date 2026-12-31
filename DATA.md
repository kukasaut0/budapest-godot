# Making sense of the data

Three archives are attached to the [release](https://github.com/kukasaut0/budapest-godot/releases). They can be used without Godot and without building anything. Licences: `LICENSE_*.txt` in each archive and [DATA_LICENSES.md](DATA_LICENSES.md).

| Archive | What is in it | Good for |
|---|---|---|
| `trees.tar.xz` | 4.1 million trees and 3 million bushes | shade, greenery, maps |
| `osm-snapshot.tar.xz` | OpenStreetMap of Budapest, 19 December 2026 | buildings, streets, shops, everything mapped |
| `satellite.tar.xz` | colours of 12,117 large roofs, crops in the fields in 2026 | roofs, solar and heat studies, farming |

## Coordinates
Trees, bushes and crops use metres from one point, 47.4975 N 19.0550 E: **x grows to the east, z grows to the south** (so north is negative z).
```python
import math
M = math.pi/180*6378137                      # 111319.49 metres in a degree
def lonlat(x, z): return 19.055 + x/(M*math.cos(math.radians(47.4975))), 47.4975 - z/M
def xz(lon, lat): return (lon-19.055)*M*math.cos(math.radians(47.4975)), -(lat-47.4975)*M
```
This is a flat approximation, made for the game; do not measure land with it. The map files use ordinary longitude and latitude (WGS 84).

## Trees and bushes
`crowns.npy`: one row a tree, 32-bit numbers: `x, z, height, radius of the crown`, all in metres.
`bushes.npy`: one row a bush: `x, z, height`.
```python
import numpy as np
t = np.load('crowns.npy')                    # (4091115, 4)
x, z = xz(19.0445, 47.5269)                  # Margaret Island
near = t[np.hypot(t[:, 0]-x, t[:, 1]-z) < 200]
print(len(near), 'trees within 200 m, the tallest', near[:, 2].max(), 'm')
np.savetxt('near.csv', [(*lonlat(a, b), h, r) for a, b, h, r in near], '%.6f', ',', header='lon,lat,height,radius', comments='')
```
`near.csv` opens in QGIS (Layer > Add Delimited Text Layer), Excel or kepler.gl.

They were found by a program in a height map seen from space, not counted on the ground. Heights are whole metres and begin at 3 m. Trees standing close together may be one row, a wide crown may be two, and no kind of tree is given.

## The map
`city/budapest-2026-12-19.osm.pbf` is an ordinary OpenStreetMap file, without the names of the contributors. QGIS opens it directly; so do `osmium`, `ogr2ogr` and `pyosmium`:
```
osmium tags-filter budapest-2026-12-19.osm.pbf nwr/building -o buildings.osm.pbf
osmium export buildings.osm.pbf -o buildings.geojson
```
What the tags mean: [OpenStreetMap wiki](https://wiki.openstreetmap.org/wiki/Map_features). Useful ones: `building`, `building:levels`, `height`, `start_date`, `roof:shape`, `highway`, `shop`, `addr:*`. Only about 9 % of the buildings have storeys or a height.

`osm/*.json` are smaller answers of the Overpass API for the inner city and its surroundings, needed only to build the 3D city. The question behind each is in `tools/budapest/osm/<name>.q`. For any other purpose use the `.pbf`: it is whole and newer in places.

## Roof colours
`satroofs.json`: `{"<OpenStreetMap number of the building>": [red, green, blue, plants, points]}`
- red, green, blue: share of the light thrown back, times 1000 (300 is a light roof, 60 a dark one)
- plants: vegetation index times 100 (above about 30: a green roof, or trees over it)
- points: how many satellite points of 10 m were used; with fewer than 4 take care

The number is that of the way or relation in the map file, `https://www.openstreetmap.org/way/<number>`. Only roofs large enough for the satellite are there.

## Crops
`crops.npz`, a grid of 20 m; row `i`, column `j` lies at `x = x0 + j*step`, `z = z0 + i*step`.
- `p[k, i, j]`: how sure crop `k` is, 0 to 255, in the order fallow, wheat, barley, sunflower, maize, alfalfa, ploughed. All 0: not a field
- `light`: brightness against the average of that crop, in percent
```python
q = np.load('crops.npz'); kind = q['p'].argmax(0); field = q['p'].max(0) > 0
```
Read from the colours over the year and never checked in the fields.

## What the built city adds
Built files in `data/` (see [README](README.md)) are for the game, but two are useful elsewhere: `city_height.npz` (`h`, ground in metres above the Danube, a grid of 12.5 m from `x0, z0`; add 97 for metres above the sea) and `../budapest_source/city/osm/levels.json` (**estimated** storeys, `w<number>` for ways, `r<number>` for relations). An estimate is not a measurement.

## With Claude Code
Unpack an archive beside this file, start `claude` and ask in plain words, for example *"make a map of the tallest trees in district XII from crowns.npy"*. This page tells it what the columns mean.
