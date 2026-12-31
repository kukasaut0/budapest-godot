"""The Great Market Hall on Fővám tér: blender -b --factory-startup -P tools/blender/market.py [-- preview_folder]
x and z are the city's own, heights count from the ground at the front. u runs across the front from its middle, e out of it (the hall lies at negative e).
writes market_base.npz; tools/hybrid/market_model.py lays the photographed walls on it. Sizes measured on two photographs whose cameras were solved from the
mapped front, 57.2 m wide (published: nave 150 m, six aisles on each side). Guessed: the lower storey of the sides, the back. Colours (1,0,1) become the
photographed brick, (0,1,1) the photographed glazed tiles."""
import math, sys
from pathlib import Path
import numpy as np
sys.path.insert(0, str(Path(__file__).parent)); sys.dont_write_bytecode = True
import stone
from house import *

BRICK, BRICK2, RED, CREAM = (.60, .48, .32), (.52, .38, .25), (.50, .26, .17), (.64, .60, .51)
GREEN, YELLOW, OCHRE, BROWN = (.25, .40, .22), (.80, .65, .25), (.50, .33, .12), (.36, .20, .12)
FOOT, JAMB = (.39, .27, .19), (.24, .17, .13)
ROOF, ROOF2, ZINC, IRON = (.33, .23, .20), (.30, .20, .175), (.46, .50, .48), (.10, .11, .11)
GLAZE = (.16, .20, .23)
ROCK, TILES, DARK_ = (1., 0., 1.), (0., 1., 1.), (.07, .07, .075)

H0, D = A((245, 1145.5)), A((.783, -.622)); O = A((D[1], -D[0]))


def pt(u, e): return H0+D*u+O*e


class F:
    """a wall seen from outside: u to the right, y up, e towards the viewer"""
    def __init__(s, a, d): s.a, s.d = A(a), A(d); s.o = A((s.d[1], -s.d[0]))
    def __call__(s, u, y, e=0.): return (float(s.a[0]+s.d[0]*u+s.o[0]*e), float(y), float(s.a[1]+s.d[1]*u+s.o[1]*e))


MAIN = F(H0, D)


def faces(u0, u1, e0, e1):      # the four walls of a block: front, right, back, left, each with its width
    c = [pt(u0, e1), pt(u1, e1), pt(u1, e0), pt(u0, e0)]
    for a, b in zip(c, c[1:]+c[:1]):
        L = float(np.linalg.norm(b-a)); yield F(a, (b-a)/L), L


def rect(f, u0, u1, y0, y1, col, e=0.):
    sq4(f(u0, y0, e), f(u1, y0, e), f(u1, y1, e), f(u0, y1, e), col)


def box(f, u0, u1, y0, y1, e0, e1, col):
    for a, b in ((u0, u1),):
        rect(f, a, b, y0, y1, col, e1)
        sq4(f(a, y1, e1), f(b, y1, e1), f(b, y1, e0), f(a, y1, e0), col)
        sq4(f(a, y0, e0), f(b, y0, e0), f(b, y0, e1), f(a, y0, e1), col)
        sq4(f(b, y0, e1), f(b, y0, e0), f(b, y1, e0), f(b, y1, e1), col)
        sq4(f(a, y0, e0), f(a, y0, e1), f(a, y1, e1), f(a, y1, e0), col)


def banded(f, u0, u1, y0, y1, e=0., course=.42):      # yellow brick with a red course every third
    n = max(int((y1-y0)/course+.5), 1)
    for i in range(n):
        a, b = y0+(y1-y0)*i/n, y0+(y1-y0)*(i+1)/n
        col = RED if i % 6 == 4 else BRICK if i % 2 else BRICK2
        k = max(int((u1-u0)/1.6), 1); s = (u1-u0)/k
        for j in range(k): rect(f, u0+j*s, u0+(j+1)*s, a, b, jit(col, .035), e)


def lattice(f, u0, u1, y0, y1, e=.02, s=.75):      # the diamonds of red brick between the arches
    nu, ny = max(int((u1-u0)/s), 1), max(int((y1-y0)/s), 1); a, b = (u1-u0)/nu, (y1-y0)/ny
    for i in range(nu):
        for j in range(ny):
            u, y = u0+a*(i+.5), y0+b*(j+.5); col = RED if (i+j) % 2 == 0 else CREAM
            r = .5 if (i+j) % 2 == 0 else .2
            sq4(f(u-a*r, y, e), f(u, y-b*r, e), f(u+a*r, y, e), f(u, y+b*r, e), col)


def arch(f, u, y, w, h, fill=GLAZE, ring=.3, e=.06, bars=0, stripes=True, n=14, deep=.16):
    """a round-headed opening w wide and h high, its ring of bricks alternately red and cream"""
    r = w/2; sp = y+h-r
    rect(f, u-r, u+r, y, sp, fill, e)
    for i in range(n):
        t0, t1 = math.pi*i/n, math.pi*(i+1)/n
        a, b = f(u+r*math.cos(t0), sp+r*math.sin(t0), e), f(u+r*math.cos(t1), sp+r*math.sin(t1), e)
        tri(f(u, sp, e), a, b, fill)
    if ring:
        k = max(int(math.pi*(r+ring)/.5), 7) | 1
        for i in range(k):
            t0, t1 = math.pi*i/k, math.pi*(i+1)/k
            p = lambda R, t: f(u+R*math.cos(t), sp+R*math.sin(t), e+deep)
            sq4(p(r, t0), p(r+ring, t0), p(r+ring, t1), p(r, t1), jit(RED if stripes and i % 2 else CREAM, .03))
            sq4(f(u+r*math.cos(t0), sp+r*math.sin(t0), e), p(r, t0), p(r, t1), f(u+r*math.cos(t1), sp+r*math.sin(t1), e), CREAM)
        for s in (-1, 1):
            box(f, u+s*(r+ring/2)-ring/2, u+s*(r+ring/2)+ring/2, y, sp, e, e+deep*.8, CREAM if stripes else BRICK2)
            box(f, u+s*(r+ring/2)-ring/2-.06, u+s*(r+ring/2)+ring/2+.06, sp-.18, sp+.02, e, e+deep+.08, CREAM)
    if bars:
        for i in range(1, bars+1):
            v = u-r+w*i/(bars+1); top = sp+math.sqrt(max(r*r-(v-u)**2, 0))
            box(f, v-.045, v+.045, y, top, e, e+.07, IRON)
        for i in range(1, int((sp-y)/1.1)+1): box(f, u-r, u+r, y+i*(sp-y)/(int((sp-y)/1.1)+.5)-.04, y+i*(sp-y)/(int((sp-y)/1.1)+.5)+.04, e, e+.07, IRON)
        box(f, u-r, u+r, sp-.06, sp+.06, e, e+.1, IRON)


def round_window(f, u, y, r, e=.1, n=18):
    for i in range(n):
        t0, t1 = TAU*i/n, TAU*(i+1)/n
        p = lambda R, t, d=0.: f(u+R*math.cos(t), y+R*math.sin(t), e+d)
        tri(p(0, 0), p(r, t0), p(r, t1), GLAZE)
        sq4(p(r, t0, .12), p(r+.35, t0, .12), p(r+.35, t1, .12), p(r, t1, .12), RED if i % 2 else CREAM)


def cornice(f, u0, u1, y, out=.45, teeth=True):
    box(f, u0, u1, y, y+.3, 0, out, CREAM); box(f, u0, u1, y+.3, y+.45, 0, out+.12, CREAM); box(f, u0, u1, y-.16, y, 0, out*.5, RED)
    if teeth:
        k = max(int((u1-u0)/.62), 1)
        for i in range(k): u = u0+(u1-u0)*(i+.5)/k; box(f, u-.14, u+.14, y-.62, y-.16, 0, .24, CREAM)


def paint(i, j):      # the glazed tiles of Zsolnay: green diamonds edged with yellow
    a, b = (i+j) % 8, (i-j) % 8
    if a == 0 or b == 0: return YELLOW
    if a == 4 and b == 4: return BROWN
    if a in (1, 7) or b in (1, 7): return OCHRE
    if a in (2, 6) or b in (2, 6): return GREEN
    return YELLOW if ((i+j)//8+(i-j)//8) % 2 else GREEN


def tiles(p0, p1, p2, p3, color=paint, size=.34):
    """a slope: eaves p0-p1, ridge p3-p2 (seen from outside)"""
    p0, p1, p2, p3 = map(np.array, (p0, p1, p2, p3))
    nu = max(int(np.linalg.norm(p1-p0)/size), 2); nv = max(int(np.linalg.norm((p3+p2)/2-(p0+p1)/2)/size), 2)
    g = lambda s, t: tuple((p0+(p1-p0)*s)*(1-t)+(p3+(p2-p3)*s)*t)
    for j in range(nv):
        for i in range(nu):
            a, b, c, d = g(i/nu, j/nv), g((i+1)/nu, j/nv), g((i+1)/nu, (j+1)/nv), g(i/nu, (j+1)/nv)
            col = jit(color(i-nu//2, j), .05); tri(a, b, c, col); tri(a, c, d, col)


def pinnacle(f, u, y, e, h=2.2, s=.3, col=CREAM):
    box(f, u-s, u+s, y, y+h*.55, e-s, e+s, col); box(f, u-s*1.35, u+s*1.35, y+h*.55, y+h*.63, e-s*1.35, e+s*1.35, col)
    p = f(u, y, e); drum(p[0], p[2], y+h*.63, s*.9, .03, h*.37, col, 8); drum(p[0], p[2], y+h-.1, .12, .12, .22, col, 6)


def dormer(f, u, y, e, w=.8, h=1.0):      # on a roof: a little arched window with a gable and a finial
    box(f, u-w/2, u+w/2, y, y+h, e-1.2, e, CREAM); arch(f, u, y+.1, w*.55, h*.8, ring=0, e=e+.02)
    tri(f(u-w/2-.15, y+h, e+.05), f(u+w/2+.15, y+h, e+.05), f(u, y+h+w*.75, e+.05), CREAM)
    for s in (-1, 1):
        a, b = (u+s*(w/2+.15), y+h), (u, y+h+w*.75)
        q = [f(a[0], a[1], e+.1), f(b[0], b[1], e+.1), f(b[0], b[1], e-1.6), f(a[0], a[1], e-1.2)]
        if s < 0: q = q[::-1]
        sq4(*q, GREEN)
    p = f(u, y, e); beam((p[0], y+h+w*.75, p[2]), (p[0], y+h+w*.75+.7, p[2]), .07, .07, IRON)


def plain_box(u0, u1, y0, y1, e0, e1, col): box(MAIN, u0, u1, y0, y1, e0, e1, col)


def base(f, u0, u1, doors, h, col=ROCK, back=-2.2):
    """the lowest metres, which people and cars hide on the photographs: stone foot, brick, dark doorways (middle, width) that go in"""
    x = u0
    for c, w in sorted(doors)+[(u1+9, 0)]:
        r = min(c-w/2, u1)
        if r > x: rect(f, x, r, .75, h, col, 0); box(f, x, r, -1.5, .75, 0, .16, CREAM); box(f, x, r, .75, .87, 0, .22, CREAM)
        if c < u1:
            for u in (c-w/2, c+w/2): sq4(f(u, -1.5, 0), f(u, -1.5, back), f(u, h, back), f(u, h, 0), JAMB); sq4(f(u, h, 0), f(u, h, back), f(u, -1.5, back), f(u, -1.5, 0), JAMB)
            rect(f, c-w/2, c+w/2, -1.5, h, DARK_, back); sq4(f(c-w/2, h, back), f(c+w/2, h, back), f(c+w/2, h, 0), f(c-w/2, h, 0), DARK_); x = c+w/2


def stone_lion(u, e, y, s):      # sits on the shoulders of the gable, looks to the square
    p = pt(u, e); q = lambda du, de: pt(u+du, e+de)
    for du, de, h0, h1, r0, r1 in ((0, -.35, 0, .7, .5, .45), (0, -.15, .6, 1.25, .46, .36), (0, .05, 1.15, 1.75, .42, .3), (0, .22, 1.35, 1.7, .22, .16), (.2, .28, 0, .95, .13, .12), (-.2, .28, 0, .95, .13, .12)): k = q(du, de); drum(k[0], k[1], y+h0, r0, r1, h1-h0, CREAM, 10)


g = MAIN
# ---------------------------------------------------------------- the wings beside the gable
for s in (-1, 1):
    a, b = sorted((s*10.1, s*22.3)); f = F(pt(0, .15), D); m = lambda u: s*u
    base(f, a, b, [(m(12.0), 2.15), (m(16.15), 2.15), (m(20.3), 2.15)], 2.6)
    for y, o, th in ((9.65, .45, .25), (9.9, .75, .22)): box(f, a, b, y, y+th, 0, o, (.47, .43, .35))
    for i in range(int((b-a)/.42)): u = a+(i+.5)*.42; box(f, u-.09, u+.09, 9.35, 9.65, 0, .38, OCHRE)
    box(f, a, b, 5.85, 6.05, 0, .28, CREAM)
    for e0, e1 in ((.95, -4.6), (-10.2, -4.6)):
        q = [g(a, 10.1, e0), g(b, 10.1, e0), g(b, 15.45, e1), g(a, 15.45, e1)]; sq4(*(q if e0 > e1 else [q[1], q[0], q[3], q[2]]), TILES)
    box(MAIN, a, b, 15.35, 15.55, -4.75, -4.45, OCHRE)
    for u in np.arange(a+.3, b, .5): box(MAIN, u-.06, u+.06, 15.55, 15.85, -4.67, -4.53, OCHRE)
    for u in (12.2, 16.2, 20.1):      # dormers with steep gilded gables
        u = m(u); y = 12.0; e = -1.1; box(MAIN, u-.38, u+.38, y-.6, y+.75, e-1.2, e, OCHRE); rect(MAIN, u-.22, u+.22, y-.25, y+.55, GLAZE, e+.02)
        tri(g(u-.5, y+.75, e+.06), g(u+.5, y+.75, e+.06), g(u, y+2.1, e+.06), OCHRE); sq4(g(u-.5, y+.75, e+.06), g(u, y+2.1, e+.06), g(u, y+2.1, e-2.1), g(u-.5, y+.75, e-1.2), OCHRE); sq4(g(u, y+2.1, e+.06), g(u+.5, y+.75, e+.06), g(u+.5, y+.75, e-1.2), g(u, y+2.1, e-2.1), OCHRE); beam(g(u, y+2., e), g(u, y+2.7, e), .09, .09, OCHRE)
    rect(F(pt(0, -10.), -D), -b, -a, -1.5, 10.1, ROCK)

for u0, u1 in ((-22.2, -10.2), (10.2, 22.2), (-9.5, -3.6), (3.6, 9.5)): rect(MAIN, u0, u1, 2.5, 4.6, DARK_, -1.9)

# ---------------------------------------------------------------- the corner towers: 6.3 m wide, 9.6 m deep
E0, E1 = .7, -8.9
for s in (-1, 1):
    a, b = sorted((s*22.3, s*28.5)); f = F(pt(0, E0), D); base(f, a, b, [(s*25.4, 1.9)], 4.0)
    w = F(pt(s*28.5, E0), -O) if s > 0 else F(pt(s*28.5, E1), O); L = E0-E1; c = 4.95 if s > 0 else L-4.95; base(w, 0, L, [(c, 5.1)], 4.0, ROCK, -3.5)
    k = F(pt(s*22.3, E1), O) if s > 0 else F(pt(s*22.3, E0), -O); rect(k, 0, L, -1.5, 14., ROCK); rect(F(pt(0, E1), -D), -b, -a, -1.5, 14., ROCK)
    for (f_, L_) in ((F(pt(a, E0), D), b-a), (F(pt(b, E1), -D), b-a), (F(pt(b, E0), -O), L), (F(pt(a, E1), O), L)):
        for y, o, th in ((13.45, .3, .25), (13.7, .6, .2), (13.9, .85, .22)): box(f_, -o, L_+o, y, y+th, -.3, o, (.47, .43, .35) if y > 13.6 else OCHRE)
        for i in range(int(L_/.42)): u = (i+.5)*.42; box(f_, u-.09, u+.09, 13.1, 13.5, 0, .5, OCHRE)
        box(f_, -.25, L_+.25, 10.25, 10.4, -.2, .25, CREAM); box(f_, -.25, L_+.25, 5.85, 6.05, -.2, .28, CREAM)
    f = F(pt(s*25.4, E0), D)      # the balcony
    box(f, -1.75, 1.75, 5.75, 6.05, 0, 1.15, CREAM); box(f, -1.8, 1.8, 6.85, 7.0, .85, 1.2, CREAM)
    for u in np.arange(-1.65, 1.66, .3): box(f, u-.07, u+.07, 6.05, 6.85, .95, 1.1, CREAM)
    for v in (-1, 1):
        box(f, v*1.7-.08, v*1.7+.08, 6.05, 7.0, 0, 1.1, CREAM)
        for x in (.45, 1.45): box(f, v*x-.16, v*x+.16, 4.7, 5.75, 0, .45, CREAM); box(f, v*x-.16, v*x+.16, 5.2, 5.75, .4, .95, CREAM)
    ra, rb, re0, re1 = a-.7, b+.7, E0+.7, E1-.7; mu = (a+b)/2; top = 25.0; z0, z1 = -2.35, -5.75      # the steep roof with its short ridge
    C = [g(ra, 14.1, re0), g(rb, 14.1, re0), g(rb, 14.1, re1), g(ra, 14.1, re1)]; T = [g(mu-.12, top, z0), g(mu+.12, top, z0), g(mu+.12, top, z1), g(mu-.12, top, z1)]
    for i in range(4): j = (i+1) % 4; sq4(C[i], C[j], T[j], T[i], TILES); beam(C[i], T[i], .2, .2, OCHRE)
    beam(T[0], T[3], .28, .22, OCHRE)
    for z in (z0, z1): k = pt(mu, z); [drum(k[0], k[1], top+h0, r0, r1, h, OCHRE, 8) for h0, r0, r1, h in ((-.9, .5, .16, 1.2), (.3, .22, .14, .15), (.45, .11, .1, .8), (1.25, .24, .2, .15), (1.4, .1, .03, .9))]
    for f_, u, r, L_ in ((F(pt(a, E0), D), (b-a)/2, .7, 0), (F(pt(b, E0), -O), L/2, .7, 0), (F(pt(a, E1), O), L/2, .7, 0)):      # dormers
        e = -.75; y = 15.9; box(f_, u-.42, u+.42, y-.6, y+.8, e-1.4, e, OCHRE); rect(f_, u-.24, u+.24, y-.2, y+.6, GLAZE, e+.02); tri(f_(u-.55, y+.8, e+.06), f_(u+.55, y+.8, e+.06), f_(u, y+2.4, e+.06), OCHRE); beam(f_(u, y+2.3, e), f_(u, y+3., e), .1, .1, OCHRE)
        sq4(f_(u-.55, y+.8, e+.06), f_(u, y+2.4, e+.06), f_(u, y+2.4, e-1.4), f_(u-.55, y+.8, e-1.), OCHRE); sq4(f_(u, y+2.4, e+.06), f_(u+.55, y+.8, e+.06), f_(u+.55, y+.8, e-1.), f_(u, y+2.4, e-1.4), OCHRE)

# ---------------------------------------------------------------- the great gable: its face is a photograph
EG, Q, N = 1.3, 10.1, 9.4; f = F(pt(0, EG), D); base(f, -Q, Q, [(0, 5.2), (5.0, 1.65), (-5.0, 1.65)], 2.6)
for s in (-1, 1):
    k = F(pt(s*Q, EG), -O) if s > 0 else F(pt(s*Q, -1.2), O); rect(k, 0, 2.5, -1.5, 18.2, ROCK)
    for j in range(26): box(k, (0 if s > 0 else 2.5-.5-.3*(j % 2)), (.5+.3*(j % 2) if s > 0 else 2.5), .9+j*.66, 1.5+j*.66, 0, .07, CREAM); box(f, *sorted((s*Q, s*(Q-.55-.3*(j % 2)))), .9+j*.66, 1.5+j*.66, 0, .07, CREAM) if j < 2 else None
    q0, q1 = (s*(Q+1.0), 18.0), (s*2.7, 22.35); u_ = up(O)      # the raking edge with its brackets, a lead slope behind it
    beam(f(*q0, .15), f(*q1, .15), 1.3, .3, (.47, .43, .35), u_); beam(f(q0[0], q0[1]-.28, .05), f(q1[0], q1[1]-.28, .05), .9, .28, OCHRE, u_)
    sq4(*[f(*p) for p in ((q0[0], q0[1]+.17, .8), (q0[0], q0[1]+.17, -2.4), (q1[0], q1[1]+.17, -2.4), (q1[0], q1[1]+.17, .8))][::s], ZINC)
    for k in range(1, 26): v = k/26; u, y = q0[0]+(q1[0]-q0[0])*v, q0[1]+(q1[1]-q0[1])*v; box(f, u-.09, u+.09, y-.75, y-.35, 0, .45, OCHRE)
    box(f, *sorted((s*(Q+1.0), s*(Q-.4))), 17.75, 18.1, -1.2, .85, CREAM); box(f, *sorted((s*(Q+.35), s*(Q-1.4))), 18.1, 19.75, -1.2, .5, CREAM); box(f, *sorted((s*(Q+.5), s*(Q-1.5))), 19.75, 19.95, -1.35, .65, CREAM); stone_lion(s*(Q-.55), EG-.2, 19.95, 1)
box(f, -3.05, 3.05, 21., 23.3, -1.3, .3, BRICK); box(f, -3.5, 3.5, 23.3, 23.75, -1.6, .8, CREAM); box(f, -3.2, 3.2, 23.0, 23.3, -1.4, .55, OCHRE); box(f, -2.6, 2.6, 23.75, 24.3, -1.3, .45, CREAM); box(f, -1.15, 1.15, 24.3, 26.0, -.5, .1, CREAM)
for u in (-1.45, -1.05, 1.05, 1.45): pinnacle(f, u, 24.3, .05 if abs(u) > 1.2 else -.4, 3.1, .2)
pinnacle(f, 0, 25.9, -.1, 1.1, .22)
for s in (-1, 1): sq4(*[f(*p) for p in ((s*2.4, 24.3, .2), (s*1.6, 24.3, .2), (s*1.6, 25.3, .2), (s*1.65, 25.3, .2))][::s], CREAM); box(f, s*1.35-.25, s*1.35+.25, 19.9, 22.9, .25, .6, CREAM)
# the porch: a stone arch on pairs of columns, a ledge with a balustrade
box(f, -3.9, -2.45, -1.5, 5.9, 0, .95, CREAM); box(f, 2.45, 3.9, -1.5, 5.9, 0, .95, CREAM); n = 16
for i in range(n):
    t0, t1 = math.pi*i/n, math.pi*(i+1)/n; p = lambda t, e: f(2.45*math.cos(t), 2.75+2.45*math.sin(t), e)
    sq4(p(t0, .95), f(2.45*math.cos(t0), 5.9, .95), f(2.45*math.cos(t1), 5.9, .95), p(t1, .95), CREAM); sq4(p(t0, -.1), p(t0, .95), p(t1, .95), p(t1, -.1), CREAM)
    for r0, r1, e in ((2.45, 2.75, 1.05), (2.75, 3.0, 1.0)): sq4(*[f(r*math.cos(t), 2.75+r*math.sin(t), e) for r, t in ((r0, t0), (r1, t0), (r1, t1), (r0, t1))], CREAM if r0 < 2.5 else (.56, .51, .42))
rect(f, -2.45, 2.45, 2.6, 5.3, DARK_, -.05)
for i in range(1, 9): box(f, -2.45+i*.545-.03, -2.45+i*.545+.03, 2.75, 2.75+math.sqrt(max(2.4**2-(-2.45+i*.545)**2, 0)), 0, .08, IRON)
box(f, -2.45, 2.45, 2.7, 2.85, 0, .12, IRON)
for s in (-1, 1):
    for u in (2.85, 3.5): p = f(s*u, 0, 1.25); drum(p[0], p[2], -.2, .34, .34, 1.1, CREAM, 12); drum(p[0], p[2], .9, .23, .19, 3.9, CREAM, 14); drum(p[0], p[2], 4.8, .2, .36, .5, CREAM, 12); box(f, s*u-.36, s*u+.36, 5.3, 5.45, .9, 1.6, CREAM)
box(f, -4.15, 4.15, 5.45, 5.75, 0, 1.6, CREAM); box(f, -4.3, 4.3, 5.75, 6.0, 0, 1.8, CREAM)

# ---------------------------------------------------------------- the nave
tin = lambda i, j: ROOF if (i//7) % 2 else ROOF2; DEEP = -150.
for s in (-1, 1):
    side = F(pt(s*N, DEEP if s < 0 else -.6), O if s < 0 else -O); L = -DEEP-.6
    rect(side, 0, L, 9., 17.4, ROCK)
    for u in np.arange(14.5, L-3, 5.8): arch(side, u, 13.4, 2.8, 3.2, ring=.26, bars=3)
    box(side, 0, L, 17.0, 17.35, 0, .4, OCHRE); box(side, 0, L, 17.35, 17.6, 0, .75, (.47, .43, .35))
    for u in np.arange(.4, L, .84): box(side, u-.12, u+.12, 16.65, 17.0, 0, .35, OCHRE)
    q = [g(s*10.2, 17.6, -.4), g(s*10.2, 17.6, DEEP-.3), g(s*4.7, 21.3, DEEP-.3), g(s*4.7, 21.3, -.4)]
    if s < 0: q = [q[1], q[0], q[3], q[2]]
    tiles(*q, color=tin, size=1.1)
    lantern = F(pt(s*4.4, DEEP if s < 0 else -2.4), O if s < 0 else -O); rect(lantern, 0, L-2, 21.2, 22.4, (.10, .11, .12))
    for u in np.arange(.8, L-2, 1.6): box(lantern, u-.05, u+.05, 21.2, 22.4, 0, .1, ZINC)
    P_ = [(5.0, 22.3), (4.4, 23.0), (3.3, 23.8), (1.8, 24.4), (0, 24.65)]      # the curved lead roof of the lantern
    for (u0, h0), (u1, h1) in zip(P_, P_[1:]):
        for k in range(75): e0, e1 = -2.2-k*1.975, -2.2-(k+1)*1.975; q = [g(s*u0, h0, e0), g(s*u0, h0, e1), g(s*u1, h1, e1), g(s*u1, h1, e0)]; sq4(*(q if s > 0 else [q[1], q[0], q[3], q[2]]), ZINC if k % 2 else (.43, .47, .44))
for e, way in ((-2.3, 1), (DEEP+.05, -1)):
    w = F(pt(0, e), D*way)
    for (u0, h0), (u1, h1) in zip([(5.0, 22.3), (4.4, 23.0), (3.3, 23.8), (1.8, 24.4), (0, 24.65)], [(4.4, 23.0), (3.3, 23.8), (1.8, 24.4), (0, 24.65), (0, 24.65)]):
        for s in (-1, 1): sq4(*[w(*p) for p in ((s*u0, 21.2), (s*u0, h0), (s*u1, h1), (s*u1, 21.2))][::-s], ZINC)
# the back gable, after the photograph from the garden: brick, three windows, two round ones
back = F(pt(0, DEEP-.2), -D); rect(back, -N-.4, N+.4, 8., 17.5, ROCK)
for s in (-1, 1): sq4(*[back(*p) for p in ((0, 17.5), (s*(N+.4), 17.5), (s*2.2, 22.6), (0, 22.6))][::s], ROCK); beam(back(s*(N+.9), 17.5, .1), back(s*2., 22.9, .1), .7, .35, CREAM, up(-O)); box(back, *sorted((s*(N+.6), s*(N-.9))), 17.4, 19.0, -.9, .4, CREAM); arch(back, s*4.9, 9.4, 2.9, 5.0, ring=.45, bars=3); round_window(back, s*4.2, 16.3, .85)
arch(back, 0, 9.4, 4.7, 9.4, ring=.5, bars=5); box(back, -2.2, 2.2, 22.3, 23.6, -.8, .4, BRICK); box(back, -2.5, 2.5, 23.6, 23.9, -1., .6, CREAM)
rect(F(pt(0, -.62), D), -N, N, 9., 17.5, ROCK)

# ---------------------------------------------------------------- six aisles on each side, narrow links between them
W, PITCH, START = 28.45, 23.3, -9.6
for s in (-1, 1):
    S = F(pt(s*W, 0), -O) if s > 0 else F(pt(s*W, -150), O); U = (lambda v, i: 9.6+PITCH*i+v) if s > 0 else (lambda v, i: 150-(9.6+PITCH*i+v))      # v: along one bay, away from the square
    rng = lambda a, b, i: sorted((U(a, i), U(b, i)))
    for i in range(6):
        c = 13.45; lo, hi = 3.4, 23.3
        # the lower storey, hidden on the photographs by a tram stop: arched windows with gratings
        rect(S, *rng(0, PITCH, i), .75, 4.75, ROCK); box(S, *rng(0, PITCH, i), -1.5, .9, 0, .2, CREAM)
        for v in (1.7, 7.3, 11.4, 15.5, 19.8): arch(S, U(v, i), 1.7, 2.0, 2.7, DARK_, .3, bars=3)
        box(S, *rng(0, PITCH, i), 5.9, 6.1, 0, .3, CREAM); [box(S, U(v, i)-.09, U(v, i)+.09, 5.6, 5.9, 0, .22, OCHRE) for v in np.arange(.2, PITCH, .42)]
        # the link: a flat roof behind a cornice
        box(S, *rng(-.2, lo, i), 10.1, 10.4, -.3, .55, (.47, .43, .35)); q = [g(s*N, 10.38, START-PITCH*i), g(s*(W+.3), 10.38, START-PITCH*i), g(s*(W+.3), 10.38, START-PITCH*i-lo), g(s*N, 10.38, START-PITCH*i-lo)]; sq4(*(q if s < 0 else q[::-1]), ROOF2)
        for v in (lo, hi):      # the glazed side walls of the aisle over the links
            e = START-PITCH*i-v; sg = 1 if v == lo else -1; k = F(pt(N if sg*1 > 0 else W, e), D) if sg > 0 else F(pt(W, e), -D); k = F(pt(s*W, e), D*sg) ; x0, x1 = (-(W-N), 0) if s*sg > 0 else (0, W-N)
            rect(k, x0, x1, 10.3, 12.9, ROCK); rect(k, x0+1.2 if x0 == 0 else x0+.4, x1-1.2 if x1 == 0 else x1-.4, 10.6, 12.4, DARK_, .03)
            for u in np.arange(x0+2.2, x1-1., 1.5): box(k, u-.06, u+.06, 10.6, 12.4, .03, .12, ZINC)
        # gable edge and roof
        for v0, sg in ((lo-.6, 1), (hi+.5, -1)):
            p0, p1 = (U(v0, i), 12.75), (U(c, i), 17.95); beam(S(*p0, .25), S(*p1, .25), 1.2, .28, (.47, .43, .35), up(S.o)); beam(S(p0[0], p0[1]-.27, .15), S(p1[0], p1[1]-.27, .15), .75, .26, OCHRE, up(S.o))
            for k in range(1, 24): z = k/24; x, y = p0[0]+(p1[0]-p0[0])*z, p0[1]+(p1[1]-p0[1])*z; box(S, x-.09, x+.09, y-.72, y-.34, 0, .42, OCHRE)
            v = lo+.9 if sg > 0 else hi-.9; box(S, *rng(v-.95, v+.95, i), 12.7, 13.0, -.6, .75, CREAM); cc = S(U(v, i), 13., 0); a_, b_ = rng(v-.7, v+.7, i)
            K0 = [S(a_, 13., .55), S(b_, 13., .55), S(b_, 13., -.8), S(a_, 13., -.8)]; m = (a_+b_)/2; K1 = [S(m-.25, 14.9, .15), S(m+.25, 14.9, .15), S(m+.25, 14.9, -.45), S(m-.25, 14.9, -.45)]; [sq4(K0[j], K0[(j+1) % 4], K1[(j+1) % 4], K1[j], CREAM) for j in range(4)]; sq4(*K1, CREAM)
            e0, e1 = START-PITCH*i-v0, START-PITCH*i-c; q = [g(s*(N-.2), 12.85, e0), g(s*(W+.55), 12.85, e0), g(s*(W+.55), 18.1, e1), g(s*(N-.2), 18.1, e1)]
            if (sg > 0) == (s > 0): q = [q[1], q[0], q[3], q[2]]
            tiles(*q, color=tin, size=1.1)
    rect(S, *sorted((9.6-.75, 9.6)) if s > 0 else (150-9.6, 150-8.85), -1.5, 10.3, ROCK)
    rect(F(pt(0, START-6*PITCH+.0), -D), *sorted((-s*N, -s*W)), -1.5, 12.9, ROCK)

# ---------------------------------------------------------------- the low rooms at the back, up to the mapped outline
tail = [pt(*c) for c in ((28.4, -149.4), (24.9, -152.), (11.7, -165.6), (-6.2, -183.5), (-28.9, -174.2), (-29.0, -149.4))]
for a, b in zip(tail, tail[1:]):
    d = (b-a)/np.linalg.norm(b-a)
    if np.dot(A((d[1], -d[0])), (a+b)/2-pt(0, -160)) < 0: a, b, d = b, a, -d
    L = float(np.linalg.norm(b-a)); t = F(a, d); rect(t, 0, L, .75, 8.6, ROCK); box(t, 0, L, -1.5, .9, 0, .2, CREAM); box(t, 0, L, 8.6, 8.95, -.2, .5, CREAM); box(t, 0, L, 5.0, 5.2, 0, .2, CREAM)
    for u in np.arange(2.4, L-2, 4.2): arch(t, u, 5.5, 1.9, 2.6, ring=.3, bars=2); arch(t, u, 1.6, 2.0, 2.7, DARK_, .3, bars=2)
stone.floor_poly([(float(p[0]), float(p[1])) for p in tail], 8.75, ROOF)
k = pt(-17., -160.); drum(k[0], k[1], 8.7, 1.5, 1.05, 19., BRICK2, 16); drum(k[0], k[1], 27.7, 1.3, 1.3, .6, CREAM, 16); drum(k[0], k[1], 28.3, 1.0, 1.1, 1.2, BRICK2, 16)      # the chimney

mid = pt(0, -60)
def eye(u, e, h): p = pt(u, e); return (float(p[0]), float(p[1]), h)
save('market_base', [(eye(0, 62, 9), eye(0, 0, 13)), (eye(75, 45, 45), eye(0, -35, 8)), (eye(67, 38, 2), eye(20, -10, 11)), (eye(95, -140, 55), eye(0, -90, 8))], (float(mid[0]), float(mid[1])))
