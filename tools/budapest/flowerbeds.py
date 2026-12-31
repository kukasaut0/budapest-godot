"""Plants in the flower beds. Mapped: 563 beds and their outlines (landuse=flowerbed). Guessed: what grows there: bands of one colour, two or three to a bed, as the gardeners of the city plant them;
the kind of flower changes with the season (bloom.gdshader). An instance is a patch of half a metre.
  python flowerbeds.py      once for a new map: writes ../budapest_source/city/osm/beds.json"""
import json, math
from pathlib import Path
import numpy as np, shapely
import clip
FILE = Path(__file__).resolve().parents[3]/'budapest_source'/'city'/'osm'/'beds.json'
STEP = .46; MOST = 1600; OWN = {954851958}      # OWN: made by hand (castle.py)


def dice(*q): return (hash(tuple(int(v) for v in q))*2654435761 % 2**32 >> 7) % 1000/1000.
def rows(p, i):
    """[(x, z, yaw, phase)] of the patches in one bed: the phase holds the colour (its eighth) and chance; large beds are planted in drifts with bare soil between"""
    p = p.buffer(-.16)
    if p.is_empty: return []
    step = max(STEP, math.sqrt(p.area/MOST)); b = p.bounds; x, z = np.meshgrid(np.arange(b[0]//step, b[2]//step+2), np.arange(b[1]//step, b[3]//step+2)); k = (x*7919+z*104729+i) % 997/997.; k2 = (x*31337+z*271+i) % 991/991.
    x, z = (x+(z % 2)*.5+(k-.5)*.35).ravel()*step, (z+(k2-.5)*.35).ravel()*step; m = shapely.contains_xy(p, x, z) & ((p.area < 260) | (np.sin(x*.9+i % 7)+np.sin(z*.8+x*.3) > -.25).ravel()); x, z, k, k2 = x[m], z[m], k.ravel()[m], k2.ravel()[m]
    if not len(x): return []
    deep = shapely.distance(shapely.points(x, z), p.boundary); wide = max(deep.max(), .3); band = np.minimum(deep/max(wide/2.6, .5), 2).astype(int); first = int(dice(i, 1)*7.99); C = [first, (first+2+int(dice(i, 2)*3.99)) % 8, (first+1+int(dice(i, 3)*5.99)) % 8]; col = np.array(C)[band]
    return list(zip(x, z, k*math.tau, (col+.06+.88*k2)/8.))
def mapped(g):
    """[(outline, number)] of the beds that touch this block, whole, so that neighbours agree"""
    if not FILE.exists(): return []
    out = []
    for e in json.load(open(FILE)):
        p = g['rel_poly'](e) if e['type'] == 'relation' else g['way_poly'](e)
        if p is not None and p.area > .8 and e['id'] not in OWN and p.intersects(g['WORLD']): out.append((shapely.make_valid(p), e['id']))
    return out
def plant(g, kind, trees, high):
    """rows of inst.bin for all mapped beds; trees: STRtrees of what they must not stand on; high(x, z): height of the soil over the ground"""
    out = []; ground = g['ground']; beds = 0
    for p, i in mapped(g):
        a = p.bounds; near = [shapely.make_valid(clip.rect(q, a[0]-.5, a[1]-.5, a[2]+.5, a[3]+.5)) for t in trees for q in t.geometries[t.query(p)]]      # only the piece at the bed: the streets of the core are one outline with ten thousands of corners
        free = p.difference(shapely.union_all(near).buffer(.12)) if near else p
        shapely.prepare(free); n = len(out)
        for x, z, yaw, ph in rows(p, i):
            if shapely.intersects_xy(free, x, z) and shapely.intersects_xy(g['WORLD'], x, z): out.append((kind, x, ground(x, z)+high(x, z)+.02, z, yaw, 0., .85+.3*((ph*97) % 1), ph))
        beds += len(out) > n
    print('flower beds', beds, 'patches', len(out)); return out
if __name__ == '__main__':
    E = [e for e in json.load(open(FILE.with_name('u.json')))['elements'] if (e.get('tags') or {}).get('landuse') == 'flowerbed' and e['type'] != 'node']; json.dump(E, open(FILE, 'w')); print(len(E))
