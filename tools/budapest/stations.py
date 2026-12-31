"""Keleti, Nyugati and Déli stations: hollow train halls with ribs and glass, and their fronts; Déli as a low glass building. Called by build_data.py (inner city only).
Mapped: outlines, tracks, platforms, side wings; Keleti's hall 46 m wide and 31 m high with a round roof. Published: Nyugati's hall 146 m long,
42 m wide, 25 m high. Guessed: everything else, such as the arch, columns, sculptures and glazing, and the height of Nyugati's towers.
Déli: outline mapped, height of about 10 m as its tallest part has in the surface model Copernicus GLO-30, a large glass front published, its division guessed."""
import math
import numpy as np, shapely
from shapely.geometry import Point, Polygon, box
KELETI, NYUGATI, TOWERS = {1512257035, 1512257036}, {497219029}, {1510924475, 1510924476, 1510924477, 1510924478}
DELI = 706621044
PAVILIONS, WINGS = {1510924473, 1510924474}, set(range(1512257037, 1512257047))      # Nyugati's and Keleti's, modelled in Blender
DROP = KELETI | NYUGATI | TOWERS | {DELI} | PAVILIONS | WINGS
STONE, TRIM, GLASS, IRON, SHEET, SKY = (.84, .78, .64), (.90, .86, .76), (.20, .26, .30), (.36, .40, .40), (.47, .48, .47), (.52, .60, .64)
BRICK = '#d8c0b2'      # the brick of Nyugati's side buildings, less strong than the map's colour


def prepare(final):
    for it in final:
        if it['t'].get('building:colour') == '#dfb09d' and 1510924470 <= it['id'] <= 1510924490: it['t'] = dict(it['t'], **{'building:colour': BRICK})


class Hall:
    """s runs along the hall from the front, t across it, y up from the ground"""
    def __init__(h, g, o, a):
        h.g, h.o, h.a = g, np.array(o, float), np.array(a, float)/np.hypot(*a); h.b = np.array([-h.a[1], h.a[0]]); h.y0 = g['ground'](*h.o); h.sink = g['props']
    def p(h, s, t, y): q = h.o+h.a*s+h.b*t; return np.array([q[0], h.y0+y, q[1]])
    def quad(h, A, B, C, D, col, inner=None):      # seen from both sides
        A, B, C, D = (h.p(*q) for q in (A, B, C, D)); h.sink.quad(A, B, C, D, col); h.sink.quad(A, D, C, B, inner or col)
    def bar(h, A, B, w, d, col, up=None): h.g['beam'](h.p(*A), h.p(*B), w, d, col, up if up is not None else (h.a[0], 0, h.a[1]))
    def box(h, s0, s1, t0, t1, y0, y1, col): h.bar(((s0+s1)/2, (t0+t1)/2, y0), ((s0+s1)/2, (t0+t1)/2, y1), abs(t1-t0), abs(s1-s0), col)
    def plate(h, shape, s, col, inner=None):
        """a flat upright piece, drawn in (t, y)"""
        for q in h.g['polys'](shape):
            for tri in h.g['cdt'](q): A, B, C = (h.p(s, *v[:2]) for v in tri); h.sink.tri(A, B, C, col); h.sink.tri(A, C, B, inner or col)
    def shell(h, prof, s0, s1, step, glazed):
        """roof along the profile [(t, y)], bays of about step metres, ribs under it; glazed(k): is strip k glass?"""
        n = max(round((s1-s0)/step), 1); S = np.linspace(s0, s1, n+1)
        for a, b in zip(S, S[1:]):
            for k, (u, v) in enumerate(zip(prof, prof[1:])): h.quad((a, *u), (b, *u), (b, *v), (a, *v), SKY if glazed(k) else SHEET, SKY if glazed(k) else (.62, .62, .58))
        for a in S:
            for u, v in zip(prof, prof[1:]): h.bar((a, u[0]*.985, u[1]-.45), (a, v[0]*.985, v[1]-.45), .28, .7, IRON)
        return S
    def grid(h, shape, s, across, up, col=IRON, w=.16):
        """glazing bars over a piece of glass"""
        x0, y0, x1, y1 = shape.bounds
        for L in [shapely.LineString([(t, y0-1), (t, y1+1)]) for t in np.arange(math.ceil(x0/across)*across, x1, across)]+[shapely.LineString([(x0-1, y), (x1+1, y)]) for y in np.arange(y0+up, y1, up)]:
            for q in shapely.get_parts(L.intersection(shape)):
                if q.geom_type == 'LineString' and q.length > .3: c = q.coords; h.bar((s, *c[0]), (s, *c[-1]), w, w, col)
    def platforms(h, s0, s1, strips, tracks):
        """0.55 m high with a pale edge and a ramp at the head; buffer stops where the tracks end"""
        for a, b in strips:
            h.quad((s0+5, a, .55), (s1, a, .55), (s1, b, .55), (s0+5, b, .55), (.52, .51, .49)); h.quad((s0, a, .03), (s0+5, a, .55), (s0+5, b, .55), (s0, b, .03), (.52, .51, .49))
            for e, sd in ((a, 1), (b, -1)): h.quad((s0+5, e, 0), (s1, e, 0), (s1, e, .55), (s0+5, e, .55), (.60, .59, .56)); h.quad((s0+5, e+.7*sd, .56), (s1, e+.7*sd, .56), (s1, e+.9*sd, .56), (s0+5, e+.9*sd, .56), (.86, .84, .76))
        for t in tracks:
            h.box(s0-.6, s0-.2, t-1.3, t+1.3, .8, 1.25, (.66, .14, .11))
            for q in (-.75, .75): h.box(s0-.5, s0-.2, t+q-.12, t+q+.12, 0, .8, IRON); h.bar((s0-2., t+q, .1), (s0-.5, t+q, .9), .15, .15, IRON)
    def figure(h, s, t, y, H, col=(.60, .57, .50)):
        """a standing figure in a cloak, without likeness"""
        q = h.p(s, t, y); r = H*.17; D = h.g['drum']; D(q[0], q[2], q[1], r*1.15, r*.75, H*.55, col, 8); D(q[0], q[2], q[1]+H*.55, r*.95, r*.45, H*.27, col, 8); h.g['dome'](q[0], q[2], q[1]+H*.84, H*.075, H*.13, col); D(q[0], q[2], q[1]+H*.76, H*.05, H*.075, H*.08, col, 8)


def keleti(g):
    h = Hall(g, (2088.1, -326.55), (1, 0)); W, L, E, R = 22.95, 180.6, 18., 13.; prof = [(W*math.cos(f), E+R*math.sin(f)) for f in np.linspace(0, math.pi, 19)]
    S = h.shell(prof, 0, L, 9, lambda k: k in (3, 4, 8, 9, 13, 14))
    for a in S: h.bar((a, -W, E), (a, W, E), .09, .09, IRON)
    for sd in (-1, 1):
        h.quad((0, sd*W, 0), (L, sd*W, 0), (L, sd*W, E), (0, sd*W, E), STONE); h.quad((0, sd*22.6, 0), (L, sd*22.6, 0), (L, sd*22.6, E), (0, sd*22.6, E), STONE)
        for a in S[:-1]:
            c = a+(S[1]-S[0])/2; h.box(a-.35, a+.35, sd*(W-.65), sd*(W+.1), 0, E, TRIM)
            for q in (sd*22.5, sd*(W+.12)): h.quad((c-2.4, q, 14.4), (c+2.4, q, 14.4), (c+2.4, q, 17.3), (c-2.4, q, 17.3), GLASS)
    end = Polygon(prof+[(-W, 9), (W, 9)]).buffer(0); h.plate(end, L, GLASS); h.grid(end, L+.05, 2.9, 3.2); h.bar((L, -W, 9), (L, W, 9), .8, .8, IRON)
    h.platforms(32, L+.3, ((-22.3, -10.2), (-1.7, 6.8), (15.3, 22.3)), (-8.5, -3.5, 8.5, 13.5))
    # the front with its great arch and the wings: tools/blender/termini.py
    return len(S)


def nyugati(g):
    h = Hall(g, (129.1, -1421.95), (.7587, -.6515)); L, W, R, E = 146., 21.3, 25., 14.; slope = lambda t: R-(R-E)*abs(t)/W; roof = lambda w: [(t, slope(t)) for t in (*np.linspace(-w, -2.6, 6), *np.linspace(2.6, w, 6))]
    for w, a, b in ((15.6, 0, 16), (W, 16, L)):
        P = roof(w); S = h.shell(P, a, b, 8, lambda k, m=len(P)//2-1: k in (m-2, m+2, m-4, m+4))
        for s in S:      # tie rods and struts of the trusses
            h.bar((s, -w, slope(w)-.5), (s, 0, slope(w)+1.6), .1, .1, IRON); h.bar((s, 0, slope(w)+1.6), (s, w, slope(w)-.5), .1, .1, IRON)
            for t in (-w/2, 0, w/2): h.bar((s, t, slope(w)-.5+2.1*(1-abs(t)/w)), (s, t, slope(t)-.8), .14, .14, IRON)
            for sd in (-1, 1): h.bar((s, sd*(w-.4), 0), (s, sd*(w-.4), slope(w)), .45, .45, IRON)
        for sd in (-1, 1):
            h.quad((a, sd*w, 0), (b, sd*w, 0), (b, sd*w, slope(w)), (a, sd*w, slope(w)), (.80, .74, .62)); q = sd*(w-.08); h.quad((a, q, slope(w)-4), (b, q, slope(w)-4), (b, q, slope(w)-.6), (a, q, slope(w)-.6), GLASS)
        for sd in (-1, 1): h.bar((a, sd*2.6, slope(2.6)+.9), (b, sd*2.6, slope(2.6)+.9), .3, 1.8, IRON)      # raised lantern on the ridge
        for sd in (-1, 1): h.quad((a, sd*3.2, slope(2.6)+1.8), (b, sd*3.2, slope(2.6)+1.8), (b, 0, R+2.2), (a, 0, R+2.2), SHEET)
    top = Polygon([(-3.2, slope(2.6)-.1), (-3.2, slope(2.6)+1.8), (0, R+2.2), (3.2, slope(2.6)+1.8), (3.2, slope(2.6)-.1)]); h.plate(top, 0, GLASS); h.plate(top, L, GLASS); h.platforms(24, L, ((-20.8, -14.2), (-5.6, 7.1), (15.6, 20.8)), (-12.4, -7.4, 8.9, 13.8))
    step = Polygon([(-W, 0), *roof(W), (W, 0)]).difference(box(-15.6, 0, 15.6, 40)); h.plate(step, 16, (.80, .74, .62))
    front = Polygon([(-15.6, 0), *roof(15.6), (15.6, 0)]); doors = shapely.union_all([box(t-1.6, 0, t+1.6, 3.2) for t in (-10.4, -5.2, 0, 5.2, 10.4)]); h.plate(front.difference(doors), .1, GLASS); h.grid(front.difference(doors), 0, 1.3, 2.6, IRON, .14)
    for t in (-10.4, -5.2, 5.2, 10.4): h.bar((-.1, t+2.6*(1 if t < 0 else -1), 0), (-.1, t+2.6*(1 if t < 0 else -1), slope(t)-.4), .42, .5, IRON)
    for y in (3.4, 8.8, 14.2): h.bar((-.1, -15.6, y), (-.1, 15.6, y), .5, .4, IRON)
    P = roof(15.6)
    for u, v in zip(P, P[1:]): h.bar((-.2, *u), (-.2, *v), .6, .9, IRON)
    q = np.array([[1.35*math.cos(f), 17.6+1.35*math.sin(f)] for f in np.linspace(0, 2*math.pi, 25)]); h.plate(Polygon(q), -.35, (.93, .92, .86)); h.bar((-.45, 0, 17.6), (-.45, 0, 18.6), .1, .1, (.05, .05, .05)); h.bar((-.45, 0, 17.6), (-.45, .7, 17.9), .12, .12, (.05, .05, .05))
    for u, v in zip(q, q[1:]): h.bar((-.4, *u), (-.4, *v), .2, .2, IRON)
    end = Polygon([(-W, 8.5), *roof(W), (W, 8.5)]); h.plate(end, L, GLASS); h.grid(end, L+.05, 2.1, 2.8); h.bar((L, -W, 8.5), (L, W, 8.5), .7, .7, IRON)
    # the two pavilions with their towers, the iron arcade and the gable's ornaments: tools/blender/termini.py


def deli(g):
    it = next((i for i in g['final'] if i['id'] == DELI), None)
    if it is None: print('stations: Déli is not on the map'); return
    P = shapely.geometry.polygon.orient(it['g'].simplify(.5), 1); s, beam, ground = g['props'], g['beam'], g['ground']; c = list(P.exterior.coords); base = min(ground(*q) for q in c); top = max(ground(*q) for q in c)+8.6; white, dark = (.86, .85, .81), (.17, .19, .20)
    ring = lambda Q, y0, y1, col: [(s.quad((a[0], y0, a[1]), (b[0], y0, b[1]), (b[0], y1, b[1]), (a[0], y1, a[1]), col), s.quad((a[0], y0, a[1]), (a[0], y1, a[1]), (b[0], y1, b[1]), (b[0], y0, b[1]), col)) for q in g['polys'](Q) for a, b in zip(q.exterior.coords, list(q.exterior.coords)[1:])]
    def flat(Q, y, col):
        for q in g['polys'](Q):
            for t in g['cdt'](q): A, B, C = ((v[0], y, v[1]) for v in t); s.tri(A, B, C, col); s.tri(A, C, B, col)
    mid = top-4.6; low = P.buffer(-2.2, join_style='mitre'); ring(low, base-.5, mid, GLASS); ring(P, mid+1.1, top, (.09, .11, .13))
    def band(y0, y1, out):
        Q = P.buffer(out, join_style='mitre'); ring(Q, y0, y1, white); flat(Q, y0, white); flat(Q, y1, (.55, .54, .51))
        for y in np.arange(y0+.35, y1-.1, .35): ring(P.buffer(out+.03, join_style='mitre'), y, y+.05, (.68, .68, .65))      # the ribs of the cladding
    band(mid, mid+1.1, 1.0); band(top, top+2.2, 1.6); up = P.buffer(-9, join_style='mitre'); ring(up, top+2.2, top+4., white); flat(up, top+4., (.50, .49, .47))
    for q in g['polys'](up.buffer(-5)):      # plant on the roof
        x0, z0, x1, z1 = q.bounds
        for x in np.arange(x0+2, x1-4, 9):
            for z in np.arange(z0+2, z1-4, 11):
                if q.contains(shapely.box(x, z, x+3.5, z+2.5)): beam((x+1.75, top+4., z), (x+1.75, top+5.2, z), 3.5, 2.5, (.62, .63, .62), (0, 0, 1))
    for a, b in zip(c, c[1:]):
        a, b = np.array(a), np.array(b); L = np.hypot(*(b-a))
        if L < 1.5: continue
        d = (b-a)/L; o = np.array([d[1], -d[0]]); n = max(round(L/1.2), 1)
        for k in range(n): p = a+(b-a)*k/n+o*.06; beam((p[0], mid+1.1, p[1]), (p[0], top, p[1]), .08, .1, dark, (o[0], 0, o[1]))
        u, v = a+o*.08, b+o*.08; y = (mid+1.1+top)/2; beam((u[0], y, u[1]), (v[0], y, v[1]), .09, .1, dark)
        for k in range(max(round(L/6), 1)+1):      # columns of the open ground floor, doors and glazing bars behind them
            p = a+(b-a)*k/max(round(L/6), 1)-o*.5; beam((p[0], base-.5, p[1]), (p[0], mid, p[1]), .55, .55, white, (o[0], 0, o[1]))
        for k in range(max(round(L/2.2), 1)):
            p = a+(b-a)*(k+.5)/max(round(L/2.2), 1)-o*2.14; beam((p[0], base-.5, p[1]), (p[0], mid, p[1]), .1, .12, (.55, .56, .56), (o[0], 0, o[1]))
        u, v = a-o*2.12, b-o*2.12; y = ground(*((a+b)/2))+3.; beam((u[0], y, u[1]), (v[0], y, v[1]), .3, .14, dark)


def build(g): n = len(g['props'].v); keleti(g); nyugati(g); deli(g); print('stations: triangles', (len(g['props'].v)-n)//3)
