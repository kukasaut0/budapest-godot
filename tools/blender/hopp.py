"""The Hopp Ferenc villa, Andrássy út 103: blender -b --factory-startup -P tools/blender/hopp.py [-- preview_folder]
x and z are the city's own, heights count from the street. A raised basement, a rusticated stone ground floor, a yellow
brick upper floor with stone corners under a bracketed eaves cornice, the arched door with its balcony, and the tower
with its railing. s runs along Andrássy út to the north-east, t away from the street."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent)); sys.dont_write_bytecode = True
from classic import *
from museum import FRAME

STONE, STONE2, BASE = (.72, .66, .52), (.68, .62, .49), (.55, .50, .41)
BRICK, TRIM, JOINT = (.74, .60, .33), (.80, .75, .63), (.50, .45, .35)
WOOD, IRON, ZINC = (.33, .20, .12), (.13, .13, .14), (.36, .38, .40)


def P(s, t): return ((s+t)/math.sqrt(2), (t-s)/math.sqrt(2))


def ring(s0, s1, t0, t1): return [P(s0, t0), P(s1, t0), P(s1, t1), P(s0, t1)]


def basement(f):
    rect(f, 0, f.L, 0, 1.6, BASE); slab(f, -.1, f.L+.1, 0, .35, 0, .15, JOINT); slab(f, -.15, f.L+.15, 1.45, 1.65, 0, .18, TRIM)


def ground_floor(f):
    rect(f, 0, f.L, 1.6, 5.8, STONE)
    for k in range(8): y = 1.65+k*.52; slab(f, 0, f.L, y+.44, y+.50, 0, .02, JOINT)
    for u in (0, f.L-.5): slab(f, u, u+.5, 1.65, 5.8, 0, .09, STONE2)
    cornice(f, 0, f.L, 5.8, .28, False)


def upper_floor(f):
    rect(f, 0, f.L, 6.2, 10.2, BRICK)
    for k in range(int(3.9/.2)): slab(f, 0, f.L, 6.35+k*.2, 6.37+k*.2, 0, .008, (.62, .50, .30))
    for k in range(8):
        y, w = 6.3+k*.49, .75 if k % 2 else .5
        for u0, u1 in ((0, w), (f.L-w, f.L)): slab(f, u0, u1, y, y+.44, 0, .09, TRIM)
    rect(f, 0, f.L, 10.2, 10.45, TRIM, .04); cornice(f, -.2, f.L+.2, 10.45, .6, True)


def framed(f, u, y, h):
    rect(f, u-.72, u+.72, y-.12, y+h+.15, TRIM, .09)
    window(f, u, y, 1.05, h, 0, .11)
    slab(f, u-.85, u+.85, y-.22, y-.1, 0, .25, TRIM)
    slab(f, u-.78, u+.78, y+h+.25, y+h+.42, 0, .14, TRIM); slab(f, u-.95, u+.95, y+h+.42, y+h+.6, 0, .34, TRIM)
    for s in (-1, 1): slab(f, u+s*.72-.08, u+s*.72+.08, y+h+.1, y+h+.42, 0, .22, TRIM)


def walls(r, fronts={}, skip=()):
    for i, (p, q) in enumerate(zip(r, r[1:]+r[:1])):
        if i in skip: continue
        f = F(p, q, r); basement(f); ground_floor(f); upper_floor(f)
        if i in fronts: fronts[i](f); continue
        n = max(1, int(f.L/3.4))
        for k in range(n):
            u = f.L*(k+.5)/n
            framed(f, u, 2.6, 2.4); framed(f, u, 6.9, 2.5)
            rect(f, u-.45, u+.45, .5, 1.25, GLASS, .03)


def hip(r, y, h):
    cx, cz = sum(p[0] for p in r)/4, sum(p[1] for p in r)/4
    big = [(cx+(x-cx)*1.08, cz+(z-cz)*1.04) for x, z in r]
    top = [(cx+(x-cx)*.25, cz+(z-cz)*.6) for x, z in r]
    for i in range(4):
        j = (i+1) % 4
        m = ((big[i][0]+big[j][0])/2-cx, 1, (big[i][1]+big[j][1])/2-cz)
        quad((big[i][0], y, big[i][1]), (big[j][0], y, big[j][1]), (top[j][0], y+h, top[j][1]), (top[i][0], y+h, top[i][1]), jit(ZINC, .02), m)
    roof([top], y+h, ZINC)


def recess(f):
    """the arched door under its little balcony"""
    u = f.L-1.3 if f.L > 3 else f.L/2
    for k in range(6): slab(f, u-1.1, u+1.1, 0, 1.6-k*.27, 0, .4+k*.3, STONE2)
    arch(f, u, 1.6, 4.0, .75, WOOD, TRIM, .08)
    framed(f, u, 6.45, 2.9)
    slab(f, u-1.15, u+1.15, 6.15, 6.35, 0, .9, TRIM)
    slab(f, u-1.1, u+1.1, 7.2, 7.27, .8, .87, IRON)
    for k in range(13): x = u-1.08+k*.18; slab(f, x-.02, x+.02, 6.35, 7.2, .82, .85, IRON)


def tower():
    r = ring(2045.4, 2050.0, -122.0, -117.4)
    for p, q in zip(r, r[1:]+r[:1]):
        f = F(p, q, r); c = f.L/2
        basement(f); ground_floor(f); upper_floor(f)
        arch(f, c, 2.3, 4.2, .55, FRAME, TRIM, .09)
        arch(f, c, 6.9, 8.9, .55, FRAME, TRIM, .09)
        rect(f, 0, f.L, 11.0, 14.0, STONE, 0)
        for u0, u1 in ((.45, c-.95), (c+.95, f.L-.45)):
            rect(f, u0, u1, 11.5, 13.0, BRICK, .03); rect(f, u0, u1, 13.15, 13.6, STONE2, .06)
        arch(f, c, 11.4, 12.9, .45, FRAME, TRIM, .09)
        for u in (0, c-.85, c+.65, f.L-.2): slab(f, u, u+.2, 11.0, 14.0, 0, .12, TRIM)
        cornice(f, -.2, f.L+.2, 14.0, .6, True)
        slab(f, 0, f.L, 15.4, 15.48, 0, .07, IRON)
        for k in range(17): x = .1+k*(f.L-.2)/16; slab(f, x-.02, x+.02, 14.6, 15.4, .02, .05, IRON)
        for u in (0, f.L-.3): slab(f, u, u+.3, 14.55, 15.6, -.1, .12, TRIM)
    roof([r], 14.6, ZINC)
    beam3((*[P(2047.7, -119.7)][0][:1], 14.6, P(2047.7, -119.7)[1]), (P(2047.7, -119.7)[0], 18.0, P(2047.7, -119.7)[1]), .09, .09, IRON)


def hopp():
    wing = ring(2052.2, 2061.2, -125.1, -104.5)
    side = ring(2061.2, 2063.8, -119.0, -104.5)
    back = ring(2045.6, 2052.2, -119.5, -108.0)
    walls(wing); walls(side, skip=(3,)); walls(back, {0: recess}, skip=(1,))
    for r in (wing, back): hip(r, 11.0, 1.6)
    hip(side, 11.0, .7)
    for s, t in ((2054.5, -112.0), (2049.0, -111.0)):
        x, z = P(s, t); box_ = [(x-.4, z-.4), (x+.4, z-.4), (x+.4, z+.4), (x-.4, z+.4)]
        for p, q in zip(box_, box_[1:]+box_[:1]): g = F(p, q, box_); rect(g, 0, g.L, 11.0, 13.8, BRICK, 0); slab(g, -.1, g.L+.1, 13.8, 14.0, 0, .12, TRIM)
    tower()


if __name__ == '__main__':
    hopp()
    cx, cz = P(2054.5, -119)
    eyes = [(2062, -150, 9, 2053, -122, 7), (2035, -143, 16, 2053, -117, 8), (2054, -142, 3, 2052, -120, 6)]
    save('hopp', views=[((*P(a, b), h), (*P(c, d), k)) for a, b, h, c, d, k in eyes], centre=(cx, cz))
