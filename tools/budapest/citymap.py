"""Shared by shops.py and details.py: the finished map data and tests for free space. argv = <osm_dir> <data_dir> ..."""
import json, math, sys, flatroofs
from pathlib import Path
from collections import Counter, defaultdict
import numpy as np, shapely
from shapely.geometry import Point, LineString, Polygon, box
from shapely.strtree import STRtree
import lanes, meshio, streets
SRC, OUT = Path(sys.argv[1]), Path(sys.argv[2]); WALK, ROAD = streets.WALK, streets.ROAD
R0, LAT, LON = 6378137., 47.4975, 19.0550
proj = lambda la, lo: (math.radians(lo-LON)*R0*math.cos(math.radians(LAT)), -math.radians(la-LAT)*R0)
meta = json.load(open(OUT/'meta.json')); NX, NZ, CELL, x0, z0 = int(meta['nx']), int(meta['nz']), meta['cell'], meta['x0'], meta['z0']; hgt = np.fromfile(OUT/'height.bin', np.float32).reshape(NZ, NX)
def ground(x, z):
    u = min(max((x-x0)/CELL, 0), NX-1.001); v = min(max((z-z0)/CELL, 0), NZ-1.001); i, j = int(u), int(v); u -= i; v -= j
    a, b, c, d = hgt[j, i], hgt[j, i+1], hgt[j+1, i], hgt[j+1, i+1]; return float(a+(b-a)*u+(c-a)*v if u+v <= 1 else d+(c-d)*(1-u)+(b-d)*(1-v))
roads = json.load(open(OUT/'roads.json')); rec = json.load(open(OUT/'buildings.json'))
WORLD = box(meta['x0']+5, meta['z0']+5, meta['x1']-5, meta['z1']-5)
lines = [LineString(np.reshape(r['p'], (-1, 2))) for r in roads]; idx = [i for i, r in enumerate(roads) if r['k'] != 'tram' and not r['br']]; dline = [lines[i] for i in idx]; dt = STRtree(dline)
drive_t = STRtree([lanes.area(roads[i]) for i in idx if roads[i]['k'] != 'ped']+(list(shapely.from_wkb((OUT/'turns.wkb').read_bytes()).geoms) if (OUT/'turns.wkb').exists() else [])); ped_t = STRtree([lines[i].buffer(roads[i]['w']/2, quad_segs=4) for i in idx if roads[i]['k'] == 'ped'])
tram_t = STRtree([l for l, r in zip(lines, roads) if r['k'] == 'tram']+([LineString(np.reshape(r['p'], (-1, 2))) for r in json.load(open(OUT/'rails.json')) if not r['br'] and len(r['p']) > 3] if (OUT/'rails.json').exists() else [])); deck_t = STRtree([l.buffer(r['w']/2+3) for l, r in zip(lines, roads) if r['br']])
G = [Polygon(np.reshape(b['r'][0], (-1, 2)), [np.reshape(h, (-1, 2)) for h in b['r'][1:]]).buffer(0) for b in rec]; build_t = STRtree(G+[Polygon(p) for p in (json.load(open(OUT/'blocked.json')) if (OUT/'blocked.json').exists() else [])])      # porticoes and steps count as buildings
walks = STRtree([LineString(np.reshape(w['p'], (-1, 3))[:, [0, 2]]) for w in json.load(open(OUT/'traffic.json'))['walks']])
# pavement triangles exactly as built
raw = meshio.load_bytes(OUT/'street.bin'); tris = []
for _, _, o, nv, ni in json.load(open(OUT/'street.json')):
    p = np.frombuffer(raw, np.float32, nv*3, o).reshape(-1, 3); k = np.frombuffer(raw, np.float32, nv*2, o+nv*20).reshape(-1, 2)[:, 1]; t = np.frombuffer(raw, np.int32, ni, o+nv*44).reshape(-1, 3); t = t[k[t[:, 0]] == 3]; tris.append(p[t])
tris = np.concatenate(tris).astype(float); walk_t = STRtree(shapely.polygons(tris[:, :, [0, 2]]))
near = lambda t, x, z, d: len(t.query(Point(x, z), predicate='dwithin', distance=d)) > 0
on = lambda t, x, z: len(t.query(Point(x, z), predicate='intersects')) > 0
def level(x, z):
    for k in walk_t.query(Point(x, z), predicate='intersects'):      # on the paving as built: on slopes it differs from the ground
        a, b, c = tris[k]; n = np.cross(b-a, c-a)
        if abs(n[1]) > 1e-6: return float(a[1]-((x-a[0])*n[0]+(z-a[2])*n[2])/n[1])
    return ground(x, z)+(ROAD if on(drive_t, x, z) or on(ped_t, x, z) else .1)
inst = np.fromfile(OUT/'inst.bin', np.float32).reshape(-1, 8); names = json.load(open(OUT/'inst_kinds.json')); 
roofs = [names.index(k) for k in flatroofs.ON_ROOF]; old = inst[~np.isin(inst[:, 0], roofs)]; wide = np.isin(old[:, 0], [names.index(k) for k in ('car', 'hatch', 'van', 'shelter', 'fountain')])
trees = np.fromfile(OUT/'trees.bin', np.float32).reshape(-1, 4)
old_t, car_t, tree_t = STRtree(shapely.points(old[~wide][:, [1, 3]].astype(float))), STRtree(shapely.points(old[wide][:, [1, 3]].astype(float))), STRtree(shapely.points(trees[:, [0, 2]].astype(float)))
out = []; grid = defaultdict(list); drop = Counter()
def clear(x, z, h, kerb=.12):
    if not WORLD.contains(Point(x, z)) or near(build_t, x, z, h+.03) or near(drive_t, x, z, h+kerb) or near(tram_t, x, z, h+1.35) or near(deck_t, x, z, h) or near(walks, x, z, h+.3): return False
    if near(old_t, x, z, h+.35) or near(car_t, x, z, h+2.1) or near(tree_t, x, z, h+.35): return False
    c = (int(x//6), int(z//6)); return all(math.hypot(x-a, z-b) > h+r+.2 for i in (-1, 0, 1) for j in (-1, 0, 1) for a, b, r in grid[c[0]+i, c[1]+j])
def road_at(x, z, far=40):
    k = dt.query_nearest(Point(x, z), max_distance=far, all_matches=False)
    if not len(k): return None
    l = dline[k[0]]; s = l.project(Point(x, z)); a, b = l.interpolate(max(s-.5, 0)), l.interpolate(min(s+.5, l.length)); d = np.array([b.x-a.x, b.y-a.y]); d /= max(np.hypot(*d), 1e-6); p = l.interpolate(s); return roads[idx[k[0]]], np.array([p.x, p.y]), d, np.array([-d[1], d[0]]), s, l
def fronts(i):
    """street-facing walls of building i: (length, start, direction, outward, edge index)"""
    b = rec[i]; cc = np.reshape(b['r'][0], (-1, 2)); m = len(cc); E = b['e'][0]; out = []
    for k in range(m):
        p0, p1 = cc[k], cc[(k+1) % m]; L = math.dist(p0, p1)
        if L < 3.5 or E[k] not in (0, 5): continue
        d = (p1-p0)/L; o = np.array([d[1], -d[0]]); mid = (p0+p1)/2
        if G[i].contains(Point(mid+o*.3)): o = -o
        if not near(build_t, *(mid+o*1.2), .1): out.append((L, p0, d, o, k))
    return out
