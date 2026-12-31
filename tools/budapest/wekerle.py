"""The Wekerle estate in Kispest, 1909-1926: about 900 houses by design type, the three-storey houses round Kós Károly tér, both gatehouses, the church of St Joseph the Worker. Only outer blocks: +7+4, +7+5, +8+4, +8+5.
Mapped: outlines, storeys, year, roof shape and design type of the houses; the nave of the church 20 m, its roof 8 m.
From free photographs, only looked at: which gables, towers, loggias and arches the houses on the square have and in which order, their colours, the brown weathered tiles.
Guessed: pitch of the roofs, widths of the sections, the colour of every single house outside the square, the south side of the square, the height of the church tower (35 m), the avenue trees."""
import math
import numpy as np, shapely
from shapely.geometry import LineString, Point, Polygon, box
from kit import Front, Kit, DARK, PALE, STONE, WHITE, GOLD, IRON
from outerpest import area, disc, frame, steps
from rozsadomb import pieces, tall
from obuda import prism, stones
ESTATE = box(4680, 3890, 6210, 5480); H, PITCH = 10.4, 1.12      # eaves of the houses on the square
CHURCH, CNAVE, GATE_E, GATE_W = 288513504, 449507467, 288814068, 288433554
SQUARE = {288520518, 288520520, 289093013, 288814069, 288306477, 289093012, 288372717, 288372721, 288372725, 288513506, 288513507, 287956794, 287956795, 287960711, 287960712}
PLAIN = {CHURCH, CNAVE, GATE_E, GATE_W, *SQUARE}
CREAM, WOOD, GL, BASE, OCHRE, GREY, LIME, ROSE, RUST, MAUVE, TEAL, REDDISH = (.84, .80, .70), (.25, .17, .13), (.17, .19, .21), (.60, .53, .43), (.72, .54, .32), (.55, .54, .52), (.60, .66, .38), (.76, .52, .49), (.50, .29, .23), (.52, .43, .40), (.42, .58, .50), (.48, .25, .22)
FRAME = (.74, .71, .65)      # pale windows on the north, west and south sides; Kós and his friends on the east side had brown ones
TILE, OLD, NEW = (.40, .29, .24), (.34, .29, .26), (.52, .36, .28)
ESTATE_WALLS = ['#e6dcc4', '#ded3b8', '#d8d4c8', '#c9a873', '#d3b88a', '#c7b7a4', '#b9b4a8', '#d9c2ae', '#cdbf9c', '#e8e3d6']; ESTATE_ROOFS = ['#5b4a42', '#54463f', '#5f493f', '#5e5048', '#6a4a3e', '#74503f', '#4f4540', '#665048']


# ---------------------------------------------------------------- on the map
def old(it): y = it['t'].get('start_date', '')[:4]; return it['t'].get('building:design') or y.isdigit() and 1908 < int(y) < 1927
def mine(it): return it['id'] not in PLAIN and not it['part'] and it['g'].area > 60 and ESTATE.contains(it['g'].centroid) and old(it)
def prepare(final):
    out = []; yard = box(5364, 4535, 5416, 4565); whole = shapely.union_all([it['g'].buffer(.05) for it in final if yard.contains(it['g'].centroid) and (it['id'] == CHURCH or it['part'])])      # nave and tower of the church are mapped as parts of their own
    done = False
    for it in final:
        i, t, P = it['id'], it['t'], it['g']
        if i in (GATE_E, GATE_W): continue
        if yard.contains(P.centroid) and (i == CHURCH or it['part']):
            if done: continue
            it, t, P, i, done = {**it, 'id': CHURCH, 'part': False}, {'building': 'church', 'name': 'Munkás Szent József-templom', 'amenity': 'place_of_worship', 'start_date': '1930'}, whole, CHURCH, True
        if i in SQUARE: out.append({**it, 't': {**t, 'height': str(H+6.4), 'roof:height': '6.4', 'steep': str(PITCH), 'building:colour': '#ddd4be', 'roof:colour': '#584640', 'roof:material': 'roof_tiles', 'start_date': t.get('start_date', '1914')}}); continue
        if i == CHURCH:
            base = {k: v for k, v in t.items() if k not in ('height', 'roof:shape', 'building:material', 'building:colour')}; N, T, W = box(5364.6, 4538.95, 5402.2, 4557.), box(5391.8, 4556.9, 5400.7, 4564.3), dict([('building:colour', '#e6dfc9'), ('roof:colour', '#8f9da8'), ('roof:material', 'metal')])
            for g, q in ((N, {'height': '20', 'roof:height': '8', 'roof:shape': 'gabled'}), (T, {'height': '26.5', 'roof:shape': 'flat'})): out += [{**it, 'g': s, 'part': False, 't': {**base, **W, **q}} for s in pieces(P.intersection(g))]
            out += [{**it, 'g': s, 'part': False, 't': {**base, **W, 'height': '8.6', 'roof:height': '2.8', 'roof:shape': 'hipped'}} for s in pieces(P.difference(shapely.union_all([N, T]).buffer(.05)))]; continue
        if mine(it):
            r = np.random.default_rng(i % 99991); q = {'building': 'house', 'building:levels': t.get('building:levels', '1'), 'roof:shape': t.get('roof:shape', 'half-hipped'), 'steep': str(1.05+.2*r.random()), 'building:colour': ESTATE_WALLS[r.integers(10)], 'roof:colour': ESTATE_ROOFS[r.integers(8)], 'roof:material': 'roof_tiles'}
            it = {**it, 't': {**t, **q}}
        out.append(it)
    final[:] = out


def clear(g): return shapely.union_all([box(5247, 4566, 5262, 4756), box(5416, 4568, 5432, 4756), box(5262, 4563, 5416, 4578), box(5255, 4746, 5420, 4760), box(5386, 4560, 5412, 4590), box(5190, 4662, 5250, 4677), box(5430, 4650, 5540, 4664), Point(5382, 4632).buffer(8)])
def build(g):
    k = Kit(g); n0 = len(k.sink.v)
    if g['WORLD'].intersects(ESTATE): estate(k, g)
    for part in (square, gate_east, gate_west, church): part(k)
    if len(k.sink.v) > n0: print('Wekerle: tris', (len(k.sink.v)-n0)//3)


# ---------------------------------------------------------------- the small houses: wide eaves, timber in the cut-off gables, old trees along the streets
def ends(k, r, roof):      # the gable walls of a house, from the triangles of its roof: [(front along the wall, [(u, height), ...] from left to right)]
    n = r.get('gn') or 0; out = {}
    for j in range(r['r0']+r['rn']-n, r['r0']+r['rn'], 3):
        q = np.array(roof[j:j+3], float); b = q[q[:, 1] < .01]
        if len(b) < 2 or np.hypot(*(b[1]-b[0])[::2]) < .3: continue
        d = (b[1]-b[0])[::2]; d = d/np.hypot(*d); d = d if (d[0], d[1]) > (0, 0) else -d; o = np.array([d[1], -d[0]]); out.setdefault((*np.round(d, 2), round(float(b[0][::2]@o), 1)), []).append(q)
    for (dx, dz, _), Q in out.items():
        d = np.array([dx, dz]); d /= np.hypot(*d); q = np.concatenate(Q); u = q[:, ::2]@d; a = q[np.argmin(u), ::2]; S = {}
        for v, h in zip(u-u.min(), q[:, 1]): S[round(float(v), 1)] = max(S.get(round(float(v), 1), 0.), float(h))
        yield Front(a, d, float(u.max()-u.min()), r['y']+r['h']), sorted(S.items())
def estate(k, g):
    roof = g['roof_v']; X = []; n = 0
    for it, r in zip(g['kept'], g['rec']):
        if it['id'] in PLAIN or not ESTATE.contains(it['g'].centroid) or 'steep' not in it['t']: continue
        P, t = it['g'], it['t']; r['ne'] = 1; X.append(P.centroid); rng = np.random.default_rng(it['id'] % 99991+7); s0 = float(t['steep']); c = t['roof:colour']; col = tuple(int(c[j:j+2], 16)/255 for j in (1, 3, 5)); dark = WOOD if rng.random() < .7 else (.38, .27, .18); wall = t['building:colour']; W = tuple(int(wall[j:j+2], 16)/255 for j in (1, 3, 5)); H1 = r['y']+r['h']; gables = []; n += 1
        for f, S in ends(k, r, roof):
            if P.contains(Point(f(f.L/2, 0, .3)[::2])): f, S = Front(f(f.L, 0, 0)[::2], -f.d, f.L, f.y), [(f.L-u, h) for u, h in S][::-1]
            U = S; top = max(h for _, h in U); gables.append(LineString([f(0, 0, 0)[::2], f(f.L, 0, 0)[::2]]).buffer(.2))
            if top < 1.2: continue
            for (a, p), (b, q) in zip(U, U[1:]): k.beam(f(a, p+.02, .28), f(b, q+.02, .28), .3, .5, dark)      # the boards under the edge of the roof
            hi = [u for u, h in U if h > top*.55]; a, b = min(hi), max(hi); m = (a+b)/2
            if top > 2.4 and b-a > 1.6 and rng.random() < .55: k.box(f, a+.1, b-.1, top*.62, top-.08, 0, .07, dark); [k.box(f, u-.035, u+.035, top*.62, top-.1, .07, .11, tuple(v*.7 for v in dark)) for u in np.arange(a+.3, b-.2, .34)]
            if top > 2. and f.L > 4: w = .5 if f.L < 7 else 1.05; [k.window(f, m+v, .45, .85, min(1.25, top*.62-.75), GL, WHITE, .09, .05) for v in ((-w/2-.1, w/2+.1) if w > 1 else (0,))]
        for s in k.sides(P, H1, .8):      # eaves
            if any(q.contains(Point(s(s.L/2, 0, 0)[::2])) for q in gables): continue
            e = .5; k.quad(s(-.1, .03, -.15), s(s.L+.1, .03, -.15), s(s.L+.1, -e*s0*.6, e), s(-.1, -e*s0*.6, e), col); k.quad(s(-.1, -.2, 0), s(s.L+.1, -.2, 0), s(s.L+.1, -e*s0*.6-.06, e), s(-.1, -e*s0*.6-.06, e), dark)
    if len(X) < 30: return
    hull = shapely.union_all([p.buffer(26) for p in X]); T = [tuple(q[:2]) for q in g['streets'].TREES]; near = shapely.STRtree(shapely.points(T)) if T else None; new = []
    for q in g['roads']:
        if q.get('br') or q['k'] not in ('minor', 'main') or q['w'] > 9.5: continue
        l = LineString(np.reshape(q['p'], (-1, 2)))
        for side in (-1, 1):
            for a in np.arange(7., l.length-6, 9.5):
                p, v = l.interpolate(a), l.interpolate(a+.5); d = np.array([v.x-p.x, v.y-p.y]); d /= np.hypot(*d) or 1; o = np.array([p.x, p.y])+np.array([-d[1], d[0]])*side*(q['w']/2+1.5); z = Point(o)
                if not hull.contains(z) or near is not None and len(near.query(z, predicate='dwithin', distance=6)) or any(math.dist(o, w[:2]) < 6 for w in new[-60:]): continue
                new.append((*o, 1.2+.35*math.sin(a*7.3+p.x)))
    g['WILLOWS'].extend(new); print('estate houses', n, 'avenue trees', len(new))


# ---------------------------------------------------------------- pieces of the big houses
def half(k, f, u0, u1, e0, e1, y, sl, clip, col, over=.55):      # a gable roof whose front end is cut off by a small hip; clip = 1: a plain pointed gable. Returns (height of the cut, half its width)
    m, w = (u0+u1)/2, (u1-u0)/2; top = y+sl*w; yc = y+(top-y)*clip; b = (top-yc)/sl; a = w+over; yb = y-sl*over; e2 = e1+over*.8; back = e2-(top-yc)/sl*1.1
    for s in (-1, 1): A, B, D, E, F = f(m+s*a, yb, e0), f(m+s*a, yb, e2), f(m+s*b, yc, e2), f(m, top, back), f(m, top, e0); k.quad(A, B, D, E, col); k.tri(A, E, F, col); k.beam(f(m+s*a, yb-.12, e2-.05), f(m+s*b, yc-.12, e2-.05), .16, .34, WOOD)
    if b > .05: k.tri(f(m-b, yc, e2), f(m+b, yc, e2), f(m, top, back), col); k.beam(f(m-b, yc-.1, e2-.05), f(m+b, yc-.1, e2-.05), .16, .3, WOOD)
    return yc, b
def fin(k, f, u, y, e, w, h, roof, back=3.):      # a steep pointed dormer
    k.tri(f(u-w/2, y, e), f(u+w/2, y, e), f(u, y+h, e), WOOD); k.panel(f, u-w*.16, u+w*.16, y+h*.12, y+h*.42, e+.04, GL); [k.quad(f(u+s*w*.6, y-h*.1, e+.2), f(u, y+h+.1, e+.2), f(u, y+h+.1, e-back), f(u+s*w*.6, y-h*.1, e-back), roof) for s in (-1, 1)]; p = f(u, y+h, e+.15); k.spike(p[0], p[2], p[1], .9, WOOD, .06)
def win(k, f, u, y, w=1.15, h=1.5, trim=WOOD, n=2, e=.16, sill=True):
    k.window(f, u, y, w, h, GL, trim, .09, e); [k.panel(f, u-w/2+w*j/n-.03, u-w/2+w*j/n+.03, y, y+h, e+.03, trim) for j in range(1, n)]; k.panel(f, u-w/2, u+w/2, y+h*.62, y+h*.62+.06, e+.03, trim)
    if sill: k.box(f, u-w/2-.15, u+w/2+.15, y-.42, y-.12, e, e+.3, WOOD)
def rough(k, f, u0, u1, y1, e=.24, n=1): stones(k, f, u0, u1, 0, y1, e, int(f.L*31+u0*7+n), ((.62, .52, .38), (.70, .60, .45), (.54, .46, .36), (.66, .58, .48)), .8, .42)
def loggia(k, f, u0, u1, y, h=2.9, e=.9, col=WOOD):      # a timber gallery hung before the wall
    k.box(f, u0, u1, y, y+1.05, e-.14, e, col); k.box(f, u0, u1, y-.22, y, 0, e+.05, col); k.box(f, u0, u1, y+h-.3, y+h, 0, e+.05, col); k.panel(f, u0, u1, y+1.05, y+h-.3, .2, (.10, .09, .09)); n = max(round((u1-u0)/1.7), 1); [k.box(f, u-.09, u+.09, y+1.05, y+h-.3, e-.18, e, col) for u in np.linspace(u0+.1, u1-.1, n+1)]; [k.beam(f(u, y-1.1, .1), f(u, y-.15, e-.1), .14, .14, col) for u in np.linspace(u0+.3, u1-.3, max(n//2, 1)+1)]
def front(k, f, secs, roof=TILE, base=1.1, trim=WOOD):
    """sections (u0, u1, kind, colour, number): g cut-off gable, p pointed gable, t tower with a steep tiled roof, l timber gallery and pointed dormers, a arches with a balcony, n plain with n dormers, o the same with round-headed windows"""
    for u0, u1, kind, col, n in secs:
        L, m = u1-u0, (u0+u1)/2; bays = max(round(L/3.1), 1); U = [u0+(j+.5)*L/bays for j in range(bays)]; e = .12 if kind in 'nola' else .28; k.box(f, u0, u1, 0, H, 0, e, col, True); F = k.moved(f, e-.14)
        rough(k, f, u0, u1, base, e+.12); top = H
        if kind in 'gp':
            clip = .56 if kind == 'g' else 1.; yc, b = half(k, f, u0, u1, -6.5, e, H, 1.28, clip, roof); prism(k, f, [(u0, H-.05), (u1, H-.05)]+([(m+b, yc-.1), (m-b, yc-.1)] if b > .05 else [(m, yc-.1)]), -.4, e, col); hh = (yc-H)*(.8 if b > .05 else .42)
            [win(k, F, m+v*.62, H+.55, .5, min(hh, 1.6), trim, 1, .17, False) for v in (-1, 0, 1)]; k.box(F, m-1.25, m+1.25, H+.15, H+.4, .14, .5, WOOD)
        if kind == 't':
            k.box(f, u0, u1, H, H+2.6, -L, e, col, True); k.box(f, u0-.1, u1+.1, H+2.5, H+2.75, -L-.1, e+.25, WOOD, True); w = L/2; k.squared(f, m, H+2.7, e-w, [(w+.7, -.25), (w*.8, 2.6), (w*.45, 7.4), (w*.2, 10.2), (.12, 10.6)], roof); p = f(m, H+13.2, e-w); k.spike(p[0], p[2], p[1], 1.3, WOOD, .1); [win(k, F, m+v, H+.5, .8, 1.2, trim, 1, .17, False) for v in (-1.1, 1.1)]
        if kind == 'l': loggia(k, f, u0+.2, u1-.2, 7.); [fin(k, f, u0+(j+.5)*L/n, H+.7, .1, 1.7, 3.6, roof) for j in range(n)]
        if kind in 'no' and n: [k.dormer(f, u0+(j+.5)*L/n, H+.9, -.9, 1.5, 1.3, roof, WOOD, 2.4, GL) for j in range(n)]
        if kind == 'a':
            for u in U: k.arch(F, u, .25, 2.3, 3., (.16, .15, .15), col, .25, .2); k.box(f, u-.09+L/bays/2, u+.09+L/bays/2, 3.6, 4., 0, 1.3, BASE)
            k.box(f, u0+.1, u1-.1, 3.65, 3.95, 0, 1.5, PALE); k.balustrade(f, u0+.2, u1-.2, 3.95, 1.35); [fin(k, f, u0+(j+.5)*L/n, H+.7, .1, 1.9, 4.2, roof) for j in range(n)]
        elif u1-u0 > 3:
            for j, u in enumerate(U): k.arch(F, u, 1.25, 1.2, 1.7, GL, trim if kind != 'o' else PALE, .12, .18, bars=1)
        for y in ((4.4,) if kind == 'l' else (4.4, 7.6)):
            for u in U: k.arch(F, u, y, 1.25, 1.8, GL, PALE, .12, .18, bars=2) if kind == 'o' and y > 7 else win(k, F, u, y, min(1.35, L/bays*.6), 1.5, trim)
        if kind in 'nola': k.box(f, u0, u1, H-.12, H+.1, 0, .75, WOOD); k.quad(f(u0-.05, H+.12, -.2), f(u1+.05, H+.12, -.2), f(u1+.05, H-.42, .8), f(u0-.05, H-.42, .8), roof)
def door(k, f, u, col=WOOD, stone=True, w=2.2, h=3.2):
    if stone: rough(k, f, u-w/2-1., u+w/2+1., h+.7, .42, 3)
    F = k.moved(f, .4 if stone else .14); k.arch(F, u, .15, w, h, col, BASE, .3, .06, sill=False); [k.panel(F, u+v-.03, u+v+.03, .2, h*.72, .1, DARK) for v in (-w/4, 0, w/4)]


# ---------------------------------------------------------------- the houses round the square, clockwise from the east gate
def square(k):
    here = [i for i in SQUARE if i in k.at]
    if not here: return
    made = [LineString([(5436.6, 4649.1), (5436.7, 4642.3)])]
    def F(a, b): f = frame(a, b); f.y = k.ground(*f(f.L/2, 0, 3)[::2])-.05; made.append(LineString([a, b])); return f
    W2 = (.82, .79, .73)
    # east side, seen from the park from right to left
    front(k, F((5455., 4769.6), (5434.9, 4747.9)), [(0, 9, 'n', CREAM, 2), (9, 17, 'g', CREAM, 0), (17, 29.6, 'l', CREAM, 0)]); f = F((5434.9, 4747.9), (5435.3, 4698.2)); front(k, f, [(0, 9.5, 'g', CREAM, 0), (9.5, 29.3, 'a', CREAM, 2), (29.3, 37.1, 't', CREAM, 0), (37.1, 49.7, 'l', CREAM, 3)]); door(k, f, 34.5)
    f = F((5435.3, 4698.2), (5435.6, 4667.9)); front(k, f, [(0, 10.5, 'g', W2, 0), (10.5, 20.5, 'n', W2, 2), (20.5, 30.3, 'g', W2, 0)], base=3.4); [k.arch(k.moved(f, .3), u, .3, 2.2, 2.7, (.14, .14, .15), WOOD, .14, .1) for u in (22.7, 26.)]
    f = F((5435.6, 4642.2), (5436.1, 4609.4)); front(k, f, [(0, 9.8, 'g', CREAM, 0), (9.8, 23., 'n', CREAM, 0), (23., 32.8, 'g', CREAM, 0)], base=2.6); k.box(f, 11., 21.8, H+.2, H+2.3, -4., -.3, WOOD, True); [win(k, k.moved(f, -.4), u, H+.75, 1.3, 1.1, WOOD, 2, .16, False) for u in np.arange(12.2, 21.5, 1.7)]; k.quad(f(10.6, H+2.1, .2), f(22.2, H+2.1, .2), f(22.2, H+4.4, -4.2), f(10.6, H+4.4, -4.2), TILE); loggia(k, f, 1., 5.6, 4.1, 2.4, 1.1); door(k, f, 7.6); door(k, f, 13.)
    f = F((5436.1, 4609.4), (5436.3, 4582.)); front(k, f, [(0, 9., 'p', W2, 0), (9., 18.6, 'n', W2, 2), (18.6, 27.4, 'p', W2, 0)], roof=NEW); door(k, f, 14.); front(k, F((5436.3, 4582.), (5448.1, 4569.1)), [(0, 17.5, 'o', W2, 2)], roof=NEW)
    # north side
    f = F((5333.3, 4563.3), (5284., 4562.4)); front(k, f, [(0, 9., 'n', (.72, .66, .55), 1), (9., 21., 'n', TEAL, 1), (21., 31., 'g', (.72, .66, .55), 0), (31., 41., 'n', TEAL, 1), (41., 49.3, 'g', (.72, .66, .55), 0)], roof=OLD, trim=FRAME); door(k, f, 26., stone=False)
    f = F((5284., 4562.4), (5258.5, 4561.8)); front(k, f, [(0, 8., 'l', REDDISH, 0), (8., 17.5, 'p', REDDISH, 0), (17.5, 25.5, 'l', REDDISH, 1)], roof=OLD, trim=FRAME); door(k, f, 12.7); front(k, F((5258.5, 4561.8), (5236.9, 4539.8)), [(0, 11., 'n', REDDISH, 1), (11., 20., 'p', REDDISH, 0), (20., 30.8, 'n', REDDISH, 1)], roof=OLD, trim=FRAME)
    # west side
    front(k, F((5224., 4558.4), (5242.2, 4576.9)), [(0, 3., 'n', W2, 0), (3., 9.6, 'p', W2, 0), (9.6, 16.8, 'l', W2, 0), (16.8, 25.9, 'p', MAUVE, 0)], roof=OLD, trim=FRAME); f = F((5242.2, 4576.9), (5242.1, 4585.4)); front(k, f, [(0, 8.5, 'p', MAUVE, 0)], roof=OLD, trim=FRAME); p = f(-3.6, H+3.6, -5.); k.turned(p[0], p[2], p[1], [(1.6, 0), (1.6, 3.1), (2.1, 3.2)], WOOD, 8); k.turned(p[0], p[2], p[1]+3.2, [(2.3, 0), (.9, 2.4), (.06, 6.6)], (.42, .46, .46), 8); k.spike(p[0], p[2], p[1]+9.6, 1., IRON, .08)
    f = F((5242.1, 4585.4), (5241.3, 4627.6)); front(k, f, [(0, 8., 'l', W2, 0), (8., 17., 'p', W2, 0), (17., 30., 'o', GREY, 2), (30., 42.2, 'n', OCHRE, 2)], roof=OLD, trim=FRAME); door(k, f, 23.); f = F((5241.3, 4627.6), (5240.8, 4657.3)); front(k, f, [(0, 9., 'n', GREY, 1), (9., 20.5, 'g', GREY, 0), (20.5, 29.7, 'n', GREY, 1)], roof=OLD, trim=FRAME, base=3.); [k.quad(f(u0, 7.55, .2), f(u1, 7.55, .2), f(u1, 6.75, 1.3), f(u0, 6.75, 1.3), NEW) for u0, u1 in ((0, 29.7),)]; door(k, f, 4.)
    f = F((5240.4, 4683.1), (5239.8, 4712.7)); front(k, f, [(0, 8.6, 'p', W2, 0), (8.6, 20., 'n', W2, 2), (20., 29.6, 'g', W2, 0)], roof=OLD, trim=FRAME, base=2.4); door(k, f, 14.)
    f = F((5239.8, 4712.7), (5239.2, 4750.4)); front(k, f, [(0, 7., 'g', LIME, 0), (7., 31., 'o', LIME, 0), (31., 37.7, 'n', LIME, 1)], roof=TILE, base=2.8); k.box(f, 33.6, 37.9, 5.6, 6., -.4, 1.9, WOOD, True); loggia(k, f, 33.8, 37.7, 6., 3.4, 1.8); k.squared(f, 35.7, 9.3, .3, [(3., 0), (.1, 3.6)], NEW); front(k, F((5239.2, 4750.4), (5223.9, 4766.1)), [(0, 6., 'n', GREY, 0), (6., 21.9, 'n', ROSE, 1)], roof=OLD, trim=FRAME)
    # south side
    front(k, F((5228.1, 4786.2), (5251.8, 4760.4)), [(0, 12., 'n', CREAM, 1), (12., 22., 'g', CREAM, 0), (22., 35., 'n', CREAM, 1)], roof=OLD, trim=FRAME); f = F((5251.8, 4760.4), (5277., 4761.1)); front(k, f, [(0, 8., 'n', CREAM, 1), (8., 17., 'p', CREAM, 0), (17., 25.2, 'n', CREAM, 1)], roof=OLD, trim=FRAME); door(k, f, 12.5); f = F((5277., 4761.1), (5318.9, 4762.2)); front(k, f, [(0, 13., 'n', OCHRE, 2), (13., 22., 'g', OCHRE, 0), (22., 33., 'n', OCHRE, 2), (33., 41.9, 'p', OCHRE, 0)], roof=OLD, trim=FRAME); door(k, f, 17.5)
    f = F((5344., 4762.9), (5384.6, 4764.)); front(k, f, [(0, 9., 'p', CREAM, 0), (9., 20., 'n', CREAM, 2), (20., 29., 'g', CREAM, 0), (29., 40.6, 'n', CREAM, 2)], roof=OLD, trim=FRAME); door(k, f, 24.5); f = F((5384.6, 4764.), (5422.4, 4765.1)); front(k, f, [(0, 14., 'n', (.80, .72, .56), 2), (14., 24., 'g', (.80, .72, .56), 0), (24., 37.8, 'n', (.80, .72, .56), 2)], roof=OLD, trim=FRAME); door(k, f, 19.); front(k, F((5422.4, 4765.1), (5442.5, 4786.2)), [(0, 10., 'n', (.80, .72, .56), 1), (10., 20., 'p', (.80, .72, .56), 0), (20., 29.1, 'n', (.80, .72, .56), 1)], roof=OLD, trim=FRAME)
    for i in here:
        for P, r in k.at[i]:      # all other walls: plaster, three rows of plain windows
            k.blank(r); y, h = r['y'], r['h']; k.walls(P, y, y+h-.02, CREAM if i % 3 else (.77, .73, .64), .04); k.walls(P, y, y+1., BASE, .09)
            for s in k.sides(P, y, 3.):
                if any(l.distance(Point(s(s.L*q, 0, 0)[::2])) < .7 for l in made for q in (.5,)): continue
                n = max(round(s.L/3.3), 1); [k.window(s, (j+.5)*s.L/n, v, 1.05, 1.45, GL, WHITE, .08, .06) for j in range(n) for v in (1.5, 4.6, 7.7)]; k.box(s, 0, s.L, h-.12, h+.05, 0, .45, WOOD)


# ---------------------------------------------------------------- the gatehouses
def vault(k, f, u0, u1, arches, top, e0, e1, col, trim=None):      # a wall with round arches through it; arches: (middle, width, height of its crown, where the round part begins)
    at = u0
    for c, w, y, s in arches:
        k.box(f, at, c-w/2, 0, top, e0, e1, col, True); A = [(c+w/2*math.cos(a), s+(y-s)*math.sin(a)) for a in np.linspace(math.pi, 0, 19)]
        for (a, p), (b, q) in zip(A, A[1:]): [k.quad(f(a, p, e), f(b, q, e), f(b, top, e), f(a, top, e), col) for e in (e0, e1)]; k.quad(f(a, p, e0), f(b, q, e0), f(b, q, e1), f(a, p, e1), tuple(v*.85 for v in col)); trim and [k.beam(f(a, p, e), f(b, q, e), .34, .5, trim) for e in (e0, e1)]
        at = c+w/2
    k.box(f, at, u1, 0, top, e0, e1, col, True); k.quad(f(u0, top, e0), f(u1, top, e0), f(u1, top, e1), f(u0, top, e1), col)
def gate_east(k):      # Károly Kós: a long red wall with one wide arch under a tiled roof, small arches of rough stone beside it
    if 289093013 not in k.at: return
    f = frame((5436.4, 4667.9), (5436.6, 4649.1)); f.y = k.ground(*f(10.6, 0, 3)[::2])-.05; top = 7.4; ST = (.64, .54, .40); vault(k, f, 0, 18.8, [(2.4, 2.9, 3.4, 1.9), (10.9, 11.6, 6.1, 1.2)], top, -7., 0, RUST); k.saddle(f, -.2, 19., -7.8, .8, top-.1, 4.7, TILE, 'u')
    for s in (f, Front(f(18.8, 0, -7.)[::2], -f.d, 18.8, f.y, -f.o)):
        c = 2.4 if s is f else 16.4; k.box(s, 0, 18.8, top-.2, top+.05, 0, .7, WOOD); [stones(k, s, a, b, 0, y, .16, int(a*9+c), (ST, (.56, .47, .35), (.70, .60, .45)), .8, .42) for a, b, y in ((min(c-2.4, 18.8), c-1.45, 3.6), (c+1.45, c+2.4, 3.6)) if b > a]; k.box(s, c-2.4, c+2.4, 3.6, 3.9, 0, .24, ST); win(k, s, c, 4.6, 2.2, 1.4, WOOD, 4, .06)
        a0, b0 = (4.9, 5.1) if s is f else (1.9, 2.1); [stones(k, s, u, u+.5, 0, 1.5, .16, int(u*13), (ST, (.56, .47, .35)), .5, .42) for u in ((4.75, 16.7) if s is f else (1.6, 13.5))]; [prism(k, s, [((10.9 if s is f else 7.9)+v-.3, 6.5), ((10.9 if s is f else 7.9)+v, 7.1), ((10.9 if s is f else 7.9)+v+.3, 6.5), ((10.9 if s is f else 7.9)+v, 5.95 if abs(v) < 1 else 6.1)], 0, .1, ST) for v in (0,)]
    g = Front((5436.6, 4649.1), f.d, 6.8, f.y, f.o); vault(k, g, 0, 6.8, [(3.4, 3., 3.5, 2.)], H, -.3, .3, RUST); rough(k, g, 0, 1.85, 3.9, .5); rough(k, g, 4.95, 6.8, 3.9, .5); [win(k, k.moved(g, .16), u, v, 1.4, 1.5, WOOD, 3) for u in (1.8, 5.) for v in (4.8, 7.7)]; k.panel(g, 1.9, 4.9, 0, 3.4, .02, (.12, .11, .10)); k.squared(g, 3.4, H, -3.2, [(4.5, -.2), (1.2, 3.9), (0, 4.2)], TILE)
def gate_west(k):      # Dezső Zrumeczky: a great dark timber gable across the street, low tiled wings with small arches
    if 288372717 not in k.at and 289093012 not in k.at: return
    f = frame((5240.8, 4657.3), (5240.4, 4683.1)); f.y = k.ground(*f(12.3, 0, 3)[::2])-.05; W, C = (.70, .47, .33), 12.6; top = 6.4; vault(k, f, 0, 25.8, [(3.4, 2.8, 3.3, 1.9), (C, 9.6, 5.1, 4.8), (22.2, 2.8, 3.3, 1.9)], top, -8.2, 0, W); k.saddle(f, -.2, 26., -8.9, .7, top-.1, 4.4, NEW, 'u')
    D, DD = (.23, .15, .12), (.17, .11, .09)
    for s, m in ((f, 1), (Front(f(25.8, 0, -8.2)[::2], -f.d, 25.8, f.y, -f.o), -1)):
        c = C if m > 0 else 25.8-C; k.box(s, 0, 25.8, top-.2, top+.05, 0, .6, WOOD); prism(k, s, [(c-6.6, 4.9), (c+6.6, 4.9), (c, 14.4)], -.2, .75, D); [k.box(s, c+u-.05, c+u+.05, 5., 14.2-abs(u)*1.44-.3, .75, .82, DD) for u in np.arange(-6., 6.1, .5)]; k.box(s, c-6.7, c+6.7, 4.6, 5., -.1, 1., DD)
        for a in (-1, 1): k.beam(s(c+a*7.1, 4.4, .9), s(c, 14.7, .9), .35, .5, DD); k.box(s, *sorted((c+a*4.8, c+a*5.5)), 0, 4.7, -.1, .8, BASE); k.beam(s(c+a*5., 2.6, .5), s(c+a*2.6, 4.7, .5), .3, .3, D); k.box(s, c+a*2.2-.5, c+a*2.2+.5, 7.2, 8.6, .8, .9, GL)
        k.box(s, c-.5, c+.5, 9.6, 11., .8, .9, GL); [win(k, s, u, 4.2, 1.5, 1.2, WOOD, 3, .06) for u in ((3.4, 22.2) if m > 0 else (3.6, 22.4))]; [stones(k, s, u-1.9, u-1.4, 0, 2., .14, int(u*7), (BASE, (.52, .46, .38)), .5, .4) for u in (3.4, 22.2)]
    for a in (-1, 1): k.quad(f(C+a*7.2, 4.3, 1.1), f(C, 14.8, 1.1), f(C, 14.8, -9.3), f(C+a*7.2, 4.3, -9.3), OLD)
    for v in (1., -9.2): p = f(C, 14.7, v); k.spike(p[0], p[2], p[1], 1.6, WOOD, .1)


# ---------------------------------------------------------------- the church, 1930: cream walls, pale metal roof, a square tower with three openings on each side
def church(k):
    if CHURCH not in k.at: return
    Q = tall(k, CHURCH); f = frame((5391.8, 4564.3), (5400.7, 4564.3)); f = Front((5391.8, 4564.3), (1., 0.), 8.9, 0, (0., 1.)); f.y = k.ground(5396., 4568.)-.1; W, S, Z, G = (.86, .82, .70), (.76, .70, .56), (.56, .62, .67), (.33, .42, .36); T = Q[0]; HT = T[1]['y']+T[1]['h']-f.y; C, D = 4.45, 3.7
    for P, r in Q:
        k.blank(r); y, h = r['y'], r['h']; k.walls(P, y, y+h-.02, W, .04); k.walls(P, y, y+1.2, S, .12); k.cornice(P, y+h-.4, .4, .35, S)
        if P is T[0]: continue
        for s in k.sides(P, f.y, 3.):
            m = s(s.L/2, 0, .5); low = max([q['y']+q['h']-f.y for p, q in k.at[CHURCH] if p is not P and p.contains(Point(m[0], m[2]))] or [0]); t = y+h-f.y
            if low >= t-1.5: continue
            n = max(round(s.L/5.), 1)
            for j in range(n): u = (j+.5)*s.L/n; k.arch(s, u, low+(2.6 if not low else 1.1), 1.2, min(t-low-(3.8 if not low else 2.), 4.6), GL, S, .16, .08); k.box(s, u+s.L/n/2-.3, u+s.L/n/2+.3, low, t-.4, 0, .22, W)
    P = max(Q[1:], key=lambda q: q[1]['h'])[0]; x0, z0, x1, z1 = P.bounds; top = [r for p, r in Q if p is P][0]; w = Front((x0, z1), (0., -1.), z1-z0, f.y, (-1., 0.)); t = top['y']+top['h']-f.y      # the west front
    k.gable(w, (z1-z0)/2, t, z1-z0, 8.4, W, -.4, .12, S); disc(k, w, (z1-z0)/2, 12.8, 1.5, .14, S, 20); disc(k, w, (z1-z0)/2, 12.8, 1.2, .18, GL, 20); [k.arch(w, (z1-z0)/2+v, 0.6, 1.8 if v else 2.6, 3.6 if v else 5., (.30, .20, .14), S, .3, .14) for v in (-5., 0, 5.)]; steps(k, w, 5.5, 12.5, 0, .6, 2.6, .1, STONE, 4)
    for s in k.faces(f, C, 0, -D, 4.45, D):
        hw = 4.45 if abs(s.d[0]) > .5 else D
        for v in (9., 17.4, HT-.4): k.box(s, -hw-.1, hw+.1, v, v+.35, 0, .3, S)
        [k.box(s, *sorted((m*hw, m*(hw-.8))), 0, HT, 0, .16, W) for m in (-1, 1)]; [k.arch(s, v, 18.6, 1.15, 5.4, DARK, S, .18, .1) for v in (-1.75, 0, 1.75)]; [k.panel(s, -2.4, 2.4, v, v+.1, .14, S) for v in np.arange(19., 22.8, .5)]; disc(k, s, 0, 15.3, 1.15, .12, S, 22); disc(k, s, 0, 15.3, .98, .16, (.88, .87, .82), 22); k.beam(s(0, 15.3, .2), s(0, 16., .2), .08, .05, IRON); k.beam(s(0, 15.3, .2), s(.45, 15., .2), .08, .05, IRON); [k.panel(s, -.25, .25, v, v+1.6, .1, DARK) for v in (4., 11.)]; [k.arch(s, v, 24.4, .55, 1.1, DARK, S, .1, .08) for v in (-2.4, -1.2, 0, 1.2, 2.4)]
    k.squared(f, C, HT, -D, [(4.7, 0), (4.7, .35), (4.2, .5), (.1, 9.)], G); p = f(C, HT+8.8, -D); k.spike(p[0], p[2], p[1], 1., GOLD, .2); k.cross(p[0], p[2], p[1]+.9, 1.6, (1., 0.), GOLD)
