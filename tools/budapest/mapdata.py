"""Map data for the whole city, from one dated OpenStreetMap extract instead of many queries.
  python mapdata.py [file.osm.pbf] [--only t]      default: the newest ../budapest_source/city/*.osm.pbf (download.bbbike.org/osm/bbbike/Budapest/)
Writes ../budapest_source/city/osm/<x>.json in the form the Overpass server gives, so that every step can read them:
  a water, parks, woods, trees   b buildings   r streets, light tracks   f lamps, crossings, fences, statues   m street furniture   s shops
  d12 house numbers (unused: they come with b)   w small streets, paths   l railways, chairlifts   u land use   p places, summits   city, districts, quarters: boundaries
  e entrances of buildings
  g guard rails, playground pieces, gates and barriers, speed humps, solar panels, picnic tables, traffic mirrors, wayside crosses, boundary stones, air shafts, hides, shelters that are no buildings
  x along railways: level crossings, signals, buffer stops, kilometre stones, masts of the contact line
  t tall things and lines: chimneys, masts, tanks, cranes, pylons and their wires, pipes above ground, sign gantries, monuments drawn as an outline
--only writes just the files named (letters), so that nothing else looks changed to build.py."""
import json, sys, time
import math
import shapely
import memorials
from pathlib import Path
import osmium
SRC = Path(__file__).resolve().parents[3]/'budapest_source'/'city'; OUT = SRC/'osm'
BOX = (47.335, 18.905, 47.625, 19.355)      # the city and 1.5 km round it
AMENITY = set('cafe restaurant bar pub fast_food pharmacy bank ice_cream bureau_de_change post_office nightclub cinema theatre library casino'.split())
FURNITURE = dict(emergency={'fire_hydrant'}, amenity=set('vending_machine recycling post_box telephone drinking_water clock parcel_locker charging_station bicycle_rental toilets public_bookcase'.split()), highway=set('give_way stop traffic_signals bus_stop'.split()),
                 man_made=set('street_cabinet manhole flagpole water_tap water_well planter'.split()), advertising=None, tourism={'information'}, railway=set('subway_entrance tram_stop'.split()), barrier=set('planter block'.split()), power=set('substation transformer'.split()), traffic_sign=None)
TALL = set('chimney tower water_tower mast communications_tower storage_tank silo crane flare gasometer cooling_tower obelisk antenna gantry goods_conveyor'.split()); ABOVE = {'overground', 'overhead', 'surface'}
GATE = set('gate lift_gate swing_gate sliding_gate sliding_beam wicket_gate kissing_gate'.split()); SMALL = dict(advertising={'totem'}, leisure={'picnic_table', 'firepit'}, highway={'traffic_mirror', 'speed_camera', 'speed_display'}, historic=set('wayside_cross wayside_shrine boundary_stone'.split()), man_made={'ventilation_shaft'}, amenity=set('hunting_stand shelter fuel grit_bin trolley_bay bicycle_repair_station taxi marketplace'.split()), barrier=GATE | {'cycle_barrier'})
OFFICE = set('estate_agent insurance lawyer notary travel_agent financial'.split())
STREET = set('motorway trunk primary secondary tertiary unclassified residential living_street pedestrian motorway_link trunk_link primary_link secondary_link tertiary_link'.split())
LIGHT = {'tram', 'light_rail', 'narrow_gauge', 'funicular'}      # tracks that build_data.py draws together with the streets


RARE = dict(aeroway={'navigationaid'}, highway={'elevator'}, natural={'cave_entrance', 'shrub'}, historic={'aircraft'}, man_made={'cutline'}, power={'catenary_portal'})      # rarities.py
def kinds(t, typ):
    """which files an element belongs to; typ n, w or r"""
    k = []; g = t.get; hw = g('highway')
    if typ != 'r' and 'building' not in t and (any(g(q) in v for q, v in SMALL.items()) or typ == 'n' and 'traffic_calming' in t or g('power') == 'generator' and g('generator:source') == 'solar' or typ == 'n' and ('playground' in t or g('leisure') in ('playground', 'fitness_station')) or typ == 'w' and g('barrier') in ('guard_rail', 'jersey_barrier') or typ == 'n' and (memorials.mine(t) or hw == 'turning_circle') or typ == 'w' and g('area:highway') == 'traffic_island'): k.append('g')
    if typ != 'r' and 'building' not in t and (any(g(q) in v for q, v in RARE.items()) or typ == 'w' and g('power') == 'portal'): k.append('g')
    if typ == 'n':
        if g('natural') == 'tree': k.append('a')
        if 'entrance' in t and g('entrance') != 'no' and g('level', '0') in ('0', '') or g('amenity') == 'parking_entrance' and g('parking') != 'surface': k.append('e')
        if hw in ('crossing', 'street_lamp', 'bus_stop') or g('amenity') in ('bench', 'waste_basket', 'fountain', 'bicycle_parking') or g('barrier') == 'bollard' or g('railway') == 'tram_stop' or (g('historic') in ('memorial', 'monument') and ('statue' in g('memorial', '') or 'bust' in g('memorial', ''))) or (g('tourism') == 'artwork' or g('historic') in ('memorial', 'monument')) and memorials.figure(t): k.append('f')
        if any(q in t and (v is None or g(q) in v) for q, v in FURNITURE.items()): k.append('m')
        if g('man_made') in TALL or g('power') in ('tower', 'pole', 'portal'): k.append('t')
        if g('railway') in ('level_crossing', 'signal', 'buffer_stop', 'milestone') or g('power') == 'catenary_mast': k.append('x')
        if 'place' in t or g('natural') == 'peak' or 'ele' in t and ('survey_point' in t.values() or g('railway') == 'station'): k.append('p')
    else:
        area = typ == 'w' or g('type') == 'multipolygon'
        if area and (g('natural') in ('water', 'wood') or g('leisure') in ('park', 'garden') or g('landuse') in ('grass', 'forest', 'meadow') or g('man_made') == 'bridge'): k.append('a')
        if area and ('building' in t or 'building:part' in t): k.append('b')
        if area and typ == 'r' and hw in ('pedestrian', 'footway', 'living_street', 'service'): k.append('r')      # squares drawn in several pieces, with lawns or buildings left out
        if area and typ == 'r' and 'platform' in (g('railway'), g('public_transport')) and 'building' not in t: k.append('l')      # platforms with holes or shared edges
        if area and ('landuse' in t or 'leisure' in t or 'natural' in t or 'amenity' in t and 'building' not in t or 'aeroway' in t or g('waterway') in ('riverbank', 'dock') or g('historic') in ('ruins', 'archaeological_site') or g('man_made') in ('pier', 'embankment', 'breakwater')): k.append('u')
        if typ == 'w':
            if hw in STREET or g('railway') in LIGHT: k.append('r')
            elif hw or g('man_made') == 'pier': k.append('w')
            if 'railway' in t and g('railway') not in LIGHT or 'aerialway' in t: k.append('l')
            if g('barrier') in ('fence', 'wall', 'hedge', 'retaining_wall', 'city_wall'): k.append('f')
            if g('waterway') in ('river', 'stream', 'canal', 'ditch', 'drain'): k.append('u')
            if g('man_made') in TALL or g('man_made') == 'pipeline' and g('location') in ABOVE or g('power') in ('line', 'minor_line') or 'building' not in t and (g('historic') in ('memorial', 'monument') or g('tourism') == 'artwork'): k.append('t')
        if g('boundary') == 'administrative' and g('admin_level') in ('8', '9', '10') and typ == 'r': k.append('d')
    if typ != 'r' and ('shop' in t or g('amenity') in AMENITY or 'craft' in t or g('office') in OFFICE): k.append('s')
    return k


ONE = dict(man_made={'street_cabinet', 'planter', 'water_well'}, barrier={'planter', 'block', 'bollard'}, amenity={'charging_station', 'recycling', 'bicycle_parking', 'bench', 'clock', 'post_box', 'parcel_locker'}, advertising={'billboard', 'column', 'poster_box', 'totem'})


def points(t, g):
    """things that every step reads as points, but the map draws as an outline or a line: [(lat, lon)] and the direction of the longer side"""
    if len(g) < 2 or 'building' in t or not (any(t.get(k) in v for k, v in ONE.items()) or 'playground' in t and t.get('leisure') != 'playground'): return [], 0
    kx = 111320*math.cos(math.radians(g[0]['lat'])); c = [((p['lon']-g[0]['lon'])*kx, (p['lat']-g[0]['lat'])*111320) for p in g]; back = lambda x, y: (round(g[0]['lat']+y/111320, 7), round(g[0]['lon']+x/kx, 7))
    if g[0] == g[-1] and len(g) > 3: r = shapely.Polygon(c).minimum_rotated_rectangle; q = list(r.exterior.coords) if r.geom_type == 'Polygon' else c; (a, b), (d, e) = ((q[0], q[1]), (q[1], q[2])) if math.dist(q[0], q[1]) >= math.dist(q[1], q[2]) else ((q[1], q[2]), (q[2], q[3])); m = ((e[0]-d[0])/2, (e[1]-d[1])/2); l = shapely.LineString([(a[0]+m[0], a[1]+m[1]), (b[0]+m[0], b[1]+m[1])])
    else: l = shapely.LineString(c)
    if l.length < .01: return [back(*c[0])], 0
    row = t.get('barrier') == 'bollard'; step = 1.6 if row else 2.2 if t.get('amenity') == 'bench' else 3.2 if t.get('amenity') == 'bicycle_parking' else 1e9; n = max(int(l.length/step+.5), 1)
    if row and len(g) > 2 and all(.7 < math.dist(p, q) < 3.5 for p, q in zip(c, c[1:])): return [back(*p) for p in c], 0      # one point for each post
    p, q = l.coords[0], l.coords[-1]; return [back(*l.interpolate((k/n if row else (k+.5)/n), normalized=True).coords[0]) for k in range(n+row)][:60], round(math.degrees(math.atan2(q[0]-p[0], q[1]-p[1])) % 180, 1)


def closing(mm, inside):
    """straight pieces that close an outline which the extract cuts off at its edge (the Danube north and south of the city)"""
    ends = {}
    for q in mm:
        if q['role'] != 'inner' and len(q['geometry']) > 1:
            for p in (q['geometry'][0], q['geometry'][-1]): ends.setdefault((p['lat'], p['lon']), []).append(p)
    loose = [v[0] for v in ends.values() if len(v) % 2]
    return [dict(type='way', ref=0, role='outer', geometry=loose)] if len(loose) == 2 and not any(inside(p['lat'], p['lon']) for p in loose) else []


def main():
    t0 = time.time(); av = sys.argv[1:]; only = av.pop(av.index('--only')+1) if '--only' in av else ''; av = [a for a in av if a != '--only']; src = Path(av[0]) if av else max(SRC.glob('*.osm.pbf')); files = {k: [] for k in 'abrfmswlupdtxge'}; rel, need = [], set(); OUT.mkdir(parents=True, exist_ok=True)
    for r in osmium.FileProcessor(str(src), osmium.osm.RELATION):
        t = dict(r.tags); k = kinds(t, 'r')
        if k: m = [(q.type, q.ref, q.role) for q in r.members]; rel.append((r.id, t, m, k)); need |= {i for ty, i, _ in m if ty == 'w'}
    inside = lambda la, lo: BOX[0] < la < BOX[2] and BOX[1] < lo < BOX[3]; P = lambda n: dict(lat=round(n.lat, 7), lon=round(n.lon, 7)); geo = {}
    for o in osmium.FileProcessor(str(src), osmium.osm.NODE | osmium.osm.WAY).with_locations().with_filter(osmium.filter.EmptyTagFilter().enable_for(osmium.osm.NODE)):
        if o.is_node():
            t = dict(o.tags); k = kinds(t, 'n')
            if k and inside(o.location.lat, o.location.lon):
                for q in k: files[q].append(dict(type='node', id=o.id, **P(o.location), tags=t))
            continue
        t = dict(o.tags); k = kinds(t, 'w')
        if 'building' not in t and (extra := [q for q in kinds(t, 'n') if q in 'fgm' and q not in k]):
            at, along = points(t, [P(n.location) for n in o.nodes if n.location.valid()])
            for i, (la, lo) in enumerate(at):
                if inside(la, lo): [files[q].append(dict(type='node', id=10**12+o.id*100+i, lat=la, lon=lo, tags=dict(t, _along=str(along)))) for q in extra]
        if not k and o.id not in need: continue
        g = [P(n.location) for n in o.nodes if n.location.valid()]
        if o.id in need: geo[o.id] = g
        if not k or len(g) < 2 or not any(inside(p['lat'], p['lon']) for p in g): continue
        for q in k:
            if q == 's': la, lo = [p['lat'] for p in g], [p['lon'] for p in g]; files[q].append(dict(type='way', id=o.id, center=dict(lat=(min(la)+max(la))/2, lon=(min(lo)+max(lo))/2), tags=t))
            else: files[q].append(dict(type='way', id=o.id, geometry=g, tags=t))
    for i, t, m, k in rel:
        mm = [dict(type='way', ref=q, role=ro, geometry=geo[q]) for ty, q, ro in m if ty == 'w' and geo.get(q)]
        if any(inside(p['lat'], p['lon']) for q in mm for p in q['geometry']):
            if t.get('natural') == 'water': mm += closing(mm, inside)
            for q in k: files[q].append(dict(type='relation', id=i, members=mm, tags=t))
    d = files.pop('d'); files['city'] = [e for e in d if e['tags'].get('name') == 'Budapest' and e['tags']['admin_level'] == '8']; files['districts'] = [e for e in d if e['tags']['admin_level'] == '9']; files['quarters'] = [e for e in d if e['tags']['admin_level'] == '10']; files['d12'] = []
    for n, e in files.items():
        if only and n not in (only.split(',') if ',' in only or only in files else only): continue      # letters, or one longer name
        (OUT/f'{n}.json').write_text(json.dumps(dict(source=src.name, elements=e), ensure_ascii=False, separators=(',', ':'))); print(f'{n:10}{len(e):8} elements {(OUT/f"{n}.json").stat().st_size/1e6:7.1f} MB')
    print(f'map data from {src.name} in {time.time()-t0:.0f} s'); assert len(files['city']) == 1 and len(files['districts']) >= 23, 'boundaries missing'


if __name__ == '__main__': main()
