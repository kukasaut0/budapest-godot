# Hybrid sights: a measured model that wears straightened photographs

Free photographs are straightened into flat drawings in metres. The same drawings give the **shape** (bays, heights,
roofs) and the **surface** (each wall shows its own drawing). It costs **more** work than modelling alone, so it is used
**only for the 20 sights below**. Everything else stays modelled. For these the number of triangles may be high.

All commands: `P=../budapest_source/venv/bin/python`, then `$P -I tools/hybrid/hybrid.py <step> <sight> ...`

## Steps

1. **Photographs.** `fetch <sight> words...`, look at `sheet.jpg`, then `get <sight> 3=front 7=side`. Only CC0, public
   domain, CC BY, CC BY-SA. Good ones: straight on, high resolution, soft light, few trees.
2. **Cameras.** `zoom <sight> front.jpg x0,y0,x1,y1` to read pixels; in `<sight>.json`, `views`, give at least 8 points
   `[pixel x, pixel y, s, e, h]` spread in all three directions (mapped corners). `atlas` solves; aim under 10 px mean.
3. **Measure.** `measure <sight> view u0 u1 h0 h1 depth [ppm] [ends]`: the photograph straightened on one upright plane with
   a metre grid. Give the plane the wall really stands on, or lengths come out wrong. Read bays, heights, openings, radii.
4. **Drawings.** `sheets` in the json: view, `u` and `h` range, `depth`, `ppm`; `off` = height of that ground over the model's
   zero; `openings` (cut out and set back by `deep`); `cover` = [u0, u1, h0, h1, to u, flip] hides flags, lamps, people with
   a clean bay; `soft` < 1 lightens hard shadows; `target` another colour than `stone`. `tiles`: plain wall and roof.
5. **Model.** `<sight>_model.py` with the kit in `sheet_kit.py` (wall, mansard, spire, lathe ...). One wall, one drawing, buttresses at
   the photographed bays. Never let single triangles choose their photograph: that gave ragged edges and false holes.
6. **Look.** `skin <sight>`, `view <sight> [night]`: only this model, seconds. `cameras` in the json adds own views; set one
   at the photographer's place and compare with the photograph.
7. **Top view** (always, before the full build). `top <sight>` draws the model from above under the mapped ground plan
   (red outline, blue courtyard) and prints the courtyard area roofed over and the footprint missing. Open `top.jpg` and
   fix both: photographs show only the fronts, so a filled courtyard looks right in every other picture (the palace's did).
   It assumes the model is saved in city coordinates.
8. **Credits** in `assets/budapest/<sight>_credits.txt`. CC BY-SA material: the combined picture carries the same licence.
9. Full build and in-city pictures once. `landmarks.py` uses the skin wherever `<sight>.json` exists.

`skin.py` and `atlas.py` still hold the first method (camera projection on a finished model); it is not good enough for fronts.

A sheet may also use a photograph that is already head-on as its drawing, without rectifying: give it
`file`, `origin` (pixel of u=0, h=0) and `scale` (pixels per metre) instead of a view (see matthias.json).

Matthias Church builds on a Blender model: run `tools/blender/matthias.py` (writes `matthias_base.npz`), then
`tools/hybrid/matthias_model.py`, before `tools/budapest/build.py`.

**Check the scale before modelling** (learnt on Matthias Church): straightened photographs may be stretched upwards. Compare two
known lengths of the map (building parts, tower axes) with the picture, and a round window's width with its height. `scale` may be
`[across, up]`. Compare with a level camera far away (in `cameras`: 500 m, 11 degrees), not one that looks up.

## Limits (say so, don't hide it)

Light and shadow of the photograph stay fixed; sides no photograph shows repeat a photographed bay; thin open structures
(bridges, statues, colonnades) take photographs badly.

## The 40 sights

| # | Sight | `<sight>` (model) | Fit for photographs | State |
|---|-------|-------|---------------------|-------|
| 1 | Parliament | parliament | good | done, approved |
| 2 | Buda Palace (the Royal Palace building; "Buda Castle" means the whole hill) | palace | good | done |
| 3 | Matthias Church | matthias | good | done, approved |
| 4 | Fisherman's Bastion | bastion | shapes only, stone from a photograph | done |
| 5 | St Stephen's Basilica | basilica | good | done |
| 6 | Chain Bridge | chainbridge | poor: only the pylons | done without photographs: deck, railing, girders and chains remodelled (`tools/budapest/oldbridges.py`) |
| 7 | Heroes' Square | heroes | poor: statues and columns | done without photographs on the walls: measured with a camera solved from the fourteen mapped kings (41 m with the angel, colonnades 12.5 m), horsemen, chariots and columns modelled anew; the scan of the angel has its own capital. The bronzes are free sculptures after photographs, not likenesses |
| 8 | Great Synagogue | synagogue | good | done: front and towers from two photographs (`synagogue_flat.py`), brick tile on the rest |
| 9 | Opera | opera | good | done: front, loggia, porch, wings from one photograph with its camera solved (`opera_flat.py`); heights and porch corrected |
| 10 | Vajdahunyad castle | vajdahunyad | good | done: every tower measured on photographs, gate wall and chapel porch photographed, stone and tiles from photographs (`vajdahunyad_flat.py`); guessed: cloister, knights' wing, back of the Baroque wing |
| 11 | Gellért baths | made in code | good | done: rebuilt on its mapped plan (dome block, both towers, round terrace), river wing and gate from two photographs with solved cameras (`gellertbath_flat.py`); guessed: west and south sides repeat a bay of the river wing, glass roof of the pool hall, ground storey |
| 12 | Great Market Hall | market | good | done: front, towers, long side and glazed tiles photographed with two solved cameras (`market_flat.py`), six gabled aisles on each side, nave with lantern; guessed: lowest 2.5 m (hidden by people and cars), yard end |
| 13 | Liberty Bridge | made in code | poor: open steelwork | done without photographs on it: truss, portals, eagles, lamps and railing remodelled from one photograph with a solved camera (`tools/budapest/oldbridges.py`) |
| 14 | Citadella and Liberty statue | citadella | walls good, statue poor | done: bronzes sculpted (`tools/blender/libertystatue.py`), pedestal in stone blocks with cross and inscription, glass hall, roof pavilion, red boat, flag (`gellert.py`); no photo skins; lawn mound and court stairs not made |
| 15 | National Museum | natmuseum | good | done: columns 14.8 m and gable 25.9 m measured, wings 22.4 m; only the gable is photographed, the smooth walls are modelled; middle hall's roof is a guess |
| 16 | Museum of Fine Arts | fine | good | done: rebuilt to heights measured with a solved camera (the main block stands 40 m behind the front and is 25 m high), gable figures, name band and rough stone photographed (`fine_flat.py`); guessed: roofs behind the front, west side |
| 17 | Gresham Palace | gresham | good | done: river front measured and photographed with one solved camera (`gresham_flat.py`), modelled shops, towers and roofs; the other three streets repeat the front's bays (no photograph) |
| 18 | New York palace | newyork | good | done: two cameras solved together (`newyork_flat.py`), third one for the tower (59 m, needles 39 m); shops modelled without names; side streets repeat the front's bays |
| 19 | Keleti station | keleti | good | done: attic 37.4 m, arch radius 9.8 m; front, fan window and wings from photographs; the hall is still tools/budapest/stations.py |
| 20 | Széchenyi baths | szechenyi | good | done: rebuilt on the mapped plan with five domes, pool court, round hall and terrace house; five cameras solved (`szechenyi_flat.py`), the photographed panels are listed by `tools/blender/szechenyi.py`; guessed: street height of the side wings (13 m), roofs between the halls, east and north fronts |
| 21 | Nyugati station | termini_nyugati | good | done: cornice 18.6 m, gable 25.6 m, spires 38.9 m; fronts from one photograph; the halls are still tools/budapest/stations.py |
| 22 | Hungarian Academy of Sciences | mta | good | done: middle block to 30.4 m (balustrade 32), wings 21.5 m, courtyard on the mapped plan; front from one photograph, one wing bay from another |
| 23 | Vigadó | vigado | good | done: Danube front from a photograph, window bays at their true spacing |
| 24 | Music Academy | zene | good | done: front from a straightened photograph, columns, balconies and canopy standing out |
| 25 | Museum of Applied Arts | applied | good | done: tower, wing bays and tiled roofs from photographs; ground floor modelled (scaffolded in the photo) |
| 26 | Palace of Justice (Kossuth tér) | justice | good | done: front from one head-on photograph, north end mirrored from the south; sides and back not photographed; wings lowered about 3 m |
| 27 | Ministry of Agriculture | agrar | good | done: front from one photograph, wing bay assembled from its clean parts; walls raised about 2.5 m, arches respaced; sides and back not photographed |
| 28 | Kunsthalle | mucsarnok | good | done: front from one photograph (gable mosaic, door, wing storeys); portico raised 1 m at the tip; sides and back not photographed |
| 29 | Museum of Ethnography | neprajz | walls repeat: shapes first | done: every wall wears the photographed lace of one end wall; roof garden and soffit as modelled |
| 30 | Castle Garden Bazaar | varkert | good | done: the stair pavilion’s front from one photograph, great arch lowered to match; rest of the bazaar as modelled |
| 31 | National Bank | mnb | good | done: reliefs of the corner bays and the front above 18 m from two photographs; attic storey corrected (giant columns stop below it) |
| 32 | Klotild palaces | klotild | good | done: east end with tower from one photograph (towers moved to that end, tower top 47 m), long faces repeat its bay and gable, the north palace mirrored; tower top, roofs, shop floors modelled |
| 33 | Párisi udvar | parisi | good | done: corner front (moved to its mapped side) and long sides from two photographs; guessed: heights, turrets, roof, ground floor, rear; no glass roof over the arcade |
| 34 | Inner City Parish Church | belvarosi | good | done: whole model; west front and tower faces from two photographs; sides, apse, roofs and spires modelled; heights from photographs (towers 37 m to the cornice, mapped 30) |
| 35 | Elisabeth Bridge | elisabeth | poor: shapes only | done, no photo skin: pylons, stays without hangers, cables on the deck’s own middle line, railing, girders, piers, Pest anchor block (`tools/blender/elisabeth.py`, `tools/budapest/elisabeth.py`); guessed: cable spacing 22.8 m, girder depth, piers, anchor block |
| 36 | Margaret Bridge | made in code | poor: shapes only | done, no photo skin: ribbed arches with oval panels and crossed bars, parapet, round cutwaters, winged figures, middle monument (`tools/budapest/oldbridges.py`); guessed: six ribs, all sizes; not modelled: deck lamp posts and columns, bank abutments |
| 37 | House of Terror | terror | good | done: street fronts and cut corner from one straightened photograph (`tools/hybrid/terror_flat.py`), blade with the word cut through it, side walls, balcony; no banner, portraits, arrow cross or star; guessed: plinth, door, back sides, courtyard |
| 38 | Rumbach Street synagogue | rumbach | good | done: front from one photograph, towers, porch, tablets (walls and roof behind are the city's) |
| 39 | National Theatre | made in code | shapes first | done, no photo skin: glass front with columns and figures, drum, winged roofs, tall columns, roof arches and lattice, rear house, ship terrace, sunken old front, spiral ziggurat (`tools/budapest/arenas.py`); guessed: all heights but the ziggurat's, window counts, roof arches, rear corner; not modelled: lettering, banners, ivy leaves, hedges; statues are plain shapes |
| 40 | Bálna and Müpa | in code | none needed: modelled, photos looked at only | done: brick warehouses with arched windows and slate gables (mapped versions taken out), longer glass whale with south glass wall and north crystal; Müpa in travertine with slit windows, river portico, glass theatre front. Heights, window counts and slit places guessed; no lettering; city build not yet run |

The three "made in code" sights need their model saved as `models/<sight>.npz` first.

Fisherman's Bastion: `tools/blender/bastion.py` (Blender) and then `bastion_model.py` run before `build.py`. Its three parts stand on
their own ground levels (NORTH, MIDDLE, SOUTHERN in `bastion.py`). Look at every sight in the city from standing height as well: the
preview has a flat floor and does not show gates that hang above the ground or are buried in it.

St Stephen's Basilica: `tools/blender/basilica.py` (writes `basilica_base.npz`: body, colonnade, domes), then `basilica_model.py` (west
front and towers). Is a photograph stretched? Compare the width and height of something round, such as a clock face: `front5.jpg`
is squashed upwards by about 5 %, so its towers have a `scale` of `[across, up]`. An opening is only cut if it starts more than 2 cm above the
foot of its panel; otherwise it stays flat without a warning.
