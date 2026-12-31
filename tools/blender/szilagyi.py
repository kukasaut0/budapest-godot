"""The Reformed church on Szilágyi Dezső tér (Samu Pecz, 1896): red brick, polygonal apses round an octagonal crossing
tower, roofs of coloured Zsolnay tiles, the slim tower at the north-east corner. City coordinates (x east, z south)."""
import math, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
from stone import *

BRICK, BRICK2, PALE = (.64, .33, .235), (.55, .29, .22), (.85, .81, .71)
ORANGE, RUST, GOLD_T, GREEN_T, DARK = (.74, .35, .16), (.53, .22, .15), (.86, .66, .2), (.24, .42, .24), (.30, .21, .19)
FOOT = [(-1199.2, -708.5), (-1196.8, -708.6), (-1197.1, -715.6), (-1189.3, -715.9), (-1188.8, -698.3), (-1199.1, -697.9), (-1201.1, -696.0),
        (-1200.2, -693.0), (-1202.0, -689.7), (-1206.9, -689.2), (-1209.2, -692.0), (-1210.3, -697.0), (-1215.9, -696.0), (-1220.5, -693.5),
        (-1224.2, -697.3), (-1220.7, -703.8), (-1224.6, -708.5), (-1220.7, -712.4), (-1214.7, -707.8), (-1209.5, -708.2), (-1208.2, -714.5),
        (-1203.1, -715.9), (-1200.2, -712.0)]
CROSS = (-1211.0, -702.8)


def inside(p):
    n = 0
    for (x0, z0), (x1, z1) in zip(FOOT, FOOT[1:]+FOOT[:1]):
        if (z0 > p[1]) != (z1 > p[1]) and p[0] < x0+(p[1]-z0)*(x1-x0)/(z1-z0): n += 1
    return n % 2 == 1


def outward(a, b):
    a, b = np.array(a), np.array(b); d = (b-a)/np.linalg.norm(b-a); o = np.array((-d[1], d[0]))
    return (-o if inside((a+b)/2+o*.3) else o), d


def lancet(p, d, o, w, sill, h):
    window(p, d, o, w, sill, h, .05, False)
    archivolt(p, d, o, w, sill+h-w/2, .24, .14, PALE, 8)
    box(np.array(p)+np.array(o)*.1, d, sill-.22, sill, w+.55, .3, PALE, False)


def buttress(p, o, h):
    p, o = np.array(p, float), np.array(o, float); d = (-o[1], o[0])
    for h0, h1, out in ((0, h*.55, 1.1), (h*.55, h*.86, .7)):
        box(p+o*out/2, d, h0, h1, .75, out, jit(BRICK2))
        e = p+o*out
        def at(q, y, s): r = q+np.array(d)*s*.43; return P(r[0], y, r[1])
        quad(at(e+o*.08, h1, -1), at(e+o*.08, h1, 1), at(p, h1+out*1.1, 1), at(p, h1+out*1.1, -1), PALE, (o[0], 1, o[1]))


def rose(p, d, o, h, r):
    p, d, o = np.array(p, float), np.array(d, float), np.array(o, float)
    def at(rad, t, e): q = p+d*rad*math.cos(t)+o*e; return P(q[0], h+rad*math.sin(t), q[1])
    out = (o[0], 0, o[1])
    for i in range(20):
        t0, t1 = TAU*i/20, TAU*(i+1)/20
        quad(at(0, 0, .08), at(r, t0, .08), at(r, t1, .08), at(r, t1, .08), GLASS, out)
        quad(at(r, t0, .2), at(r*1.25, t0, .2), at(r*1.25, t1, .2), at(r, t1, .2), PALE, out)
        quad(at(r*1.25, t0, .14), at(r*1.45, t0, .14), at(r*1.45, t1, .14), at(r*1.25, t1, .14), BRICK2, out)
    for i in range(8):
        t = TAU*i/8; quad(at(.1, t-1.2, .12), at(r, t-.05, .12), at(r, t+.05, .12), at(.1, t+1.2, .12), PALE, out)


def band(pts, h, col=PALE, out=.22, th=.4):
    """a cornice round a closed ring of points"""
    c = np.mean(pts, 0)
    for a, b in zip(pts, pts[1:]+pts[:1]):
        a, b = np.array(a, float), np.array(b, float); L = np.linalg.norm(b-a); d = (b-a)/L; o = np.array((-d[1], d[0]))
        if o @ ((a+b)/2-c) < 0: o = -o
        box((a+b)/2+o*out/2, d, h, h+th, L+out, out+.06, col)
        for i in range(int(L/.7)): box(a+d*(i+.5)*L/int(L/.7)+o*.07, d, h-.28, h, .3, .14, col, False)


def ring(c, r, n, a0=0.0):
    return [(c[0]+r*math.cos(a0+TAU*i/n), c[1]+r*math.sin(a0+TAU*i/n)) for i in range(n)]


def tiles(c, r, h0, h1, n, a0, tip=.12, zig=True):
    """a pyramid of glazed tiles: courses of two reds, a zigzag of yellow and green at the foot, gold hips"""
    k = max(int((h1-h0)/.45), 6)
    def pt(i, f): t = a0+TAU*i/n; rr = r*(1-f)+tip*f; return np.array((c[0]+rr*math.cos(t), h0+(h1-h0)*f, c[1]+rr*math.sin(t)))
    for s in range(n):
        tm = a0+TAU*(s+.5)/n; out = (math.cos(tm), r/(h1-h0), math.sin(tm))
        for j in range(k):
            f0, f1 = j/k, (j+1)/k; m = max(int(8*(1-f0)), 2)
            for q in range(m):
                u, v = q/m, (q+1)/m
                a = pt(s, f0)*(1-u)+pt(s+1, f0)*u; b = pt(s, f0)*(1-v)+pt(s+1, f0)*v; e = pt(s, f1)*(1-v)+pt(s+1, f1)*v; f = pt(s, f1)*(1-u)+pt(s+1, f1)*u
                col = ORANGE if (j//2+q) % 3 else RUST
                if j % 7 == 5: col = RUST
                quad(P(*a), P(*b), P(*e), P(*f), jit(col, .07), out)
        if zig:
            nz = np.array(out)/np.linalg.norm(out)*.07
            def on(u, f): return pt(s, f)*(1-u)+pt(s+1, f)*u+nz
            for q in range(3):
                u = q/3
                quad(P(*on(u, .04)), P(*on(u+1/3, .04)), P(*on(u+1/6, .2)), P(*on(u+1/6, .2)), GOLD_T, out)
                quad(P(*(on(u+.07, .055)+nz*.3)), P(*(on(u+1/3-.07, .055)+nz*.3)), P(*(on(u+1/6, .14)+nz*.3)), P(*(on(u+1/6, .14)+nz*.3)), GREEN_T, out)
        a, b = pt(s, 0), pt(s, 1); side = np.array((-math.sin(a0+TAU*s/n), 0, math.cos(a0+TAU*s/n)))*.14
        up = np.array((math.cos(a0+TAU*s/n)*.12, .06, math.sin(a0+TAU*s/n)*.12))
        quad(P(*(a-side+up)), P(*(a+side+up)), P(*(b+side*.4+up)), P(*(b-side*.4+up)), GOLD_T, tuple(up))


def spike(c, h, s=1.0):
    lathe(c, [(.3*s, h-.2), (.14*s, h+.5*s), (.34*s, h+.85*s), (.34*s, h+1.05*s), (.09*s, h+1.3*s), (.07*s, h+2.4*s), (.2*s, h+2.55*s), (0, h+2.8*s)], 8, IRON)


# the walls follow the mapped plan
for a, b in zip(FOOT, FOOT[1:]+FOOT[:1]):
    o, d = outward(a, b); a, b = np.array(a), np.array(b); L = np.linalg.norm(b-a)
    a2, b2 = a+o*.22, b+o*.22
    seg_wall(a2-d*.15, b2+d*.15, 0, 13.0, o, BRICK, 1.8, .55)
    box((a2+b2)/2+o*.1, d, 0, 1.3, L+.35, .25, PALE)
    box((a2+b2)/2+o*.1, d, 12.6, 13.1, L+.35, .3, PALE)
    if L > 3.4:
        n = max(int(L/3.4), 1)
        for i in range(n):
            p = a2+d*(i+.5)*L/n
            lancet(p, d, o, 1.0, 3.0, 3.2); lancet(p, d, o, .8, 8.2, 3.4)
for a, o in (((-1224.4, -708.5), (-.9, -.3)), ((-1224.0, -697.5), (-.9, .3)), ((-1220.5, -693.6), (-.2, .98)), ((-1220.7, -712.4), (-.2, -.98)),
             ((-1207.0, -689.4), (-.3, .95)), ((-1201.9, -689.9), (.7, .7)), ((-1207.5, -715.4), (-.6, -.8)), ((-1202.5, -715.8), (.3, -.95))):
    buttress(a, np.array(o)/np.linalg.norm(o), 14.5)

# the four apses, higher than the walls between them
for c, r in (((-1204.8, -694.3), 4.7), ((-1204.8, -711.0), 4.7), ((-1219.8, -698.2), 4.1), ((-1219.9, -707.9), 4.1)):
    away = math.atan2(c[1]-CROSS[1], c[0]-CROSS[0]); a0 = away-TAU/16
    pts = ring(c, r, 8, a0)
    for i, (a, b) in enumerate(zip(pts, pts[1:]+pts[:1])):
        a, b = np.array(a), np.array(b); m = (a+b)/2; o = (m-c)/np.linalg.norm(m-c); d = (b-a)/np.linalg.norm(b-a)
        seg_wall(a, b, 12.9, 16.6, o, BRICK, 1.5, .5)
        if o @ (np.array(c)-CROSS) > -1: lancet(m, d, o, .9, 13.2, 3.0)
    band(pts, 16.6)
    tiles(c, r+.35, 17.0, 24.2, 8, a0)
    spike(c, 24.0, .8)

# the crossing: an octagon with round windows and a little arcade, under its tall tiled cap
a0 = TAU/16
pts = ring(CROSS, 7.0, 8, a0)
for a, b in zip(pts, pts[1:]+pts[:1]):
    a, b = np.array(a), np.array(b); m = (a+b)/2; o = (m-CROSS)/np.linalg.norm(m-CROSS); d = (b-a)/np.linalg.norm(b-a); L = np.linalg.norm(b-a)
    seg_wall(a, b, 12.8, 29.0, o, (.70, .42, .29), 1.5, .5)
    rose(m, d, o, 22.0, 1.25)
    for i in range(4): lancet(a+d*(i+.5)*L/4, d, o, .55, 25.4, 2.1)
    box(a+o*.1, d, 13, 29, .5, .4, BRICK2)
band(pts, 24.6, out=.18, th=.3); band(pts, 29.0, out=.4, th=.6)
tiles(CROSS, 7.6, 29.6, 42.5, 8, a0)
for i in range(8):
    t = a0+TAU*(i+.5)/8; u = np.array((math.cos(t), math.sin(t))); q = np.array(CROSS)+u*6.2; d = (-u[1], u[0])
    def at(s, y, e=0.0): r = q+np.array(d)*s+u*e; return P(r[0], y, r[1])
    quad(at(-.8, 30.3, .2), at(.8, 30.3, .2), at(0, 32.3, .2), at(0, 32.3, .2), PALE, (u[0], 0, u[1]))
    quad(at(-.35, 30.5, .24), at(.35, 30.5, .24), at(0, 31.4, .24), at(0, 31.4, .24), DARK, (u[0], 0, u[1]))
spike(CROSS, 42.3, 1.3)


def roof_arm(x0, x1, zc, half, eave, ridge):
    """a tiled saddle roof along x with gables of brick at x1"""
    for s in (-1, 1):
        k = 14
        for j in range(k):
            f0, f1 = j/k, (j+1)/k
            for q in range(12):
                u, v = x0+(x1-x0)*q/12, x0+(x1-x0)*(q+1)/12
                def at(x, f): return P(x, eave+(ridge-eave)*f, zc+s*half*(1-f))
                col = ORANGE if (j//2+q) % 3 else RUST
                if j == 2: col = GOLD_T if q % 2 else GREEN_T
                quad(at(u, f0), at(v, f0), at(v, f1), at(u, f1), jit(col, .07), (0, half, s*(ridge-eave)))
    box(((x0+x1)/2, zc), (1, 0), ridge-.12, ridge+.18, x1-x0, .4, GOLD_T)


# the arm towards the river with its great gable, rose window and door
ZC, HALF = -703.4, 5.1
X = -1188.75
seg_wall((X, ZC-HALF), (X, ZC+HALF), 13, 16.5, (1, 0), BRICK, 1.5, .5)
for i in range(16):
    h0, h1 = 16.5+i*.5, 16.5+(i+1)*.5; w = HALF*(1-(h0-16.5)/8.4)
    seg_wall((X, ZC-w), (X, ZC+w), h0, h1, (1, 0), BRICK, 1.3, .5)
for s in (-1, 1):
    def at(f, y, e): return P(X+e, y, ZC+s*(HALF+.35)*(1-f))
    quad(at(0, 16.4, .25), at(1, 24.9, .25), at(1, 25.5, .25), at(0, 17.0, .25), PALE, (1, 0, 0))
    quad(at(0, 17.0, .25), at(1, 25.5, .25), at(1, 25.5, -.5), at(0, 17.0, -.5), PALE, (0, 1, s))
    pinnacle(X, ZC+s*HALF, 16.6, .6, 2.2)
spike((X, ZC), 25.2, .8)
roof_arm(-1208, X-.3, ZC, HALF+.3, 16.6, 24.4)
for s in (-1, 1):
    seg_wall((-1204, ZC+s*HALF), (X, ZC+s*HALF), 13, 16.6, (0, s), BRICK, 1.6, .5)
    box(((-1204+X)/2, ZC+s*(HALF+.12)), (1, 0), 16.3, 16.75, X+1204, .3, PALE)
rose((X, ZC), (0, 1), (1, 0), 16.2, 1.9)
for z in (-1.1, 0, 1.1): lancet((X, ZC+z), (0, 1), (1, 0), .55, 20.0, 2.0 if z else 2.6)
flat_arch((X+.25, ZC), (0, 1), (1, 0), 3.4, 0, 4.4, (.30, .18, .10), .12)
for i, col in enumerate((PALE, BRICK2, PALE)): archivolt((X+.25, ZC), (0, 1), (1, 0), 3.4+i*.6, 4.4, .3, .3-i*.05, col, 12)
quad(P(X+.4, 6.4, ZC-2.9), P(X+.4, 6.4, ZC+2.9), P(X+.4, 9.8, ZC), P(X+.4, 9.8, ZC), PALE, (1, 0, 0))
quad(P(X+.45, 6.8, ZC-2.1), P(X+.45, 6.8, ZC+2.1), P(X+.45, 9.2, ZC), P(X+.45, 9.2, ZC), BRICK2, (1, 0, 0))
for z in (-4.4, 4.4): buttress((X+.1, ZC+z), (1, 0), 14.5)
# the saddle roofs over the low spans between the apses
tiles((-1212, -703), 10.5, 13.0, 20.0, 8, TAU/16, 6.5, False)

# the tower
TC, TW, TD = (-1193.2, -712.3), 7.6, 7.0
corners = [(TC[0]+sx*TW/2, TC[1]+sz*TD/2) for sx, sz in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
for a, b in zip(corners, corners[1:]+corners[:1]):
    a, b = np.array(a), np.array(b); m = (a+b)/2; o = (m-TC)/np.linalg.norm(m-TC); d = (b-a)/np.linalg.norm(b-a)
    seg_wall(a+o*.1, b+o*.1, 0, 30.0, o, BRICK2, 1.4, .5)
    lancet(m+o*.1, d, o, 1.0, 5.0, 3.2); lancet(m+o*.1, d, o, .8, 11.5, 3.0)
    for s in (-.7, .7): lancet(m+d*s+o*.1, d, o, .8, 18.0, 4.2)
    lancet(m+o*.1, d, o, .7, 25.0, 2.6)
for c in corners:
    o = (np.array(c)-TC)/np.linalg.norm(np.array(c)-TC)
    for u in ((np.sign(o[0]), 0), (0, np.sign(o[1]))): buttress(np.array(c)-np.array((np.sign(o[0]), np.sign(o[1])))*.4+np.array(u)*.4, u, 27.0)
    pinnacle(c[0], c[1], 30.4, .85, 3.6)
band(corners, 15.8, out=.2, th=.35); band(corners, 30.0, out=.35, th=.55)
a0 = TAU/16
oct_ = ring(TC, 3.6, 8, a0)
for a, b in zip(oct_, oct_[1:]+oct_[:1]):
    a, b = np.array(a), np.array(b); m = (a+b)/2; o = (m-TC)/np.linalg.norm(m-TC); d = (b-a)/np.linalg.norm(b-a)
    seg_wall(a, b, 30.4, 41.0, o, BRICK2, 1.2, .5)
    lancet(m, d, o, 1.2, 31.8, 4.8)
    if abs(o[0]) > .9 or abs(o[1]) > .9:
        rose(m, d, o, 38.8, .9)
        quad(*[P(m[0]+d[0]*s+o[0]*.15, y, m[1]+d[1]*s+o[1]*.15) for s, y in ((-1.5, 41.0), (1.5, 41.0), (0, 44.2), (0, 44.2))], PALE, (o[0], 0, o[1]))
    pinnacle(a[0], a[1], 41.2, .4, 2.0)
band(oct_, 37.0, out=.2, th=.3); band(oct_, 41.0, out=.3, th=.5)
k = 30
for i in range(k):
    f0, f1 = i/k, (i+1)/k
    col = PALE if i in (9, 19) else (.36, .235, .2)
    lathe(TC, [(3.6*(1-f0)+.2*f0, 41.5+18.0*f0), (3.6*(1-f1)+.2*f1, 41.5+18.0*f1)], 8, col, a0, TAU+a0, .08)
spike(TC, 59.3, 1.2)

save('szilagyi', [((-1150, -665, 30), (-1208, -705, 22)), ((-1262, -680, 30), (-1208, -703, 20)), ((-1190, -745, 18), (-1200, -708, 24))], CROSS)
