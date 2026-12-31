"""The supermarkets and fast food houses (Tesco, Lidl, Auchan, CBA, McDonald's, Burger King, KFC):
blender -b --factory-startup -P tools/blender/shops.py [-- preview_folder]
One shape per chain, on each mapped outline (shops.json: rings and ground height as built). Colours only, no names or logos."""
import json, math, sys
from pathlib import Path
import numpy as np
sys.path.insert(0, str(Path(__file__).parent)); sys.dont_write_bytecode = True
from stone import *
from museum import inside, F, rect, slab
from stores import GREY, METAL, FRAME, glazing, docks

SHOPS = json.loads((Path(__file__).parent/'shops.json').read_text())
STYLE = {      # wall, band, second stripe
    'lidl': ((.80, .80, .77), (.05, .22, .50), (.93, .72, .05)), 'tesco': ((.82, .82, .80), (.05, .18, .46), (.76, .06, .08)),
    'auchan': ((.82, .81, .78), (.74, .05, .07), (.10, .42, .18)), 'cba': ((.76, .69, .55), (.70, .07, .07), (.86, .84, .78)),
    'mcdonald': ((.20, .16, .13), (.14, .13, .12), (.96, .72, .03)), 'burgerking': ((.30, .26, .23), (.72, .08, .06), (.93, .50, .05)),
    'kfc': ((.85, .84, .81), (.72, .04, .05), (.72, .04, .05))}
FAST = {'mcdonald', 'burgerking', 'kfc'}
WOOD = (.45, .27, .13)


def faces_of(rings):
    for k, ring in enumerate(rings):
        for a, b in zip(ring, ring[1:]+ring[:1]):
            if math.dist(a, b) < .3: continue
            f = F(a, b, ring)
            if k: f.o = -f.o
            yield f, k


def roof(rings, top, col):
    flat = [p for r in rings for p in r]
    for t in tessellate_polygon([[Vector((x, z, 0)) for x, z in r] for r in rings]):
        a, b, c = [P(flat[i][0], top, flat[i][1]) for i in t]; quad(a, b, c, c, col, (0, 1, 0))


def cladding(f, g, top, wall, step=3.0):
    n = max(int(f.L/step+.5), 1)
    for i in range(n): rect(f, f.L*i/n, f.L*(i+1)/n, g-2, top, jit(wall, .03))
    slab(f, 0, f.L, g-2, g+.45, 0, .05, (.30, .31, .32))
    slab(f, -.08, f.L+.08, top, top+.25, -.2, .12, METAL)


def units(rings, front, top, n):
    """cooling units on the flat roof"""
    pts = np.array(rings[0]); c = pts.mean(0); d = front.d; o = front.o; done = 0
    for u, e in ((0, 0), (5, 2), (-5, -2), (3, -5), (-6, 4), (10, -3), (-11, -1), (0, 7), (15, 3), (-16, 4)):
        p = c+d*u+o*e
        if done < n and all(inside(rings[0], p+d*a+o*b) for a in (-2, 2) for b in (-1.5, 1.5)):
            box(p, d, top, top+1.0, 2.4, 1.5, GREY); box(p+d*.5, d, top+1.0, top+1.15, .9, .9, IRON); done += 1


def market(s, rings, g, top):
    wall, band, stripe = STYLE[s['chain']]; faces = list(faces_of(rings))
    for f, _ in faces:
        cladding(f, g, top, wall)
        slab(f, 0, f.L, top-1.25, top-.45, 0, .12, band); slab(f, 0, f.L, top-1.5, top-1.3, 0, .1, stripe)
    outer = sorted((f for f, k in faces if not k), key=lambda f: -f.L); front = outer[0]
    w = min(front.L*.6, 30.0); u0 = front.L/2-w/2; u1 = u0+w; m = front.L/2
    glazing(front, u0, u1, g+.3, min(g+3.4, top-1.6), .1, 2.0)
    slab(front, u0-.6, u1+.6, g+3.45, g+3.62, 0, 2.2, METAL); slab(front, u0-.6, u1+.6, g+3.45, g+3.75, 2.2, 2.3, band)
    slab(front, m-1.4, m+1.4, g, g+2.5, .1, .22, (.12, .14, .15)); slab(front, m-.04, m+.04, g, g+2.5, .22, .27, FRAME)
    for i in range(min(int(w/2.6), 6)):      # trolleys
        u = u0+1+i*1.1; slab(front, u, u+.7, g+.35, g+.95, 1.0, 1.9, METAL); slab(front, u+.1, u+.2, g, g+.35, 1.1, 1.8, IRON)
    for f in outer[1:]:
        if np.dot(f.o, front.o) < -.5 and f.L > 14: docks(f, g-.6) if top-g > 5.6 else None; break
    roof(rings, top, (.50, .51, .50)); units(rings, front, top, 6)


def fast(s, rings, g, top):
    wall, band, stripe = STYLE[s['chain']]; chain = s['chain']; faces = list(faces_of(rings))
    outer = sorted((f for f, k in faces if not k), key=lambda f: -f.L); front = outer[0]
    for f, _ in faces:
        cladding(f, g, top, wall, 1.6)
        if f.L > 4: glazing(f, .7, f.L-.7, g+.5, min(g+2.9, top-.55), .08, 1.7)
        if chain == 'mcdonald': slab(f, 0, f.L, top-.35, top-.18, 0, .12, stripe)
        elif chain == 'burgerking': slab(f, 0, f.L, top-.7, top-.15, 0, .14, band); slab(f, 0, f.L, top-.82, top-.72, 0, .12, stripe)
        else:
            slab(f, 0, f.L, top-.45, top-.1, 0, .12, band)
            for u in np.arange(.15, .75, .2): slab(f, u, u+.1, g+.4, top-.45, 0, .14, band)
    if front.L > 8:      # the entrance: a taller box with its own cladding
        u0, u1 = front.L*.62, min(front.L*.62+4.5, front.L-.5)
        col = {'mcdonald': WOOD, 'burgerking': (.18, .15, .13), 'kfc': band}[chain]
        slab(front, u0, u1, g+2.95, top+.9, -.4, .35, col)
        for u in (u0, u1-.35): slab(front, u, u+.35, g-.2, g+2.95, 0, .35, col)
        if chain == 'mcdonald':
            for u in np.arange(u0+.1, u1, .32): slab(front, u, u+.09, g+2.95, top+.9, .35, .45, (.58, .36, .18))
        elif chain == 'kfc':
            for u in np.arange(u0+.5, u1-.3, 1.2): slab(front, u, u+.45, g+2.95, top+.9, .35, .39, (.9, .89, .86))
        else: slab(front, u0+.6, u1-.6, top+.1, top+.45, .35, .42, stripe)
        slab(front, u0-.3, u1+.3, g+2.75, g+2.95, .3, 1.5, METAL if chain != 'mcdonald' else stripe)
        slab(front, (u0+u1)/2-.9, (u0+u1)/2+.9, g, g+2.4, .08, .2, (.12, .14, .15))
    roof(rings, top, (.30, .30, .29)); units(rings, front, top, 3)


def shop(s):
    g = s['y']; chain = s['chain']
    rings = [[(r[i], r[i+1]) for i in range(0, len(r), 2)] for r in s['r']]
    rings = [r[:-1] if r[0] == r[-1] else r for r in rings]
    a = abs(sum(p[0]*q[1]-q[0]*p[1] for p, q in zip(rings[0], rings[0][1:]+rings[0][:1])))/2
    if chain in FAST: fast(s, rings, g, g+min(max(s['h'], 4.0), 5.5))
    elif a > 5000: market(s, rings, g, g+min(max(s['h'], 8.0), 13.0))
    else: market(s, rings, g, g+min(max(s['h'], 4.8), 7.0))


if __name__ == '__main__':
    for s in SHOPS.values(): shop(s)
    pick = [next(k for k, s in SHOPS.items() if s['chain'] == c) for c in ('lidl', 'mcdonald', 'kfc', 'burgerking')]
    fr = []
    for k in pick:
        s = SHOPS[k]; r = [(s['r'][0][i], s['r'][0][i+1]) for i in range(0, len(s['r'][0]), 2)]
        a, b = max(zip(r, r[1:]+r[:1]), key=lambda e: math.dist(*e)); f = F(a, b, r)
        d = 45 if s['chain'] == 'lidl' else 24
        p, q = f.p(f.L/2+d*.5, d), f.p(f.L/2, 0); fr.append(((p[0], p[1], s['y']+d*.3), (q[0], q[1], s['y']+2.5)))
    R = SHOPS[pick[0]]['r'][0]
    save('shops', views=fr, centre=(R[0], R[1]))
