"""Bruchsteiner house, corner of Jósika and Csengery utca: see measures/bruchsteiner.json. Extras: the bowed oriels on hooded corbels,
the shaped gables with rosettes, vase finials, curved balconies, carved panels, roller blinds, the rounded corner"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
from facade import *
# a richly carved house: fewer sides on everything turned, or it is several times the size of its neighbours
import facade, stone
_lathe = stone.lathe
def lathe(c, profile, n=32, *a, **k): return _lathe(c, profile, max(4, n//2 if n > 8 else n-2), *a, **k)
facade.lathe = lathe
h = House('bruchsteiner', 258717765); h.build()
WALL, TRIM = h.front['0'].style['wall'], h.front['0'].style['trim']
SHADE, BLIND, SLATE, DARK, SOFFIT = mix(TRIM, .82), (.62, .53, .42), (.23, .23, .25), (.07, .07, .08), (.42, .50, .53)


def blind(f, r, u, e, drop):
    """a roller blind let down over the upper part of an opening, its slats as fine lines"""
    a, t = r['w']/2-.07, r['top']; y0 = t-(t-r['sill'])*drop; g = e-r.get('deep', .18)+.09; P, sp = f.head(r, u); X, Y = zip(*P); n = 10
    for i in range(n):
        x0, x1 = u-a+2*a*i/n, u-a+2*a*(i+1)/n
        quad(f(x0, y0, g), f(x1, y0, g), f(x1, float(np.interp(x1, X, Y))-.05, g), f(x0, float(np.interp(x0, X, Y))-.05, g), BLIND, f.O)
    y = y0
    while y < sp-.08: f.rect(u-a, u+a, y, y+.022, mix(BLIND, .72), g+.02); y += .11


def carved(f, u0, u1, h0, h1, e, n=None, col=TRIM):
    """relief: a field of small stones of uneven depth"""
    for _ in range(n or int((u1-u0)*(h1-h0)*10)):
        u, y, a, b = random.uniform(u0, u1), random.uniform(h0, h1), random.uniform(.04, .11), random.uniform(.03, .09)
        f.bar(max(u0, u-a), min(u1, u+a), max(h0, y-b), min(h1, y+b), jit(mix(col, random.uniform(.86, 1.06))), e+random.uniform(.025, .085), e)


def disc(f, u, y, r, e, col, n=14, rim=True):
    for j in range(n):
        a, b = 2*math.pi*j/n, 2*math.pi*(j+1)/n; p = lambda t, k, z: f(u+r*k*math.cos(t), y+r*k*math.sin(t), z)
        quad(f(u, y, e), p(a, 1, e), p(b, 1, e), p(b, 1, e), col, f.O)
        if rim: quad(p(a, 1, e+.06), p(b, 1, e+.06), p(b, 1.22, e+.06), p(a, 1.22, e+.06), TRIM, f.O)


def vase(f, u, y, e, k=1.):
    p = f(u, 0, e); lathe((p[0], p[2]), [(a*k, y+b*k) for a, b in ((.2, 0), (.1, .15), (.13, .3), (.34, .55), (.3, .68), (.13, .74), (.19, .86), (.07, .98), (.09, 1.08), (0, 1.22))], 8, TRIM)


def pier(f, u, e=0.):
    """a little pier on a corbel between two gables, with its vase"""
    for i, w in enumerate((.08, .13, .19)): f.bar(u-w, u+w, 20.55+i*.2, 20.75+i*.2, SHADE, e+.12+i*.07, e)
    carved(f, u-.2, u+.2, 20.2, 20.75, e+.05, 9)
    f.bar(u-.26, u+.26, 21.15, 21.3, TRIM, e+.38, e-F); f.bar(u-.15, u+.15, 21.3, 22.75, TRIM, e+.24, e-F); f.bar(u-.25, u+.25, 22.75, 22.95, TRIM, e+.34, e-F)
    p = f(u, 0, e+.28); lathe((p[0], p[2]), [(.08, 21.3), (.065, 22.6), (.11, 22.75)], 7, TRIM)
    vase(f, u, 22.95, e+.05, .85)


SMALL = ((0, 1), (.14, .98), (.27, .9), (.36, .76), (.4, .6), (.5, .56), (.63, .55), (.72, .45), (.77, .26), (.86, .17), (1, .16))
TALL = ((0, 1), (.13, .985), (.25, .93), (.34, .84), (.36, .73), (.47, .71), (.55, .63), (.57, .46), (.68, .42), (.8, .33), (.86, .17), (1, .13))
def gable(f, c, w, h0, h1, shape, e=0., hood=None, wall_=WALL):
    pts = [(-x, y) for x, y in reversed(shape[1:])]+list(shape); p = lambda x, y, z: f(c+w/2*x, h0+(h1-h0)*y, z)
    for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
        quad(p(x0, 0, e+.04), p(x1, 0, e+.04), p(x1, y1, e+.04), p(x0, y0, e+.04), wall_, f.O)
        quad(p(x1, 0, e-F), p(x0, 0, e-F), p(x0, y0, e-F), p(x1, y1, e-F), wall_, tuple(-v for v in f.O))
        t = .2/(h1-h0); cap = SLATE if hood and max(y0, y1) > .42 else TRIM
        quad(p(x0, y0, e-F-.08), p(x1, y1, e-F-.08), p(x1, y1, e+.24), p(x0, y0, e+.24), cap, (0, 1, 0))
        quad(p(x0, y0-t, e+.24), p(x1, y1-t, e+.24), p(x1, y1, e+.24), p(x0, y0, e+.24), TRIM, f.O)
        quad(p(x0, y0-t, e+.04), p(x1, y1-t, e+.04), p(x1, y1-t, e+.24), p(x0, y0-t, e+.24), SHADE, (0, -1, 0))
        quad(p(x0, y0-2.1*t, e+.09), p(x1, y1-2.1*t, e+.09), p(x1, y1-1.6*t, e+.09), p(x0, y0-1.6*t, e+.09), SHADE, f.O)
        for x, y, s_ in ((x0, y0, -1), (x1, y1, 1)):
            if abs(x) > .99: quad(p(x, 0, e-F), p(x, 0, e+.04), p(x, y, e+.04), p(x, y, e-F), wall_, (s_*f.d[0], 0, s_*f.d[1]))
    vase(f, c, h1-.02, e, .55)
    for x, y in (pts[3], pts[-4], pts[7], pts[-8]): carved(f, c+w/2*x-.14, c+w/2*x+.14, h0+(h1-h0)*y-.05, h0+(h1-h0)*y+.25, e+.14, 8)


def rosette(f, u, y, e=0.):
    disc(f, u, y, .34, e+.06, TRIM)
    for j in range(8): disc(f, u+.19*math.cos(j*math.pi/4), y+.19*math.sin(j*math.pi/4), .065, e+.075, DARK, 7, False)
    disc(f, u, y, .06, e+.075, DARK, 7, False)


def attic(f, u):
    """the tall gable over an oriel: two narrow lights under a trefoil"""
    gable(f, u, 3.7, 22.03, 26.9, TALL, hood=True)
    for k in (-1, 1):
        x = u+k*.23; f.rect(x-.14, x+.14, 23.4, 24.3, DARK, .055); disc(f, x, 24.3, .14, .055, DARK, 10, False)
        f.bar(x-.2, x-.14, 23.35, 24.3, TRIM, .12, .04); f.bar(x+.14, x+.2, 23.35, 24.3, TRIM, .12, .04)
    f.bar(u-.55, u+.55, 23.2, 23.36, TRIM, .2, .04)
    for x, y in ((-.14, 24.85), (.14, 24.85), (0, 25.1)): disc(f, u+x, y, .12, .06, mix(WALL, .6), 10)
    carved(f, u-.4, u+.4, 22.3, 22.85, .04, 22)


def bowed(f, c, w, y, d, e=0., rail=.9):
    """a curved balcony with a pierced stone parapet"""
    N = 14; pt = lambda j, k, z: f(c+w/2*k*(-1+2*j/N), z, e+d*k*max(0, 1-(-1+2*j/N)**2)**.5+.05)
    for j in range(N):
        out = f.O
        quad(pt(j, 1, y), pt(j+1, 1, y), pt(j+1, 1, y+.2), pt(j, 1, y+.2), TRIM, out)
        quad(pt(j, 1, y+rail-.14), pt(j+1, 1, y+rail-.14), pt(j+1, 1.03, y+rail), pt(j, 1.03, y+rail), TRIM, out)
        for z, g in ((y, -1), (y+.2, 1), (y+rail, 1)): quad(pt(j, 1.02, z), pt(j+1, 1.02, z), f(c+w/2*(-1+2*(j+1)/N), z, e), f(c+w/2*(-1+2*j/N), z, e), SHADE, (0, g, 0))
        quad(pt(j, .97, y+.2), pt(j+1, .97, y+.2), pt(j+1, .97, y+rail-.14), pt(j, .97, y+rail-.14), mix(SHADE, .7 if j % 2 else .95), out)
        q = pt(j+.5, 1.0, y+.2); lathe((q[0], q[2]), [(.05, y+.2), (.085, y+.38), (.04, y+rail-.22), (.06, y+rail-.14)], 5, TRIM, cap=False)
    for k, q in ((0, .9), (1, .65), (2, .4)): f.bar(c-w/2*q, c+w/2*q, y-.2*(k+1), y-.2*k, SHADE if k else TRIM, e+d*q*.8, e)
    carved(f, c-w/2*.7, c+w/2*.7, y-.6, y-.05, e+d*.55, 40)


def oriel(f, c, m):
    """the bowed bay over two storeys and a half: m = 1 has its narrow window right of the front one, -1 left"""
    pl = [(c+m*a, e) for a, e in ((-1.85, 0), (-1.62, .55), (-1.25, .85), (.45, .85), (1.2, .58), (1.78, .18), (1.86, 0))]
    if m < 0: pl.reverse()
    U, Ev = zip(*pl); E = lambda u: float(np.interp(u, U, Ev))
    facets = []
    for (u0, e0), (u1, e1) in zip(pl, pl[1:]):
        A, B = [np.array((p[0], p[2])) for p in (f(u0, 0, e0), f(u1, 0, e1))]; d = (B-A)/np.linalg.norm(B-A); o = np.array((d[1], -d[0]))
        if o @ np.array(f.o) < 0: o = -o
        facets.append((Front(A, B, o, {}, f.style, [0, 0]), u0, e0, u1, e1))
    # which facets carry windows: the long front one, and the two of the side joined as one
    big = next(i for i, q in enumerate(facets) if q[3]-q[1] > 1.6)
    A, B = (f(c+m*.45, 0, .85), f(c+m*1.78, 0, .18)) if m > 0 else (f(c+m*1.78, 0, .18), f(c+m*.45, 0, .85))
    A, B = np.array((A[0], A[2])), np.array((B[0], B[2])); d = (B-A)/np.linalg.norm(B-A); o = np.array((d[1], -d[0])); o = o if o @ np.array(f.o) > 0 else -o
    side = Front(A, B, o, {}, f.style, [0, 0])
    keep = [q for q in facets if not (min(m*(q[1]-c), m*(q[3]-c)) >= .449 and max(m*(q[1]-c), m*(q[3]-c)) <= 1.781)]
    front = facets[big][0]
    def rows(g, w, narrow):
        out = []
        for y0, y1, head, drop in ((10.6, 12.8, 'straight', .4), (14.8, 17.1, 'round', .2), (19.0, 21.0, 'round', .3)):
            out.append(dict(u=[g.L/2], w=w, sill=y0, top=y1, head=head, surround=.11, sill_out=.1, bars=(1, 1), deep=.12, drop=drop))
        return out
    for g, rr in [(q[0], rows(q[0], 1.1, False) if q[0] is front else []) for q in keep]+[(side, rows(side, .6, True))]:
        lo = 9.95
        for r in rr:
            a, b = g.L/2-r['w']/2, g.L/2+r['w']/2
            g.rect(0, g.L, lo, r['sill'], WALL); g.rect(0, a, r['sill'], r['top'], WALL); g.rect(b, g.L, r['sill'], r['top'], WALL); lo = r['top']
            g.opening(r, 0); blind(g, r, g.L/2, 0, r['drop']+random.uniform(-.1, .2))
            carved(g, max(0, a-.1), min(g.L, b+.1), r['top']+.16, r['top']+.55, 0.)
        g.rect(0, g.L, lo, 21.75, WALL)
    for g in (front, side):      # medallions, and the carved parapets under the windows above
        disc(g, g.L/2, 13.65, min(.42, g.L*.28), .04, SHADE); carved(g, g.L/2-.25, g.L/2+.25, 13.4, 13.9, .04, 18)
        carved(g, .15, g.L-.15, 18.2, 18.75, 0.)
    N = 14; us = sorted({c-1.86+3.72*i/N for i in range(N+1)} | set(U))
    def ring(y0, y1, out, col):
        for u0, u1 in zip(us, us[1:]):
            a, b = E(u0)+out, E(u1)+out
            quad(f(u0, y0, a), f(u1, y0, b), f(u1, y1, b), f(u0, y1, a), col, f.O)
            for y, g in ((y0, -1), (y1, 1)): quad(f(u0, y, 0), f(u1, y, 0), f(u1, y, b), f(u0, y, a), col, (0, g, 0))
    for y in (9.7, 14.15, 17.75): ring(y, y+.18, .08, SHADE); ring(y+.18, y+.38, .18, TRIM)
    ring(21.55, 21.75, .14, TRIM); ring(21.75, 22.0, .24, TRIM)
    for u, e in (pl[2], pl[3], pl[1] if m > 0 else pl[-2]):      # twisted colonettes at the corners
        p = f(u, 0, e+.04)
        for y0, y1 in ((10.1, 14.15), (14.55, 17.75), (18.15, 21.55)):
            n = int((y1-y0)/.22); pr = [(.13, y0), (.13, y0+.2)]+[(.075 if i % 2 else .11, y0+.3+(y1-y0-.65)*i/n) for i in range(n+1)]+[(.15, y1-.12), (.15, y1)]
            lathe((p[0], p[2]), pr, 7, TRIM)
    # the hood under it: from an arch over the windows of the first floor out to the foot of the bay
    def lower(u): x = (u-c)/1.78; return 7.35+1.85*math.sqrt(max(0, 1-x*x))
    for u0, u1 in zip(us, us[1:]):
        P = []
        for u in (u0, u1):
            y = lower(u); e = E(u); P.append([(y, .7*e), (y+(9.7-y)*.45, .78*e+.02), (9.7, e+.05)])
        for k in (0, 1):
            (ya, ea), (yb, eb) = P[0][k], P[1][k]; (yc, ec), (yd, ed) = P[1][k+1], P[0][k+1]
            quad(f(u0, ya, ea), f(u1, yb, eb), f(u1, yc, ec), f(u0, yd, ed), mix(TRIM, .9 if k == 0 else .98), f.O)
        quad(f(u0, P[0][0][0], 0), f(u1, P[1][0][0], 0), f(u1, P[1][0][0], P[1][0][1]), f(u0, P[0][0][0], P[0][0][1]), SOFFIT, (0, -1, 0))
        quad(f(u0, lower(u0), .7*E(u0)+.07), f(u1, lower(u1), .7*E(u1)+.07), f(u1, lower(u1)+.18, .72*E(u1)+.09), f(u0, lower(u0)+.18, .72*E(u0)+.09), TRIM, f.O)
    for _ in range(80):
        u = random.uniform(c-1.75, c+1.75); t = random.random(); y = lower(u)+.2+(9.62-lower(u)-.2)*t; e = E(u)*(.72+.28*t)
        if y < 9.65: f.bar(u-random.uniform(.03, .09), u+random.uniform(.03, .09), y-.06, y+.06, jit(mix(TRIM, random.uniform(.85, 1.05))), e+.08, e-.05)
    for k in (-1, 1): carved(f, c+k*1.62-.15, c+k*1.62+.15, 6.9, 7.6, .14, 16)
    # its own little crest in front of the tall gable
    for k, col in ((-1, TRIM), (1, TRIM)):
        for u0, u1 in zip(us, us[1:]):
            y = lambda u: 22.0+(lambda x: .35+.85*max(0, 1-((abs(x)-.45)/.42)**2)+(.25 if abs(x) < .15 else 0))((u-c)/1.86)
            a, b = E(u0)+.1, E(u1)+.1
            if k < 0: quad(f(u0, 22.0, a), f(u1, 22.0, b), f(u1, y(u1), b), f(u0, y(u0), a), WALL, f.O)
            else:
                quad(f(u0, y(u0)-.14, a+.08), f(u1, y(u1)-.14, b+.08), f(u1, y(u1), b+.08), f(u0, y(u0), a+.08), col, f.O)
                quad(f(u0, y(u0), a-.25), f(u1, y(u1), b-.25), f(u1, y(u1), b+.08), f(u0, y(u0), a+.08), SLATE, (0, 1, 0))
    vase(f, c, 23.45, .6, .5)
    for k in (-1.86, 1.86): vase(f, c+k, 22.4, .1, .45)


def panel(f, u, y0, y1):
    """two carved fields one above the other beside their neighbours"""
    f.bar(u-1.18, u+1.18, y1-.12, y1, TRIM, .2, 0); f.bar(u-1.18, u+1.18, y0, y0+.1, TRIM, .14, 0)
    for k in (-1, 1):
        for a, b in ((y0+.18, y0+.48), (y0+.56, y1-.2)):
            x = u+k*.56; f.bar(x-.46, x+.46, a, b, SHADE, .05, 0); carved(f, x-.34, x+.34, a+.05, b-.05, .05)


BAYS = {'0': [7.8, 12.0, 16.2, 26.0], '1': [2.2, 6.0]}; ORIELS = {'0': [(3.25, 1), (21.5, 1)], '1': [(11.6, -1)]}
for k, f in h.front.items():
    for r in f.m['rows']:
        if r['kind'] == 'window' and r['sill'] > 4:
            for i, u in enumerate(r['u']): blind(f, r, u, 0., random.choice((.6, .5, .4, .3, .2)))
    for u in BAYS[k]:
        if not (k == '0' and u == 12.0): panel(f, u, 12.6, 14.2)
        for y0, y1 in ((9.05, 9.6), (16.9, 17.6), (21.05, 21.65)): carved(f, u-.85, u+.85, y0, y1, 0.)
        carved(f, u-1.05, u+1.05, 8.45, 9.0, .02)
        for x in (-1.22, 1.22):
            for y in (7.95, 12.45, 15.95, 20.05): f.bar(u+x-.16, u+x+.16, y, y+.14, TRIM, .2, 0); carved(f, u+x-.13, u+x+.13, y-.25, y, .08, 5)
        if k == '0' and u < 20: bowed(f, u, 3.1, 17.75, .65)
        gable(f, u, 3.4, 22.03, 24.3, SMALL); rosette(f, u, 23.25, .04)
    for c, m in ORIELS[k]:
        oriel(f, c, m); attic(f, c)
        for x in (-.95, .95): f.bar(c+x-.55, c+x+.55, 5.2, 5.6, SHADE, .1, 0); carved(f, c+x-.45, c+x+.45, 5.22, 5.58, .1, 18)
    for u in ([1.1, 5.55, 9.9, 14.1, 18.5, 24.0, 28.1] if k == '0' else [.35, 4.1, 8.6, 14.2]): pier(f, u)
    for u in BAYS[k]:      # the parapet fields under the first floor
        if k == '1' or u > 20:
            for x in (-.6, .6): f.bar(u+x-.45, u+x+.45, 5.2, 5.6, SHADE, .1, 0); carved(f, u+x-.35, u+x+.35, 5.24, 5.56, .1, 12)

# the rounded corner, its rings, and the rain pipe down the middle of it
a, b = h.front['0'], h.front['1']
p0 = np.array(a(0, 0, 0)); c = p0-.46*(np.array((a.o[0], 0, a.o[1]))+np.array((b.o[0], 0, b.o[1]))); R = .78; C = (c[0], c[2])
lathe(C, [(R+.02, -1.5), (R+.02, 4.55)], 24, a.colour(2.)); lathe(C, [(R, 4.55), (R, 22.0)], 24, WALL, cap=False)
for y, o in ((4.55, .2), (4.8, .3), (9.7, .12), (9.95, .22), (17.65, .14), (17.85, .24), (21.75, .2), (22.0, .26)): lathe(C, [(R, y), (R+o, y+.02), (R+o, y+.2), (R, y+.22)], 24, TRIM)
y = 5.55
while y < 21.5:
    if not (9.4 < y < 10.3 or 17.3 < y < 18.3): lathe(C, [(R+.022, y), (R+.022, y+.025)], 24, mix(WALL, .86), cap=False)
    y += .42
d = np.array((a.o[0]+b.o[0], a.o[1]+b.o[1])); d /= np.linalg.norm(d)
lathe((c[0]+d[0]*(R+.3), c[2]+d[1]*(R+.3)), [(.07, .2), (.07, 22.0), (.14, 22.3)], 8, (.55, .56, .57))
lathe(C, [(R+.12, 22.2), (R+.2, 22.45), (R-.1, 22.55), (0, 22.6)], 24, TRIM); vase(a, .35, 22.55, -.35, .9)
h.save()
