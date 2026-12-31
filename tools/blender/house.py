"""What the big houses are made of: walls of laid stone, courses of tiles over any outline, windows of several styles, towers and domes.
A script fills PARTS (name: {'p': rings, 'eave': rings}), WALL and RISE (name: height of the eaves and of the roof) and calls these."""
import math, random, sys
from pathlib import Path
import numpy as np
from mathutils import Vector
from mathutils.geometry import delaunay_2d_cdt
sys.path.insert(0, str(Path(__file__).parent)); sys.dont_write_bytecode = True
from stone import *
import stone

STONE, PALE, SHADE, GLASS = (.74, .69, .59), (.84, .80, .71), (.60, .55, .46), stone.GLASS
DARK, TILE, TILE2, SLATE, COPPER, FACE = (.05, .055, .06), (.54, .25, .17), (.45, .19, .13), (.30, .31, .33), (.33, .50, .43), (.90, .88, .80)
PARTS, WALL, RISE = {}, {}, {}
A = lambda p: np.array(p, float); up = lambda o: (float(o[0]), 0., float(o[1]))


def beam(p, q, w, h, col, u=(0, 1, 0)):
    p, q, u = map(A, (p, q, u)); f = q-p; n = np.linalg.norm(f)
    if n < 1e-6: return
    f /= n; r = np.cross(f, u)
    if np.linalg.norm(r) < 1e-3: r = np.cross(f, (1, 0, 0))
    r /= np.linalg.norm(r); v = np.cross(r, f); r *= w/2; v *= h/2
    K = [p-r-v, p+r-v, p+r+v, p-r+v]; B = [k+q-p for k in K]; col = jit(col, .03)
    for a, b, c, d in [(K[0], K[1], K[2], K[3]), (B[1], B[0], B[3], B[2])]+[(K[(k+1) % 4], K[k], B[k], B[(k+1) % 4]) for k in range(4)]:
        tri(P(*a), P(*b), P(*c), col); tri(P(*a), P(*c), P(*d), col)


def sq(a, b, c, col): tri(a, b, c, col)
def sq4(a, b, c, d, col): col = jit(col, .03); tri(a, b, c, col); tri(a, c, d, col)


def drum(x, z, y, r0, r1, h, col, n=24):
    for k in range(n):
        a0, a1 = TAU*k/n, TAU*(k+1)/n; p = lambda a, r, yy: (x+r*math.cos(a), yy, z+r*math.sin(a))
        sq4(p(a0, r0, y), p(a1, r0, y), p(a1, r1, y+h), p(a0, r1, y+h), col)


def dome(x, z, y, r, h, col, n=32):
    for k in range(14):
        f0, f1 = k/14*math.pi/2, (k+1)/14*math.pi/2; drum(x, z, y+h*math.sin(f0), r*math.cos(f0), r*math.cos(f1), h*(math.sin(f1)-math.sin(f0)), col if k % 2 else (col[0]*.93, col[1]*.93, col[2]*.93), n)
    for t in np.arange(12)*math.pi/6:      # ribs
        for k in range(10):
            f0, f1 = k/10*math.pi/2, (k+1)/10*math.pi/2
            beam(*[(x+r*1.01*math.cos(f)*math.cos(t), y+h*math.sin(f), z+r*1.01*math.cos(f)*math.sin(t)) for f in (f0, f1)], .22, .18, col, (math.cos(t), 0, math.sin(t)))


def spike(x, z, y, h=1.6): drum(x, z, y-.3, .2, .08, .6, DARK, 6); drum(x, z, y+.25, .08, .22, .2, PALE, 8); drum(x, z, y+.45, .22, .03, .25, PALE, 8); beam((x, y+.6, z), (x, y+h, z), .07, .07, DARK)


def cone(x, z, y, r, h, col=TILE, n=16):
    k = max(int(h/.42), 5); R = lambda f: r*(1-f)+.08*f
    drum(x, z, y-.14, r+.22, r+.04, .14, SHADE, n)
    for i in range(k): f0, f1 = i/k, (i+1)/k; drum(x, z, y+h*f0, R(f0)+.07, R(f1), h*(f1-f0), col if i % 2 else (col[0]*.86, col[1]*.86, col[2]*.86), n)
    spike(x, z, y+h, max(1.2, h*.22))


def turret(x, z, y, r, h, tip, wall=STONE, roof=TILE, n=12):
    k = max(int(h/.55), 1)
    for i in range(k): drum(x, z, y+h*i/k, r, r, h/k, jit(wall, .06), n)
    drum(x, z, y-.9, r*.35, r, .9, SHADE, n); drum(x, z, y, r*1.1, r*1.1, .2, PALE, n)
    drum(x, z, y+h-.15, r, r*1.22, .3, PALE, n); drum(x, z, y+h+.15, r*1.22, r*1.22, .2, PALE, n)
    for t in np.arange(n)*TAU/n+TAU/n/2:
        q = A((math.cos(t), math.sin(t)))*r*math.cos(math.pi/n)*1.02; o = q/np.linalg.norm(q); beam((x+q[0], y+h-1.5, z+q[1]), (x+q[0], y+h-.55, z+q[1]), min(r*.22, .5), .1, DARK, up(o))
    cone(x, z, y+h+.35, r*1.22, tip, roof, n)


# ---------------------------------------------------------------- outlines
def rings(n, key='p'): return [[A(q) for q in r] for r in PARTS[n][key]]


def sides(R, least=1.5):      # corner, direction, way out, length
    for c in R:
        for a, b in zip(c, c[1:]+c[:1]):
            L = float(np.hypot(*(b-a)))
            if L >= least: d = (b-a)/L; yield a, d, A((d[1], -d[0])), L


def inside(R, p):
    n = 0
    for c in R:
        for a, b in zip(c, c[1:]+c[:1]):
            if (a[1] > p[1]) != (b[1] > p[1]) and p[0] < a[0]+(p[1]-a[1])*(b[0]-a[0])/(b[1]-a[1]): n += 1
    return n % 2 == 1


def clear(n, p, h): return not any(m != n and inside(rings(m), p) and WALL[m] > h for m in PARTS)
def free(n, a, d, o, L, h): return any(clear(n, a+d*L*t+o*1.3, h) for t in (.12, .5, .88))      # some of this side is in the open


def frame(a, d, o): return lambda u, y, e: (float(a[0]+d[0]*u+o[0]*e), float(y), float(a[1]+d[1]*u+o[1]*e))


# ---------------------------------------------------------------- walls
def walls(n, gable=None, quoins=True):
    R = rings(n); H = WALL[n]
    for a, d, o, L in sides(R, .05):
        b = a+d*L; f = frame(a, d, o)
        seg_wall(a, b, -3., H, o, STONE, 1.25, .55)
        if not free(n, a, d, o, L, 1.): continue
        beam(f(-.15, .2, .08), f(L+.15, .2, .08), .36, 1.5, SHADE); beam(f(-.2, 1.02, .12), f(L+.2, 1.02, .12), .44, .16, PALE)      # plinth
    for c in R if quoins else []:      # quoins at the corners that stand out
        for i in range(len(c)):
            p, q, r = c[i-1], c[i], c[(i+1) % len(c)]; d0 = (q-p)/max(np.linalg.norm(q-p), 1e-9); d1 = (r-q)/max(np.linalg.norm(r-q), 1e-9)
            if d0[0]*d1[1]-d0[1]*d1[0] < .7: continue
            k = int((H-1.2)/.55)
            for j in range(k):
                y = 1.1+j*.55+.27
                for dd, oo in ((-d0, A((d0[1], -d0[0]))), (d1, A((d1[1], -d1[0])))):
                    w = .95 if (j % 2 == 0) == (dd is d1) else .55; m = q+dd*w/2+oo*.03
                    beam((m[0]-dd[0]*w/2, y, m[1]-dd[1]*w/2), (m[0]+dd[0]*w/2, y, m[1]+dd[1]*w/2), .1, .5, PALE)


def cornice_all(n, teeth=True, h=None):
    h = WALL[n] if h is None else h
    for a, d, o, L in sides(rings(n), .8):
        if not free(n, a, d, o, L, h-.4): continue
        f = frame(a, d, o); beam(f(-.2, h-.14, .16), f(L+.2, h-.14, .16), .42, .3, PALE); beam(f(-.1, h-.4, .08), f(L+.1, h-.4, .08), .22, .22, SHADE)
        if teeth:
            k = int(L/.6)
            for i in range(k): u = L*(i+.5)/k; beam(f(u, h-.86, .12), f(u, h-.5, .12), .24, .24, PALE, up(o))


# ---------------------------------------------------------------- roofs
def roof(n, col=TILE, col2=TILE2, gabled=None, court=None):
    R = rings(n, 'eave'); H = WALL[n]; pts, edges, faces = [], [], []
    for c in R:
        k0 = len(pts); m = []
        for a, b in zip(c, c[1:]+c[:1]):
            k = max(int(np.linalg.norm(b-a)/.9), 1); m += [a+(b-a)*i/k for i in range(k)]
        pts += m; edges += [(k0+i, k0+(i+1) % len(m)) for i in range(len(m))]
    E = [(a, b) for c in R for a, b in zip(c, c[1:]+c[:1])]
    def dist(p): return min(np.linalg.norm(p-a-(b-a)*np.clip(np.dot(p-a, b-a)/max(np.dot(b-a, b-a), 1e-9), 0, 1)) for a, b in E)
    all_ = np.array([q for c in R for q in c]); grid = []
    for x in np.arange(all_[:, 0].min(), all_[:, 0].max(), .8):
        for z in np.arange(all_[:, 1].min(), all_[:, 1].max(), .8):
            p = A((x, z))
            if inside(R, p) and dist(p) > .4: grid.append(p)
    pts += grid
    V2, _, F, *_ = delaunay_2d_cdt([Vector((float(p[0]), float(p[1]))) for p in pts], edges, [], 0, 1e-4)
    Q = [A((v.x, v.y)) for v in V2]; D = max([dist(p) for p in grid] or [1.])
    if gabled: a, b = map(A, gabled); d = (b-a)/np.linalg.norm(b-a); half = np.linalg.norm(b-a)/2; hgt = [RISE[n]*max(0, 1-abs(np.dot(q-a, d)-half)/half) for q in Q]
    else:
        D = min(D, 6.5); hgt = [RISE[n]*min(dist(q)/D, 1) for q in Q]
        if court: hgt = [h if dist(q) < D else RISE[n]*max(1-(dist(q)-D)/(court-D), 0) for h, q in zip(hgt, Q)]      # a wide block: wings of this depth round a flat middle
    step = .42
    for t in F:
        if not inside(R, sum(Q[i] for i in t)/3): continue
        T = [(Q[i][0], H+hgt[i], Q[i][1]) for i in t]; lo, hi = min(p[1] for p in T), max(p[1] for p in T)
        nrm = np.cross(np.subtract(T[1], T[0]), np.subtract(T[2], T[0]))
        if nrm[1] > 0: T = [T[0], T[2], T[1]]
        for band in range(int((lo-H)/step), int((hi-H)/step)+1):      # the courses of tiles
            y0, y1 = H+band*step, H+(band+1)*step; poly = T
            for lim, s in ((y0, 1), (y1, -1)):
                out = []
                for p, q in zip(poly, poly[1:]+poly[:1]):
                    fp, fq = s*(p[1]-lim), s*(q[1]-lim)
                    if fp >= 0: out.append(p)
                    if fp*fq < 0: k = fp/(fp-fq); out.append(tuple(p[j]+(q[j]-p[j])*k for j in range(3)))
                poly = out
                if len(poly) < 3: break
            if len(poly) < 3: continue
            c = col if band % 2 else col2
            for i in range(1, len(poly)-1): tri(P(*poly[0]), P(*poly[i]), P(*poly[i+1]), c)
    for c in R:      # the eave board and its underside
        for a, b in zip(c, c[1:]+c[:1]):
            L = np.linalg.norm(b-a)
            if L < .05: continue
            if not gabled: beam((a[0], H-.02, a[1]), (b[0], H-.02, b[1]), .2, .2, SHADE)


def dormers(n, step=6.5, least=9.):
    for a, d, o, L in sides(rings(n, 'eave'), least):
        if not free(n, a, d, o, L, WALL[n]+1): continue
        k = int(L/step)
        for i in range(k):
            u = L*(i+.5)/k; e = -1.5; y = WALL[n]+RISE[n]*.2; f = frame(a, d, o)
            if not inside(rings(n), a+d*u+o*(e-1.5)): continue
            beam(f(u, y-.3, e), f(u, y+1., e), 1.1, .25, PALE, up(o)); sq4(f(u-.3, y, e+.15), f(u+.3, y, e+.15), f(u+.3, y+.8, e+.15), f(u-.3, y+.8, e+.15), DARK)
            sq(f(u-.7, y+1., e+.2), f(u+.7, y+1., e+.2), f(u, y+1.8, e+.2), PALE)
            for s in (-1, 1): sq4(f(u+s*.75, y+.95, e+.3), f(u, y+1.85, e+.3), f(u, y+1.85, e-1.8), f(u+s*.75, y+.95, e-1.8), TILE2); sq4(f(u+s*.55, y-.3, e), f(u+s*.55, y+1., e), f(u+s*.55, y+1., e-1.4), f(u+s*.55, y-.3, e-1.4), STONE)
            spike(*[f(u, 0, e+.2)[j] for j in (0, 2)], y+1.85, .9)


def chimneys(n, step=13.):
    for a, d, o, L in sides(rings(n), 10.):
        k = int(L/step)
        for i in range(k):
            q = a+d*(L*(i+.8)/(k+.6))-o*3.6
            if not inside(rings(n), q): continue
            y = WALL[n]+RISE[n]*.35; box(q, d, y, y+RISE[n]*.75+.8, 1.0, .65, (.66, .40, .30)); box(q, d, y+RISE[n]*.75+.8, y+RISE[n]*.75+1.05, 1.25, .9, PALE)


# ---------------------------------------------------------------- windows: f(u, y, e), o the way out
def arch_pts(u, y, w, h, pointed):
    R = w/2
    if pointed:      # two arcs of radius w
        s = h-R*1.73
        L = [(u+R-w*math.cos(t), y+s+w*math.sin(t)) for t in np.linspace(0, math.pi/3, 6)]
        Rr = [(u-R+w*math.cos(t), y+s+w*math.sin(t)) for t in np.linspace(math.pi/3, 0, 6)]
        return s, L+Rr[1:]
    s = h-R; return s, [(u-R*math.cos(t), y+s+R*math.sin(t)) for t in np.linspace(0, math.pi, 11)]


def arched(f, o, u, y, w, h, pointed=True, trim=PALE, e=.06, tracery=True, fill=DARK):
    R = w/2; s, C = arch_pts(u, y, w, h, pointed)
    sq4(f(u-R, y, e), f(u+R, y, e), f(u+R, y+s, e), f(u-R, y+s, e), fill)
    for (a0, b0), (a1, b1) in zip(C, C[1:]): sq(f(u, y+s, e), f(a0, b0, e), f(a1, b1, e), fill)
    for grow, th, dp, col in ((0, .16, .22, trim), (.17, .14, .34, trim)):      # the moulded arch, in two orders
        _, G = arch_pts(u, y-grow, w+2*grow, h+2*grow, pointed)
        for (a0, b0), (a1, b1) in zip(G, G[1:]): beam(f(a0, b0, e+dp/2), f(a1, b1, e+dp/2), th, dp, col, up(o))
        for q in (u-R-grow, u+R+grow): beam(f(q, y, e+dp/2), f(q, y+s, e+dp/2), th, dp, col, up(o))
    for q in (u-R-.17, u+R+.17): beam(f(q, y+s-.12, e+.2), f(q, y+s+.08, e+.2), .28, .4, trim, up(o))      # capitals
    beam(f(u-R-.34, y-.12, e+.18), f(u+R+.34, y-.12, e+.18), .44, .22, trim)
    if tracery and w >= .95:
        beam(f(u, y, e+.08), f(u, y+s, e+.08), .09, .12, trim, up(o))
        for c in (u-R/2, u+R/2):
            _, G = arch_pts(c, y+s-R*.7, R, R*1.3, pointed)
            for (a0, b0), (a1, b1) in zip(G, G[1:]): beam(f(a0, b0, e+.08), f(a1, b1, e+.08), .07, .1, trim, up(o))
        C2 = [(u+R*.27*math.cos(t), y+s+R*.66+R*.27*math.sin(t)) for t in np.linspace(0, TAU, 9)]
        for (a0, b0), (a1, b1) in zip(C2, C2[1:]): beam(f(a0, b0, e+.08), f(a1, b1, e+.08), .06, .08, trim, up(o))


def pointed(f, o, u, y, w, h): arched(f, o, u, y, w, h, True)
def roman(f, o, u, y, w, h): arched(f, o, u, y, w, h, False)


def cross_window(f, o, u, y, w, h, head='label'):
    e = .06; sq4(f(u-w/2, y, e), f(u+w/2, y, e), f(u+w/2, y+h, e), f(u-w/2, y+h, e), DARK)
    for s in (-1, 1): beam(f(u+s*(w/2+.09), y, e+.12), f(u+s*(w/2+.09), y+h, e+.12), .18, .24, PALE, up(o))
    beam(f(u, y, e+.06), f(u, y+h, e+.06), .09, .1, PALE, up(o)); beam(f(u-w/2, y+h*.64, e+.06), f(u+w/2, y+h*.64, e+.06), .1, .09, PALE)
    beam(f(u-w/2-.3, y-.11, e+.18), f(u+w/2+.3, y-.11, e+.18), .42, .2, PALE); beam(f(u-w/2-.2, y+h+.1, e+.12), f(u+w/2+.2, y+h+.1, e+.12), .26, .2, PALE)
    for s in (-1, 1): beam(f(u+s*w*.36, y-.5, e+.1), f(u+s*w*.36, y-.2, e+.1), .16, .2, PALE, up(o))
    if head == 'label':
        beam(f(u-w/2-.34, y+h+.34, e+.16), f(u+w/2+.34, y+h+.34, e+.16), .36, .14, PALE)
        for s in (-1, 1): beam(f(u+s*(w/2+.28), y+h-.25, e+.14), f(u+s*(w/2+.28), y+h+.3, e+.14), .14, .24, PALE, up(o))
    else:
        beam(f(u-w/2-.4, y+h+.36, e+.18), f(u+w/2+.4, y+h+.36, e+.18), .4, .16, PALE)
        for s in (-1, 1): beam(f(u+s*(w/2+.4), y+h+.45, e+.18), f(u, y+h+1.0, e+.18), .16, .4, PALE, up(o))
        sq(f(u-w/2-.3, y+h+.44, e+.05), f(u+w/2+.3, y+h+.44, e+.05), f(u, y+h+.95, e+.05), SHADE)


def square(f, o, u, y, w, h): cross_window(f, o, u, y, w, h)
def ped(f, o, u, y, w, h): cross_window(f, o, u, y, w, h, 'pediment')
def baroque_win(f, o, u, y, w, h):
    arched(f, o, u, y, w, h, False, tracery=False)
    beam(f(u, y+h-.05, .45), f(u, y+h+.45, .45), .3, .25, PALE, up(o)); beam(f(u, y, .1), f(u, y+h-.1, .1), .07, .08, PALE, up(o)); beam(f(u-w/2, y+h-w/2, .1), f(u+w/2, y+h-w/2, .1), .07, .08, PALE)


def wing(n, rows, step, w, h, win, gables=(), pil=False):      # the long fronts: windows storey by storey, a string course below each, stepped gables on the roof edge
    H = WALL[n]
    for a, d, o, L in sides(rings(n), 2.6):
        if not free(n, a, d, o, L, rows[0]+h): continue
        f = frame(a, d, o); k = max(int(round(L/step)), 1)
        for v in rows:
            if v+h+.4 > H or not free(n, a, d, o, L, v+h): continue
            if v > 4: beam(f(0, v-.75, .1), f(L, v-.75, .1), .24, .24, PALE)
            for j in range(k):
                if clear(n, a+d*L*(j+.5)/k+o*1.3, v+h): win(f, o, L*(j+.5)/k, v, w, h)
        if pil and L > 7:
            for j in range(k+1):
                u = min(max(L*j/k, .4), L-.4); beam(f(u, 1.1, .1), f(u, H-.9, .1), .55, .2, PALE, up(o)); beam(f(u, H-.9, .16), f(u, H-.45, .16), .85, .32, PALE, up(o)); beam(f(u, 1.1, .16), f(u, 1.6, .16), .75, .32, PALE, up(o))
        if L > 9:
            for s in gables:
                u, G = L*s, 5.4
                for t in range(5):
                    b = G*(1-t/5); beam(f(u, H+t*1.15-.2, -.15), f(u, H+(t+1)*1.15-.2, -.15), b, .6, STONE, up(o)); beam(f(u-b/2-.1, H+(t+1)*1.15-.2, -.15), f(u+b/2+.1, H+(t+1)*1.15-.2, -.15), .8, .16, PALE)
                beam(f(u, H+5.5, -.15), f(u, H+6.4, -.15), .3, .3, PALE, up(o)); spike(*[f(u, 0, -.15)[j] for j in (0, 2)], H+6.4, 1.)
                roman(frame(a+o*.17, d, o), o, u, H+.7, .9, 1.9)


def merlons(n, y, step=1.7, h=1.1):
    for a, d, o, L in sides(rings(n), .9):
        f = frame(a, d, o); beam(f(-.1, y+.2, .1), f(L+.1, y+.2, .1), .5, .5, PALE); k = max(int(L/step), 1)
        for i in range(k): u = L*(i+.5)/k; beam(f(u, y+.45, .1), f(u, y+.4+h, .1), step*.55, .45, STONE, up(o)); beam(f(u-step*.3, y+h+.48, .1), f(u+step*.3, y+h+.48, .1), .6, .18, PALE)


def gallery(n, y, h=2.6, e=.7):      # a storey that stands out on brackets, as over a defended tower
    for a, d, o, L in sides(rings(n), 2.):
        f = frame(a, d, o); k = max(int(round(L/1.2)), 2)
        seg_wall(a-d*e+o*e, a+d*(L+e)+o*e, y, y+h, o, STONE, 1.0, .5)
        sq4(f(0, y, 0), f(L, y, 0), f(L+e, y, e), f(-e, y, e), SHADE); sq4(f(0, y+h, 0), f(L, y+h, 0), f(L+e, y+h, e), f(-e, y+h, e), PALE)
        for i in range(k+1):
            u = L*i/k
            for j in range(3): beam(f(u, y-1.25+j*.4, 0), f(u, y-1.25+j*.4, e*(j+1)/3), .34, .4, PALE)
        for i in range(k):
            u = L*(i+.5)/k; roman(frame(a+o*e, d, o), o, u, y+.7, .42, 1.15) if i % 1 == 0 else None
        beam(f(-e, y+h, e+.08), f(L+e, y+h, e+.08), .34, .3, PALE); beam(f(-e, y, e+.05), f(L+e, y, e+.05), .26, .24, PALE)


def clock(f, o, u, y, r=1.1, e=.12):
    C = [(u+r*math.cos(t), y+r*math.sin(t)) for t in np.linspace(0, TAU, 25)]
    for (a0, b0), (a1, b1) in zip(C, C[1:]): sq(f(u, y, e), f(a0, b0, e), f(a1, b1, e), FACE); beam(f(a0, b0, e+.04), f(a1, b1, e+.04), .16, .16, PALE, up(o))
    for t in np.arange(12)*math.pi/6: beam(f(u+r*.72*math.cos(t), y+r*.72*math.sin(t), e+.05), f(u+r*.9*math.cos(t), y+r*.9*math.sin(t), e+.05), .08, .05, DARK, up(o))
    beam(f(u, y, e+.08), f(u+r*.3, y+r*.5, e+.08), .1, .05, DARK, up(o)); beam(f(u, y, e+.08), f(u-r*.66, y+r*.3, e+.08), .08, .05, DARK, up(o))


def tower(n, levels, corner=None):      # windows on the free sides of a tower, small turrets on its corners
    walls(n); cornice_all(n)
    for a, d, o, L in sides(rings(n), 4.):
        f = frame(a, d, o)
        for h in levels:
            if free(n, a, d, o, L, h+2.5):
                pointed(f, o, L/2, h, 1.1, 2.6)
                if h > 4: beam(f(0, h-.9, .08), f(L, h-.9, .08), .2, .2, PALE)
    if corner:
        rad, h, tip = corner
        for c in rings(n)[0][:4]: turret(*c, WALL[n]-1.4, rad, h, tip)


