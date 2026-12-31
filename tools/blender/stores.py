"""The DIY and furniture halls (IKEA, OBI, Praktiker): blender -b --factory-startup -P tools/blender/stores.py [-- preview_folder]
One shape per chain, on each mapped outline (stores.json: rings and ground height as built). Colours only, no names or logos."""
import json, math, sys
from pathlib import Path
import numpy as np
sys.path.insert(0, str(Path(__file__).parent)); sys.dont_write_bytecode = True
from stone import *
from museum import A, inside, F, rect, slab

STORES = json.loads((Path(__file__).parent/'stores.json').read_text())
GREY, ROOFC, METAL, FRAME = (.55, .57, .58), (.50, .51, .50), (.66, .68, .69), (.80, .81, .80)
STYLE = {      # wall, band, portal, trim
    'ikea': ((.04, .17, .40), None, (.93, .70, .05), (.93, .70, .05)),
    'obi': ((.80, .79, .75), (.86, .32, .03), (.86, .32, .03), (.62, .63, .62)),
    'praktiker': ((.78, .79, .78), (.06, .20, .45), (.06, .20, .45), (.91, .70, .08))}


def walls(f, y0, y1, chain):
    """ribbed cladding, a dark plinth, the chain's band and a coping"""
    wall, band, _, trim = STYLE[chain]
    n = max(int(f.L/3.0+.5), 1)
    for i in range(n):
        u0, u1 = f.L*i/n, f.L*(i+1)/n
        rect(f, u0, u1, y0, y1, jit(wall, .03))
        if f.L > 6: slab(f, u0-.05, u0+.05, y0+3.7, y1-.3, 0, .06, tuple(k*.86 for k in wall))
    slab(f, 0, f.L, y0, y0+3.5, 0, .05, (.30, .31, .32))
    if band: slab(f, 0, f.L, y1-2.3, y1-.9, 0, .12, band); slab(f, 0, f.L, y1-2.65, y1-2.4, 0, .1, trim)
    else: slab(f, 0, f.L, y1-.95, y1-.7, 0, .08, trim)
    slab(f, -.1, f.L+.1, y1, y1+.35, -.25, .18, METAL)


def glazing(f, u0, u1, y0, y1, e, bay=2.4):
    rect(f, u0, u1, y0, y1, GLASS, e)
    n = max(int((u1-u0)/bay+.5), 1)
    for i in range(n+1): u = u0+(u1-u0)*i/n; slab(f, u-.06, u+.06, y0, y1, e, e+.1, FRAME)
    for y in (y0, y0+2.6, y1-.1):
        if y < y1: slab(f, u0, u1, y, y+.1, e, e+.12, FRAME)


def portal(f, g, top, chain):
    """the way in: a box standing out of the front, glazed below, a canopy and doors; windows beside it"""
    wall, band, col, trim = STYLE[chain]
    w = min(22.0, f.L*.4); m = f.L*.5; u0, u1 = m-w/2, m+w/2; h = top+(1.0 if chain == 'ikea' else .4); dep = 4.5
    slab(f, u0, u1, g+4.6, h, 0, dep, col)
    for u in (u0, u1-1.2): slab(f, u, u+1.2, g-.5, g+4.6, 0, dep, col)
    glazing(f, u0+1.2, u1-1.2, g, g+4.6, dep-.5)
    if h-g > 8: glazing(f, u0+2.5, u1-2.5, g+5.4, h-1.6, dep+.03, 1.9)
    slab(f, u0-.5, u1+.5, g+3.5, g+3.75, dep-.5, dep+2.6, trim if chain != 'obi' else METAL)
    for u in (u0, (u0+u1)/2, u1): slab(f, u-.09, u+.09, g-.3, g+3.5, dep+2.2, dep+2.38, IRON)
    for u in (m-3.2, m+3.2):      # sliding doors
        slab(f, u-1.5, u+1.5, g, g+2.9, dep-.5, dep-.36, (.12, .14, .15)); slab(f, u-.04, u+.04, g, g+2.9, dep-.36, dep-.3, FRAME)
    for a, b in ((max(u0-18, 2), u0-1), (u1+1, min(u1+18, f.L-2))):
        if b-a > 3: glazing(f, a, b, g+.6, g+3.2, .12)
    for i in range(int((u0-6)/2.2)):      # a row of trolleys and bollards
        slab(f, 4+i*2.2, 4.25+i*2.2, g-.3, g+.8, 5.0, 5.25, IRON)


def docks(f, g):
    n = min(int((f.L-10)/6), 6)
    for i in range(n):
        u = f.L/2+(i-(n-1)/2)*6.0
        slab(f, u-1.7, u+1.7, g+.9, g+4.3, 0, .1, (.42, .44, .45))
        for k in range(8): slab(f, u-1.7, u+1.7, g+1.1+k*.4, g+1.16+k*.4, .1, .13, (.30, .32, .33))
        slab(f, u-2.0, u+2.0, g+4.5, g+4.65, 0, 1.6, METAL)
        for s in (-1.55, 1.3): slab(f, u+s, u+s+.25, g+.7, g+1.5, .1, .45, IRON)


def store(s):
    chain, g = s['chain'], s['y']; h = min(max(s['h'], 9.0), 13.0); top = g+h
    rings = [[(r[i], r[i+1]) for i in range(0, len(r), 2)] for r in s['r']]
    rings = [r[:-1] if r[0] == r[-1] else r for r in rings]
    faces = []
    for k, ring in enumerate(rings):
        for a, b in zip(ring, ring[1:]+ring[:1]):
            if math.dist(a, b) < .3: continue
            f = F(a, b, rings[0])
            if k: f = F(a, b, ring); f.o = -f.o
            walls(f, g-3, top, chain); faces.append((f.L, len(faces), f, k))
    outer = sorted((x for x in faces if not x[3]), reverse=True)
    front = outer[0][2]; portal(front, g, top, chain)
    back = next((x[2] for x in outer[1:] if np.dot(x[2].o, front.o) < -.5 and x[0] > 16), outer[1][2] if outer[1][0] > 16 else None)
    if back: docks(back, g)
    loops = [[Vector((x, z, 0)) for x, z in r] for r in rings]; flat = [p for r in rings for p in r]
    for t in tessellate_polygon(loops):
        a, b, c = [P(flat[i][0], top, flat[i][1]) for i in t]; quad(a, b, c, c, ROOFC, (0, 1, 0))
    # on the roof: rows of skylights along the front and cooling units between them
    d, o = front.d, front.o; rel = np.array(rings[0])-front.a; us, es = rel@d, rel@o
    solid = lambda p, r: all(inside(rings[0], p+d*sx*r+o*sy*r) and not any(inside(q, p+d*sx*r+o*sy*r) for q in rings[1:]) for sx in (-1, 1) for sy in (-1, 1))
    for i, e in enumerate(np.arange(es.min()+9, es.max()-6, 13.0)):
        for j, u in enumerate(np.arange(us.min()+8, us.max()-6, 11.0)):
            p = front.a+d*u+o*e
            if not solid(p, 4.5): continue
            if i % 2 == 0:
                box(p, d, top, top+.45, 7.4, 2.2, METAL, False); box(p, d, top+.45, top+.75, 7.0, 1.8, (.55, .66, .72))
            elif (i*7+j*3) % 5 < 2:
                box(p, d, top+.3, top+1.7, 3.2, 2.0, GREY); box(p+d*.8, d, top+1.7, top+1.9, 1.1, 1.1, IRON); box(p+d*3.0, d, top+.25, top+.75, 3.0, .6, METAL)
    if chain == 'ikea':      # flagpoles by the way in
        m = front.L/2
        for i in range(6):
            p = front.p(m-24-i*2.5, 9); lathe((p[0], p[1]), [(.09, g-.3), (.05, g+11)], 6, METAL)
            col = (.04, .17, .40) if i % 2 else (.93, .70, .05)
            q = p+d*1.3
            quad(P(p[0], g+8.6, p[1]), P(q[0], g+8.6, q[1]), P(q[0], g+10.8, q[1]), P(p[0], g+10.8, p[1]), col, (o[0], 0, o[1]))
            quad(P(p[0], g+8.6, p[1]), P(q[0], g+8.6, q[1]), P(q[0], g+10.8, q[1]), P(p[0], g+10.8, p[1]), col, (-o[0], 0, -o[1]))


if __name__ == '__main__':
    for s in STORES.values(): store(s)
    one = STORES['40657291']; R = one['r'][0]; cx, cz = sum(R[::2])/(len(R)//2), sum(R[1::2])/(len(R)//2)
    fr = []
    for k in ('40657291', '6281785', '55247582'):
        s = STORES[k]; r = [(s['r'][0][i], s['r'][0][i+1]) for i in range(0, len(s['r'][0]), 2)]
        a, b = max(zip(r, r[1:]+r[:1]), key=lambda e: math.dist(*e)); f = F(a, b, r)
        p, q = f.p(f.L/2+35, 75), f.p(f.L/2, 0); fr.append(((p[0], p[1], s['y']+28), (q[0], q[1], s['y']+4)))
    save('stores', views=fr, centre=(cx, cz))
