"""The Orthodox cathedral of the Dormition on Petőfi tér, after a photograph: the white front towards the river with its
pediment between two towers under tall dark baroque spires, the nave and round apse behind."""
import math, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import numpy as np
from stone import quad, P, box, lathe, save, jit
import classical
classical.STONE, classical.SHADE, classical.WHITE, classical.BASE = (.86, .85, .81), (.73, .72, .69), (.92, .91, .87), (.79, .78, .74)
classical.FRAME, classical.DOOR = (.55, .55, .52), (.27, .18, .10)
from classical import *

ST, WH, SH = classical.STONE, classical.WHITE, classical.SHADE
GOLD, DARK, VERDI, TIN = (.83, .64, .22), (.10, .12, .13), (.15, .24, .20), (.40, .43, .45)


def pediment(w, u0, u1, h, rise, e):
    um = (u0+u1)/2
    quad(w(u0, h, e), w(u1, h, e), w(um, h+rise, e), w(um, h+rise, e), ST, O(w))
    for a, b in ((u0, um), (um, u1)):
        ha, hb = (h, h+rise) if a == u0 else (h+rise, h)
        quad(w(a, ha, e), w(b, hb, e), w(b, hb, e+.55), w(a, ha, e+.55), SH, (0, -1, 0))
        quad(w(a, ha, e+.55), w(b, hb, e+.55), w(b, hb+.4, e+.55), w(a, ha+.4, e+.55), WH, O(w))
        quad(w(a, ha+.4, e-.3), w(b, hb+.4, e-.3), w(b, hb+.4, e+.55), w(a, ha+.4, e+.55), TIN, (0, 1, 0))
    w.slab(u0, u1, h-.25, h+.1, WH, e+.55)


def helm(c, h, col):
    """the baroque spire: a bell-shaped foot, an open lantern stage, a second swell and the long point with its cross"""
    a0, a1 = TAU_8, math.tau+TAU_8
    lathe(c, [(4.2, h), (4.3, h+.5), (3.5, h+1.2), (2.7, h+2.4), (2.45, h+3.4), (2.9, h+3.7), (2.9, h+4.0), (2.3, h+4.1)], 8, col, a0, a1, .06)
    lathe(c, [(2.3, h+4.1), (2.3, h+8.6), (2.85, h+8.9), (2.85, h+9.3), (2.1, h+9.7), (1.4, h+10.8), (1.7, h+11.4), (1.5, h+11.8), (.85, h+12.3), (.2, h+19.0)], 8, col, a0, a1, .06)
    for i in range(4):
        t = i*math.pi/2; o = (math.cos(t), math.sin(t)); d = (-o[1], o[0]); r = 2.3*math.cos(math.pi/8)+.04
        def at(s, y, e=0.0): return P(c[0]+o[0]*(r+e)+d[0]*s, y, c[1]+o[1]*(r+e)+d[1]*s)
        quad(at(-.5, h+4.7), at(.5, h+4.7), at(.5, h+7.6), at(-.5, h+7.6), (.04, .05, .06), (o[0], 0, o[1]))
        for y in (4.5, 7.7): quad(at(-.75, h+y, .08), at(.75, h+y, .08), at(.75, h+y+.22, .08), at(-.75, h+y+.22, .08), GOLD, (o[0], 0, o[1]))
    for sx in (-1, 1):
        for sz in (-1, 1):
            q = (c[0]+sx*3.0, c[1]+sz*3.0)
            lathe(q, [(.35, h), (.2, h+.6), (.5, h+1.3), (.35, h+1.9), (.1, h+2.2)], 8, col); lathe(q, [(.22, h+2.2), (.3, h+2.5), (0, h+3.0)], 8, GOLD)
    lathe(c, [(.15, h+18.8), (.5, h+19.4), (0, h+19.9)], 8, GOLD)
    box(c, (1, 0), h+19.7, h+21.9, .18, .18, GOLD); box(c, (.275, .962), h+21.0, h+21.25, 1.3, .18, GOLD)


TAU_8 = math.tau/16
A, B = np.array((-329.1, 448.4)), np.array((-321.5, 475.0))
w = wall(A, B, (-.962, .275), .2); L = w.L; TW = 8.2
w.rect(0, L, -2.5, 23.0, ST, 0); w.slab(0, L, -2.5, 1.1, classical.BASE, .25)
h = 1.2
while h < 7.6: w.slab(0, L, h+.06, h+.56, jit(classical.BASE, .02), .08); h += .62
entablature(w, -.2, L+.2, 8.0, 9.6, 0); entablature(w, -.2, L+.2, 20.4, 22.6, 0)
for u in (.45, TW-.45, TW+.9, L-TW-.9, L-TW+.45, L-.45):
    w.slab(u-.55, u+.55, 9.6, 10.3, WH, .4); w.slab(u-.38, u+.38, 10.3, 19.8, WH, .3); w.slab(u-.65, u+.65, 19.6, 20.45, WH, .45)
    w.slab(u-.6, u+.6, 1.1, 8.0, WH, .18)
# doors
for u, wd, hh in ((L/2, 3.2, 5.6), (TW/2, 1.7, 4.2), (L-TW/2, 1.7, 4.2)):
    r = wd/2; arch(w, u, -.3, hh-r, r, classical.DOOR, .14); w.rect(u-.04, u+.04, -.3, hh, DARK, .17)
    archivolt(w, u, hh-r, r, .35, .25); w.slab(u-r-.6, u+r+.6, hh+.55, hh+.9, WH, .5)
for u in (TW/2, L-TW/2):
    arched(w, u, 11.2, 5.4, 1.8, 0); pediment(w, u-1.6, u+1.6, 17.6, .9, .1)
    w.slab(u-1.0, u+1.0, 18.9, 19.8, WH, .16)
    square(w, u, 6.0, 1.3, 1.2, 0, False)
arched(w, L/2, 11.0, 7.0, 2.8, 0); pediment(w, L/2-2.3, L/2+2.3, 18.6, 1.3, .15)
for s in (-1, 1):
    u = L/2+s*3.9
    w.slab(u-.85, u+.85, 11.4, 16.4, WH, .08); arch(w, u, 12.0, 14.9, .6, SH, .11); statue(xz(w, u, .3), 12.0, 1.35, WH)
pediment(w, TW-.3, L-TW+.3, 22.8, 4.6, .15)
w.rect(L/2-.9, L/2+.9, 23.3, 25.0, GOLD, .2); w.rect(L/2-.6, L/2+.6, 23.55, 24.75, (.45, .12, .10), .23)
statue(xz(w, L/2, .1), 27.6, 1.2, WH)
for u in (TW+.3, L-TW-.3): urn(xz(w, u, .1), 23.0, 1.2)

# the two towers
for k, u in enumerate((TW/2, L-TW/2)):
    half = 3.75; c = np.array(xz(w, u, -half-.02))
    pts = [c+w.d*s*half+w.o*t*half for s, t in ((-1, 1), (1, 1), (1, -1), (-1, -1))]
    for a, b in zip(pts, pts[1:]+pts[:1]):
        m = (a+b)/2; o = (m-c)/np.linalg.norm(m-c); f = wall(a, b, o, 0.0); FL = f.L
        f.rect(0, FL, 16.4 if o @ w.o < .5 else 22.6, 33.2, ST, 0)
        entablature(f, -.2, FL+.2, 26.0, 27.2, 0); entablature(f, -.15, FL+.15, 33.0, 34.3, 0)
        for uu in (.45, 1.25, FL-1.25, FL-.45):
            f.slab(uu-.27, uu+.27, 23.0, 26.0, WH, .22); f.slab(uu-.27, uu+.27, 27.2, 33.0, WH, .22)
        square(f, FL/2, 23.4, 1.9, 1.5, 0, False)
        arched(f, FL/2, 27.8, 4.4, 1.8, 0)
        for y in range(10): f.slab(FL/2-.85, FL/2+.85, 28.1+y*.36, 28.25+y*.36, DARK, .09)
        pediment(f, FL/2-2.4, FL/2+2.4, 34.3, 1.5, .1)
    quad(*[P(p[0], 34.3, p[1]) for p in pts], TIN, (0, 1, 0))
    helm(tuple(c), 34.4, DARK if k else VERDI)

# the nave behind, along the mapped walls, with the round apse
FOOT = [(-321.5, 475.0), (-316.4, 473.5), (-317.2, 469.6), (-292.0, 462.7), (-288.7, 458.6), (-287.4, 453.5), (-288.9, 448.6), (-292.4, 444.7),
        (-297.6, 443.3), (-322.6, 450.2), (-323.6, 447.1), (-329.1, 448.4)]
AREA = sum(a[0]*b[1]-b[0]*a[1] for a, b in zip(FOOT, FOOT[1:]+FOOT[:1]))
# the back of the front wall, seen above the nave's roof
quad(*[w(u, h, -.05) for u, h in ((0, 16.0), (L, 16.0), (L, 23.0), (0, 23.0))], SH, (-w.o[0], 0, -w.o[1]))
quad(w(TW-.3, 23.0, -.05), w(L-TW+.3, 23.0, -.05), w(L/2, 27.6, -.05), w(L/2, 27.6, -.05), SH, (-w.o[0], 0, -w.o[1]))
for a, b in zip(FOOT, FOOT[1:]):
    a, b = np.array(a), np.array(b); d = (b-a)/np.linalg.norm(b-a); o = np.array((-d[1], d[0]))
    if AREA > 0: o = -o
    f = wall(a, b, o, .18); FL = f.L
    f.rect(-.1, FL+.1, -2.5, 16.5, ST, 0); f.slab(-.1, FL+.1, -2.5, 1.1, classical.BASE, .2)
    entablature(f, -.2, FL+.2, 15.2, 16.8, 0)
    if FL > 3.6:
        n = max(int(FL/5.2), 1)
        for i in range(n): arched(f, (i+.5)*FL/n, 6.5, 6.0, 1.7, 0)
        for i in range(n+1): u = min(max(i*FL/n, .35), FL-.35); f.slab(u-.3, u+.3, 1.1, 15.2, WH, .2)
# its roof: a ridge from the front to the apse
r0, r1 = np.array((-320.0, 460.6)), np.array((-296.0, 454.0))
ridge = lambda p: P(p[0], 22.4, p[1])
eave = lambda p: P(p[0], 16.8, p[1])
S = [(-317.0, 470.0), (-292.0, 463.0)]; N = [(-322.8, 449.8), (-297.6, 443.0)]
TILE = (.45, .24, .17)
quad(eave(S[0]), eave(S[1]), ridge(r1), ridge(r0), TILE, (0, 1, .5))
quad(eave(N[0]), eave(N[1]), ridge(r1), ridge(r0), TILE, (0, 1, -.5))
apse = [(-292.0, 463.0), (-288.5, 458.8), (-287.2, 453.5), (-288.8, 448.3), (-292.3, 444.4), (-297.6, 443.0)]
for a, b in zip(apse, apse[1:]): quad(eave(a), eave(b), ridge(r1), ridge(r1), jit(TILE, .1), (1, 1, 0))
quad(eave(S[0]), eave(N[0]), ridge(r0), ridge(r0), ST, (-1, 0, 0))

save('ortodox', [((-390, 484, 14), (-322, 459, 24)), ((-360, 420, 40), (-318, 460, 26)), ((-260, 410, 40), (-305, 458, 14))], centre=(-308, 458))
