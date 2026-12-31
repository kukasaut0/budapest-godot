"""The church of Perpetual Adoration on Üllői út (way 254158934): a neo-Gothic front of pale stone with its portal,
rose window and arcaded gallery, the tall tower behind it between two turrets, the nave with its buttresses and roof."""
import math, sys
from pathlib import Path
import numpy as np
sys.path.insert(0, str(Path(__file__).parent))
import classical
classical.STONE = (.80, .755, .65)
from stone import P, tri, quad, box, lathe, jit, Wall, save, TAU

WALL, TRIM, SHADE = (.80, .755, .65), (.875, .845, .76), (.64, .60, .52)
ROOF, GLASS, DOOR, GOLD = (.27, .30, .33), (.07, .11, .16), (.24, .15, .09), (.80, .63, .25)

F = np.array((1612.0, 1573.5)); OUT = np.array((.447, -.894)); D = np.array((.894, .447))
def at(u, s): return F+D*u-OUT*s                                   # u across the front, s back into the church
def p(u, s, h): q = at(u, s); return P(q[0], h, q[1])
OUT3, BACK3 = (OUT[0], 0, OUT[1]), (-OUT[0], 0, -OUT[1])
def side(k): return (D[0]*k, 0, D[1]*k)


def pointed(w, u, sill, spring, r, col, e, seg=7):
    """a pointed opening: two arcs of radius 2r"""
    w.rect(u-r, u+r, sill, spring, col, e)
    out = (w.o[0], 0, w.o[1]); c = w(u, spring, e)
    pts = [(u-r+2*r*math.cos(math.pi/3*i/seg), spring+2*r*math.sin(math.pi/3*i/seg)) for i in range(seg+1)]      # right half
    pts += [(2*u-x, h) for x, h in pts[::-1][1:]]
    for (a, ha), (b, hb) in zip(pts, pts[1:]): q = w(b, hb, e); quad(c, w(a, ha, e), q, q, col, out)


def hood(w, u, spring, r, th, e, col=TRIM, seg=7):
    out = (w.o[0], 0, w.o[1])
    for k in (1, -1):
        for i in range(seg):
            a, b = math.pi/3*i/seg, math.pi/3*(i+1)/seg
            q = lambda rr, t: w(u+k*(-r+rr*math.cos(t)), spring+rr*math.sin(t), e)
            quad(q(2*r, a), q(2*r+th, a), q(2*r+th, b), q(2*r, b), jit(col), out)


def lancet(w, u, sill, spring, r, e=.06):
    pointed(w, u, sill-.15, spring, r+.22, TRIM, e); pointed(w, u, sill, spring, r, GLASS, e+.04)
    w.slab(u-.05, u+.05, sill, spring+r, TRIM, e+.07); hood(w, u, spring, r+.22, .18, e+.14)
    w.slab(u-r-.35, u+r+.35, sill-.4, sill-.15, TRIM, e+.2)


def gablet(w, u, h0, half, rise, e, col=WALL):
    """a steep gable standing on the wall, with its two raking stones and a finial"""
    out = (w.o[0], 0, w.o[1]); apex = w(u, h0+rise, e)
    quad(w(u-half, h0, e), w(u+half, h0, e), apex, apex, col, out)
    for k in (-1, 1):
        quad(w(u+k*(half+.15), h0, e+.14), w(u, h0+rise+.25, e+.14), w(u, h0+rise-.1, e+.14), w(u+k*(half-.2), h0, e+.14), TRIM, out)
    q = w(u, 0, e); lathe((q[0], q[2]), [(.1, h0+rise+.1), (.24, h0+rise+.45), (.08, h0+rise+.7), (0, h0+rise+1.15)], 6, TRIM)


def spire(c, r, h0, h1, n=8, col=ROOF):
    lathe(c, [(r, h0), (r*.5, h0+(h1-h0)*.5), (.06, h1)], n, col, math.pi/n, TAU+math.pi/n)
    lathe(c, [(.09, h1-.2), (.28, h1+.15), (.07, h1+.5)], 8, GOLD)
    box(c, D, h1+.4, h1+1.8, .09, .09, GOLD); box(c, D, h1+1.15, h1+1.24, .7, .09, GOLD)


# --- the front ---------------------------------------------------------------------------------
HW = 8.25
front = Wall(at(-HW, 0), at(HW, 0), OUT); M = HW
front.rect(0, 2*HW, 0, 17.0, WALL, .05)
front.slab(0, 2*HW, 0, 1.1, SHADE, .3)
# the portal: orders stepping in, door, tympanum, wimperg
for k, (r, col) in enumerate(((2.75, TRIM), (2.4, SHADE), (2.05, TRIM), (1.7, SHADE))):
    pointed(front, M, 0, 4.0, r, col, .10+k*.04)
pointed(front, M, 0, 4.0, 1.45, DOOR, .28); front.slab(M-1.5, M+1.5, 3.85, 4.15, TRIM, .42)
pointed(front, M, 4.15, 4.3, 1.15, GOLD, .31); front.slab(M-.06, M+.06, 0, 3.85, SHADE, .34)
hood(front, M, 4.0, 2.75, .3, .45)
for k in (-1, 1):
    front.slab(M+k*3.35-.28, M+k*3.35+.28, 0, 8.2, TRIM, .55)
    q = front(M+k*3.35, 0, .35); lathe((q[0], q[2]), [(.42, 8.2), (.3, 8.6), (0, 10.3)], 4, TRIM, math.pi/4, TAU+math.pi/4)
    quad(front(M+k*3.1, 6.3, .6), front(M, 10.3, .6), front(M, 9.7, .6), front(M+k*2.75, 6.3, .6), TRIM, OUT3)
# rose window
def disc(w, u, h, r, col, e, n=24, r0=0.0):
    for i in range(n):
        a, b = TAU*i/n, TAU*(i+1)/n; q = lambda rr, t: w(u+rr*math.cos(t), h+rr*math.sin(t), e)
        quad(q(r0, a), q(r, a), q(r, b), q(r0, b), col, OUT3)
disc(front, M, 11.9, 2.35, TRIM, .65); disc(front, M, 11.9, 1.95, GLASS, .69); disc(front, M, 11.9, .55, TRIM, .74, r0=.35)
for i in range(8):
    t = TAU*i/8; d = (math.cos(t), math.sin(t)); n = (-d[1]*.06, d[0]*.06)
    q = lambda rr, s: front(M+d[0]*rr+n[0]*s, 11.9+d[1]*rr+n[1]*s, .73)
    quad(q(.5, -1), q(1.95, -1), q(1.95, 1), q(.5, 1), TRIM, OUT3)
# side bays: a lancet and a small door each
for k in (-1, 1):
    u = M+k*5.6
    pointed(front, u, 0, 2.7, 1.0, TRIM, .09); pointed(front, u, 0, 2.7, .72, DOOR, .13); hood(front, u, 2.7, 1.0, .2, .2)
    lancet(front, u, 6.2, 10.4, .72)
# the gallery of small arches
front.slab(0, 2*HW, 14.3, 14.6, TRIM, .45); front.slab(0, 2*HW, 16.8, 17.2, TRIM, .55)
for i in range(13):
    u = 1.1+i*(2*HW-2.2)/12
    pointed(front, u, 14.6, 15.85, .42, SHADE, .09); hood(front, u, 15.85, .42, .12, .16)
    for k in (-1, 1): front.slab(u+k*.52-.08, u+k*.52+.08, 14.6, 15.85, TRIM, .25)
gablet(front, M, 17.2, 4.2, 5.2, .25)
disc(front, M, 19.0, .85, TRIM, .31); disc(front, M, 19.0, .62, GLASS, .34)

# --- the turrets at the corners ------------------------------------------------------------------
for k in (-1, 1):
    c = tuple(at(k*(HW+.1), .35))
    lathe(c, [(1.45, 0), (1.45, 1.1), (1.2, 1.3), (1.2, 17.0), (1.45, 17.15), (1.45, 17.5), (1.15, 17.6), (1.15, 22.0), (1.4, 22.2), (1.4, 22.5)], 8, WALL, math.pi/8, TAU+math.pi/8)
    for h in (8.0, 14.3): lathe(c, [(1.2, h), (1.34, h+.15), (1.2, h+.3)], 8, TRIM, math.pi/8, TAU+math.pi/8)
    for i in range(8):
        t = TAU*i/8+math.atan2(OUT[1], OUT[0]); o = np.array((math.cos(t), math.sin(t))); d = np.array((-o[1], o[0])); a = np.array(c)+o*1.08
        w = Wall(a-d*.4, a+d*.4, o); pointed(w, .4, 18.4, 20.7, .28, GLASS, .04)
    spire(c, 1.3, 22.5, 29.0)

# --- the tower ------------------------------------------------------------------------------------
TS, TW = 4.6, 3.5
def square(half): return [at(-half, TS-half), at(half, TS-half), at(half, TS+half), at(-half, TS+half)]
NORM = (OUT, D, -OUT, -D)
def faces(half):
    K = square(half)
    return [(Wall(K[i], K[(i+1) % 4], NORM[i]), 2*half) for i in range(4)]
for w, L in faces(TW):
    w.rect(0, L, 13.0, 30.5, WALL)
    w.slab(-.15, L+.15, 22.6, 23.0, TRIM, .25); w.slab(-.2, L+.2, 30.2, 30.7, TRIM, .3)
    lancet(w, L/2, 18.3, 20.6, .6)
    for u in (L/2-1.35, L/2+1.35):                                 # the belfry's paired openings
        pointed(w, u, 23.6, 27.0, .95, TRIM, .08); pointed(w, u, 23.9, 27.0, .7, (.09, .09, .09), .12); hood(w, u, 27.0, .95, .2, .2)
        for h in np.arange(24.3, 27.2, .5): w.slab(u-.68, u+.68, h, h+.14, SHADE, .2)
    disc(w, L/2, 29.1, .75, TRIM, .08); disc(w, L/2, 29.1, .55, GOLD, .11); w.slab(L/2-.04, L/2+.04, 29.1, 29.55, GLASS, .14)
    gablet(w, L/2, 30.7, 2.4, 4.0, .05)
    for u in (0, L): w.slab(u-.35, u+.35, 13.0, 30.2, TRIM, .3)
for c in square(TW+.05):
    c = tuple(c); lathe(c, [(.62, 30.5), (.62, 33.6), (.8, 33.8), (.8, 34.0)], 8, TRIM); spire(c, .7, 34.0, 38.6, 6, WALL)
T = tuple(at(0, TS))
lathe(T, [(3.55, 30.5), (3.3, 33.0), (3.3, 35.2), (3.55, 35.4), (3.55, 35.7)], 8, WALL, math.pi/8, TAU+math.pi/8)
spire(T, 3.45, 35.7, 56.0)

# --- the nave and choir ----------------------------------------------------------------------------
def roof(s0, s1, half, eave, ridge, col=ROOF, back=True):
    for k in (-1, 1):
        quad(p(k*(half+.35), s0, eave), p(k*(half+.35), s1, eave), p(0, s1, ridge), p(0, s0, ridge), col, (D[0]*k, .8, D[1]*k))
    box(at(0, (s0+s1)/2), OUT, ridge-.1, ridge+.25, s1-s0, .3, SHADE)
    for s, o in ((s0, OUT3),)+(((s1, BACK3),) if back else ()):
        a = p(0, s, ridge); quad(p(-half, s, eave), p(half, s, eave), a, a, WALL, o)

H = 13.0
roof(7.9, 43.0, 8.0, H, 20.0, back=False)
for i in range(10):                                                 # the choir's end
    a, b = math.pi*i/10, math.pi*(i+1)/10; apex = p(0, 43.0, 20.0)
    q = lambda t: p(-7.9*math.cos(t), 43.0+6.9*math.sin(t), H)
    m = (a+b)/2; quad(q(a), q(b), apex, apex, jit(ROOF, .03), (-D[0]*math.cos(m)-OUT[0]*math.sin(m), .8, -D[1]*math.cos(m)-OUT[1]*math.sin(m)))
for k in (-1, 1):                                                   # the low wings beside the front
    c = at(k*10.6, 9.9); K = [at(k*7.9, 7.8), at(k*13.8, 7.8), at(k*13.8, 12.0), at(k*7.9, 12.0)]
    for i in range(4):
        a, b = K[i], K[(i+1) % 4]; m = (a+b)/2-c
        quad(P(a[0], H, a[1]), P(b[0], H, b[1]), P(c[0], 17.0, c[1]), P(c[0], 17.0, c[1]), ROOF, (m[0], 3, m[1]))

# windows and buttresses along the walls
PTS = [(1602.0, 1617.0), (1597.3, 1621.3), (1590.4, 1621.0), (1585.7, 1616.0), (1586.0, 1609.1), (1585.1, 1608.6), (1599.3, 1580.4), (1594.2, 1577.9), (1596.0, 1574.3), (1601.0, 1576.8), (1604.6, 1569.8), (1611.8, 1573.4), (1619.4, 1577.2), (1615.6, 1584.7), (1620.4, 1587.1), (1618.7, 1590.6), (1613.4, 1587.9), (1604.4, 1606.1), (1607.5, 1607.7), (1602.7, 1617.3)]
area = sum(a[0]*b[1]-b[0]*a[1] for a, b in zip(PTS, PTS[1:]+PTS[:1]))
for a, b in zip(PTS, PTS[1:]+PTS[:1]):
    a, b = np.array(a), np.array(b); L = np.linalg.norm(b-a); d = (b-a)/L
    o = np.array((d[1], -d[0]))*(1 if area > 0 else -1)
    if o @ OUT > .9 and abs((a-F) @ OUT) < 5: continue
    w = Wall(a, b, o)
    w.slab(0, L, 0, 1.1, SHADE, .18); w.slab(0, L, H-.5, H+.05, TRIM, .3)
    if L < 3.2: continue
    n = max(int(L/5.0), 1)
    for i in range(n): lancet(w, L*(i+.5)/n, 3.6, 9.0, min(.85, L/n*.22))
    for i in range(n+1):
        u = min(max(L*i/n, .4), L-.4)
        w.slab(u-.4, u+.4, 0, 7.0, WALL, .9); w.slab(u-.35, u+.35, 7.0, 11.4, WALL, .55)
        w.slab(u-.47, u+.47, 6.8, 7.2, TRIM, 1.0); w.slab(u-.42, u+.42, 11.2, 11.6, TRIM, .65)
        q = w(u, 0, .25); lathe((q[0], q[2]), [(.3, 11.6), (.35, H+.6), (0, H+2.3)], 4, TRIM, math.pi/4, TAU+math.pi/4)

C = F+OUT*0
save('orokimadas', [((*(C+OUT*62), 14), (*C, 24)), ((*(C+OUT*30+D*-28), 8), (*C, 20)), ((*(C+D*55+OUT*-10), 30), (*at(0, 22), 12))], tuple(C))
