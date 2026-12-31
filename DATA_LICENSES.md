# Data, models and pictures: who made them, and what you may do

The code is under the MIT licence (`LICENSE`). Everything below keeps its own licence.
**If you share a city built with this project, it is a work made from OpenStreetMap: keep the credit on the screen and pass on derived map data under the ODbL.**

## In the release files
| File | Source | Licence |
|---|---|---|
| `osm-snapshot.tar.xz` | Map data © OpenStreetMap contributors: BBBike extract of 19 December 2026 (account names removed) and answers of the Overpass API, December 2026 | [ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/), [copyright](https://www.openstreetmap.org/copyright) |
| `trees.tar.xz` | Trees and bushes found in *High Resolution Canopy Height Maps*, version 2, Meta and World Resources Institute, 2026 | [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/); changed: single plants instead of a height map |
| `satellite.tar.xz` | Colours of roofs and crops of 2026, for buildings and fields of OpenStreetMap. Contains modified Copernicus Sentinel data 2024-2026 | ODbL 1.0 |

## In this repository
| What | Source | Licence |
|---|---|---|
| `tools/budapest/{bridges,boats,rides,views,moves}.json`, building outlines and numbers in the scripts, `tools/budapest/models/*.npz` where they follow mapped outlines | derived from OpenStreetMap, © OpenStreetMap contributors | ODbL 1.0 for the map-derived data |
| `scripts/world/`, most of `assets/shaders/` | [godot-osm-city](https://github.com/808baul/godot-osm-city) | MIT (`third_party/godot-osm-city/LICENSE`) |
| `assets/budapest/cars.bin`, `cars_hu.json` | 20 car models, authors in `cars_credits.txt` | CC BY 4.0; changed: thinned, recoloured |
| `assets/budapest/scooter.glb` | "Vespa" by Jasmine Roberts, poly.pizza | CC BY 3.0 |
| `assets/budapest/people.bin` | MakeHuman community | CC0 |
| `assets/budapest/stars.bin` | Olaf Frohn, d3-celestial | BSD 3-Clause (`stars_LICENSE.txt`) |
| `tools/budapest/models/archangel.npz` | "Gabriel archangel (mesh)" by greypixel geometrics, [Sketchfab](https://sketchfab.com/3d-models/gabriel-archangel-mesh-4c46a504e5c24bf39e326367a22ce0ed) | CC BY 4.0; changed: thinned from 1,000,000 to 8,996 triangles, with one colour each |
| `images/` | pictures from the game by kukasaut0; some walls show Wikimedia Commons photographs (`tools/hybrid/photos.json`) | CC BY-SA 4.0; map data © OpenStreetMap contributors |

Car names and shapes may be trade marks of their makers; this project has no connection with them.

## Fetched by you while building
| What | Source | Licence |
|---|---|---|
| Ground of the city | Copernicus GLO-30. Produced using Copernicus WorldDEM-30 © DLR e.V. 2010-2014 and © Airbus Defence and Space GmbH 2014-2018, provided under COPERNICUS by the European Union and ESA; all rights reserved | free of charge, with this notice |
| Ground of the inner city | [Terrain Tiles on AWS](https://registry.opendata.aws/terrain-tiles/) (Mapzen/Tilezen) and its [source agencies](https://github.com/tilezen/joerd/blob/master/docs/attribution.md) | open, with credit |
| Textures | ambientCG (`assets/textures/CREDITS.md`) | CC0 |
| Clouds | "Kloofendal 48d Partly Cloudy (Pure Sky)", Poly Haven | CC0 |
| Lettering | Barlow Condensed | SIL Open Font License |
| Photographs on 33 famous sights | Wikimedia Commons; address, author and licence of each in `tools/hybrid/photos.json` and `assets/budapest/*_credits.txt` | CC0, public domain, CC BY or **CC BY-SA**: pictures made from the last must be shared under the same licence |
| Timetable of trams, buses, HÉV, metro and boats | BKK Centre for Budapest Transport | **BKK's own terms. No open licence was found: ask BKK before you share `city/traffic.json` or `city/signs.png`.** |

## Left out on purpose
Storeys and roof shapes that the map does not give are estimated on your computer by `storeys.py`, learned from the mapped ones; they are not published here as data.
No source that forbids commercial use is part of this project.
