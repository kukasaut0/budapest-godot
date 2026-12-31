"""The Great Synagogue in Dohány utca with its museum wing: blender -b --factory-startup -P tools/blender/synagogue.py [-- preview_folder]
u runs along the front from between the towers (positive: north-west), e out of the front, heights from the ground. The corners are the mapped outlines,
the towers' 43 m is mapped; all other heights, ornament and colours are from photographs on Wikimedia Commons (looked at only). The tablets carry no real text."""
import math, random, sys
from pathlib import Path
import numpy as np
sys.path.insert(0, str(Path(__file__).parent)); sys.dont_write_bytecode = True
from house import *

BUFF, BUFF2, RED, CREAM, WHITE = (.70, .60, .46), (.67, .57, .44), (.56, .35, .28), (.84, .79, .67), (.87, .85, .79)
DOMEC, GILT, ZINC, ZINC2, WOOD, IRON = (.17, .18, .17), (.83, .66, .24), (.46, .48, .49), (.40, .42, .44), (.25, .16, .11), (.10, .11, .11)
BRICK = (1., 0., 1.)
GLAZE, SHADOW = (.14, .18, .23), (.09, .08, .08)
H0, D, O = A((414.35, 188.0)), A((-.791, -.612)), A((-.612, .791))
def pt(u, e): return H0+D*u+O*e


class F:
    """a wall from corner a to b (both as u, e), seen from outside"""
    def __init__(s, a, b):
        a, b = pt(*a), pt(*b); s.L = float(np.linalg.norm(b-a)); s.a, s.d = a, (b-a)/s.L; s.o = A((s.d[1], -s.d[0]))
    def __call__(s, u, y, e=0.): return (float(s.a[0]+s.d[0]*u+s.o[0]*e), float(y), float(s.a[1]+s.d[1]*u+s.o[1]*e))


def walls_of(P):      # the walls of an outline given as (u, e), turned to look out of it
    def inside_(p):
        n = 0
        for (ax, ay), (bx, by) in zip(P, P[1:]+P[:1]):
            if (ay > p[1]) != (by > p[1]) and p[0] < ax+(p[1]-ay)*(bx-ax)/(by-ay): n += 1
        return n % 2 == 1
    for a, b in zip(P, P[1:]+P[:1]):
        f = F(a, b); m = pt((a[0]+b[0])/2, (a[1]+b[1])/2)+f.o*.3; r = m-H0
        if inside_((float(r@D), float(r@O))): f = F(b, a)
        yield f


def rect(f, u0, u1, y0, y1, col, e=0.): sq4(f(u0, y0, e), f(u1, y0, e), f(u1, y1, e), f(u0, y1, e), col)


def box(f, u0, u1, y0, y1, e0, e1, col):
    rect(f, u0, u1, y0, y1, col, e1)
    sq4(f(u0, y1, e1), f(u1, y1, e1), f(u1, y1, e0), f(u0, y1, e0), col); sq4(f(u0, y0, e0), f(u1, y0, e0), f(u1, y0, e1), f(u0, y0, e1), col)
    sq4(f(u1, y0, e1), f(u1, y0, e0), f(u1, y1, e0), f(u1, y1, e1), col); sq4(f(u0, y0, e0), f(u0, y0, e1), f(u0, y1, e1), f(u0, y1, e0), col)


def banded(f, u0, u1, y0, y1, e=0.):      # brick with a red course every 1.04 m: the photographed wall (hybrid/synagogue_model.py) is laid on this colour
    rect(f, u0, u1, y0, y1, BRICK, e)


def checker(f, u0, u1, y0, y1, e=.04, s=.3):      # the band of little red and white star tiles
    n = max(int((u1-u0)/s), 1); s = (u1-u0)/n; h = (y1-y0)/2
    for i in range(n):
        for j in range(2):
            u, y = u0+s*(i+.5), y0+h*(j+.5); rect(f, u-s/2, u+s/2, y-h/2, y+h/2, RED if (i+j) % 2 else (.78, .62, .48), e)
            sq4(f(u-s*.32, y, e+.01), f(u, y-h*.32, e+.01), f(u+s*.32, y, e+.01), f(u, y+h*.32, e+.01), CREAM)


def disc(f, u, y, r, col, e, n=18):
    for i in range(n): tri(f(u, y, e), f(u+r*math.cos(TAU*i/n), y+r*math.sin(TAU*i/n), e), f(u+r*math.cos(TAU*(i+1)/n), y+r*math.sin(TAU*(i+1)/n), e), col)


def ring(f, u, y, r0, r1, col, e, a0=0., a1=TAU, n=18, alt=None):
    for i in range(n):
        t0, t1 = a0+(a1-a0)*i/n, a0+(a1-a0)*(i+1)/n; p = lambda r, t: f(u+r*math.cos(t), y+r*math.sin(t), e)
        sq4(p(r0, t0), p(r1, t0), p(r1, t1), p(r0, t1), alt if alt and i % 2 else col)


def star(f, u, y, r, col, e, w=.07):      # six points: two triangles of bars
    for s in (math.pi/2, -math.pi/2):
        P = [(u+r*math.cos(s+TAU*j/3), y+r*math.sin(s+TAU*j/3)) for j in range(3)]
        for (a, b), (c, d) in zip(P, P[1:]+P[:1]): beam(f(a, b, e), f(c, d, e), w, w, col, up(f.o))


def rose(f, u, y, r, e=.08, frame=True):
    if frame:
        box(f, u-r*1.45, u+r*1.45, y-r*1.45, y+r*1.45, 0, e-.04, CREAM)
        for su in (-1, 1):
            for sy in (-1, 1): ring(f, u+su*r*1.12, y+sy*r*1.12, r*.1, r*.24, WHITE, e, n=8)
    disc(f, u, y, r, GLAZE, e); ring(f, u, y, r, r*1.14, WHITE, e+.1); ring(f, u, y, r*1.14, r*1.26, RED, e+.05)
    star(f, u, y, r*.94, WHITE, e+.04, max(r*.09, .05)); ring(f, u, y, r*.3, r*.42, WHITE, e+.05, n=12)


def arch(f, u, y, w, h, e=.06, fill=GLAZE, deep=.2, tracery=True, rings=.34):
    """a round-headed window: patterned arch over it, two slim lights under a star rose"""
    r = w/2; sp = y+h-r
    rect(f, u-r, u+r, y, sp, fill, e)
    ring(f, u, sp, 0, r, fill, e, 0, math.pi, 14)
    ring(f, u, sp, r, r+rings*.55, CREAM, e+deep, 0, math.pi, int(10+w*5) | 1, RED)
    ring(f, u, sp, r+rings*.55, r+rings, WHITE, e+deep+.05, 0, math.pi, 14)
    ring(f, u, sp, r+rings, r+rings+.14, RED, e+.05, 0, math.pi, 14)
    for t in np.linspace(0, math.pi, 15)[:-1]:      # the reveal
        t1 = t+math.pi/14
        sq4(f(u+r*math.cos(t), sp+r*math.sin(t), e), f(u+r*math.cos(t), sp+r*math.sin(t), e+deep), f(u+r*math.cos(t1), sp+r*math.sin(t1), e+deep), f(u+r*math.cos(t1), sp+r*math.sin(t1), e), CREAM)
    for s in (-1, 1):
        box(f, u+s*(r+rings/2)-rings/2, u+s*(r+rings/2)+rings/2, y, sp, e-.06, e+deep, CREAM)
        box(f, u+s*(r+rings/2)-rings/2-.05, u+s*(r+rings/2)+rings/2+.05, sp-.2, sp, e, e+deep+.08, WHITE)
    box(f, u-r-rings, u+r+rings, y-.22, y, 0, e+deep+.1, WHITE)
    if not tracery: return
    box(f, u-.05, u+.05, y, sp-r*.1, e, e+.1, WHITE)
    for s in (-1, 1): ring(f, u+s*r/2, sp-r*.45, r/2-.06, r/2+.04, WHITE, e+.08, 0, math.pi, 10)
    ring(f, u, sp+r*.42, r*.38, r*.48, WHITE, e+.09, n=14); star(f, u, sp+r*.42, r*.34, WHITE, e+.07, .05)
    n = max(int((sp-r*.45-y)/.55), 1)
    for i in range(1, n): box(f, u-r, u+r, y+i*(sp-r*.45-y)/n-.025, y+i*(sp-r*.45-y)/n+.025, e, e+.05, CREAM)


def door(f, u, y, w, h, col=SHADOW):
    arch(f, u, y, w, h, .08, col, .35, False, .5)


def frieze(f, u0, u1, y):      # little arches on corbels under the cornice, red behind them
    n = max(int((u1-u0)/.72), 1); s = (u1-u0)/n
    rect(f, u0, u1, y, y+1.05, (.45, .22, .15), .02)
    for i in range(n+1): box(f, u0+s*i-.07, u0+s*i+.07, y, y+.72, 0, .22, CREAM)
    for i in range(n):
        u = u0+s*(i+.5); r = s/2-.07; ring(f, u, y+.66, r*.8, r+.04, CREAM, .2, 0, math.pi, 8)
        for k in (-1, 1): tri(f(u+k*s/2, y+1.05, .2), f(u+k*s/2, y+.66, .2), f(u+k*r*.6, y+1.05, .2), CREAM)
    box(f, u0, u1, y+1.05, y+1.25, 0, .34, WHITE); box(f, u0, u1, y+1.25, y+1.4, 0, .46, CREAM); box(f, u0, u1, y-.15, y, 0, .16, WHITE)


def merlons(f, u0, u1, y, s=.85):      # the carved stones along every roof edge
    n = max(int((u1-u0)/s), 1); s = (u1-u0)/n
    box(f, u0, u1, y, y+.18, -.25, .3, CREAM)
    for i in range(n):
        u = u0+s*(i+.5)
        box(f, u-.3, u+.3, y+.18, y+.42, -.1, .24, WHITE); box(f, u-.24, u+.24, y+.42, y+.95, -.06, .18, WHITE)
        for e in (.18, -.06): ring(f, u, y+.95, 0, .24, WHITE, e, 0, math.pi, 8)
        rect(f, u-.07, u+.07, y+.48, y+.92, (.55, .50, .42), .19); disc(f, u, y+.3, .08, (.55, .50, .42), .25, 8)


def onion(x, z, y, r, gold=True, n=24):
    """a dome on its neck, r = widest radius; returns the top of the finial"""
    pr = [(.70, 0), (.80, .14), (.92, .34), (1.0, .66), (1.01, .92), (.96, 1.18), (.84, 1.45), (.66, 1.70), (.44, 1.92), (.22, 2.10), (.11, 2.24), (.09, 2.45)]
    for (a, h0), (b, h1) in zip(pr, pr[1:]):
        for k in range(n):
            p = lambda rr, h, k: (x+rr*r*math.cos(TAU*k/n), y+h*r, z+rr*r*math.sin(TAU*k/n))
            sq4(p(a, h0, k), p(a, h0, k+1), p(b, h1, k+1), p(b, h1, k), DOMEC if k % 2 else (.20, .21, .20))
    if gold:      # the gilded band of points, above and below a ring
        P = lambda k, rr, h: (x+rr*r*math.cos(TAU*k/n), y+h*r, z+rr*r*math.sin(TAU*k/n))
        for k in range(n):
            sq4(P(k, 1.02, .80), P(k+1, 1.02, .80), P(k+1, 1.025, .98), P(k, 1.025, .98), GILT)
            tri(P(k, 1.03, .98), P(k+1, 1.03, .98), P(k+.5, .96, 1.25), GILT); tri(P(k+1, 1.03, .80), P(k, 1.03, .80), P(k+.5, .96, .50), GILT)
        for k in range(n//2): beam(P(2*k, .71, 0), P(2*k, 1.01, .80), .07, .06, GILT)
    drum(x, z, y+2.45*r, .09*r, .28*r, .2*r, DOMEC, 10); drum(x, z, y+2.65*r, .28*r, .05*r, .3*r, DOMEC, 10)
    beam((x, y+2.9*r, z), (x, y+3.45*r, z), .09, .09, GILT); drum(x, z, y+3.1*r, .03, .12*r, .1*r, GILT, 8); drum(x, z, y+3.2*r, .12*r, .03, .1*r, GILT, 8)
    return y+3.45*r


def turret(u, e, y0, y1, r=.75):      # an eight-sided pier at a corner, ending in its own little onion
    p = pt(u, e); x, z = float(p[0]), float(p[1]); y = y0; i = 0
    while y < y1-.01:
        h, col = ((.62, BUFF), (.22, RED))[i % 2]; i += 1; h = min(h, y1-y); drum(x, z, y, r, r, h, jit(col, .03), 8); y += h
    drum(x, z, y1, r, r*1.35, .25, CREAM, 8); drum(x, z, y1+.25, r*1.35, r*1.35, .2, WHITE, 8); drum(x, z, y1+.45, r*.8, r*.8, .9, CREAM, 8)
    drum(x, z, y1+1.35, r, r, .18, WHITE, 8); onion(x, z, y1+1.5, r*1.12, False, 14)


def facade(f, H, bay=5.4, ground=True, upper=True, u0=0., u1=None):
    """the common wall: base, ground windows, tall upper windows, bands, frieze and merlons"""
    u1 = f.L if u1 is None else u1; L = u1-u0
    banded(f, u0, u1, -1.5, H-2.3); banded(f, u0, u1, H-.9, H); box(f, u0, u1, -1.5, .9, 0, .2, CREAM)
    frieze(f, u0, u1, H-2.3); merlons(f, u0, u1, H)
    checker(f, u0, u1, H-3.2, H-2.5); box(f, u0, u1, H*.34, H*.34+.22, 0, .2, WHITE); checker(f, u0, u1, H*.34-.55, H*.34-.02)
    if L < 2.6: return
    n = max(int(L/bay+.3), 1); s = L/n
    for i in range(n):
        u = u0+s*(i+.5); w = min(s*.48, 2.7)
        if ground: arch(f, u, 1.5, w*.62, H*.34-3.0, rings=.26, tracery=False); 
        if upper: h = min(H*.40, H-3.9-H*.40); arch(f, u, H*.40+.2, w, h)
    for i in range(1, n):
        u = u0+s*i; box(f, u-.28, u+.28, -1.5, H-2.3, 0, .18, BUFF2)
        for y in np.arange(1.2, H-2.6, 1.3): box(f, u-.3, u+.3, y, y+.2, 0, .2, RED)


def roof_tile(p0, p1, p2, p3, size=1.4):      # sheets of zinc with their seams
    p0, p1, p2, p3 = map(np.array, (p0, p1, p2, p3)); nu = max(int(np.linalg.norm(p1-p0)/.8), 1); nv = max(int(np.linalg.norm(p3-p0)/size), 1)
    g = lambda s, t: tuple((p0+(p1-p0)*s)*(1-t)+(p3+(p2-p3)*s)*t)
    for j in range(nv):
        for i in range(nu): sq4(g(i/nu, j/nv), g((i+1)/nu, j/nv), g((i+1)/nu, (j+1)/nv), g(i/nu, (j+1)/nv), jit(ZINC if i % 3 else ZINC2, .03))


def V(u, e, y): p = pt(u, e); return (float(p[0]), float(y), float(p[1]))
def flat(P, y, col): stone.floor_poly([tuple(map(float, pt(*c))) for c in P], y, col)

# ---------------------------------------------------------------- the great hall behind
HALL, HH = [(11.3, -2.3), (11.3, -10.5), (11.9, -54.7), (12.1, -67.2), (-14.5, -67.5), (-15.1, -10.8), (-12.4, -7.6), (-12.4, -2.3)], 19.0
for f in walls_of(HALL):
    if f.L > 20:
        facade(f, HH, 6.2, False, False)
        n = int(f.L/6.2); s = f.L/n
        for i in range(n):
            u = s*(i+.5); arch(f, u, 2.2, 1.7, 4.0, rings=.26); arch(f, u, 7.6, 1.7, 3.6, rings=.26); rose(f, u, 13.9, 1.05, .1)
    else: facade(f, HH, 5.0)
zr = 23.6
for s, ue, ub in ((1, 11.4, 11.9), (-1, -14.8, -14.4)):      # two slopes, the ridge from front to back
    q = [V(ue, -5, HH+.3), V(ub, -67.3, HH+.3), V(-1.4, -67.3, zr), V(-1.4, -5, zr)]
    if s < 0: q = [q[1], q[0], q[3], q[2]]
    roof_tile(*q)
    for e in (-16, -29, -42, -55):      # roof lights
        u0, u1 = (3.5, 6.6) if s > 0 else (-9.4, -6.3); y = lambda u: zr+(HH+.3-zr)*(u+1.4)/((11.6 if s > 0 else -14.6)+1.4)
        for u, v in ((u0, u1),):
            c = [V(u, e, y(u)+.5), V(v, e, y(v)+.5), V(v, e-4, y(v)+.5), V(u, e-4, y(u)+.5)]; sq4(*c, GLAZE)
            for a, b in zip(c, c[1:]+c[:1]): beam(a, b, .2, .7, ZINC2)
for e, a, b in ((-67.4, -14.5, 12.0), (-5.0, -14.8, 11.4)):
    tri(V(a, e, HH), V(b, e, HH), V(-1.4, e, zr), BUFF); tri(V(b, e, HH), V(a, e, HH), V(-1.4, e, zr), BUFF)
flat([(11.4, -2.3), (11.5, -5), (-12.4, -5), (-12.4, -2.3)], HH, ZINC2)

# ---------------------------------------------------------------- the two front pavilions
PH = 17.5
for P, side in (([(-12.4, 1.8), (-12.6, 10.3), (-19.6, 7.5), (-18.8, -7.6), (-12.2, -7.5), (-12.4, -2.3)], -1),
                ([(11.3, 2.2), (11.2, 10.2), (19.0, 10.3), (19.4, 2.3), (19.8, -10.3), (14.3, -10.4), (11.3, -10.5), (11.3, -2.3)], 1)):
    for f in walls_of(P): facade(f, PH, 4.6)
    flat(P, PH-.05, ZINC2)
    for c in (P[1], P[2]): turret(c[0], c[1], -1.5, PH+.4)
    turret(P[0][0]+side*.3, P[0][1]+.3, 9.0, PH+.4, .6)

# the front between the towers and the towers themselves: tools/hybrid/synagogue_model.py
FH = 24.4
# ---------------------------------------------------------------- the museum wing
MUS, MH = [(19.4, 2.3), (19.0, 9.0), (43.4, 9.5), (43.7, -10.0), (35.7, -10.1), (35.5, 2.6)], 13.6
for f in walls_of(MUS):
    mid = f(f.L/2, 0, 1.)
    if f.L > 6 and not (abs(f.o@D) > .9 and (A((mid[0], mid[2]))-H0)@D < 25):
        facade(f, MH, 3.6, False, False)
        n = max(int(f.L/3.6), 1); s = f.L/n
        for i in range(n):
            u = s*(i+.5); door(f, u, .1, 2.2, 4.4); arch(f, u, 6.0, 1.8, 4.2, rings=.28)
    else: facade(f, MH, 3.6, False, False)
flat(MUS, MH-.05, ZINC)
for c in (MUS[1], MUS[2], MUS[3], MUS[4]): turret(c[0]-.5 if c[0] > 30 else c[0]+.5, c[1]-.5 if c[1] > 0 else c[1]+.5, 6.0, MH+.3, .6)

def eye(u, e, h): p = pt(u, e); return (float(p[0]), float(p[1]), h)
save('synagogue_base', [(eye(0, 55, 14), eye(0, 0, 17)), (eye(48, 50, 36), eye(5, -12, 12)), (eye(-55, -10, 34), eye(0, -28, 12)), (eye(3, 16, 9), eye(0, 0, 10))], (414, 188))
