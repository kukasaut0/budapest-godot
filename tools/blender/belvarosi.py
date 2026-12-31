"""The Inner City Parish Church at the Elisabeth Bridge on its mapped outline: blender -b --factory-startup -P tools/blender/belvarosi.py [-- preview_folder]
writes belvarosi_base.npz and the photographed panels; tools/hybrid/belvarosi_model.py joins them. The baroque west front and all faces of the two towers
wear straightened photographs (tools/hybrid/belvarosi_flat.py, heights from them); the nave with its aisles and the Gothic stone choir are modelled.
Plan: s along the west front from its north corner, t eastwards into the church, h above the square."""
import math, sys
from pathlib import Path
import numpy as np
sys.path.insert(0, str(Path(__file__).parent)); sys.dont_write_bytecode = True
import stone
from stone import quad, tri, jit, P, TAU, GLASS
from sheets import wall, poly, pane, opening, save_panels

A0 = np.array((-232.1, 581.9)); D = np.array((-218.9, 610.9))-A0; W = float(np.linalg.norm(D)); D /= W; N = np.array((D[1], -D[0]))      # N: eastwards, into the church
STONE = (1., 0., 1.)      # becomes the repeated piece of yellow wall
YELLOW, GREY, ASHLAR, PALE, ROOF = (.81, .74, .55), (.66, .68, .70), (.64, .58, .46), (.74, .70, .61), (.52, .23, .15)
COPPER, DARK, GOLD, SLATE, WOOD = (.40, .62, .50), (.25, .40, .34), (.72, .55, .20), (.24, .26, .29), (.30, .16, .08)


def xz(s, t): return A0+D*s+N*t
def at(s, t, h): p = xz(s, t); return P(p[0], h, p[1])
def side(a, b): return wall(xz(*a), xz(*b))      # a: left end seen from outside
def out(f): return (f.o[0], 0, f.o[1])
def face(f, u0, u1, h0, h1, col, e=0.): quad(f(u0, h0, e), f(u1, h0, e), f(u1, h1, e), f(u0, h1, e), col, out(f))


def slab(f, u0, u1, h0, h1, col, e):
    face(f, u0, u1, h0, h1, col, e)
    for h, k in ((h0, -1), (h1, 1)): quad(f(u0, h, 0), f(u1, h, 0), f(u1, h, e), f(u0, h, e), col, (0, k, 0))
    for u, k in ((u0, -1), (u1, 1)): quad(f(u, h0, 0), f(u, h0, e), f(u, h1, e), f(u, h1, 0), col, (k*f.d[0], 0, k*f.d[1]))


def ledge(f, u0, u1, h0, h1, e, s0, s1, k0=None, k1=None):
    """a cornice that stands out and shows the photograph's cornice"""
    k0, k1 = h0 if k0 is None else k0, h1 if k1 is None else k1
    pane('front', f, u0, u1, h0, h1, s0, s1, k0, k1, e)
    for h, k in ((h0, -1), (h1, 1)): quad(f(u0, h, 0), f(u1, h, 0), f(u1, h, e), f(u0, h, e), jit(GREY), (0, k, 0))
    for u, k in ((u0, -1), (u1, 1)): quad(f(u, h0, 0), f(u, h0, e), f(u, h1, e), f(u, h1, 0), jit(GREY), (k*f.d[0], 0, k*f.d[1]))


def slope(a, b, c, d, rows=10):
    """a tiled roof face from the eaves a-b to the ridge d-c, both given as (s, t, h)"""
    a, b, c, d = (np.array(v, float) for v in (a, b, c, d))
    for i in range(rows):
        f0, f1 = i/rows, (i+1)/rows
        quad(at(*(a+(d-a)*f0)), at(*(b+(c-b)*f0)), at(*(b+(c-b)*f1)), at(*(a+(d-a)*f1)), jit(ROOF, .09), (0, 1, 0))


def arch(f, u, w, foot, top, col, e, pointed=False, n=8):
    r = w/2; rise = r*(1.5 if pointed else 1); spring = top-rise
    top_ = [(u+r*math.cos(math.pi*i/(2*n)), spring+rise*(math.sin(math.pi*i/(2*n))**(.8 if pointed else 1))) for i in range(2*n+1)]
    ring = [(u-r, foot), (u+r, foot)]+top_
    for p, q in zip(ring, ring[1:]+ring[:1]): tri(*((f(u, spring, e), f(q[0], q[1], e), f(p[0], p[1], e))), col)


def window(f, u, w, foot, top, pointed=False, trim=PALE):
    arch(f, u, w+.5, foot-.25, top+.3, trim, .06, pointed); arch(f, u, w, foot, top, GLASS, .1, pointed)
    for k in range(1, 3 if w > 1.4 else 2): face(f, u-w/2+w*k/(3 if w > 1.4 else 2)-.05, u-w/2+w*k/(3 if w > 1.4 else 2)+.05, foot, top-w*(.75 if pointed else .5), trim, .13)


def buttress(f, u, w, deep, h, col=ASHLAR, cap=SLATE):
    """two stages with sloping caps"""
    for d, h0, h1 in ((deep, -2, h*.45), (deep*.72, h*.45, h)):
        a, b = u-w/2, u+w/2
        face(f, a, b, h0, h1, jit(col, .05), d)
        for x, k in ((a, -1), (b, 1)):
            o = (k*f.d[0], 0, k*f.d[1]); quad(f(x, h0, 0), f(x, h0, d), f(x, h1, d), f(x, h1, 0), jit(col, .05), o)
            tri(f(x, h1, 0), f(x, h1, d), f(x, h1+d*.55, 0), col) if k > 0 else tri(f(x, h1, d), f(x, h1, 0), f(x, h1+d*.55, 0), col)
        quad(f(a, h1, d+.1), f(b, h1, d+.1), f(b, h1+d*.55, 0), f(a, h1+d*.55, 0), cap, (f.o[0], 1, f.o[1]))


# ---- the west front, photographed
front = side((0, 0), (W, 0))


def holes(rows, deep=.22):
    return [(opening(s, w, h), deep, True) for s, w, h in rows]


poly('front', front, [(0, 0), (W, 0), (W, 18.8), (0, 18.8)], lambda u, h: (u, h), 0.,
     holes([(3.55, 1.55, (12.1, 14.8, 15.55)), (27.7, 1.55, (12.1, 14.8, 15.55)), (8.75, 1.45, (9.2, 12.3, 13.0)), (15.75, 1.75, (9.2, 12.5, 13.35)), (22.55, 1.35, (9.2, 12.3, 12.95)), (16.05, 2.0, (0, 4.6, 5.6))], .3))
poly('front', front, [(.15, 18.8), (7.5, 18.8), (7.5, 36.9), (.15, 36.9)], lambda u, h: (u, h), 0., holes([(3.55, 1.6, (19.9, 23.0, 23.75)), (3.55, 1.6, (28.1, 31.6, 32.35))]))
poly('front', front, [(24.1, 18.8), (31.65, 18.8), (31.65, 36.9), (24.1, 36.9)], lambda u, h: (u, h), 0., holes([(27.75, 1.6, (19.9, 23.0, 23.75)), (27.75, 1.6, (28.1, 31.6, 32.35))]))
GABLE = [(7.5, 18.8), (24.1, 18.8), (24.1, 20.9), (23.0, 21.3), (22.0, 21.9), (21.25, 23.1), (21.25, 25.8), (21.7, 25.95), (15.4, 29.65), (9.2, 25.95), (9.85, 25.8), (9.85, 23.1), (9.15, 21.9), (8.3, 21.3), (7.5, 20.9)]
poly('front', front, GABLE, lambda u, h: (u, h), 0.)
# the screen above the eaves has a back and a top
for p, q in zip(GABLE[1:], GABLE[2:]+GABLE[:1]): quad(front(*p, 0), front(*q, 0), front(*q, -.7), front(*p, -.7), jit(GREY), (0, 1, 0))
for i in range(1, len(GABLE)-1): tri(front(*GABLE[0], -.7), front(*GABLE[i], -.7), front(*GABLE[i+1], -.7), YELLOW)
ledge(front, 5.6, 27.0, 16.7, 18.7, .65, 5.6, 27.0)
ledge(front, 9.2, 21.7, 25.35, 25.95, .4, 9.2, 21.7)
for p, q in (((9.2, 25.95), (15.4, 29.65)), ((15.4, 29.65), (21.7, 25.95))):      # the raking cornices
    quad(front(p[0], p[1], .35), front(q[0], q[1], .35), front(q[0], q[1]+.3, .35), front(p[0], p[1]+.3, .35), GREY, out(front))
    quad(front(p[0], p[1]+.3, -.7), front(q[0], q[1]+.3, -.7), front(q[0], q[1]+.3, .35), front(p[0], p[1]+.3, .35), SLATE, (0, 1, 0))
face(front, 15.33, 15.47, 29.8, 31.9, GOLD, -.3); face(front, 14.85, 15.95, 30.9, 31.05, GOLD, -.29)
for s in (6.6, 24.6): buttress(front, s, 1.9, 2.2, 7.0, (.74, .66, .47))
# the portal's sculpture stands out
pane('front', front, 13.8, 18.2, 5.7, 8.3, 13.8, 18.2, 5.7, 8.3, .45)
for u0, u1, h0, h1 in ((13.8, 18.2, 5.6, 5.75),): slab(front, u0, u1, h0, h1, PALE, .5)

# ---- the towers: the other faces of the photographed front, cornices and copper spires
TOWERS = ((.15, 7.5, 0.), (24.1, 31.65, 0.))
for s0, s1, t0 in TOWERS:
    t1 = s1-s0
    faces = [side((s1, t0), (s1, t1)), side((s1, t1), (s0, t1)), side((s0, t1), (s0, t0))]
    for f in faces:
        poly('front', f, [(0, 18.8), (f.L, 18.8), (f.L, 36.9), (0, 36.9)], lambda u, h: (.2+u, h), 0., holes([(3.35, 1.6, (19.9, 23.0, 23.75)), (3.35, 1.6, (28.1, 31.6, 32.35))]))
    for f in [side((s0, t0), (s1, t0))]+faces:
        for h0, h1, e in ((18.5, 19.0, .35), (27.3, 27.95, .35), (36.35, 37.2, .6)):
            ledge(f, -e, f.L+e, h0, h1, e, .2, 7.5, *((18.55, 19.05) if h0 < 20 else (27.3, 27.95) if h0 < 30 else (36.3, 37.0)))
    mid = ((s0+s1)/2, (t0+t1)/2); c = tuple(xz(*mid)); hw = (s1-s0)/2
    quad(*[at(mid[0]+a*(hw+.55), mid[1]+b*(hw+.55), 37.2) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))], COPPER, (0, 1, 0))
    a0 = math.atan2(-N[1], -N[0])+TAU/16

    def turn(profile, col, n=8): stone.lathe((float(c[0]), float(c[1])), profile, n, col, a0, a0+TAU, .05)

    turn([(4.15, 37.2), (3.75, 37.7), (3.4, 38.8), (3.3, 39.9), (3.05, 40.7), (2.6, 41.2), (2.3, 42.2), (1.9, 43.4)], COPPER)
    turn([(2.15, 43.4), (2.0, 43.6), (1.85, 43.6), (1.85, 45.7)], DARK)
    turn([(1.85, 45.7), (2.25, 46.0), (2.2, 46.3), (1.7, 46.7), (1.6, 47.7), (1.05, 49.5), (.65, 50.1), (.57, 50.4), (.26, 51.3), (.2, 51.6)], COPPER)
    turn([(.15, 51.55), (.45, 51.9), (.45, 52.1), (.1, 52.45)], GOLD)
    for k in range(8):      # the lantern's openings
        a = a0+TAU*(k+.5)/8; o = np.array((math.cos(a), math.sin(a))); r = 1.85*math.cos(TAU/16)
        f = wall(c+o*r+np.array((o[1], -o[0]))*.7, c+o*r-np.array((o[1], -o[0]))*.7)
        if np.dot(f.o, o) < 0: f = wall(f.a+f.d*f.L, f.a)
        arch(f, .7, .8, 44.0, 45.5, GLASS, .05)
    f = side((mid[0]-1, mid[1]), (mid[0]+1, mid[1]))
    for e in (.06, -.06): face(f, .93, 1.07, 52.3, 54.4, GOLD, e); face(f, .5, 1.5, 53.55, 53.7, GOLD, e)

# the lower stage of the towers on the other sides
for faces in ([((9.1, 9.0), (0, 9.0)), ((0, 9.0), (0, 0)), ((9.1, 0), (9.1, 9.0))], [((W, 0), (W, 8.7)), ((W, 8.7), (23.5, 8.7)), ((23.5, 8.7), (23.5, 0))]):
    for a, b in faces:
        f = side(a, b); face(f, 0, f.L, -2, 18.8, STONE)
        for h in (2.8, 9.8): window(f, f.L/2, 1.3, h+1.6, h+4.4)
        slab(f, -.2, f.L+.2, 18.3, 18.8, GREY, .25); slab(f, 0, f.L, 10.6, 11.0, GREY, .15); slab(f, 0, f.L, -2, 1.2, PALE, .15)
        for u in (.5, f.L-.5): slab(f, u-.45, u+.45, 1.2, 18.3, GREY, .1)
    for s0, s1, t1 in ((0, 9.1, 9.0), (23.5, W, 8.7)):
        quad(at(s0, 0, 18.8), at(s1, 0, 18.8), at(s1, t1, 18.8), at(s0, t1, 18.8), SLATE, (0, 1, 0))

# ---- the baroque nave: low aisles with lean-to roofs and buttresses, the clerestory, the steep roof
NL, NR, RIDGE = 7.5, 23.7, 15.55
for a, b, inner, edge, t0, t1 in (((.2, 30), (.2, 9.0), NL, 0.0, 9.0, 30), ((30.3, 8.7), (30.3, 30), NR, 30.6, 8.7, 30)):
    f = side(a, b); face(f, 0, f.L, -2, 9.4, STONE); slab(f, 0, f.L, 9.1, 9.5, GREY, .3); slab(f, 0, f.L, -2, 2.2, ASHLAR, .12)
    n = 5; step = f.L/n
    for i in range(n):
        window(f, step*(i+.5), 1.1, 4.6, 7.4)
        buttress(f, min(max(step*i, .5), f.L-.5), .9, 1.3, 6.0)
    slope((edge, t0, 9.4), (edge, t1, 9.4), (inner, t1, 13.4), (inner, t0, 13.4), 6)
    end = side((0, 30), (NL, 30)) if inner == NL else side((NR, 30), (30.3, 30))
for s, a, b in ((NL, (NL, 30), (NL, 9.0)), (NR, (NR, 8.7), (NR, 30))):
    f = side(a, b); face(f, 0, f.L, 12, 19.0, STONE); slab(f, 0, f.L, 18.5, 19.1, GREY, .35)
    for i in range(5):
        window(f, f.L*(i+.5)/5, 1.3, 14.6, 17.8)
    for i in range(6): u = min(max(f.L*i/5, .35), f.L-.35); slab(f, u-.3, u+.3, 13.2, 18.5, GREY, .25)
slope((NL-.4, 30, 19.0), (NL-.4, .7, 19.0), (RIDGE, .7, 28.3), (RIDGE, 30, 28.3), 14)
slope((NR+.4, .7, 19.0), (NR+.4, 30, 19.0), (RIDGE, 30, 28.3), (RIDGE, .7, 28.3), 14)
f = side((NL, .7), (NR, .7)); tri(f(0, 19, -.01), f(f.L, 19, -.01), f(RIDGE-NL, 28.3, -.01), YELLOW)
for a, b in (((9.1, 9.0), (NL, 9.0)), ((NR, 8.7), (NR+.01, 8.7))):
    f = side(a, b); face(f, 0, f.L, 9.4, 19.0, STONE)

# ---- the Gothic choir: laid stone, tall pointed windows, buttresses, one great hipped roof
CHOIR = [(26.1, 30), (25.9, 49.6), (20.1, 53.8), (12.1, 53.8), (7.0, 48.9), (0, 48.8), (0, 30)]      # round the outside
RING = [(a, b) for a, b in zip(CHOIR, CHOIR[1:])]
for k, (a, b) in enumerate(RING):
    f = side(a, b); stone.seg_wall(xz(*a), xz(*b), -2, 17.6, f.o, ASHLAR, 1.3, .6); slab(f, -.2, f.L+.2, 17.4, 18.1, PALE, .35); slab(f, 0, f.L, -2, 1.3, ASHLAR, .2); slab(f, 0, f.L, 4.2, 4.5, PALE, .15)
    n = max(int(f.L/6.5), 1)
    for i in range(n): window(f, f.L*(i+.5)/n, min(2.2, f.L*.34), 5.6, 15.4, True)
    for i in range(n+1): buttress(f, min(max(f.L*i/n, .45), f.L-.45), .9, 1.5, 13.0, ASHLAR, PALE)
# the walls where the choir stands wider and higher than the nave
for a, b, top in (((0, 30), (NL, 30), 17.8), ((NR, 30), (26.1, 30), 17.8)):
    f = side(a, b); face(f, 0, f.L, 9.0, top, ASHLAR)
R1, R2, EAVE, HIGH = (13.0, 30), (13.0, 44.5), 18.0, 30.5
r1, r2 = (*R1, HIGH), (*R2, HIGH); E = [(a, b, EAVE) for a, b in CHOIR]
slope(E[0], E[1], r2, r1, 16)
for k in range(1, 5): slope(E[k], E[k+1], r2, r2, 12)
slope(E[5], E[6], r1, r2, 16)
f = side((0, 30), (26.1, 30)); tri(f(0, EAVE, 0), f(26.1, EAVE, 0), f(13.0, HIGH, 0), ASHLAR)
p = xz(*R2); stone.lathe((float(p[0]), float(p[1])), [(.25, HIGH-.2), (.12, HIGH+.8), (.3, HIGH+1.1), (0, HIGH+1.6)], 6, DARK)

save_panels('belvarosi')
eye = lambda s, t, h: (*xz(s, t), h)
stone.save('belvarosi_base', [(eye(16, -75, 12), eye(16, 0, 24)), (eye(-55, -35, 30), eye(14, 25, 18)), (eye(60, 85, 45), eye(14, 25, 14))], tuple(xz(16, 25)))
