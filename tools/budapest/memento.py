"""Memento Park: the brick gate, Stalin's grandstand with the boots, the end wall, the star of flowers, gravel rings and the monuments. Only outer block +2+6.
Mapped: every monument's place, the walls behind them, the ring paths, the star bed, the grandstand; subjects and materials.
From free photographs, only looked at: forms, poses, plinths, their sizes measured against the mapped walls. The map gives the gate 14 m; measured against its mapped length it is 10.6 m high.
Guessed: the way the statues look (towards the ring they stand at), the place of the volunteers' relief (from the lines of sight in two photographs), all details of reliefs. Several busts and tablets are not on the map and left out."""
import math
import numpy as np, shapely
from shapely.geometry import LineString, Point, Polygon
from kit import Front, Kit, DARK
from outerpest import area, disc, frame, steps
from obuda import prism, stones
from figures import BRONZE, GREEN, IRONY, ball, cloth, limb, loft, man, place, rifle, unit
STAND, HUTS, PARK = 1049734499, (148892772, 148892773), Point(-4210, 7922)
PLAIN = {STAND, *HUTS}
WALLS = {815606353, 815606354, 815606355, 815606356, 815606357, 815606358, 1547681258, 1547681259, 1547681267, 1547774142, 1547774146, 1547774147, 1547774148, 1547774149}
STATUES = {2630004913, 4851652520, 4851708670, 4851708671, 4851708672, 4851708673, 4851708675, 4851708676, 4851708692, 4851708693, 4851708694, 4919394057, 4919394058, 4919394059, 7617290541, 9646940119, 10600252327, 10600252328, 10600252330, 10600252332, 14076697768}
PATHS = {48656410, 48656412, 48656413, 48656414, 148892774, 148892775, 148892776}
BRICK, CAP, GRAVEL, GRANITE, LIME, CONCRETE = (.52, .345, .275), (.47, .455, .42), (.66, .63, .57), (.40, .41, .42), (.60, .565, .51), (.55, .535, .50)
A_, B_, C_, D_, E_, F_ = (-4256.9, 7909.4), (-4224.4, 7890.), (-4188.4, 7893.8), (-4179., 7932.5), (-4212., 7953.), (-4247.5, 7948.8)      # middles of the six rings


def mine(e): return e['id'] in WALLS or e['id'] in STATUES
def prepare(final):
    for it in final:
        if it['id'] == STAND: it['t'] = {'building': 'public', 'height': '6.7', 'roof:shape': 'flat', 'building:colour': '#b5afa2'}
        elif it['id'] in HUTS: it['t'] = {**it['t'], 'height': '4.9', 'roof:height': '1.8', 'roof:shape': 'gabled', 'building:colour': '#8c5a48', 'roof:colour': '#8a4634'}
def rings():
    import json
    from blocks import MAP, proj
    return [(e['id'], LineString([proj(a['lat'], a['lon']) for a in e['geometry'] if a])) for e in json.loads((MAP/'w.json').read_text())['elements'] if e['id'] in PATHS]
def clear(g):
    if not g['WORLD'].buffer(-1).contains(PARK): return Polygon()
    R = [l for i, l in rings() if i != 48656413]; lawn = shapely.union_all([Polygon(l.coords).buffer(1.5) if len(l.coords) > 12 else l.buffer(3) for l in R])
    return shapely.union_all([lawn]+[Point(*p).buffer(max(r, 6.5)) for p, r in (((-4275, 7903), 9), ((-4263, 7889), 5), ((-4230, 7864), 5), ((-4191, 7872), 6), ((-4163, 7921.5), 6), ((-4205.3, 7977), 10), ((-4241, 7968.5), 9), ((-4266, 7963), 6), ((-4273, 7934), 9), ((-4218.4, 7921.5), 14), ((-4266, 7947), 5), ((-4169, 7894), 4), ((-4176, 7879), 4), ((-4172, 7953.5), 4), ((-4162, 7937.6), 3), ((-4187, 7948.5), 4), ((-4243, 7877.6), 3), ((-4212.8, 7871.3), 3), ((-4250.6, 7891.8), 4), ((-4222, 7971), 3), ((-4189.8, 7962.2), 3), ((-4193.6, 7936.6), 6), ((-4203.5, 7893), 7), ((-4231, 7948), 5), ((-4241, 7904), 6))]+[area(gate(), -1, 32, -9, 24)])


# ---------------------------------------------------------------- tools
def gate(): return frame((-4141.7, 7887.2), (-4136.2, 7917.6))
def bricks(k, f, u0, u1, y0, y1, e0, e1, col=BRICK, row=.42, seed=1, back=True, cap=0.):
    """a brick body in rows of slightly different tone; cap: overhang of its concrete lid"""
    rng = np.random.default_rng(abs(int(u0*7+y0*13+seed))); n = max(round((y1-y0)/row), 1)
    for i in range(n):
        c = tuple(q*v for q, v in zip(col, (rng.uniform(.9, 1.1),)*3)); a, b = y0+(y1-y0)*i/n, y0+(y1-y0)*(i+1)/n; P = [f(u0, 0, e1), f(u1, 0, e1), f(u1, 0, e0), f(u0, 0, e0)]
        for j in range(4 if back else 3):
            p, q = (P[j], P[(j+1) % 4]) if back else ((P[3], P[0]), (P[0], P[1]), (P[1], P[2]))[j]; k.quad((p[0], f.y+a, p[2]), (q[0], f.y+a, q[2]), (q[0], f.y+b, q[2]), (p[0], f.y+b, p[2]), c)
    if cap: k.box(f, u0-cap, u1+cap, y1, y1+.14, e0-cap, e1+cap, CAP, True)
    else: k.quad(f(u0, y1, e0), f(u1, y1, e0), f(u1, y1, e1), f(u0, y1, e1), col)
def at(k, x, z, to):      # a front in the middle of a monument that looks towards the point to; u to the figure's right
    w = np.array((to[0]-x, to[1]-z)); w /= np.hypot(*w); return Front((x, z), (-w[1], w[0]), 0, k.ground(x, z)-.05, tuple(w))
def way(f, a=0.): c, s = math.cos(a), math.sin(a); w = f.o*c-f.d*s; return (float(w[0]), float(w[1]))      # turned by a to the figure's left
def plinth(k, f, w, d, h, base=0.): bricks(k, f, -w/2, w/2, -.4, h, -d/2, d/2, cap=.07); base and k.box(f, -w/2-base, w/2+base, -.4, .14, -d/2-base, d/2+base, CAP, True)
def relief(k, f, u0, u1, y0, y1, e, col, seed, n=26):      # worked stone or bronze: many small raised planes
    rng = np.random.default_rng(seed)
    for _ in range(n):
        w, h = (u1-u0)*rng.uniform(.05, .16), (y1-y0)*rng.uniform(.12, .42); u, y = rng.uniform(u0+w/2, u1-w/2), rng.uniform(y0, y1-h); t = rng.uniform(.03, .13); s = rng.uniform(-.35, .35)*h; v = rng.uniform(.8, 1.15)
        k.quad(f(u-w/2, y, e), f(u+w/2, y, e+t), f(u+w/2+s*.5, y+h, e+t), f(u-w/2+s*.5, y+h, e), tuple(c*v for c in col)); k.quad(f(u+w/2, y, e+t), f(u+w/2, y, e), f(u+w/2+s*.5, y+h, e), f(u+w/2+s*.5, y+h, e+t), tuple(c*.7 for c in col))


# ---------------------------------------------------------------- the ground: gravel rings, the star of red flowers
def ground(k, g):
    for i, l in rings():
        w = 1.9 if i != 48656414 else 2.6; n = max(int(l.length/1.6), 1); P = [np.array(l.interpolate(v, True).coords[0]) for v in np.linspace(0, 1, n+1)]; T = [unit3(P[min(i+1, n)]-P[max(i-1, 0)]) for i in range(n+1)]
        L = [[(q[0]+m*t[1]*w, k.ground(q[0]+m*t[1]*w, q[1]-m*t[0]*w)+.075, q[1]-m*t[0]*w) for m in (-1, 0, 1)] for q, t in zip(P, T)]; rng = np.random.default_rng(i % 9999)
        for a, b in zip(L, L[1:]):
            for j in (0, 1): k.quad(a[j], a[j+1], b[j+1], b[j], tuple(c*v for c, v in zip(GRAVEL, (rng.uniform(.93, 1.06),)*3)))
    c = (-4218.4, 7921.5); y = max(k.ground(c[0]+5*math.cos(a), c[1]+5*math.sin(a)) for a in np.arange(8))+.12
    for r, col, h in ((9.4, GRAVEL, .0), (6.9, (.27, .36, .13), .09)): p = [(c[0]+r*math.cos(a), y+h, c[1]+r*math.sin(a)) for a in np.arange(36)*math.pi/18]; [k.tri((c[0], y+h, c[1]), p[i], p[(i+1) % 36], col) for i in range(36)]; [k.quad(p[i], p[(i+1) % 36], (p[(i+1) % 36][0], y-.5, p[(i+1) % 36][2]), (p[i][0], y-.5, p[i][2]), col) for i in range(36)]
    rng = np.random.default_rng(5); q = [(math.pi/2+i*math.pi/5+math.radians(188), 4.3 if i % 2 == 0 else 1.75) for i in range(10)]; S = Polygon([(c[0]+r*math.cos(a), c[1]+r*math.sin(a)) for a, r in q]); shapely.prepare(S)
    k.slab(S, y+.05, y+.2, (.36, .035, .04)); k.slab(S.buffer(.22).difference(S), y+.05, y+.17, (.55, .53, .49))
    for x, z in rng.uniform(-4.4, 4.4, (900, 2)):
        if S.contains(Point(c[0]+x, c[1]+z)): s = rng.uniform(.10, .17); o = rng.uniform(0, 3); a = [(c[0]+x+s*math.cos(o+i*2.1), y+.2, c[1]+z+s*math.sin(o+i*2.1)) for i in range(3)]; t = (c[0]+x, y+.2+s*1.1, c[1]+z); v = rng.uniform(.75, 1.3); [k.tri(a[i], a[(i+1) % 3], t, (.42*v, .03*v, .05*v)) for i in range(3)]
def unit3(v): return v/max(np.hypot(*v), 1e-9)


# ---------------------------------------------------------------- the gate: a brick temple front between two walls with arches, in which Lenin and Marx with Engels stand
def entrance(k):
    f = gate(); f.y = k.ground(*f(15.4, 0, 1)[::2])-.05; M = 15.45; W = (.53, .355, .28); D = (.45, .295, .235)
    for m in (-1, 1):      # the side walls with their arched openings
        a, b = sorted((M+m*6.2, M+m*15.4)); c = M+m*10.3; w = 1.4; bricks(k, f, a, b, -.5, 1.25, -.55, .55, W)
        for u0, u1 in ((a, c-w), (c+w, b)): bricks(k, f, u0, u1, 1.25, 5.5, -.5, .5, W)
        q = [(c+w*math.cos(t), 3.55+w*math.sin(t)) for t in np.linspace(0, math.pi, 13)]
        for e in (-.5, .5): [k.quad(f(*p, e), f(*r, e), f(r[0], 5.5, e), f(p[0], 5.5, e), W) for p, r in zip(q, q[1:])]
        for p, r in zip([(c+w, 1.25)]+q+[(c-w, 1.25)], (q+[(c-w, 1.25)])): k.quad(f(*p, -.5), f(*r, -.5), f(*r, .5), f(*p, .5), D)
        for e in (.52, -.52):
            for r0, r1 in ((w, w+.3), (w+.42, w+.62)): [k.quad(*[f(c+r*math.cos(t), 3.55+r*math.sin(t), e+(.05 if e > 0 else -.05)) for r, t in ((r0, s), (r1, s), (r1, t2), (r0, t2))], D if r0 == w else (.56, .39, .31)) for s, t2 in zip(np.linspace(0, math.pi, 13), np.linspace(0, math.pi, 13)[1:])]
        k.box(f, c-w-.5, c+w+.5, 1.2, 1.36, -.7, .7, CAP, True); k.box(f, a, b, 5.5, 5.72, -.68, .68, D, True); k.box(f, a, b, 5.72, 6.1, -.8, .8, W, True); k.box(f, a-.02, b+.02, -.5, .4, -.62, .62, D, True)
    for u in (M-5.8, M-1.95, M+1.95, M+5.8): bricks(k, f, u-.48, u+.48, -.5, 6.3, -.55, .55, W); k.box(f, u-.6, u+.6, 6.05, 6.3, -.68, .68, D, True); k.box(f, u-.6, u+.6, -.5, .5, -.67, .67, D, True)
    k.box(f, M-6.4, M+6.4, 6.3, 7.35, -.62, .62, W, True); k.box(f, M-6.7, M+6.7, 7.35, 7.6, -.85, .85, D, True); [k.box(f, u-.09, u+.09, 7.0, 7.35, -.74, .74, D, True) for u in np.arange(M-6.2, M+6.3, .55)]
    prism(k, f, [(M-6.6, 7.6), (M, 10.3), (M+6.6, 7.6)], -.6, .6, W); [prism(k, f, [(M-m*7.3, 7.55), (M-m*7.3, 7.8), (M, 10.75), (M, 10.4)], -1., 1., D, (.47, .29, .22)) for m in (-1, 1)]
    for m in (-1, 1): k.box(f, *sorted((M+m*2.45, M+m*5.3)), 0, 3.3, -.12, -.02, (.10, .11, .11), True)      # steel gates; the middle stands open
    for m in (-1, 1): p = f(M+m*1.5, 0, -.1); k.beam((p[0], f.y+1.6, p[2]), tuple(np.array(f(M+m*1.5, 1.6, -1.6))), .06, 3.2, (.10, .11, .11))
    f2 = Front(f(M+10.3, 1.36, 0)[::2], f.d, 0, f.y+1.36, f.o); man(k, f2(0, 0, 0), 2.95, way(f2), BRONZE, lh=(.1, .66, .1), rh=(-.16, .47, .05), coat=.30, flare=.012, bulk=1.08)      # Lenin of 1965
    f3 = Front(f(M-10.3, 1.36, 0)[::2], f.d, 0, f.y+1.36, f.o); k.box(f3, -.62, .72, 0, .12, -.45, .45, CAP, True)
    for u, e, h, a in ((.28, .05, 2.85, .0), (-.36, -.16, 2.62, -.15)):      # Marx and Engels, cut from granite in flat planes
        T = man(k, f3(u, .12, e), h, way(f3, a), GRANITE, lh=(.10, .56, .10), rh=(-.10, .56, .10), coat=.04, flare=.0, bulk=1.12, n=6, hat='hair'); [k.quad(tuple(T(m*.02, .80, .10)), tuple(T(m*.155, .80, .02)), tuple(T(m*.17, .52, .04)), tuple(T(m*.05, .50, .13)), (.47, .48, .49)) for m in (-1, 1)]; limb(k, [T(0, .90, .06), T(0, .81, .10)], [.05*h, .012*h], (.45, .46, .47), 5)
def grandstand(k):
    if STAND not in k.at: return
    P, r = k.one(STAND); k.blank(r); f = frame((-4084., 7898.3), (-4088., 7880.5)); L = f.L; f.y = k.ground(*f(L/2, 0, 6)[::2])-.05; H = r['y']+r['h']-f.y; k.walls(P, r['y'], r['y']+r['h'], CONCRETE, .05)
    for u in np.linspace(0, L, 7)[1:-1]: k.box(f, u-.03, u+.03, 2., H, 0, .09, (.40, .39, .36))
    k.box(f, L/2-3, L/2+3, 2., H-.9, 0, .16, (.58, .565, .53)); steps(k, f, -2.6, L+2.6, 0, 2.05, 6.4, .06, CAP, 12); [k.box(f, *sorted((a, b)), -.5, 1.5, .1, 6.6, CONCRETE, True) for a, b in ((-2.6, -6.6), (L+2.6, L+6.6))]
    c = Front(f(L/2, 0, -2.6)[::2], f.d, 0, f.y+H, f.o); bricks(k, c, -1.5, 1.5, -.1, 3., -1.1, 1.1, cap=.06)
    for u, h, e in ((.42, 1.45, .12), (-.42, 1.55, -.12)):      # what the crowd left of the statue in 1956
        X = lambda y, a, b, d=0.: (np.array(c(u, 3.14+y, e+d)), np.array((c.d[0]*a, 0, c.d[1]*a)), np.array((c.o[0]*b, 0, c.o[1]*b))); loft(k, [X(0, .27, .42, .12), X(.16, .27, .44, .12), X(.34, .23, .32, .03), X(.6, .24, .27), X(h*.75, .30, .32), X(h, .33, .35)], BRONZE, 10); limb(k, [c(u, 3.2, e+.35), c(u, 3.24, e+.66)], [.22, .15], BRONZE, 7, .6)


# ---------------------------------------------------------------- walls
def walls(k):
    f = frame((-4287.1, 7902.2), (-4281.6, 7968.9)); n = 17      # the end wall: here the road stops
    for i in range(n):
        a, b = f.L*i/n, f.L*(i+1)/n; g = Front(f(a, 0)[::2], f.d, 0, min(k.ground(*f(u, 0, .3)[::2]) for u in (a, b)), f.o); bricks(k, g, 0, b-a+.02, -.6, 2.5, -.2, .2, seed=i); k.box(g, -.02, b-a+.04, 2.5, 2.6, -.27, .27, CAP, True)
    for a, b, two in (((-4195.4, 7931.1), (-4191.9, 7942.1), True), ((-4203.6, 7886.9), (-4203.4, 7899.3), True), ((-4243.5, 7898.3), (-4241.4, 7903.1), False), ((-4240.3, 7905.7), (-4238.3, 7910.4), False)):      # walls with blind arches and a tablet between the rings
        for s, (p, q) in enumerate(((a, b), (b, a))):
            f = frame(p, q); f.y = min(k.ground(*f(u, 0, .4)[::2]) for u in (.5, f.L-.5))-.05; n = 3 if two else 1; w = f.L/n; H = 3.6
            s or (bricks(k, f, 0, f.L, -.5, H, -.32, .32), k.box(f, -.1, f.L+.1, H, H+.14, -.42, .42, CAP, True))
            for i in range(n):
                c = w*(i+.5); k.arch(f, c, .75, min(w-1.2, 2.7), 2.35, (.49, .32, .25), (.44, .285, .225), .18, .33, 10, sill=False); k.box(f, c-w*.36, c+w*.36, .6, .75, .3, .52, CAP)
                if i == n//2: k.box(f, c-.55, c+.55, .95, 2.55, .3, .42, BRONZE); relief(k, f, c-.5, c+.5, 1., 2.5, .43, BRONZE, 31+i, 14)
            if two: [bricks(k, f, u-.42, u+.42, -.5, H+.75, .28, .72, cap=.08) for u in (w, 2*w)]
    # two panels and a pillar between them
    f = frame((-4231.8, 7943.2), (-4230.5, 7952.5)); f.y = k.ground(*f(4.6, 0, 1.5)[::2])-.05; bricks(k, f, -.3, f.L+.3, -.5, .85, -.2, .25, cap=.05); [bricks(k, f, u-.18, u+.18, -.5, .85, .2, 3.2, cap=.05) for u in (-.1, f.L+.1)]
    for j, c in enumerate((1.75, f.L-1.6)):
        k.box(f, c-1.65, c+1.65, 1., 3.5, -.16, .1, LIME, True); [man(k, f(c+u, 1.02, .12), h, way(f, a), LIME, coat=o, lh=l, hat=t, n=6) for u, h, a, o, l, t in (((-1.1, 1.9, .3, .4, (.12, .7, .1), None), (-.35, 1.85, -.4, .28, (.2, .55, .1), 'hair'), (.4, 1.95, .5, None, (.1, .68, .12), None), (1.15, 1.95, -.2, None, (.12, 1.02, .05), 'cap')) if j == 0 else ((-1.1, 2., .4, .3, (.12, .72, .1), 'cap'), (.1, 1.5, .8, .3, (.2, .5, .2), None), (1.1, 2.05, -.4, .28, (.1, .7, .12), 'cap')))]
    c = Front(f(f.L/2, 0, 2.2)[::2], f.d, 0, f.y, f.o); plinth(k, c, 1.5, 1.5, .8); bricks(k, c, -.38, .38, .94, 5., -.38, .38); k.box(c, -.5, .5, 5., 5.35, -.5, .5, (.44, .285, .225), True); k.panel(c, -.3, .3, 3.9, 4.3, .4, LIME)
    # the long carved wall of the power of the people
    f = frame((-4248.7, 7970.), (-4233.9, 7966.9)); f.y = min(k.ground(*f(u, 0, 1)[::2]) for u in (0, 7, 14))-.05; bricks(k, f, -.1, f.L+.1, -.5, .4, -.3, .3); k.box(f, 0, f.L, .4, 2.3, -.22, .22, CONCRETE, True); relief(k, f, .2, f.L-.2, .5, 2.25, .23, (.60, .585, .55), 77, 120)
    for c, r in ((3.6, .75), (9.6, .85)):
        disc(k, f, c, 1.35, r, .38, (.50, .485, .45), 20); disc(k, f, c, 1.35, r*.7, .42, (.63, .61, .57), 20); [k.quad(f(c+r*1.05*math.cos(a-.05), 1.35+r*1.05*math.sin(a-.05), .3), f(c+r*1.05*math.cos(a+.05), 1.35+r*1.05*math.sin(a+.05), .3), f(c+r*1.7*math.cos(a+.05), 1.35+min(max(r*1.7*math.sin(a+.05), -.8), .85), .3), f(c+r*1.7*math.cos(a-.05), 1.35+min(max(r*1.7*math.sin(a-.05), -.8), .85), .3), (.66, .64, .60)) for a in np.arange(14)*math.pi/7]
    # three fighters of the workers' movement in bronze
    f = frame((-4226.9, 7862.9), (-4233.3, 7864.2)); f.y = k.ground(*f(3.2, 0, 1)[::2])-.05; bricks(k, f, .1, f.L-.1, -.5, 3.6, -.3, .15, cap=.05)
    for i, (l, r, h, o) in enumerate((((.1, .67, .1), (-.16, .47, .03), 'cap', .38), ((.17, .46, .03), (-.17, .46, .03), None, .40), ((.17, .47, .08), (-.17, .47, .02), None, None))):
        c = f.L*(i+.5)/3; k.box(f, c-.88, c+.88, .75, 4.35, -.2, .42, (.50, .48, .44), True); k.panel(f, c-.78, c+.78, .82, 4.28, .44, GREEN); relief(k, f, c-.7, c+.7, .9, 4.2, .44, GREEN, 50+i, 16); man(k, f(c, 1.02, .45), 2.95, way(f), GREEN, lh=l, rh=r, hat=h, coat=o)
    # the volunteers of Buda, storming to the right, cut in dark stone
    f = frame((-4266.4, 7944.6), (-4264.9, 7950.3)); f.y = k.ground(*f(2.8, 0, 1)[::2])-.05; S = (.27, .265, .26); k.box(f, -.2, f.L+.2, -.5, .16, -.9, .9, CAP, True); k.box(f, .5, f.L-.9, .16, .95, -.35, .35, (.33, .325, .32), True)
    Q = [(.0, 1.), (-.25, 1.3), (-.1, 2.6), (.35, 3.45), (2.6, 3.62), (5.2, 3.5), (5.75, 3.0), (5.8, 1.6), (5.3, .95)]; prism(k, f, Q, -.4, .4, S); relief(k, f, .1, 5.4, 1.1, 3.3, .4, (.31, .305, .30), 91, 60)
    for i in range(7): u = .8+i*.68; limb(k, [f(u+.5, 1.1, .42), f(u+.15, 1.9, .55), f(u-.1, 2.45, .5)], [.15, .25, .1], S, 6); ball(k, f(u-.16, 2.66, .52), .16, (.33, .325, .32), 7); rifle(k, f(u+.7, 1.7, .62), f(u-.55, 3.1, .6), (.22, .215, .21), .035)
    # a curved wall of yellow tiles: two figures let a dove fly
    pts = np.array([(-4161.37, 7923.79), (-4161.23, 7922.72), (-4161.34, 7921.65), (-4161.7, 7920.64), (-4162.28, 7919.74), (-4163.06, 7918.99)]); l = LineString(pts*.72+pts.mean(0)*.28); y = k.ground(*pts[2])-.1; N = 14; P = [np.array(l.interpolate(v, True).coords[0]) for v in np.linspace(0, 1, N+1)]; mid = np.array((-4166., 7922.6)); I = [p+unit3(mid-p)*.0 for p in P]; O = [p-unit3(mid-p)*.32 for p in P]; H = 6.3; rng = np.random.default_rng(8)
    f = Front(P[N//2], unit3(P[N]-P[0]), 0, y, unit3(mid-P[N//2])); f.d = np.array((-f.o[1], f.o[0])); k.box(f, -2.4, 2.4, -.4, .3, -.6, 2.6, (.36, .35, .33), True)
    for i in range(N):
        for j in range(20): a, b = H*j/20, H*(j+1)/20; v = rng.uniform(.9, 1.08); c = (.60*v, .50*v, .335*v); k.quad((I[i][0], y+a, I[i][1]), (I[i+1][0], y+a, I[i+1][1]), (I[i+1][0], y+b, I[i+1][1]), (I[i][0], y+b, I[i][1]), c); k.quad((O[i][0], y+a, O[i][1]), (O[i+1][0], y+a, O[i+1][1]), (O[i+1][0], y+b, O[i+1][1]), (O[i][0], y+b, O[i][1]), c)
        k.quad((I[i][0], y+H, I[i][1]), (I[i+1][0], y+H, I[i+1][1]), (O[i+1][0], y+H, O[i+1][1]), (O[i][0], y+H, O[i][1]), (.62, .52, .36))
    for p, q in ((I[0], O[0]), (I[N], O[N])): k.quad((p[0], y, p[1]), (q[0], y, q[1]), (q[0], y+H, q[1]), (p[0], y+H, p[1]), (.60, .50, .335))
    T_ = (.57, .46, .30); prism(k, f, [(-1.05, 1.1), (-1.05, 3.0), (-1.3, 4.0), (-.75, 5.3), (.5, 5.5), (1.2, 4.2), (.95, 3.0), (1.05, 1.1)], .2, .3, (.20, .125, .085)); man(k, f(.42, 1.15, .32), 2.35, way(f), T_, lh=(.06, 1.2, .03), rh=(-.14, .5, .04), coat=.33, flare=.02); man(k, f(-.42, 1.15, .32), 2.35, way(f), T_, rh=(-.05, 1.2, .03), lh=(.14, .5, .04), coat=.28, flare=.03, hat='hair')
    ball(k, f(.05, 4.5, .38), .26, T_, 7, .7); [k.tri(f(0, 4.5, .4), f(m*.95, 4.85, .36), f(m*.25, 4.25, .42), T_) for m in (-1, 1)]; k.box(f, -1.2, 1.2, .3, .75, 1.2, 1.75, (.50, .48, .44), True); [limb(k, [f(u, .3, e), f(u, 1.35, e)], [.03, .03], (.07, .07, .075), 5) for u in np.linspace(-2.2, 2.2, 5) for e in (2.4,)]


# ---------------------------------------------------------------- statues
def statues(k):
    f = at(k, -4243., 7877.6, B_); plinth(k, f, 1.7, 1.7, 2.1, .12); man(k, f(0, 2.24, 0), 2.75, way(f), BRONZE, rh=(-.31, .98, .16), lh=(.10, .70, .10), coat=.42, flare=.015)      # Lenin from the works of Csepel
    f = at(k, -4212.8, 7871.3, B_); plinth(k, f, 1.15, 1.15, 1.4, .06); man(k, f(0, 1.54, 0), 2.45, way(f), GREEN, lh=(.02, .66, .12), rh=(-.04, .62, .13), coat=.0, flare=.0, bulk=1.18)      # Dimitrov in his robe
    f = at(k, -4169.2, 7893.7, C_); h = 4.7; k.box(f, -1., .9, -.3, .22, -.8, .8, (.23, .24, .23), True); T = man(k, f(0, .2, 0), h, way(f), GREEN, rh=(-.20, 1.03, .06), lh=(.17, .45, .03), lf=(.09, 0, .02), rf=(-.10, 0, .04), coat=.19, flare=.035, hat='fur', bulk=1.08)      # the soldier from the foot of the Liberty Statue
    limb(k, [T(-.20, 0, .06), T(-.20, 1.42, .06)], [.055, .05], BRONZE, 6); k.spike(*[float(v) for v in np.array(T(-.20, 1.41, .06))[[0, 2, 1]]], .5, BRONZE, .1); cloth(k, lambda a, b: T(-.20+a*(.27-.16*b)+.02*math.sin(b*9), 1.38-b*.36-a*(.12+.14*b), .02-a*.20+.03*math.sin(a*9+b*5)), 7, 6, GREEN); rifle(k, T(-.13, .52, .13), T(.10, .84, .10), BRONZE, .05); limb(k, [T(.02, .53, .10), T(-.04, .53, .10)], [.12, .12], BRONZE, 8)
    f = at(k, -4176.1, 7878.8, C_); bricks(k, f, -1.7, 1.7, -.4, 1.9, -1., 1., cap=.08); P = [(-1.7, -1.), (1.7, -1.)]; man(k, f(.62, 2.04, 0), 2.45, way(f, 1.25), GREEN, rh=(.02, .57, .24), coat=.42, flare=.01, legs=GREEN); man(k, f(-.62, 2.04, 0), 2.55, way(f, -1.25), GREEN, rh=(-.02, .56, .24), coat=.18, flare=.03, hat='fur', bulk=1.05)      # the handshake
    f = at(k, -4161.6, 7937.6, D_); plinth(k, f, 1.75, 1.75, 2.35, .1); T = man(k, f(0, 2.49, 0), 2.5, way(f), GREEN, rh=(-.05, .68, .13), coat=.23, flare=.0, hat='hair', bulk=.95); limb(k, [T(-.03, .60, .14), T(-.09, 1.1, .12)], [.02, .012], GREEN, 5); [k.tri(tuple(T(-.04-.05*t, .68+.4*t, .13)), tuple(T(-.04-.05*t+m*.075*math.sin(math.pi*(t+.12)*.88), .72+.4*t+.05, .13)), tuple(T(-.05-.05*t, .74+.4*t, .13)), GREEN) for t in np.linspace(0, 1, 12) for m in (-1, 1)]      # a woman with a palm branch
    f = at(k, -4172.4, 7953.5, D_); G = Polygon([f(u, 0, e)[::2] for u, e in ((-2.6, -.9), (-2.1, .5), (.0, 1.3), (2.3, .8), (2.7, -.6), (1.6, -1.3), (-1.4, -1.3))])
    for i in range(6): v = .9+.2*((i*7) % 5)/5; k.slab(G, f.y-.4+i*.4, f.y+i*.4, tuple(c*v for c in BRICK), False)
    k.slab(G.buffer(.08, join_style='mitre'), f.y+2., f.y+2.14, CAP); k.flat(G.buffer(.08, join_style='mitre'), f.y+2., CAP); man(k, f(1.15, 2.14, 0), 2.75, way(f, .35), GREEN, lh=(.30, .56, .12), rh=(-.16, .47, -.06), lf=(.06, 0, .10), rf=(-.05, 0, -.12), coat=None, twist=-.2); man(k, f(-1.2, 2.14, 0), 2.7, way(f, -.1), GREEN, lh=(.13, 1.16, .04), rh=(-.26, 1.04, .10), lf=(.13, 0, .02), rf=(-.14, 0, -.02), coat=None, lean=(0, -.06))
    f = frame((-4187.98, 7947.68), (-4186.03, 7949.77)); f.y = k.ground(*f(1.4, 0, 1)[::2])-.05; k.box(f, -.3, f.L+.3, -.4, .35, -.6, .9, CAP, True); k.box(f, 0, f.L, .35, 3.4, -.25, .2, LIME, True); relief(k, f, .1, f.L-.1, .5, 3.3, .2, LIME, 12, 14); man(k, f(f.L/2, .4, .28), 2.75, way(f), LIME, lh=(.05, .62, .13), rh=(-.05, .56, .14), coat=.2, flare=.03, hat='helmet', bulk=1.1)      # Soviet heroes' memorial in limestone
    f = at(k, -4189.8, 7962.2, E_); bricks(k, f, -1.7, 1.7, -.4, .32, -1.7, 1.7, cap=.1); T = man(k, f(0, .46, .2), 2.2, way(f), IRONY, lh=(.09, .58, .10), rh=(-.16, .46, .05), coat=.42, bulk=1.08); limb(k, [T(-.17, .43, .07), T(-.17, .39, .08)], [.17, .16], IRONY, 9); limb(k, [T(-.17, .39, .08), T(-.17, .34, .09)], [.1, .09], IRONY, 9)      # Szakasits with his hat
    f = at(k, -4222., 7971., E_); bricks(k, f, -1.9, 2.0, -.4, .3, -1.2, 1., cap=.08); bricks(k, f, -.35, .75, .4, 1.35, .1, .9, cap=.05); man(k, f(.2, .44, -.3), 2.55, way(f), IRONY, rh=(-.18, .80, .27), lh=(.17, .48, .06), coat=.40, bulk=1.05); k.box(f, -1.6, .2, 1.45, 1.6, -.6, -.1, CAP, True); bricks(k, f, -1.45, -1.05, .4, 1.45, -.55, -.15)      # Münnich
    # two hands round a red ball: creative thought, creative hands
    f = at(k, -4250.6, 7891.8, (-4252.4, 7899.)); bricks(k, f, -2.2, 2.2, -.4, 1.75, -.75, .75, cap=.1); R = (.225, .13, .10); ball(k, f(0, 3.35, .05), .48, (.30, .13, .105), 16); k.box(f, -.95, .95, 1.89, 2.3, -.35, .35, R, True)
    for m in (-1, 1):
        loft(k, [(np.array(f(m*u, y, 0)), np.array((f.d[0], 0, f.d[1]))*a, np.array((f.o[0], 0, f.o[1]))*b) for u, y, a, b in ((.62, 2.2, .34, .30), (.78, 2.6, .52, .34), (1.05, 3.1, .42, .34), (1.18, 3.5, .30, .32), (1.15, 3.7, .2, .28))], R, 8)
        for j, (e, t, l) in enumerate(((-.34, .12, .85), (-.12, .22, 1.1), (.11, .25, 1.05), (.33, .16, .8))): b = np.array(f(m*1.15, 3.55, e)); limb(k, [b, np.array(f(m*(1.22-t*.4), 3.55+l*.5, e*1.15)), np.array(f(m*(1.05-t*1.3), 3.55+l, e*1.2))], [.13, .115, .06], tuple(c*(1.12 if j % 2 else .92) for c in R), 6)
        limb(k, [f(m*.7, 2.9, .3), f(m*.52, 3.4, .55), f(m*.42, 3.95, .5)], [.15, .12, .06], R, 6)
    # the Hungarian fighters of Spain: comrades with raised fists beside broken granite
    f = at(k, -4263., 7888.7, A_); bricks(k, f, -2.6, 2.6, -.4, .32, -2., 2., cap=.08); S = (.46, .375, .345); c = Front(f(-.95, 0, -.1)[::2], f.d, 0, f.y, f.o); X = [f(.55+i*.06, .46, 1.0-i*.62) for i in range(5)]
    for y0, y1, w, t in ((.46, 2.5, .95, 0), (2.5, 2.95, .85, .05), (3.02, 3.4, .9, -.04), (3.45, 3.95, .98, .08)): d = Front(c(t*3, 0, 0)[::2], np.array((c.d[0]*math.cos(t)-c.d[1]*math.sin(t), c.d[0]*math.sin(t)+c.d[1]*math.cos(t))), 0, f.y, None); d.o = np.array((d.d[1], -d.d[0])); prism(k, d, [(-w, y0), (w, y0+.04), (w*.97, y1), (-w*.95, y1-.06)], -.75, .75, S); relief(k, d, -w+.1, w-.1, y0+.05, y1-.05, .75, S, int(y0*9)+3, 6); relief(k, Front(d(0, 0, 0)[::2], -d.d, 0, d.y, -d.o), -w+.1, w-.1, y0+.05, y1-.05, .75, S, int(y0*9)+4, 6)
    for i, x in enumerate(X): man(k, x, 2.15, way(f, .25), GREEN if i == 0 else IRONY, rh=(-.07, .93, .10), lh=(.13, .5, .06), elbows=(1., .1, -.1), lf=(.06, 0, .10), rf=(-.06, .02, -.12), coat=None, bulk=1.06)
    # the worker who breaks through the wall
    f = frame((-4187.6, 7870.9), (-4196.1, 7872.9)); f.y = k.ground(*f(4, 0, 1.4)[::2])-.05; bricks(k, f, -.8, f.L+.7, -.4, .25, -.6, 1.6, cap=.06)
    for u0, u1, s in ((0, 5.95, 3), (6.95, f.L, 4)): k.box(f, u0, u1, .39, 2.95, -.3, .22, LIME, True); stones(k, f, u0, u1, .39, 2.95, .25, s, [(.60, .565, .51), (.565, .53, .48), (.63, .595, .54)], .5, .32)
    prism(k, f, [(6.0, .39), (6.15, 1.5), (5.85, 2.3), (6.3, 3.25), (7.0, 3.4), (7.3, 2.9), (6.9, 2.2), (7.05, 1.2), (6.9, .39)], -.35, -.1, (.52, .49, .44)); man(k, f(6.45, .39, .3), 2.5, way(f), LIME, coat=.30, hat='cap', lh=(.15, .48, .05), rh=(-.15, .48, .05)); [k.box(f, u-.15, u+.15, 1.15, 1.6, .25, .36, LIME) for u in (1.6, 2.9, 4.2)]
    # the martyrs' monument: a man who is hit and falls
    f = at(k, -4265.8, 7963., F_); bricks(k, f, -2.2, 2.2, -.4, .75, -1.9, 1.9, cap=.1); man(k, f(0, .89, -.1), 3.9, way(f, .2), IRONY, rh=(-.12, 1.10, -.10), lh=(.41, .72, .06), lf=(.07, 0, .20), rf=(-.13, 0, -.13), hip=(.02, .43, .02), lean=(-.12, -.28), coat=.38, flare=.01, bulk=1.05)
    # the envoys on their pillars, where the road ends
    f = at(k, -4271.9, 7938.9, (-4218.4, 7930.)); plinth(k, f, 1.3, 1.3, 3.2); T = man(k, f(0, 3.34, 0), 2.75, way(f, -.25), BRONZE, rh=(-.16, 1.13, .10), lh=(.33, .85, .12), lf=(.08, 0, .12), rf=(-.07, 0, -.10), coat=.33, flare=.03, hat='fur', lean=(0, .08)); limb(k, [T(-.16, 1.05, .1), T(-.10, 1.42, .06)], [.02, .02], BRONZE, 5); cloth(k, lambda a, b: T(-.10-.30*a, 1.42-.16*b-.05*a+.02*math.sin(a*8), .06+.03*math.sin(a*7)), 5, 2, BRONZE)
    f = at(k, -4274., 7928.4, (-4218.4, 7924.)); plinth(k, f, 1.3, 1.3, 3.2); T = man(k, f(0, 3.34, 0), 2.7, way(f, .2), BRONZE, rh=(-.17, 1.14, .04), lh=(.19, 1.08, .06), coat=.27, flare=.04, legs=BRONZE); limb(k, [T(-.17, 1.08, .04), T(-.16, 1.38, .02)], [.02, .02], BRONZE, 5); cloth(k, lambda a, b: T(-.16-.03*math.sin(a*6), 1.38-.22*b-.04*a, .02-.13*a), 4, 2, BRONZE)
    # the running sailor of the Republic of Councils
    f = at(k, -4275.2, 7902.8, (-4240., 7908.)); h = 6.6; prism(k, Front(f(0, 0, 0)[::2], f.o, 0, f.y, f.d), [(-5.6, -.4), (2.6, -.4), (2.6, .12), (1.6, .12), (-2.4, 1.55), (-5.6, 1.75)], -1.1, 1.1, BRICK, CAP); b0 = f(0, .12, 0)
    T = man(k, b0, h, way(f), IRONY, hip=(0, .43, -.05), lean=(0, .62), lf=(.06, 0, .22), rf=(-.06, .20, -.44), lh=(.10, .80, .42), rh=(-.36, .97, -.04), elbows=(.6, .3, -.3), coat=.44, flare=.05, hat='cap', bulk=1.04); cloth(k, lambda a, b: T(.10-.30*a, .82+.36*math.sin(a*1.9)*(1-.22*a)+(.0-.13*b)*(.35+a), .43-.86*a+.03*math.sin(a*11+b*4)), 10, 4, IRONY)
def crowd(k):
    """Béla Kun's memorial: a crowd of flat steel, bronze and copper, standing at one end and storming at the other, he above it beside a street lamp"""
    c = (-4205.3, 7976.9); f = Front(c, (-.97, -.22), 0, k.ground(*c)-.05, None); f.d /= np.hypot(*f.d); f.o = np.array((f.d[1], -f.d[0])); rng = np.random.default_rng(1986); steel, dark = (.52, .52, .51), (.12, .12, .125)      # u: the way they march
    p = lambda r, y: [f(7.2*r*math.cos(a), y, 3.*r*math.sin(a)) for a in np.arange(28)*math.pi/14]; A, B, C = p(1.06, -.3), p(1.0, .55), p(.8, 1.05); G = (.22, .27, .12)
    for q, s, col in ((A, p(1.06, .2), CAP), (p(1.0, .2), B, G), (B, C, G)): [k.quad(q[i], q[(i+1) % 28], s[(i+1) % 28], s[i], col) for i in range(28)]
    m = f(0, 1.05, 0); [k.tri(m, C[i], C[(i+1) % 28], (.27, .30, .15)) for i in range(28)]; march = (float(f.d[0]), float(f.d[1]))
    for i in range(34):
        u = -5.4+i*.325+rng.uniform(-.12, .12); e = rng.uniform(-1.05, 1.05); t = (u+5.4)/11; run = t > .55; v = rng.uniform(.7, 1.15); lift = max(t-.6, 0)*2.4; col = dark if u < -1.4 and rng.random() < .55 else tuple(x*v for x in steel); a = rng.uniform(-.25, .25); w = (march[0]*math.cos(a)-march[1]*math.sin(a), march[0]*math.sin(a)+march[1]*math.cos(a))
        T = man(k, f(u, 1.0+lift, e), rng.uniform(1.95, 2.15), w, col, coat=None if run else rng.choice([.2, .4]), lean=(0, .3 if run else .05), lf=(.06, .03, .24) if run else (.06, 0, .05), rf=(-.06, .14, -.33) if run else (-.05, 0, -.06), rh=(-.10, .60, .16), lh=(.06, .68, .26) if run else (.14, .5, .06), hat=('helmet' if rng.random() < .3 else 'cap') if run or rng.random() < .6 else None, n=6, bulk=1.05)
        if run or rng.random() < .35: rifle(k, T(-.12, .5, .02), T(-.02, 1.02 if run else 1.25, .62 if run else .12), dark)
    k.box(f, -2.6, -1.3, 1.2, 3.15, -.55, .55, dark, True); man(k, f(-1.95, 3.15, 0), 2.2, march, dark, rh=(-.10, 1.02, .36), lh=(.14, .5, .05), coat=.38, bulk=1.05); [limb(k, [f(u, 3.15, e), f(u, 3.95, e)], [.03, .03], dark, 5) for u in (-2.55, -1.35) for e in (-.5, .5)]
    q = f(-3.3, 0, .1); k.turned(q[0], q[2], q[1], [(.16, .9), (.16, 1.5), (.075, 1.7), (.055, 5.6), (.10, 5.7), (.16, 5.85), (.24, 6.35), (.30, 6.38), (.06, 6.75), (.02, 6.95)], (.09, .10, .10), 8)


def build(g):
    k = Kit(g)
    if not g['WORLD'].buffer(-1).contains(PARK): return
    n0 = len(k.sink.v); ground(k, g); entrance(k); grandstand(k); walls(k); statues(k); crowd(k); print('Memento Park: tris', (len(k.sink.v)-n0)//3)
