"""Drawing helpers shared by the famous places. Everything goes into the sink `props` of build_data.py, whose material shows both sides of a face.
Front: a wall as seen from the street. f(u, y, e) = u along it, y above the building's foot, e out of it (negative: into the house).
Kit(globals()): finds mapped houses and draws walls, openings, roofs, spires and figures. Colours are screen values 0..1."""
import math
import numpy as np, shapely
from shapely.geometry import Polygon
GLASS, DARK, PALE, STONE, WHITE, COPPER, GOLD, IRON = (.19, .24, .28), (.05, .055, .06), (.80, .76, .67), (.70, .65, .55), (.88, .87, .83), (.34, .55, .45), (.78, .62, .24), (.12, .13, .13)
ROBE = [(0, -.02, .15, .14), (.12, -.01, .125, .11), (.3, 0, .105, .085), (.45, .01, .10, .075), (.56, .01, .085, .062), (.63, .015, .078, .058), (.74, .01, .10, .066), (.81, 0, .105, .055), (.845, 0, .06, .042), (.86, 0, .034, .034), (.90, .01, .05, .055), (.94, .012, .056, .062), (.98, .005, .035, .04), (1., 0, .01, .01)]      # height, forward, half width, half depth of a standing figure


class Front:
    def __init__(s, a, d, L, y=0., o=None): s.a, s.d, s.L, s.y = np.array(a, float), np.array(d, float), float(L), float(y); s.o = np.array(o if o is not None else (d[1], -d[0]), float)
    def __call__(s, u, y, e=0.): return (float(s.a[0]+s.d[0]*u+s.o[0]*e), float(s.y+y), float(s.a[1]+s.d[1]*u+s.o[1]*e))
    def turned(s, u, e, way):      # the same wall seen from the side: way 1 = the wall at u that looks along +u, -1 = along -u; u runs from e inwards or outwards
        p = s(u, 0, e); return Front((p[0], p[2]), -s.o*way, 0, s.y, s.d*way)


class Kit:
    def __init__(k, g):
        k.g, k.sink, k.beam, k.drum, k.dome, k.cdt, k.polys, k.ground = g, g['props'], g['beam'], g['drum'], g['dome'], g['cdt'], g['polys'], g['ground']; k.at = {}
        for it, r in zip(g['kept'], g['rec']): k.at.setdefault(it['id'], []).append((it['g'], r))
    def quad(k, a, b, c, d, col): k.sink.quad(a, b, c, d, col)
    def tri(k, a, b, c, col): k.sink.tri(a, b, c, col)

    # ---------------- mapped houses
    def one(k, i): return max(k.at[i], key=lambda q: q[0].area) if i in k.at else (None, None)
    def blank(k, r): r['e'] = [[2]*len(e) for e in r['e']]      # no windows from bake_city.gd
    def sides(k, P, y=0., least=1.5, tol=.25):
        c = np.array(shapely.geometry.polygon.orient(P.simplify(tol), 1).exterior.coords)[:, :2]
        for a, b in zip(c, c[1:]):
            L = float(np.hypot(*(b-a)))
            if L >= least: yield Front(a, (b-a)/L, L, y)
    def side(k, P, o, y=0., tol=.25):      # the longest side that looks towards o
        o = np.array(o, float)/np.hypot(*o); return max(k.sides(P, y, 1.5, tol), key=lambda f: f.L*(f.o @ o > .8)+.01*float(f.o @ o))
    def flat(k, P, y, col):
        for t in k.cdt(P): k.tri(*[(q[0], y, q[1]) for q in t], col)
    def slab(k, P, y0, y1, col, lid=None):
        for q in k.polys(P):
            for r in (q.exterior, *q.interiors):
                for a, b in zip(r.coords, r.coords[1:]): k.quad((a[0], y0, a[1]), (b[0], y0, b[1]), (b[0], y1, b[1]), (a[0], y1, a[1]), col)
            if lid is not False: k.flat(q, y1, lid or col)
    def walls(k, P, y0, y1, col, e=.07): k.slab(P.buffer(e, join_style='mitre'), y0, y1, col, False)
    def cornice(k, P, y, h=.6, out=.6, col=PALE): B = P.buffer(out, join_style='mitre'); k.slab(B, y, y+h, col); k.flat(B.difference(P), y, col)

    # ---------------- on a wall
    def panel(k, f, u0, u1, y0, y1, e, col): k.quad(f(u0, y0, e), f(u1, y0, e), f(u1, y1, e), f(u0, y1, e), col)
    def box(k, f, u0, u1, y0, y1, e0, e1, col, back=False):
        P = [[[f(u, y, e) for e in (e0, e1)] for y in (y0, y1)] for u in (u0, u1)]
        k.quad(P[0][0][1], P[1][0][1], P[1][1][1], P[0][1][1], col); k.quad(P[0][1][0], P[1][1][0], P[1][1][1], P[0][1][1], col); k.quad(P[0][0][0], P[1][0][0], P[1][0][1], P[0][0][1], col)
        for q in P: k.quad(q[0][0], q[0][1], q[1][1], q[1][0], col)
        if back: k.quad(P[0][0][0], P[1][0][0], P[1][1][0], P[0][1][0], col)
    def head(k, u, w, spring, n, pointed):      # outline of the upper part of an opening, right to left
        r = w/2
        if not pointed: return [(u+r*math.cos(t), spring+r*math.sin(t)) for t in np.linspace(0, math.pi, n+1)]
        R = w*.95; a = math.acos((R-r)/R); q = [(R*math.cos(t)-(R-r), R*math.sin(t)) for t in np.linspace(0, a, n//2+1)]; return [(u+x, spring+y) for x, y in q]+[(u-x, spring+y) for x, y in q[-2::-1]]
    def arch(k, f, u, y, w, h, col=GLASS, trim=PALE, t=.28, e=.06, n=10, pointed=False, bars=0, sill=True, stripes=None):
        """an opening with a round or pointed head, h to its top; t: width of the frame, bars: glazing bars, stripes: second colour of the arch stones"""
        r = w/2; top = w*.95*math.sin(math.acos((w*.95-r)/(w*.95))) if pointed else r; s = y+h-top; H = k.head(u, w, s, n, pointed)
        k.panel(f, u-r, u+r, y, s, e, col); [k.tri(f(u, s, e), f(*a, e), f(*b, e), col) for a, b in zip(H, H[1:])]
        if t:
            B = k.head(u, w+2*t, s, n, pointed); x = e+.14
            for i, (a, b, c, d) in enumerate(zip(H, H[1:], B[1:], B)): q = stripes if stripes and i % 2 else trim; k.quad(f(*a, x), f(*b, x), f(*c, x), f(*d, x), q); k.quad(f(*a, e), f(*b, e), f(*b, x), f(*a, x), q)
            for m in (-1, 1): k.box(f, *sorted((u+m*r, u+m*(r+t))), y, s, 0, x, trim)
            if sill: k.box(f, u-r-t-.1, u+r+t+.1, y-.25, y, 0, x+.1, trim)
        for i in range(1, bars+1): v = -r+w*i/(bars+1); k.panel(f, u+v-.05, u+v+.05, y, s+math.sqrt(max(r*r-v*v, 0))*top/r, e+.03, trim)
        if bars:
            for v in np.arange(y+w/2, s+.1, max(w/2, 1.1)): k.panel(f, u-r, u+r, v-.04, v+.04, e+.03, trim)
    def arcade(k, f, u0, u1, n, y, spring, top, e0, e1, pier, col, trim=None, columns=False, m=8, ends=True):
        """a wall from e0 to e1 with n open round arches between u0 and u1. spring: where the arches begin, top: upper edge of the wall, pier: width of the piers; columns: round ones; ends: with the outer piers"""
        w = (u1-u0)/n; r = (w-pier)/2; trim = trim or col
        for j in range(n):
            c = u0+(j+.5)*w; H = k.head(c, 2*r, spring, m, False)
            for e in (e0, e1): [k.quad(f(*a, e), f(*b, e), f(b[0], top, e), f(a[0], top, e), col) for a, b in zip(H, H[1:])]; k.panel(f, c-w/2, c-r, spring, top, e, col); k.panel(f, c+r, c+w/2, spring, top, e, col)
            for a, b in zip(H, H[1:]):
                k.quad(f(*a, e0), f(*a, e1), f(*b, e1), f(*b, e0), col); g = lambda q: (c+(q[0]-c)*(1+.22/r), spring+(q[1]-spring)*(1+.22/r)); k.quad(f(*a, e1+.05), f(*b, e1+.05), f(*g(b), e1+.05), f(*g(a), e1+.05), trim)
            q = (c, spring+r); k.box(f, q[0]-.16, q[0]+.16, q[1]-.1, q[1]+.42, e1, e1+.14, trim)
        for j in range(0 if ends else 1, n+(1 if ends else 0)):
            u = u0+j*w
            if columns: k.pillar(f, u, y, spring-y, pier*.42, (e0+e1)/2, trim)
            else: k.box(f, u-pier/2, u+pier/2, y, spring, e0, e1, col, True); k.box(f, u-pier/2-.07, u+pier/2+.07, spring-.22, spring, e0-.07, e1+.07, trim, True)
        k.quad(f(u0, top, e0), f(u1, top, e0), f(u1, top, e1), f(u0, top, e1), col); [k.quad(f(u, spring, e0), f(u, spring, e1), f(u, top, e1), f(u, top, e0), col) for u in (u0, u1)]
    def window(k, f, u, y, w, h, col=GLASS, trim=PALE, t=.2, e=.06, hood=False):
        k.panel(f, u-w/2, u+w/2, y, y+h, e, col); x = e+.12
        for a in ((u-w/2-t, u-w/2, y, y+h), (u+w/2, u+w/2+t, y, y+h), (u-w/2-t, u+w/2+t, y+h, y+h+t), (u-w/2-t-.1, u+w/2+t+.1, y-t, y)): k.box(f, *a, 0, x, trim)
        k.panel(f, u-.05, u+.05, y, y+h, e+.03, trim); k.panel(f, u-w/2, u+w/2, y+h*.62, y+h*.62+.09, e+.03, trim)
        if hood: k.box(f, u-w/2-.4, u+w/2+.4, y+h+t+.15, y+h+t+.45, 0, x+.3, trim)
    def courses(k, f, u0, u1, ys, h, col, e=.09):
        for y in ys: k.panel(f, u0, u1, y, y+h, e, col)
    def balustrade(k, f, u0, u1, y, e, h=1., col=PALE, step=.5):
        k.box(f, u0, u1, y+h-.18, y+h, e-.14, e+.14, col, True); k.box(f, u0, u1, y, y+.15, e-.14, e+.14, col, True); n = max(int((u1-u0)/step), 1)
        for i in range(n+1): u = u0+(u1-u0)*i/n; w = .2 if i % 8 == 0 or i == n else .07; k.panel(f, u-w, u+w, y, y+h-.1, e, col)
    def pillar(k, f, u, y, h, r, e, col=PALE, n=10):      # round column with foot and capital
        p = f(u, y, e); k.drum(p[0], p[2], p[1], r*1.4, r*1.35, r*.9, col, n); k.drum(p[0], p[2], p[1]+r*.9, r, r*.87, h-r*2.6, col, n); k.drum(p[0], p[2], p[1]+h-r*1.7, r*.9, r*1.5, r*1.7, col, n)

    # ---------------- roofs and tops
    def frustum(k, f, foot, top, y0, y1, col, lid=None):
        """between two rectangles (u0, u1, e0, e1): steep, hipped and pyramid roofs"""
        c = lambda q, y: [f(q[0], y, q[2]), f(q[1], y, q[2]), f(q[1], y, q[3]), f(q[0], y, q[3])]; a, b = c(foot, y0), c(top, y1)
        for i in range(4): k.quad(a[i], a[(i+1) % 4], b[(i+1) % 4], b[i], col)
        if lid: k.quad(*b, lid)
    def saddle(k, f, u0, u1, e0, e1, y, h, col, along='u', gable=None):
        """a roof with one ridge along u or e; gable: colour of the end walls"""
        m = (e0+e1)/2 if along == 'u' else (u0+u1)/2
        if along == 'u': A, B, R = [(u0, e0), (u1, e0)], [(u0, e1), (u1, e1)], [(u0, m), (u1, m)]
        else: A, B, R = [(u0, e0), (u0, e1)], [(u1, e0), (u1, e1)], [(m, e0), (m, e1)]
        p = lambda q, v: f(q[0], v, q[1])
        for s in (A, B): k.quad(p(s[0], y), p(s[1], y), p(R[1], y+h), p(R[0], y+h), col)
        if gable: [k.tri(p(A[i], y), p(B[i], y), p(R[i], y+h), gable) for i in (0, 1)]
    def tiles(k, A, B, C, D, nu, nv, paint):
        """a sloping face A B (foot) C D (top) in small squares, coloured by paint(i, j)"""
        A, B, C, D = (np.array(q, float) for q in (A, B, C, D)); p = lambda i, j: tuple(((A*(1-i/nu)+B*i/nu)*(1-j/nv)+(D*(1-i/nu)+C*i/nu)*j/nv).tolist())
        for j in range(nv):
            i = 0
            while i < nu:
                c = paint(i, j); m = i+1
                while m < nu and paint(m, j) == c: m += 1
                k.quad(p(i, j), p(m, j), p(m, j+1), p(i, j+1), c); i = m
    def gable(k, f, u, y, w, h, col, e0=0., e1=.4, trim=None):      # triangle standing on a wall
        for e in (e0, e1): k.tri(f(u-w/2, y, e), f(u+w/2, y, e), f(u, y+h, e), col)
        for s in (-1, 1): k.quad(f(u+s*w/2, y, e0), f(u+s*w/2, y, e1), f(u, y+h, e1), f(u, y+h, e0), col)
        if trim:
            for s in (-1, 1): k.beam(f(u+s*w/2, y, e1), f(u, y+h, e1), .4, .5, trim, (float(f.o[0]), 0., float(f.o[1])))
    def turned(k, x, z, y, prof, col, n=12, rot=0.):
        """a body from rings (radius, height); n = 4 square, 8 eight-sided"""
        R = [[(x+r*math.cos(rot+2*math.pi*i/n), y+h, z+r*math.sin(rot+2*math.pi*i/n)) for i in range(n)] for r, h in prof]
        for a, b in zip(R, R[1:]):
            for i in range(n): k.quad(a[i], a[(i+1) % n], b[(i+1) % n], b[i], col)
    def squared(k, f, u, y, e, prof, col): p = f(u, y, e); k.turned(p[0], p[2], p[1], [(r*math.sqrt(2), h) for r, h in prof], col, 4, math.atan2(f.d[1], f.d[0])+math.pi/4)      # square body along the wall; r = half its side
    def spike(k, x, z, y, h, col=GOLD, ball=.18): k.turned(x, z, y, [(.07, 0), (.06, h*.45), (ball, h*.5), (ball, h*.5+ball), (.05, h*.5+ball*2), (.02, h)], col, 6)
    def cross(k, x, z, y, h, d, col=GOLD): k.beam((x, y, z), (x, y+h, z), .12, .12, col); k.beam((x-d[0]*h*.28, y+h*.68, z-d[1]*h*.28), (x+d[0]*h*.28, y+h*.68, z+d[1]*h*.28), .12, .12, col)
    def dormer(k, f, u, y, e, w, h, roof, wall=PALE, back=3., col=GLASS):
        k.box(f, u-w/2, u+w/2, y, y+h, e-back, e, wall); k.panel(f, u-w*.3, u+w*.3, y+h*.12, y+h*.9, e+.03, col); k.saddle(f, u-w/2-.2, u+w/2+.2, e-back, e+.2, y+h, w*.5, roof, 'e', wall)
    def figure(k, x, z, y, h, d, col=STONE, rings=ROBE, n=8):      # d: the way it looks
        s = (-d[1], d[0]); R = [[(x+d[0]*(t*h+b*h*math.cos(q))+s[0]*a*h*math.sin(q), y+v*h, z+d[1]*(t*h+b*h*math.cos(q))+s[1]*a*h*math.sin(q)) for q in np.arange(n)*2*math.pi/n] for v, t, a, b in rings]
        for p, q in zip(R, R[1:]):
            for i in range(n): k.quad(p[i], p[(i+1) % n], q[(i+1) % n], q[i], col)
    def faces(k, f, u, y, e, half, deep=None):      # the four sides of a square tower centred at (u, e), each with u = 0 in its middle
        c = f(u, 0, e)
        deep = deep or half      # half its size across the wall, if it is not square
        for o, d, h in ((f.o, f.d, deep), (f.d, -f.o, half), (-f.o, -f.d, deep), (-f.d, f.o, half)): yield Front((c[0]+o[0]*h, c[2]+o[1]*h), d, 2*h, f.y+y, o)
    def tiled(k, r, paints, w=4.2, h=3.6, y0=.35, edge=None, e=.05):
        """a pattern of lozenges on the roof that build_data.py made for house r. paints: [(outer, inner size as a share of the lozenge, colour), ...], from the outside in;
        w, h: size of a lozenge along and up the slope; edge: colour of the lowest row of tiles"""
        V = np.asarray(k.g['roof_v'], float).reshape(-1, 3)[r['r0']:r['r0']+r['rn']].reshape(-1, 3, 3)+(0, r['y']+r['h'], 0); planes = {}
        for t in V:
            n = np.cross(t[1]-t[0], t[2]-t[0]); a = np.linalg.norm(n)
            if a < .02: continue
            n = n/a*(1 if n[1] > 0 else -1)
            if .15 < n[1] < .985: planes.setdefault((*np.round(n, 2), round(float(n @ t[0])*2)/2), []).append((n, t))
        for T in planes.values():
            n = T[0][0]; o = np.array([r['r'][0][0], r['y']+r['h'], r['r'][0][1]]); u = np.cross((0, 1, 0), n); u /= np.linalg.norm(u); v = np.cross(n, u); o = o+n*float((T[0][1][0]-o) @ n); P = shapely.union_all([Polygon([((p-o) @ u, (p-o) @ v) for p in t]).buffer(.01, join_style='mitre') for _, t in T]); shapely.prepare(P)
            x0, z0, x1, z1 = P.bounds; put = lambda q, c: [k.tri(*[tuple(o+u*a[0]+v*a[1]+n*e) for a in s], c) for g in k.polys(shapely.intersection(P, q)) if g.area > .02 for s in k.cdt(g)]
            if edge: put(shapely.box(x0, z0, x1, z0+y0), edge)
            for j in range(int((z1-z0)/h*2)+2):
                for i in range(int((x1-x0)/w)+2):
                    c = (x0+(i+.5*(j % 2))*w, z0+y0+(j+1)*h/2); D = lambda s: Polygon([(c[0]-w/2*s, c[1]), (c[0], c[1]-h/2*s), (c[0]+w/2*s, c[1]), (c[0], c[1]+h/2*s)])
                    if not P.intersects(D(1)): continue
                    for a, b, col in paints: put(D(a).difference(D(b)) if b else D(a), col)
    def moved(k, f, e): p = f(0, 0, e); return Front((p[0], p[2]), f.d, f.L, f.y, f.o)
