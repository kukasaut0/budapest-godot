# godot-osm-city

Turn an OpenStreetMap export into a real city in Godot 4.

This is the world-generation layer extracted from [TAKAVERSE](#about-takaverse), an open-world
driving game set in Dhaka, Bangladesh. It takes raw OSM building footprints and road ways and
produces a city you can drive through: 61,929 buildings in the map it was built against, each one
with its own age, materials, window rhythm and weathering history.

**Status: honest early release.** These are the real production files, lifted out of a working
game and relicensed MIT. They are not yet a drop-in Godot addon — see
[What works and what doesn't](#what-works-and-what-doesnt) before you plan around it.

## Why

Almost every open-world city ever shipped is New York, Los Angeles, Tokyo or London. The tooling
follows the games: if you want a believable Western downtown, the assets and generators exist. If
you want Dhaka, or Lagos, or Karachi, or Medellín, you start from nothing.

Nothing here is Dhaka-specific by design. The district definitions, material tables and building
typologies are data. Point it at your own city's OSM export, write your own tables, and the same
machinery runs.

## What's in here

~18,000 lines of GDScript, ~3,700 lines of shaders, ~3,000 lines of Python tooling.

### Core generation — `scripts/world/`

35 scripts. The pipeline, roughly in order:

| File | What it does |
|---|---|
| `geojson_projector.gd` | OSM geojson → local metric coordinates |
| `districts.gd` | Named district zones, each with its own palette, density and land value |
| `city_identity.gd` | Stratifies era and height across the map, promotes landmarks |
| `massing_composer.gd`, `building_form.gd` | Footprint → 3D massing, setbacks, stepped forms |
| `building_kit.gd`, `building_architecture.gd` | Typology recipes — what kind of building this is |
| `building_material.gd`, `material_table.gd` | Neighbour-aware material family assignment |
| `building_rhythm.gd`, `rhythm_table.gd` | Per-building storey height, bay spacing, window box |
| `building_biography.gd` | Paint age, upkeep, weathering — derived, not random |
| `facade_grid.gd`, `facade_kit.gd` | The window grid contract and proud relief geometry |
| `household_units.gd`, `shopfront_units.gd` | Per-unit curtains, blinds, vacancy, shop identity |
| `road_spec.gd`, `road_corridor_grid.gd`, `road_streetscape.gd` | Roads, kerbs, footpaths, junctions |
| `road_nav.gd`, `../traffic/lane_graph.gd`, `../traffic/lane_math.gd` | Drivable lane graph |
| `roadside_infill.gd`, `plot_integrator.gd` | Fills bare frontages with real buildings |
| `light_pool.gd`, `window_light_pool.gd` | Night lighting, per-window light spill |
| `distant_city.gd`, `edge_mist.gd` | Horizon skyline and map-edge treatment |

### Shaders — `assets/shaders/`

`building_facade.gdshader` is the centrepiece. Each building's identity — era, frame type, glass,
grille, opening style, material family, weathering — is packed into vertex attributes and decoded
on the GPU. A building's entire biography costs zero CPU per frame.

The `.gdshaderinc` files are **generated**, not hand-written. See `tools/rhythm/`.

### Table generators — `tools/rhythm/`, `tools/dhaka_profile/`, `tools/geodata/`

Python that emits the lookup tables both the CPU and GPU read from. The generated `.gd` and
`.gdshaderinc` pairs are how CPU-side placement and GPU-side rendering stay in agreement. If you
edit a table by hand, you break that contract.

### Audit harness — `tools/audit/`

15 headless Godot scripts that walk the generated city and assert invariants: every window aligns
to the painted floor grid, no building intersects a road corridor, material shares fall within
their district's band, and so on. They report `N passed / M failed`.

This is the part I'd most like other people to steal. Procedural generation fails silently and at
scale — you don't notice that 3% of buildings have windows sunk into the ground until you fly the
whole map. A data audit catches what screenshots don't.

Note the limitation, learned the hard way: an audit that only reads data cannot see a mismatch
between where geometry is *anchored* and where it *renders*. That class of bug needs rendering and
diffing. `docs/REPORT_SINGULARITY.md` documents one that got through.

### Engineering reports — `docs/`

13 writeups, one per major pass. Each covers what was broken, what the numbers said, what fixed it
and what I was wrong about. The reasoning is often more transferable than the code.

## What works and what doesn't

**Works:** every file here runs in production in TAKAVERSE. The generation is deterministic — same
input, same city, verified by md5 over the output. It's cache-backed: ~15s cold build, ~0.07s from
cache.

**Doesn't, yet:**

- **Not a drop-in addon.** Paths are still `res://scripts/world/...` and `res://assets/shaders/...`.
  Preserve that layout when you drop it into a project, or fix the preloads.
- **No sample data.** The Dhaka geojson is OSM-derived and therefore ODbL, which carries attribution
  and share-alike obligations distinct from this repo's MIT license. Rather than muddy that, it's
  left out. `tools/geodata/` documents how to collect and validate your own.
- **Collision and traffic simulation are not included.** `solid_world.gd` is typed against the
  game's `Vehicle` class and the traffic agents are game-side.
- **Tables are Dhaka-calibrated.** They're data and you can replace them, but out of the box you
  will get a Bengali delta city.

Decoupling into a real addon with its own `project.godot` and a sample scene is the next work.

## Requirements

Godot 4.4+ (developed against 4.7), Forward+ renderer. Python 3.10+ for the table generators.

## About TAKAVERSE

A solo-built open-world driving game set in a data-accurate Dhaka — 23 million people, and no game
has ever put it on screen. This repo is the part of it that belongs to everyone.

## License

MIT. See [LICENSE](LICENSE).

Building footprint and road data from [OpenStreetMap](https://www.openstreetmap.org/copyright),
© OpenStreetMap contributors, licensed ODbL. That license governs the map data, not this code.
