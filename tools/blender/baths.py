"""The Rudas Baths (the Gellért is in gellertbath.py): blender -b --factory-startup -P tools/blender/baths.py [-- preview_folder]
Heights are the city's own (y of the ground at the river front about 7.5), the outlines are the mapped ones (baths_parts.json)."""
import json, math, sys
from pathlib import Path
import numpy as np
sys.path.insert(0, str(Path(__file__).parent)); sys.dont_write_bytecode = True
import stone
stone.STONE, stone.TRIM, stone.SHADE = (.73, .70, .63), (.82, .79, .71), (.57, .54, .47)
from house import *

PARTS.update(json.loads((Path(__file__).parent/'baths_parts.json').read_text()))
for k_ in ('p', 'eave'): PARTS['r9'][k_] = PARTS['r9'][k_][:1]      # the mapped yard is roofed over
BASE = 7.5
WALL.update(gellert=31.1, r1=11.9, r2=14.3, r3=12.2, r4=14.6, r5=15.0, r6=19.6, r7=13.8, r8=15.8, r9=16.0, rk=10.6)
RISE.update(gellert=5.8, r2=3.4, r4=3.4, r5=3.0, r6=3.2, r7=1.6, r8=3.0)
BROWN, AWNING, IRON = (.44, .22, .17), (.47, .20, .14), (.09, .10, .11)
ROOFR, ROOFR2 = (.34, .18, .15), (.29, .15, .13)
VERD, VERD2 = (.45, .66, .55), (.36, .55, .46)
TAN, TAN2 = (.49, .30, .24), (.43, .26, .21)
PINK, CREAM, GREYST = (.80, .66, .59), (.84, .78, .63), (.58, .56, .51)


LET = {'G': [(1, .85, .7, 1), (.7, 1, .25, 1), (.25, 1, 0, .75), (0, .75, 0, .25), (0, .25, .25, 0), (.25, 0, .75, 0), (.75, 0, 1, .2), (1, .2, 1, .45), (1, .45, .55, .45)],
       'E': [(0, 0, 0, 1), (0, 1, 1, 1), (0, .5, .8, .5), (0, 0, 1, 0)], 'L': [(0, 1, 0, 0), (0, 0, 1, 0)], 'R': [(0, 0, 0, 1), (0, 1, .8, 1), (.8, 1, 1, .8), (1, .8, .8, .5), (.8, .5, 0, .5), (.45, .5, 1, 0)], 'T': [(0, 1, 1, 1), (.5, 1, .5, 0)],
       'U': [(0, 1, 0, .2), (0, .2, .25, 0), (.25, 0, .75, 0), (.75, 0, 1, .2), (1, .2, 1, 1)], 'D': [(0, 0, 0, 1), (0, 1, .7, 1), (.7, 1, 1, .7), (1, .7, 1, .3), (1, .3, .7, 0), (.7, 0, 0, 0)], 'A': [(0, 0, .5, 1), (.5, 1, 1, 0), (.22, .4, .78, .4)],
       'S': [(1, .82, .75, 1), (.75, 1, .2, 1), (.2, 1, 0, .78), (0, .78, .2, .55), (.2, .55, .8, .45), (.8, .45, 1, .22), (1, .22, .78, 0), (.78, 0, .22, 0), (.22, 0, 0, .18)]}
LET.update(B=[(0, 0, 0, 1), (0, 1, .75, 1), (.75, 1, .95, .8), (.95, .8, .7, .52), (0, .52, .7, .52), (.7, .52, 1, .28), (1, .28, .75, 0), (.75, 0, 0, 0)], I=[(.5, 0, .5, 1)], N=[(0, 0, 0, 1), (0, 1, 1, 0), (1, 0, 1, 1)],
           O=[(0, .25, 0, .75), (0, .75, .3, 1), (.3, 1, .7, 1), (.7, 1, 1, .75), (1, .75, 1, .25), (1, .25, .7, 0), (.7, 0, .3, 0), (.3, 0, 0, .25)])
LET['É'] = LET['E']+[(.35, 1.14, .7, 1.34)]


def arc(f, o, u, y, r, rz, a0, a1, th, dp, col, e, n=10):
    pts = [(u+r*math.cos(t), y+rz*math.sin(t)) for t in np.linspace(a0, a1, n+1)]
    for (p, q), (s, t) in zip(pts, pts[1:]): beam(f(p, q, e), f(s, t, e), th, dp, col, up(o))


def window(f, o, u, y, w, h, awning=True, trim=PALE):
    sq4(f(u-w/2, y, .05), f(u+w/2, y, .05), f(u+w/2, y+h, .05), f(u-w/2, y+h, .05), stone.GLASS)
    for s in (-1, 1): beam(f(u+s*(w/2+.08), y, .1), f(u+s*(w/2+.08), y+h, .1), .18, .2, trim, up(o))
    beam(f(u, y, .09), f(u, y+h, .09), .07, .07, trim, up(o)); beam(f(u-w/2, y+h*.68, .09), f(u+w/2, y+h*.68, .09), .08, .07, trim)
    beam(f(u-w/2-.25, y-.1, .16), f(u+w/2+.25, y-.1, .16), .36, .18, trim)
    arc(f, o, u, y+h, w/2+.2, .28, 0, math.pi, .16, .24, trim, .12, 7)
    if awning:
        sq4(f(u-w/2, y+h-.05, .12), f(u+w/2, y+h-.05, .12), f(u+w/2, y+h*.66, .42), f(u-w/2, y+h*.66, .42), jit(AWNING, .04))
        beam(f(u-w/2, y+h*.66, .43), f(u+w/2, y+h*.66, .43), .06, .13, AWNING)


def balcony(f, o, u, y, r=1.3, depth=.8):      # half round, on a moulded foot, with an iron rail
    P_ = [(u+r*math.cos(t), depth*math.sin(t)) for t in np.linspace(0, math.pi, 9)]
    for (a, e), (b, g) in zip(P_, P_[1:]):
        sq(f(u, y, 0), f(a, y, e), f(b, y, g), PALE); sq(f(u, y-.25, 0), f(a, y-.25, e), f(b, y-.25, g), SHADE)
        sq4(f(a, y-.25, e), f(b, y-.25, g), f(b, y, g), f(a, y, e), PALE)
        sq4(f(u+(a-u)*.4, y-.85, e*.4), f(u+(b-u)*.4, y-.85, g*.4), f(b, y-.25, g), f(a, y-.25, e), SHADE)
        beam(f(a, y+1., e), f(b, y+1., g), .08, .08, IRON); beam(f(a, y+.12, e), f(b, y+.12, g), .06, .06, IRON)
        for k in range(3):
            v, w = a+(b-a)*k/3, e+(g-e)*k/3; beam(f(v, y, w), f(v, y+1., w), .045, .045, IRON, up(o))


def base_walls(n, y0, col, plinth=True):
    R = rings(n)
    for a, d, o, L in sides(R, .05):
        f = frame(a, d, o); seg_wall(a, a+d*L, -1., WALL[n], o, col, 1.4, .6)
        if plinth and free(n, a, d, o, L, y0+1): beam(f(-.15, y0+.3, .08), f(L+.15, y0+.3, .08), .34, 1.3, SHADE)


def cornice(n, h, col=PALE, size=1.):
    for a, d, o, L in sides(rings(n), .5):
        if not free(n, a, d, o, L, h-.4): continue
        f = frame(a, d, o); beam(f(-.2, h-.16*size, .2*size), f(L+.2, h-.16*size, .2*size), .5*size, .32*size, col); beam(f(-.1, h-.46*size, .1*size), f(L+.1, h-.46*size, .1*size), .26*size, .24*size, SHADE)


def text(f, o, word, u0, y, w, h, gap, col, th, e):      # block letters; u runs against the reader
    for i, ch in enumerate(word):
        for x0, y0, x1, y1 in LET.get(ch, []): beam(f(u0-i*gap-x0*w, y+y0*h, e), f(u0-i*gap-x1*w, y+y1*h, e), th, th*.6, col, up(o))


# ---------------------------------------------------------------- Rudas
def house(n, col, floors, tiles=None, w=1.05, h=1.9, step=2.9, pil=False, ped_every=0):
    base_walls(n, BASE, col)
    H_ = WALL[n]
    for a, d, o, L in sides(rings(n), 2.2):
        if not free(n, a, d, o, L, floors[0]+1): continue
        f = frame(a, d, o); k = max(int(round(L/step)), 1)
        for i, v in enumerate(floors):
            if i: beam(f(0, v-.7, .09), f(L, v-.7, .09), .2, .2, PALE)
            for j in range(k):
                u = L*(j+.5)/k
                if not clear(n, a+d*u+o*1.3, v+h): continue
                if ped_every and i == 0: roman(f, o, u, v, w+.25, h+.9)
                else:
                    window(f, o, u, v, w, h, awning=False)
                    if ped_every and j % ped_every == 0:
                        sq(f(u-w, v+h+.45, .12), f(u+w, v+h+.45, .12), f(u, v+h+1.15, .12), col)
                        for s in (-1, 1): beam(f(u+s*w, v+h+.45, .2), f(u, v+h+1.15, .2), .18, .32, PALE, up(o))
                        beam(f(u-w, v+h+.45, .2), f(u+w, v+h+.45, .2), .16, .34, PALE)
        if pil and L > 6:
            for j in range(k+1):
                u = min(max(L*j/k, .35), L-.35); p = a+d*u+o*.28
                drum(*p, BASE, .3, .26, H_-BASE-.9, PALE, 10); drum(*p, H_-.9, .28, .45, .4, PALE, 10); beam(f(u, H_-.5, .2), f(u, H_-.25, .2), .85, .6, PALE)
    cornice(n, H_)
    if tiles: roof(n, *tiles)
    else: flat_roof(n)


def flat_roof(n):      # dark sheeting behind a low parapet, with rows of glazed skylights and vent boxes
    H_ = WALL[n]; R = rings(n)
    for a, d, o, L in sides(R, .5):
        f = frame(a, d, o); beam(f(0, H_+.3, -.15), f(L, H_+.3, -.15), .34, .65, CREAM); beam(f(-.1, H_+.66, -.12), f(L+.1, H_+.66, -.12), .52, .12, PALE)
    V_, E_ = [], []
    for c_ in R:
        k0 = len(V_); V_ += [Vector((float(p[0]), float(p[1]))) for p in c_]; E_ += [(k0+i, k0+(i+1) % len(c_)) for i in range(len(c_))]
    V2, _, F, *_ = delaunay_2d_cdt(V_, E_, [], 0, 1e-4)
    for t in F:
        if not inside(R, sum(A((V2[i].x, V2[i].y)) for i in t)/3): continue
        T_ = [(V2[i].x, H_+.1, V2[i].y) for i in t]
        if np.cross(np.subtract(T_[1], T_[0]), np.subtract(T_[2], T_[0]))[1] > 0: T_ = [T_[0], T_[2], T_[1]]
        tri(*[P(*p) for p in T_], {'r1': (.67, .66, .62), 'rk': (.24, .24, .25)}.get(n, (.45, .45, .42)))
    a, d, o, L = max(sides(R, 1.), key=lambda s: s[3]); V = np.array(R[0]); c = V.mean(0)
    deep = lambda p, m: all(inside(R, p+A(q)*m) for q in ((1, 0), (-1, 0), (0, 1), (0, -1)))
    k = 0
    for u in np.arange(-36, 36, 3.6):
        for v in np.arange(-12, 12.1, 4.):
            p = c+d*u+o*v
            if not deep(p, 2.4): continue
            k += 1
            if n == 'r1' and k % 5: continue
            if k % 5 == 0: box(p, d, H_, H_+1.0, 1.6, 1.1, (.62, .63, .62), (.45, .46, .46)); continue
            box(p, d, H_, H_+.45, 2.0, 2.0, CREAM, PALE); tip = (p[0], H_+1.15, p[1])
            Q = [(p[0]+d[0]*x+o[0]*z, H_+.46, p[1]+d[1]*x+o[1]*z) for x, z in ((-.9, -.9), (.9, -.9), (.9, .9), (-.9, .9))]
            for q, r_ in zip(Q, Q[1:]+Q[:1]): sq(q, r_, tip, stone.GLASS); sq(r_, q, tip, stone.GLASS); beam(q, tip, .09, .09, PALE)


TL = (TAN, TAN2)
house('r1', GREYST, [8.7], w=.9, h=1.4, step=2.5)
house('r2', (.88, .85, .76), [8.3, 11.6], TL)
house('r3', CREAM, [8.3], h=2.2)
house('r4', (.87, .79, .58), [8.3, 11.8], TL)
house('r5', CREAM, [8.3, 12.0], TL, ped_every=2)
house('r6', CREAM, [15.6], TL, h=2.4)
house('r7', CREAM, [8.2, 11.0], TL, h=1.6, step=2.7, pil=True, ped_every=2)
house('r8', CREAM, [8.3, 12.4], TL, w=1.1, h=2.0, step=3.1)
# the club behind the dome: low dark-roofed pavilions
base_walls('rk', BASE, (.72, .70, .66)); flat_roof('rk')
# the classicist centre towards the river: paired columns under three pediments, the doors and the name
a, b = A((-517.68, 942.54)), A((-501.08, 964.64)); L = float(np.hypot(*(b-a))); d = (b-a)/L; o = A((d[1], -d[0])); f = frame(a, d, o); H7 = WALL['r7']
GOLDEN = (.86, .72, .38)
beam(f(.3, H7+.45, .45), f(L-.3, H7+.45, .45), 1.1, 1.0, CREAM)
for i, u in enumerate((L*.2, L*.5, L*.8)):
    for s_ in (-2.9, -2.1, 2.1, 2.9):
        p = a+d*(u+s_)+o*.85; drum(*p, BASE, .42, .42, 1.2, SHADE, 8); drum(*p, BASE+1.2, .33, .27, H7-BASE-1.9, PALE, 14); drum(*p, H7-.7, .29, .5, .55, PALE, 14)
    beam(f(u-3.5, H7+.15, .75), f(u+3.5, H7+.15, .75), .6, 1.5, PALE); beam(f(u-3.6, H7+1.05, .55), f(u+3.6, H7+1.05, .55), .28, 1.3, PALE)
    sq(f(u-3.4, H7+1.1, .9), f(u+3.4, H7+1.1, .9), f(u, H7+2.9, .9), CREAM); sq(f(u+3.4, H7+1.1, .2), f(u-3.4, H7+1.1, .2), f(u, H7+2.9, .2), CREAM)
    for s_ in (-1, 1): beam(f(u+s_*3.6, H7+1.15, .6), f(u, H7+3.0, .6), .26, 1.1, PALE, up(o))
    arc(f, o, u, H7+1.75, .45, .45, 0, TAU, .14, .12, SHADE, .96, 12); spike(*[f(u, 0, .6)[j] for j in (0, 2)], H7+3.05, .9)
    roman(frame(a+o*.3, d, o), o, u, BASE+.6, 2.4, 3.6)
    if i == 1:
        beam(f(u-2., BASE+4.6, 1.5), f(u+2., BASE+4.6, 1.5), 2.0, .22, (.25, .33, .27))
        for s_ in (-1.8, 1.8): beam(f(u+s_, BASE+4.6, 2.3), f(u+s_, BASE+5.6, .4), .08, .08, IRON)
for u, w_, word in ((L*.35, 6.2, 'RUDAS'),):
    beam(f(u-3.3, H7-1.2, 1.2), f(u+3.3, H7-1.2, 1.2), .2, 1.3, (.13, .28, .20)); text(f, o, word, u+2.6, H7-1.68, .72, .95, 1.1, GOLDEN, .17, 1.34)
a, b = A((-501.08, 964.64)), A((-488.9, 980.9)); L8 = float(np.hypot(*(b-a))); d8 = (b-a)/L8; o8 = A((d8[1], -d8[0])); f8 = frame(a, d8, o8)
beam(f8(L8*.5-4.6, 11.25, .25), f8(L8*.5+4.6, 11.25, .25), .15, 1.15, IRON); text(f8, o8, 'RUDAS BISTRO', L8*.5+4.2, 10.9, .52, .72, .71, (.96, .96, .94), .11, .36)


# the wellness wing at the south end: lattice ground floor, glazed restaurant terrace, the pool on the roof
def cap(ring, y, col):
    V_ = [Vector((float(p[0]), float(p[1]))) for p in ring]; E_ = [(i, (i+1) % len(ring)) for i in range(len(ring))]
    V2, _, F, *_ = delaunay_2d_cdt(V_, E_, [], 1, 1e-4)
    for t in F:
        T_ = [(V2[i].x, y, V2[i].y) for i in t]
        if np.cross(np.subtract(T_[1], T_[0]), np.subtract(T_[2], T_[0]))[1] > 0: T_ = [T_[0], T_[2], T_[1]]
        tri(*[P(*p) for p in T_], col)


WHITE, GLAZE, BALU = (.90, .89, .86), (.20, .32, .36), (.55, .72, .74)
R9 = [A(p) for p in PARTS['r9']['p'][0]]; mid = sum(R9)/len(R9); Y1, Y2, DECK = BASE+4.6, BASE+6.9, BASE+8.6
inner = [mid+(p-mid)*.8 for p in R9]
for i, a in enumerate(R9):
    b = R9[(i+1) % len(R9)]; L = float(np.hypot(*(b-a))); d = (b-a)/L; o = A((d[1], -d[0]))
    if np.dot(o, (a+b)/2-mid) < 0: o = -o
    f = frame(a, d, o)
    beam(f(0, BASE+2.2, -.2), f(L, BASE+2.2, -.2), .4, 4.6, WHITE)
    for y_, h_ in ((Y1+.15, .7), (Y2+.85, 1.7)): beam(f(-.15, y_, .0), f(L+.15, y_, .0), .7, h_, WHITE)
    beam(f(0, Y1+1.05, .2), f(L, Y1+1.05, .2), .06, 1.1, BALU); beam(f(0, Y1+1.65, .2), f(L, Y1+1.65, .2), .1, .08, IRON)
    a2, b2 = inner[i], inner[(i+1) % len(R9)]
    for u in (0, .34, .67): beam((*[a2[0]+(b2[0]-a2[0])*u], Y1, a2[1]+(b2[1]-a2[1])*u), (a2[0]+(b2[0]-a2[0])*u, Y2, a2[1]+(b2[1]-a2[1])*u), .16, .16, IRON, (1, 0, 0))
    beam((a2[0], (Y1+Y2)/2, a2[1]), (b2[0], (Y1+Y2)/2, b2[1]), .25, Y2-Y1, GLAZE)
    if L > 6:      # a shop front between two lattice screens
        beam(f(L*.25, BASE+2.1, .03), f(L*.75, BASE+2.1, .03), .06, 3.2, GLAZE)
        for u in np.linspace(L*.25, L*.75, 6): beam(f(u, BASE+.5, .09), f(u, BASE+3.7, .09), .09, .09, WHITE, up(o))
    spans = [(0, L*.22), (L*.78, L)] if L > 6 else [(0, L)]
    for u0, u1 in spans:
        for r_, y in enumerate(np.arange(BASE+.7, BASE+3.9, .55)):
            for u in np.arange(u0+.35+.28*(r_ % 2), u1-.2, .58): beam(f(u-.17, y, .04), f(u+.17, y, .04), .05, .3, (.22, .23, .24))
    for y_, h_ in ((DECK+.65, 1.2),): beam(f(0, y_, -.1), f(L, y_, -.1), .05, h_, BALU)
    beam(f(0, DECK+1.3, -.1), f(L, DECK+1.3, -.1), .12, .1, PALE)
    for u in np.arange(0, L, 1.8): beam(f(u, DECK, -.1), f(u, DECK+1.3, -.1), .08, .08, PALE, up(o))
    if i == max(range(len(R9)), key=lambda k: np.dot(R9[(k+1) % len(R9)]-R9[k], (.6, .8))):
        text(f, o, 'RUDAS RESTAURANT', L*.5+7.6, Y1+.55, .72, 1.0, .98, (.93, .98, .96), .16, .34)
cap(R9, Y1+.5, (.70, .69, .66)); cap(R9, DECK, (.66, .62, .56))
# the round mosaic pool, its drum, the white arched ribs meeting in a spoked ring
c = A((-482.9, 998.6)); MOS = (.40, .45, .49)
drum(*c, DECK, 4.5, 4.5, .9, MOS, 28); drum(*c, DECK+.9, 4.7, 4.55, .2, (.56, .60, .63), 28)
cap([c+4.3*A((math.cos(t), math.sin(t))) for t in np.arange(28)*TAU/28], DECK+1.13, (.18, .66, .72))
drum(*c, DECK+1.0, 1.1, 1.1, 1.1, MOS, 16)
for t in np.arange(9)*TAU/9:
    u = A((math.cos(t), math.sin(t))); pts = [c+u*(1.35+3.75*math.cos(q)) for q in np.linspace(0, math.pi/2, 9)]; hs = [DECK+5.2*math.sin(q) for q in np.linspace(0, math.pi/2, 9)]
    for k in range(8): beam((pts[k][0], hs[k], pts[k][1]), (pts[k+1][0], hs[k+1], pts[k+1][1]), .34, .46, WHITE, (u[0], 0, u[1]))
    beam((c[0], DECK+5.2, c[1]), (c[0]+u[0]*1.35, DECK+5.2, c[1]+u[1]*1.35), .2, .24, WHITE)
for k in range(18):
    a_, b_ = (c+1.4*A((math.cos(t), math.sin(t))) for t in (TAU*k/18, TAU*(k+1)/18)); beam((a_[0], DECK+5.25, a_[1]), (b_[0], DECK+5.25, b_[1]), .34, .5, WHITE)
# deck chairs, and the grey metal stair house climbing along the hill side
axis = A((.67, .745)); side = A((.745, -.67))
for k in range(7):
    for v in (1.2, 4.2):
        q = c-axis*(6.2+k*1.35)+side*v
        if inside([R9], q): box(q, axis, DECK+.3, DECK+.5, .7, 1.9, (.16, .55, .74), (.22, .66, .84))
S0, S1 = A((-501.5, 989.5)), A((-489.5, 1001.0)); Q = [(S0[0], DECK, S0[1]), (S1[0], DECK, S1[1])]
for y0_, y1_, w_ in ((DECK, DECK+4.2, 0),):
    u = (S1-S0)/np.linalg.norm(S1-S0); n_ = A((u[1], -u[0]))*1.5
    V8 = [(p[0], y, p[1]) for p, y in ((S0+n_, DECK), (S1+n_, DECK), (S1+n_, DECK+1.2), (S0+n_, DECK+4.2), (S0-n_, DECK), (S1-n_, DECK), (S1-n_, DECK+1.2), (S0-n_, DECK+4.2))]
    for q_ in ((0, 1, 2, 3), (5, 4, 7, 6), (3, 2, 6, 7), (1, 5, 6, 2), (4, 0, 3, 7)):
        a_, b_, c_, e_2 = (V8[i] for i in q_)
        for T_ in ((a_, b_, c_), (a_, c_, e_2), (a_, c_, b_), (a_, e_2, c_)): tri(*[P(*p) for p in T_], (.55, .57, .59))

# the sawtooth rooflights over the middle pool hall, and chimneys on the tiled roofs
for n in ('r2', 'r4', 'r5'): chimneys(n, 9.)
VERD, VERD2 = (.55, .68, .63), (.45, .57, .52)
# the Turkish dome: an eight sided green copper roof with a lantern, on the flat roof of the north wing
c = A((-566., 908.)); y = WALL['r1']+.1
drum(*c, y, 9.2, 9.2, .8, GREYST, 8); drum(*c, y+.8, 9.2, 8.2, .5, VERD2, 8); drum(*c, y+1.3, 6.6, 6.6, 1.0, GREYST, 8)
P_ = [(6.6, 0), (6.1, 1.2), (5.0, 2.3), (3.4, 3.2), (1.6, 3.7)]
for (a, h0), (b, h1) in zip(P_, P_[1:]): drum(*c, y+2.3+h0, a, b, h1-h0, VERD, 8)
for t in np.arange(8)*TAU/8:
    for (a, h0), (b, h1) in zip(P_, P_[1:]): beam((c[0]+a*math.cos(t), y+2.3+h0, c[1]+a*math.sin(t)), (c[0]+b*math.cos(t), y+2.3+h1, c[1]+b*math.sin(t)), .3, .24, VERD2)
drum(*c, y+6., 1.6, 1.6, .25, VERD2, 8); drum(*c, y+6.25, 1.2, 1.2, 1.5, IRON, 8)
for t in np.arange(8)*TAU/8: beam((c[0]+1.4*math.cos(t), y+6.2, c[1]+1.4*math.sin(t)), (c[0]+1.4*math.cos(t), y+7.8, c[1]+1.4*math.sin(t)), .22, .22, VERD, (1, 0, 0))
drum(*c, y+7.75, 1.75, 1.6, .25, VERD2, 8); dome(*c, y+8., 1.5, 1.2, VERD, 8); spike(*c, y+9.1, 1.2)
for i in range(14):      # the little skylights of the baths' domes, and the chimney
    t = TAU*i/14; box(c+A((math.cos(t), math.sin(t)))*7.6, A((1, 0)), y+.9, y+1.45, .5, .5, IRON, PALE)
drum(-531., 934., 8, .75, .6, 17, (.88, .86, .82), 12); drum(-531., 934., 25, .8, .8, .4, PALE, 12)

save('baths', [((-60, 1500, 55), (-185, 1515, 24)), ((-190, 1340, 70), (-190, 1500, 25)), ((-440, 940, 40), (-540, 935, 10)), ((-480, 850, 70), (-545, 935, 8))], (-350, 1200))
