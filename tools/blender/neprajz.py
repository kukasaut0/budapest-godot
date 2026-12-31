"""The Museum of Ethnography in the City Park, 2022: two wings on one circle of 1 km that rise from the ground to 24 m,
gardens and stairs on top, the walls dark glass behind bands of white pixel lace after folk ornament, the ground floor set
back under a slanting soffit, the far ends leaning out; after photographs on Wikimedia Commons (looked at, not copied).
    blender -b --factory-startup -P tools/blender/neprajz.py [-- preview_folder]"""
import math, random, sys
from pathlib import Path
import numpy as np
sys.path.insert(0, str(Path(__file__).parent)); sys.dont_write_bytecode = True
from stone import *
from museum import beam3
import sheets
sheets.NAMES.append('front')

A2 = lambda p: np.array(p, float)
# each wing: far corner, far corner, then the two near corners, in the same order
WINGS = [[(1873, -1663), (1916, -1696), (1937, -1579), (1981, -1612)],
         [(2052, -1428), (2096, -1461), (1988, -1512), (2031, -1546)]]
BASE = 9.8
C = [sum(map(A2, w))/4 for w in WINGS]; AX = (C[1]-C[0])/np.linalg.norm(C[1]-C[0])
T = [float(A2(p) @ AX) for w in WINGS for p in w]; MID = (min(T)+max(T))/2

DARK, GLASS_, LACE, METAL, PALE, GRASS, PATH, STEP = (.09, .10, .12), (.16, .20, .25), ((.83, .84, .84), (.74, .76, .77)), (.52, .54, .56), (.72, .71, .68), ((.25, .36, .13), (.30, .40, .16), (.36, .40, .19)), (.62, .60, .55), (.33, .33, .34)
random.seed(22)


def rise(p): return BASE+500-math.sqrt(500**2-float(A2(p) @ AX-MID)**2)


SPAN, FOOT = 54.2, BASE+4.4      # the photographed end wall: its width, and the height of its lowest lace


def skin(f, u, v, lo0, lo1, hi1, hi0, o):
    """one piece of wall from u to v showing the photograph, mirrored every SPAN along and below the soffit"""
    for k in range(int(u//SPAN), int(v//SPAN)+1):
        p, q = max(u, k*SPAN), min(v, (k+1)*SPAN)
        if q-p < .01: continue
        t = lambda w: (w-u)/(v-u); lo = lambda w: lo0+(lo1-lo0)*t(w); hi = lambda w: hi0+(hi1-hi0)*t(w)
        s = lambda w: (w-k*SPAN) if k % 2 == 0 else (k+1)*SPAN-w
        low = min(lo(p), lo(q)); cuts = [FOOT] if low < FOOT-.01 and max(hi(p), hi(q)) > FOOT else []
        parts = [(lo, hi)] if not cuts else [(lo, lambda w: max(min(hi(w), FOOT), lo(w))), (lambda w: max(min(hi(w), FOOT), lo(w)), hi)]
        for a, b in parts:
            c = [(p, a(p)), (q, a(q)), (q, b(q)), (p, b(p))]
            for tri in ((0, 1, 2), (0, 2, 3)):
                P = [np.array(f(c[i][0], c[i][1], .06)) for i in tri]; n = np.cross(P[1]-P[0], P[2]-P[0])
                if np.linalg.norm(n) < 1e-6: continue
                i = list(tri)
                if n[0]*o[0]+n[2]*o[1] > 0: i = [i[0], i[2], i[1]]; P = [P[0], P[2], P[1]]
                sheets.V.append([tuple(x) for x in P]); sheets.UV.append([(s(c[j][0]), abs(c[j][1]-FOOT)) for j in i]); sheets.K.append(0)


def wall(a, b, out, lean=0.):
    """a face from a to b (plan), looking out; lean: how far the top stands out"""
    a, b = A2(a), A2(b); L = float(np.linalg.norm(b-a)); d = (b-a)/L; o = np.array((-d[1], d[0]))
    if o @ A2(out) < 0: o = -o
    top = lambda u: rise(a+d*u)
    def f(u, y, e=0.):
        k = lean*min(max((y-BASE)/max(top(u)-BASE, 1), 0), 1); p = a+d*u+o*(e+k); return (float(p[0]), float(y), float(p[1]))
    O = (float(o[0]), 0, float(o[1])); n = max(int(L/3), 1); U = np.linspace(0, L, n+1)
    deep = lambda u: top(u)-BASE > 7.5
    yb = lambda u: BASE+4.4 if deep(u) else BASE-3
    for u, v in zip(U, U[1:]):
        lo0, lo1 = yb(u), yb(v)
        if deep(u) and deep(v):      # the glass ground floor set back, the soffit over it
            quad(f(u, BASE-3, -4), f(v, BASE-3, -4), f(v, BASE+2.9, -4), f(u, BASE+2.9, -4), jit(DARK), O)
            quad(f(u, BASE+2.9, -4), f(v, BASE+2.9, -4), f(v, lo1), f(u, lo0), jit((.34, .35, .37)), (O[0], -1, O[2]))
        else:
            for w, other in ((u, v), (v, u)):      # close the side of the set back floor
                if deep(w) and not deep(other): quad(f(w, BASE-3, -4), f(w, BASE-3), f(w, yb(w)), f(w, BASE+2.9, -4), jit(DARK), O)
            lo0 = lo1 = BASE-3
        t0, t1 = top(u)-1.9, top(v)-1.9
        if max(t0-lo0, t1-lo1) > 0: skin(f, u, v, lo0, lo1, max(t1, lo1), max(t0, lo0), o)
        quad(f(u, max(t0, lo0-1), .25), f(v, max(t1, lo1-1), .25), f(v, top(v)+.9, .25), f(u, top(u)+.9, .25), jit(METAL, .02), O)      # the metal brow
        beam3(f(u, top(u)+.95, -.1), f(v, top(v)+.95, -.1), .9, .14, PALE)


def wing(corners):
    F0, F1, N0, N1 = map(A2, corners)
    P2 = lambda s, w: (F0*(1-s)+N0*s)*(1-w)+(F1*(1-s)+N1*s)*w      # s: from the far end inwards; w: across
    centre = (F0+F1+N0+N1)/4
    at = lambda s, w, dy=0.: (float(P2(s, w)[0]), rise(P2(s, w))+dy, float(P2(s, w)[1]))
    out = lambda a, b: (a+b)/2-centre
    wall(N0, F0, out(N0, F0)); wall(F1, N1, out(F1, N1)); wall(F0, F1, out(F0, F1), lean=3.2); wall(N0, N1, out(N0, N1))
    ns, nw = 48, 14
    for i in range(ns):      # the garden, in strips of planting
        for j in range(nw):
            s, t, w, v = i/ns, (i+1)/ns, j/nw, (j+1)/nw
            stairs = j in (1, nw-2)
            path = abs((w+v)/2-.5-.3*math.sin(s*9)) < .06
            col = STEP if stairs else PATH if path else GRASS[((i//3)*5+(j//2)*3) % 3]
            quad(at(s, w, .12), at(s, v, .12), at(t, v, .12), at(t, w, .12), jit(col, .05), (0, 1, 0))
    L = float(np.linalg.norm(N0-F0))
    for w in (1.5/nw, (nw-1.5)/nw):      # steps up the sides
        for k in range(int(L/.9)):
            s = k*.9/L; a, b = at(s, w-.45/nw, .3), at(s, w+.45/nw, .3); beam3(a, b, .34, .22, (.50, .50, .50))
    for w in (.012, 2/nw, (nw-2)/nw, .988):      # rails
        for i in range(ns):
            beam3(at(i/ns, w, 1.15), at((i+1)/ns, w, 1.15), .06, .06, IRON)
            beam3(at(i/ns, w, .1), at(i/ns, w, 1.15), .05, .05, IRON)
    beam3(at(.004, 0, 1.2), at(.004, 1, 1.2), .08, .08, IRON)
    for _ in range(260):      # low shrubs and grasses
        s, w = random.uniform(.03, .96), random.uniform(.16, .84)
        if abs(w-.5-.3*math.sin(s*9)) < .09: continue
        p = P2(s, w); h = rise(p)+.1; r = random.uniform(.4, 1.0)
        lathe((float(p[0]), float(p[1])), [(r, h), (r*.75, h+r*.55), (.05, h+r*.9)], 6, (.20+random.uniform(0, .12), .31+random.uniform(-.04, .08), .12), 0, TAU, .1)


for w in WINGS: wing(w)
sheets.save_panels('neprajz')
save('neprajz_base', views=[((1850, -1720, 16), (1900, -1672, 20)), ((1990, -1720, 14), (1925, -1650, 16)), ((2150, -1520, 70), (2000, -1540, 14))], centre=(1985, -1563))
