"""The Gerbeaud house on Vörösmarty tér and the three hotels by it and the river: InterContinental, Marriott and Kempinski.
Each on its own outline from the map, after photographs on Wikimedia Commons (looked at, not copied). No signs.
blender -b --factory-startup -P tools/blender/hotels.py [-- preview_folder]"""
import json, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent)); sys.dont_write_bytecode = True
from classic import *
from museum import inside
import stone

MAP = Path(__file__).resolve().parents[3]/'budapest_source/city/osm/b.json'
DARK, STEEL, FLAT = (.15, .17, .19), (.62, .64, .66), (.46, .45, .43)


def bays(L, w):
    n = max(int(round(L/w)), 1); return [(L*i/n, L*(i+1)/n) for i in range(n)]


def outline(e):
    """the outer ring, joined from its pieces if the map has it in several"""
    parts = [e['geometry']] if e.get('geometry') else [m['geometry'] for m in e['members'] if m['role'] == 'outer' and 'geometry' in m]
    xy = [[((q['lon']-19.055)*75206, (47.4975-q['lat'])*111320) for q in g] for g in parts]
    ring = xy.pop(0)
    while xy:
        k, q = min(enumerate(xy), key=lambda s: min(math.dist(ring[-1], s[1][0]), math.dist(ring[-1], s[1][-1])))
        xy.pop(k); ring += q[1:] if math.dist(ring[-1], q[0]) < math.dist(ring[-1], q[-1]) else q[::-1][1:]
    if math.dist(ring[0], ring[-1]) < .5: ring = ring[:-1]
    return ring


def walls(ring): return [F(ring[i], ring[(i+1) % len(ring)], ring) for i in range(len(ring)) if math.dist(ring[i], ring[(i+1) % len(ring)]) > .3]


def plant(ring, H):     # lift houses and machines on a flat roof
    roof([ring], H, FLAT)
    xs, zs = [p[0] for p in ring], [p[1] for p in ring]
    for _ in range(14):
        x, z = random.uniform(min(xs), max(xs)), random.uniform(min(zs), max(zs))
        if all(inside(ring, (x+dx, z+dz)) for dx in (-6, 6) for dz in (-6, 6)): box((x, z), (.87, .48), H, H+random.uniform(1.0, 3.0), random.uniform(3, 7), random.uniform(2, 4), jit(STEEL, .08))


def balconies(ring, H, wall, band, floor):
    """the slab hotels of the river: a tall glazed ground floor, then on every floor a long balcony front over a band of glass"""
    for f in walls(ring):
        L = f.L
        rect(f, 0, L, 0, H, wall)
        if L > 3:
            rect(f, .2, L-.2, .2, 4.0, GLASS, .05)
            for u, _ in bays(L-.4, 2.8): slab(f, .2+u, .32+u, .2, 4.0, .05, .14, DARK)
            slab(f, 0, L, 4.2, 5.0, 0, 1.4, band)
        for k in range(int((H-5.0)/floor)):
            y = 5.0+k*floor
            if L < 3: continue
            rect(f, .25, L-.25, y+.1, y+floor-.35, GLASS, .04)
            if L > 9:      # a long face: balconies with walls between the rooms
                slab(f, 0, L, y+floor-.3, y+floor, 0, 1.0, band)
                slab(f, 0, L, y+.1, y+1.05, .86, 1.0, jit(band, .04))
                for u, _ in bays(L, 4.0): slab(f, u, u+.16, y, y+floor, 0, .95, wall)
            else:
                slab(f, 0, L, y+floor-.35, y+floor+.05, 0, .12, band)
                for u, _ in bays(L, 2.0): slab(f, u, u+.1, y+.1, y+floor-.35, .04, .12, wall)
        slab(f, 0, L, H-.2, H+.9, -.3, .2, band)
    plant(ring, H+.1)


def kempinski(ring):
    """grey-pink granite with square windows; the rounded and broken-up parts are glass"""
    H, floor = 29.0, 3.3
    wall, pale, green = (.66, .57, .53), (.78, .72, .66), (.24, .34, .36)
    for f in walls(ring):
        L = f.L
        rect(f, 0, L, 0, H, wall)
        slab(f, 0, L, 0, .8, 0, .12, (.34, .28, .27))
        slab(f, 0, L, 5.4, 6.0, 0, .45, pale)
        if L < 7.0:      # glass between thin posts
            rect(f, .1, L-.1, .8, H-1.2, green, .06)
            for u, _ in bays(L, 1.5): slab(f, u, u+.09, .8, H-1.2, .06, .15, STEEL)
            for k in range(8): slab(f, 0, L, 6.0+k*2.85, 6.14+k*2.85, .06, .2, pale)
        else:
            for u0, u1 in bays(L, 4.6):
                m = (u0+u1)/2
                rect(f, m-1.6, m+1.6, .8, 4.9, GLASS, .05); slab(f, u0, u0+.5, .8, 5.4, 0, .3, pale)
            for k in range(1, int((H-6.0)/floor)):
                y = 6.0+(k-1)*floor+.6
                for u0, u1 in bays(L, 3.1):
                    m = (u0+u1)/2
                    window(f, m, y+.2, 1.5, 1.9, 0, .02)
            rect(f, .6, L-.6, H-floor-.8, H-1.2, green, .06)
            for u, _ in bays(L-1.2, 1.6): slab(f, .6+u, .68+u, H-floor-.8, H-1.2, .06, .14, STEEL)
        slab(f, 0, L, H-1.2, H-.4, 0, .5, pale)
        slab(f, 0, L, H-.4, H+.8, -.4, .15, wall)
    plant(ring, H+.1)


def gerbeaud(ring):
    """cream-white neo-Renaissance: arches and dark red awnings below, four floors of hooded windows, a low dome on each corner"""
    H = 21.5
    wall, low, rc = (.87, .84, .76), (.79, .75, .66), (.30, .33, .36)
    awning = (.36, .09, .10)
    edges = walls(ring)
    for f in edges:
        L = f.L
        rect(f, 0, L, 0, H, wall)
        slab(f, 0, L, 0, .6, 0, .14, (.55, .52, .47))
        slab(f, 0, L, .6, 5.6, 0, .08, low)
        for j in range(1, 10): slab(f, 0, L, .6+j*.5, .65+j*.5, .08, .11, tuple(c*.8 for c in low))
        slab(f, 0, L, 5.6, 6.0, 0, .45, wall)
        slab(f, 0, L, 9.9, 10.1, 0, .2, wall)
        cornice(f, 0, L, H-.2, .8, L > 8)
        if L < 2.8: continue
        for u0, u1 in bays(L, 3.5):
            m = (u0+u1)/2
            arch(f, m, .6, 3.5, min(1.15, (u1-u0)*.38), DARK, wall, .1)
            if L > 12: slab(f, m-1.2, m+1.2, 3.25, 3.55, .1, 1.25, awning)
            for k, (y, h) in enumerate(((6.7, 2.5), (10.8, 2.5), (14.6, 2.2), (18.1, 1.8))):
                window(f, m, y, min(1.25, (u1-u0)*.55), h, (2, 1, 1, 0)[k], .02)
        if L > 6:
            for u, _ in bays(L, 14.0): slab(f, u, u+.5, 6.0, H-.3, 0, .28, wall)
    roof([ring], H+.45, rc)
    # the corners: the two ends of the longest faces, a square attic with a low dome
    pts = []; mid = sum(q[1] for q in ring)/len(ring)
    for f in sorted(edges, key=lambda f: -f.L)[:4]:
        for u in (3.0, f.L-3.0):
            p = f.p(u, -3.0)
            if p[1] > mid and len(pts) < 2 and all(math.dist(p, q) > 18 for q in pts): pts.append(p)
    for p in pts:
        f = max(edges, key=lambda f: f.L)
        box(p, f.d, H+.45, H+2.4, 4.6, 4.6, wall)
        box(p, f.d, H+2.4, H+2.8, 5.1, 5.1, low)
        for i in range(7):
            a, b = i/7*math.pi/2, (i+1)/7*math.pi/2
            w = 4.6*math.cos((a+b)/2)+.3
            box(p, f.d, H+2.8+2.7*math.sin(a), H+2.8+2.7*math.sin(b), w, w, jit(rc, .03))
        box(p, f.d, H+5.5, H+6.7, .4, .4, low)


BUILD = {11897: gerbeaud, 24050409: lambda r: balconies(r, 38.0, (.34, .30, .27), (.80, .78, .73), 3.0),
         191243451: lambda r: balconies(r, 31.0, (.62, .61, .59), (.84, .83, .80), 2.9), 24051070: kempinski}


found = {e['id']: e for e in json.load(open(MAP))['elements'] if e['id'] in BUILD and e['type'] in ('way', 'relation') and e.get('tags')}
for i, make in BUILD.items():
    stone.V.clear(); stone.C.clear()
    ring = outline(found[i]); make(ring)
    xs, zs = [p[0] for p in ring], [p[1] for p in ring]
    cx, cz = sum(xs)/len(xs), sum(zs)/len(zs); r = max(max(xs)-min(xs), max(zs)-min(zs))
    print('AT', i, round(cx), round(cz), found[i]['type'])
    save(f'hotel_{i}', [((cx-r*.9, cz+r*.9, r*.55), (cx, cz, 10))], (cx, cz))
