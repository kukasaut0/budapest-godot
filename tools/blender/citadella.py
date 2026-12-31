"""The round western fort of the Citadella (A Szabadság Bástyája), after photographs: rough ashlar on the mapped outline, gun ports in
stone surrounds, tall openings on the north arm, a cornice and a parapet, the roof laid out in a grid. h = 0 at the roof, x z as in the city."""
import json, math, random, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import numpy as np
from stone import TAU, jit, quad, P, save, Wall

MAP = Path(__file__).resolve().parents[3]/'budapest_source/city/osm/b.json'
rel = next(e for e in json.loads(MAP.read_text())['elements'] if e.get('id') == 20421437)


def ring(role):
    part = [[((p['lon']-19.055)*75206, (47.4975-p['lat'])*111320) for p in m['geometry']] for m in rel['members'] if m['role'] == role]
    r = part.pop(0)
    while part:
        for i, q in enumerate(part):
            if math.dist(q[0], r[-1]) < .1: r += q[1:]; part.pop(i); break
            if math.dist(q[-1], r[-1]) < .1: r += q[::-1][1:]; part.pop(i); break
        else: break
    r = [np.array(p) for p in (r[:-1] if math.dist(r[0], r[-1]) < .1 else r)]
    area = sum(a[0]*b[1]-b[0]*a[1] for a, b in zip(r, r[1:]+r[:1]))
    return r if area > 0 else r[::-1]


OUT, IN = ring('outer'), ring('inner')
STONE, SHADE, LIME, DARK = (.63, .60, .52), (.50, .47, .41), (.72, .70, .63), (.07, .07, .075)
random.seed(11)


def ashlar(w, h0, h1, e=.06):
    w.rect(0, w.L, h0, h1, SHADE, e-.015); h = h0
    while h < h1-.01:
        t = min(.4+random.random()*.14, h1-h)
        if h1-h-t < .22: t = h1-h
        u = 0.0
        while u < w.L-.01:
            v = min(u+.6+random.random()*.9, w.L)
            if w.L-v < .35: v = w.L
            c = jit(STONE if random.random() > .14 else SHADE, .07); w.rect(u+.015, v-.015, h+.015, h+t-.015, c, e+random.random()*.03); u = v
        h += t


def port(w, u, h):
    """a low gun port with a deep surround of big stones"""
    w.slab(u-1.05, u+1.05, h-.34, h, LIME, .3)
    for s in (-1, 1):
        w.slab(u+min(s*.55, s*.95), u+max(s*.55, s*.95), h, h+.45, jit(LIME, .05), .24); w.slab(u+min(s*.55, s*.9), u+max(s*.55, s*.9), h+.45, h+.9, jit(STONE, .05), .2)
    for k in range(5):
        a0, a1 = math.pi*(.93-.172*k), math.pi*(.93-.172*(k+1))
        pt = lambda r, a: w(u+r*math.cos(a)*1.05, h+.72+r*math.sin(a)*.62, .26)
        quad(pt(.56, a0), pt(.56, a1), pt(1.0, a1), pt(1.0, a0), jit(LIME, .06), (w.o[0], 0, w.o[1]))
    w.rect(u-.57, u+.57, h, h+1.0, DARK, .13)
    w.slab(u-.03, u+.03, h, h+1.0, (.2, .19, .18), .16)


def opening(w, u, h0, h1, r):
    """a tall round-headed opening"""
    w.rect(u-r, u+r, h0, h1, DARK, .12)
    for k in range(12):
        a0, a1 = math.pi*k/12, math.pi*(k+1)/12; pt = lambda rr, a, e: w(u+rr*math.cos(a), h1+rr*math.sin(a), e)
        quad(pt(r, a0, .12), pt(r, a1, .12), pt(0, 0, .12), pt(0, 0, .12), DARK, (w.o[0], 0, w.o[1]))
        quad(pt(r, a0, .24), pt(r, a1, .24), pt(r+.45, a1, .24), pt(r+.45, a0, .24), LIME if k % 2 else jit(LIME, .08), (w.o[0], 0, w.o[1]))
    for s in (-1, 1): w.slab(u+min(s*r, s*(r+.45)), u+max(s*r, s*(r+.45)), h0, h1, LIME, .24)
    w.slab(u-r-.6, u+r+.6, h0-.3, h0, LIME, .34)
    for k in (-1, 0, 1): w.slab(u+k*r*.5-.04, u+k*r*.5+.04, h0, h1, (.19, .18, .17), .16)
    w.slab(u-r, u+r, h1-.05, h1+.05, (.19, .18, .17), .17)


for pts, inner in ((OUT, False), (IN, True)):
    for a, b in zip(pts, pts[1:]+pts[:1]):
        d = b-a; L = float(np.hypot(*d))
        if L < .3: continue
        o = np.array((d[1], -d[0]))/L                       # out of an anticlockwise ring ...
        if inner: o = -o                                    # ... into the court for the inner one
        w = Wall(a, b, o)
        ashlar(w, -16.0, -.75)
        w.slab(0, L, -.75, -.4, LIME, .34); w.slab(0, L, -.95, -.75, SHADE, .2)
        if not inner:                                       # the parapet (the court has a glass rail in the game)
            ashlar(w, -.4, .9); w.slab(0, L, .9, 1.12, LIME, .2)
            back = Wall(a-o*1.1, b-o*1.1, -o); back.rect(0, L, 0, 1.05, STONE); quad(w(0, 1.12), w(L, 1.12), back(L, 1.05), back(0, 1.05), LIME, (0, 1, 0))
        if L < 3.6: continue
        north = not inner and o[1] < -.75
        if north or inner:
            n = max(int(L/(4.6 if north else 5.5)), 1)
            for k in range(n):
                u = (k+.5)*L/n
                if north: opening(w, u, -9.0, -4.0, 1.25); port(w, u, -12.6)
                else: opening(w, u, -12.0, -9.4, .9); opening(w, u, -6.2, -3.8, .9)
        else:
            n = max(int(L/6.5+.3), 1)
            for k in range(n):
                for h in (-4.6, -9.8): port(w, (k+.5)*L/n, h)

# the roof: square slabs between darker joints
pip = lambda p, r: sum((a[1] > p[1]) != (b[1] > p[1]) and p[0] < a[0]+(p[1]-a[1])/(b[1]-a[1])*(b[0]-a[0]) for a, b in zip(r, r[1:]+r[:1])) % 2 == 1
X0, X1, Z0, Z1 = min(p[0] for p in OUT), max(p[0] for p in OUT), min(p[1] for p in OUT), max(p[1] for p in OUT)
S = 2.4
for x in np.arange(X0, X1, S):
    for z in np.arange(Z0, Z1, S):
        c = [(x+.12, z+.12), (x+S-.12, z+.12), (x+S-.12, z+S-.12), (x+.12, z+S-.12)]
        if all(pip(np.add(p, q), OUT) and not pip(np.add(p, q), IN) for p in c for q in ((1.3, 0), (-1.3, 0), (0, 1.3), (0, -1.3))):
            col = jit((.55, .54, .50), .08); quad(*[P(px, .09, pz) for px, pz in c], col, (0, 1, 0))

cx, cz = (X0+X1)/2, (Z0+Z1)/2
save('citadella', views=[((cx-75, cz-50, 12), (cx, cz, -6)), ((cx-10, cz-75, 45), (cx, cz, -6)), ((cx-48, cz+6, -5), (cx, cz, -6))], centre=(cx, cz))
