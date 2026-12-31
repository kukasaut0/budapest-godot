"""District III: the towers of the Óbuda gasworks, the Óbuda synagogue, St Peter and Paul, the Reformed church, the Good Shepherd and Holy Trinity churches, Kiscell palace, the 315 m long Faluház, the Guckler lookout, the stone
Reformed church and St Eusebius in Csillaghegy, the Reformed church of Békásmegyer, the electricity headquarters on Szentendrei út. Only outer blocks: +2-2, +3-1, +4-1, +4-2, +4-3, +4-4, +5-4.
Mapped: all outlines and places, 12 storeys of the Faluház, 18 m of the headquarters. Published: 56 m of the gasworks' water tower (welovebudapest.com). From free photographs, only looked at: the forms and colours, and by measuring
them against the mapped widths the heights of the three tar towers (39 m) and of the churches.
Guessed: the back of every church, the inner division of the outline in Békásmegyer and of Holy Trinity, which panels of the Faluház are green or blue, the back of the headquarters.
The map gives the Guckler lookout 20 m; on the photographs it is 12 m from the ground (its deck is 13 m wide), and so it is drawn."""
import math
import numpy as np, shapely
from shapely.geometry import Point, Polygon
from kit import Front, Kit, GLASS, DARK, PALE, STONE, WHITE, COPPER, GOLD, IRON
from outerpest import area, disc, frame, steps
from rozsadomb import around, pieces, tall
TAR, WATER = (253040244, 253040245, 253040247), 253040248
SYN, PETER, REF, SHEPHERD, TRINITY, OZSEB, OZBELL, CSREF, BMREF = 117516299, 251576205, 231612434, 251872911, 252571964, 237913173, 294601687, 348703155, 175061123
KISCELL, FALU, GUCKLER, POWER = 3190675, 40664437, 376863655, 189791734
PLAIN = {*TAR, WATER, SYN, PETER, REF, SHEPHERD, TRINITY, OZSEB, CSREF, BMREF, KISCELL, FALU, GUCKLER, POWER}      # monuments.py leaves the fronts of these alone
FRONT = {SYN: ((-703.8, -4398.2), (-698.6, -4412.9)), PETER: ((-761.1, -4587.6), (-762.5, -4568.9)), REF: ((-978., -4660.8), (-978.4, -4655.6)), SHEPHERD: ((-1273.4, -4531.5), (-1273.5, -4519.9)), TRINITY: ((-1691.5, -5412.7), (-1680.1, -5401.5)),
         CSREF: ((-382.4, -9640.1), (-389.8, -9640.9)), BMREF: ((-.6, -11401.2), (-6.8, -11404.4)), KISCELL: ((-2009.9, -4572.4), (-2043.8, -4564.))}      # u runs to the left of somebody who looks at the front; Kiscell: from the north side, e runs into the house
YELLOW, CREAM, BRICK, BUFF, LIME, ZINC, RED, SLATE, BROWN, WOOD, PATINA = (.83, .76, .56), (.87, .84, .76), (.60, .36, .24), (.76, .66, .47), (.84, .82, .76), (.42, .45, .47), (.62, .33, .23), (.25, .26, .28), (.28, .19, .14), (.80, .66, .42), (.41, .57, .49)
ROCK = ((.45, .39, .34), (.50, .41, .34), (.47, .37, .31), (.53, .47, .40), (.42, .38, .34), (.54, .44, .36))
CENTRE, HALF = np.array((527.7, -10627.)), 13.3      # St Eusebius: a square tent
AX = [np.array(q) for q in ((.594, .805), (.803, -.596), (-.594, -.805), (-.803, .596))]      # its four sides: south-east, north-east, north-west, south-west


# ---------------------------------------------------------------- on the map
def prepare(final):
    out = []
    for it in final:
        i, t, P = it['id'], it['t'], it['g']; drop = ('building:levels', 'building:min_level', 'height', 'min_height', 'roof:height', 'roof:levels', 'roof:shape', 'roof:angle', 'roof:orientation', 'roof:direction', 'building:material', 'material', 'man_made', 'layer')
        bare = {k: v for k, v in t.items() if k not in drop}; put = lambda g, **q: [q.update(height=q['height']+q.get('roof_height', 0))]+[out.append({**it, 'g': s, 't': {**bare, **{k.replace('_', ':'): str(v) for k, v in q.items()}}}) for s in pieces(g)]
        if i in FRONT: f = frame(*FRONT[i])
        if i in TAR: put(P.centroid.buffer(9.1, 12), height=15, roof_shape='flat', building_colour='#b59a78', roof_colour='#6b7073')
        elif i == WATER: put(P.centroid.buffer(5.6, 10), height=30, roof_shape='flat', building_colour='#b59a78', roof_colour='#6b7073')
        elif i == SYN:
            W = dict(building_colour='#dccf9f', roof_colour='#55524f'); put(P.intersection(area(f, -4, 18.55, -41, -2.55)), height=13.4, roof_height=5.6, roof_shape='hipped', **W); put(P.intersection(area(f, 18.6, 21, -41, 0)), height=11.4, roof_shape='flat', **W)
        elif i == PETER:
            W = dict(building_colour='#dcc98d', roof_colour='#a24f36'); T = area(f, 6.5, 12.3, -5.6, .1); put(P.intersection(T), height=24., roof_shape='flat', **W); put(P.intersection(area(f, -.5, 19.5, -25.3, 1)).difference(T.buffer(.04)), height=11., roof_height=6.6, roof_shape='gabled', **W)
            put(P.intersection(area(f, -3, 22, -35.6, -25.35)), height=11., roof_height=6.6, roof_shape='hipped', **W); put(P.intersection(area(f, -3, 22, -60, -35.65)), height=7.4, roof_height=2.6, roof_shape='hipped', **W)
        elif i == REF:
            W = dict(building_colour='#dcc27c', roof_colour='#8a4b38'); T = area(f, -.05, 5.25, -5.2, .05); put(T, height=19.4, roof_shape='flat', **W); put(P.intersection(area(f, -5, 11, -30, -3.6)).difference(T.buffer(.04)), height=7.2, roof_height=6., roof_shape='gabled', **W)
        elif i == SHEPHERD: put(P, height=14.4, roof_height=6., roof_shape='gabled', building_colour='#c99a6c', roof_colour='#8d4c38')
        elif i == TRINITY:
            B = area(f, -8, 8.95, -9., 1).union(area(f, 13.7, 17., -7.7, 1)); W = dict(building_colour='#e4e2dc', roof_colour='#4a4541'); put(P.intersection(B), height=3., roof_shape='flat', **W); put(P.difference(B.buffer(.04)), height=5.2, roof_height=4.6, roof_shape='hipped', **W)
        elif i == OZSEB: put(P.buffer(-1.6, join_style='mitre'), height=2.7, roof_shape='flat', building_colour='#d9d6cd', roof_colour='#7a7670')
        elif i == CSREF:
            W = dict(building_colour='#8d7a66', roof_colour='#9a4c38'); put(P.intersection(area(f, -9, 15, -12.55, -1.5)), height=9.2, roof_height=4., roof_shape='hipped', **W); put(P.intersection(area(f, -9, 15, -25, -12.6)), height=7.4, roof_height=4., roof_shape='gabled', **W)
        elif i == BMREF:
            W = dict(building_colour='#e6e4dd', roof_colour='#b35a3e'); T = area(f, 0, 5, -5, 0); wing = area(f, 5.05, 14, -4.1, 4); hall = shapely.union_all([area(f, -40, 45, -60, -9), area(f, 5.05, 45, -9.1, -4.15)]); neck = area(f, -1.2, 5.1, -8.95, -5.05)
            put(T, height=10.8, roof_shape='flat', **W); put(P.intersection(wing), height=3.4, roof_height=1.6, roof_shape='hipped', **W); put(P.intersection(hall), height=7.6, roof_height=5., roof_shape='hipped', **W); put(P.intersection(neck), height=5., roof_shape='flat', **W)
            put(P.difference(shapely.union_all([T, wing, hall, neck]).buffer(.04)), height=6.2, roof_height=2.8, roof_shape='hipped', **W)
        elif i == FALU: out.append({**it, 't': {**t, 'building:colour': '#aeb2ae', 'roof:colour': '#85878a'}})
        elif i == GUCKLER: put(P.centroid.buffer(5.3, 8), height=2.5, roof_shape='flat', building_colour='#cfccc4', roof_colour='#a9a59b')
        elif i == POWER: q = P.buffer(-4.2, join_style='mitre'); W = dict(roof_shape='flat', building_levels=4, building_colour='#cfc4ae', roof_colour='#a09c93'); put(P.difference(q.buffer(.04)), height=15.2, **W); put(q, height=18., **{**W, 'building_colour': '#3c4a50'})
        else: out.append(it)
    final[:] = out


def clear(g):
    F = {i: frame(*FRONT[i]) for i in FRONT}
    return shapely.union_all([Point(127., -7331.).buffer(26), area(F[SYN], 0, 15.6, -3, 6), area(F[PETER], 0, 19, 0, 9), area(F[PETER], 7, 12, 0, 30), area(F[REF], 0, 5.2, 0, 14), area(F[SHEPHERD], 0, 12, 0, 8), area(F[TRINITY], 0, 17, 0, 14), Point(*CENTRE).buffer(24), area(F[CSREF], -3, 11, 0, 10), area(F[BMREF], -9, 15, 0, 14), Point(-4221.6, -6461.2).buffer(16)])
def build(g):
    k = Kit(g); n0 = len(k.sink.v)
    for part in (gasworks, synagogue, peter, reformed, shepherd, trinity, ozseb, csillag, bekas, faluhaz, guckler, power): part(k)
    if len(k.sink.v) > n0: print('III: tris', (len(k.sink.v)-n0)//3)
def prism(k, f, Q, e0, e1, col, top=None):      # a convex outline (u, y) drawn out along e; top: colour of every side that looks up
    m = (sum(q[0] for q in Q)/len(Q), sum(q[1] for q in Q)/len(Q))
    for e in (e0, e1): [k.tri(f(*Q[0], e), f(*a, e), f(*b, e), col) for a, b in zip(Q[1:], Q[2:])]
    for a, b in zip(Q, Q[1:]+Q[:1]):
        up = abs(b[0]-a[0]) > .25*abs(b[1]-a[1]) and (a[1]+b[1])/2 > m[1]; k.quad(f(*a, e0), f(*b, e0), f(*b, e1), f(*a, e1), top if up and top else col)
def stones(k, s, u0, u1, y0, y1, e, seed, cols=ROCK, w=1.05, h=.5, at=None):      # rough blocks in rows; at(u, y): distance from the wall, for one that leans
    rng = np.random.default_rng(seed); n = max(int((y1-y0)/h), 1); h = (y1-y0)/n
    for j in range(n):
        u = u0
        while u < u1-.05:
            v = min(u+w*rng.uniform(.6, 1.5), u1); v = u1 if u1-v < .3 else v; c = np.array(cols[rng.integers(len(cols))])*rng.uniform(.88, 1.1); a, b = y0+j*h, y0+(j+1)*h; A = at or (lambda u, y: e)
            k.quad(s(u, a, A(u, a)), s(v, a, A(v, a)), s(v, b, A(v, b)), s(u, b, A(u, b)), tuple(c)); u = v


# ---------------------------------------------------------------- the gasworks, 1913: one water tower and three tar towers of red and yellow brick, white heads, hoods of zinc
def shaft(k, x, z, y, r, y0, y1, n, slits):      # brick piers on a yellow wall
    k.turned(x, z, y+y0, [(r, 0), (r, y1-y0)], BUFF, 3*n); w = math.pi*r/n*.52
    for j in range(n):
        a = 2*math.pi*j/n; s = around(x, z, a, r, y); k.box(s, -w/2-.25, w/2+.25, y0, y1, -.3, .28, BRICK); q = around(x, z, a+math.pi/n, r*math.cos(math.pi/n/3)+.02, y)
        for m, v, wd, ht in slits: j % 2 == m and [k.panel(q, u-wd/2, u+wd/2, v, v+ht, .1, DARK) or k.box(q, u-wd/2-.12, u+wd/2+.12, v-.22, v, 0, .22, LIME) for u in ((0,) if wd > .8 else (-.75, 0, .75) if wd < .5 else (-.6, .6))]
def hood(k, x, z, y, prof, col, n, cap):      # a cone of standing seams under a little white lantern
    k.turned(x, z, y, prof, col, n)
    for j in range(n): a = 2*math.pi*(j+.0)/n; [k.beam((x+r0*math.cos(a), y+h0+.03, z+r0*math.sin(a)), (x+r1*math.cos(a), y+h1+.03, z+r1*math.sin(a)), .1, .12, tuple(c*.86 for c in col)) for (r0, h0), (r1, h1) in zip(prof, prof[1:])]
    r, h = prof[-1]; k.turned(x, z, y+h, [(r+.25, 0), (r+.3, .35), (r-.15, .45), (r-.15, 1.4*cap), (r+.2, 1.5*cap), (r+.2, 1.7*cap), (.12, 4.*cap)], WHITE, 8, math.pi/8); [k.panel(around(x, z, a*math.pi/4, (r-.1)*.95, y+h), -.32, .32, .6, 1.3*cap, .1, DARK) for a in range(8)]; k.spike(x, z, y+h+4*cap-.1, 1.4, GOLD, .14)
def gasworks(k):
    for i in TAR:
        if i not in k.at: continue
        P, r = k.one(i); k.blank(r); c = P.centroid; x, z, y = c.x, c.y, k.ground(c.x, c.y)-.1
        k.turned(x, z, y-.6, [(9.9, 0), (9.9, 1.6), (9.5, 1.9), (9.5, 4.1), (9.75, 4.2), (9.75, 4.6), (9.3, 4.7)], BRICK, 48); k.turned(x, z, y+4.1, [(9.8, 0), (9.8, .3)], LIME, 48); shaft(k, x, z, y, 9.25, 4., 14.6, 16, ((0, 7.6, .42, 3.2), (1, 5.2, 1., 1.)))
        k.turned(x, z, y+14.3, [(9.6, 0), (9.75, .3), (9.75, .7), (9.6, .9), (10.05, 2.1), (10.05, 8.6), (10.5, 8.9), (10.5, 9.3)], LIME, 48)
        for j in range(16):
            s = around(x, z, 2*math.pi*j/16, 10.0, y); k.box(s, -.28, .28, 15.2, 23.2, 0, .22, WHITE); q = around(x, z, 2*math.pi*(j+.5)/16, 9.86, y)
            if j % 4 == 1: k.arch(q, 0, 17.4, 1.3, 3.2, (.15, .18, .20), WHITE, .16, .14)
            elif j % 2 == 0: [k.panel(q, u-.42, u+.42, 20.5, 21.7, .2, (.15, .18, .20)) for u in (-.75, .75)]
            else: k.panel(q, -1.2, 1.2, 16.6, 19.8, .18, WHITE)
        hood(k, x, z, y+23.5, [(10.6, 0), (9.2, 1.5), (6.2, 5.7), (3.6, 10.), (2.35, 11.6)], ZINC, 24, .98)
    if TAR[1] in k.at:      # a small brick house at the foot
        c = k.one(TAR[1])[0].centroid; f = Front((c.x-9.7, c.y+8.4), (.66, .75), 0, k.ground(c.x-9.7, c.y+8.4)-.1, (-.75, .66)); k.box(f, -3.4, 3.4, 0, 4., -6, 0, BRICK, True); k.gable(f, 0, 4., 6.8, 3.6, BRICK, -.3, .02); k.saddle(f, -3.8, 3.8, -6, .5, 3.8, 3.9, (.66, .38, .27), 'e'); k.arch(f, 0, .2, 1.7, 3.4, DARK, BUFF, .22, .08); [k.window(f, u, 1.2, .9, 1.7, DARK, BUFF, .14, .06) for u in (-2.2, 2.2)]; [k.panel(f, u-.45, u+.45, 0, 4., .05, BUFF) for u in (-1.25, 1.25)]
    if WATER not in k.at: return
    P, r = k.one(WATER); k.blank(r); c = P.centroid; x, z, y = c.x, c.y, k.ground(c.x, c.y)-.1; S = (.60, .56, .48)
    k.turned(x, z, y-.6, [(7.2, 0), (7.2, 5.), (7.7, 5.1), (7.7, 5.4), (5.9, 7.2)], S, 16, math.pi/16); [k.window(around(x, z, a*math.pi/8, 7.06, y), 0, 1.8, 1.1, 1.3, DARK, LIME, .14, .08) or k.box(around(x, z, (a+.5)*math.pi/8, 7.2, y), -.35, .35, 0, 4.4, -.3, .3, tuple(q*.9 for q in S)) for a in range(16)]
    shaft(k, x, z, y, 5.72, 6., 30.4, 12, ((0, 9., .8, 1.9), (0, 17., .8, 1.9), (0, 25., .8, 1.9), (1, 13., .8, 1.9), (1, 21., .8, 1.9)))
    k.turned(x, z, y+30., [(6.15, 0), (6.4, .4), (6.4, .9), (6.2, 1.), (7.1, 3.4), (7.75, 5.), (7.75, 5.5), (7.45, 5.6), (7.45, 12.), (8.4, 12.3), (8.4, 12.7), (7.3, 12.7)], LIME, 36)
    for j in range(24): a = 2*math.pi*j/24; k.beam((x+6.35*math.cos(a), y+31., z+6.35*math.sin(a)), (x+7.75*math.cos(a), y+35., z+7.75*math.sin(a)), .42, .4, WHITE)
    for j in range(12):
        a = .45+2*math.pi*j/12; s = around(x, z, a+math.pi/12, 7.4, y); k.box(s, -.3, .3, 35.6, 42., 0, .2, WHITE); q = around(x, z, a, 7.3, y)
        if j % 3: [k.panel(q, u-.35, u+.35, 39., 40.4, .2, (.15, .18, .20)) for u in (-.7, .7)]
        else:
            k.box(q, -2., 2., 36.4, 40.9, -.2, .3, (.30, .26, .23)); disc(k, q, 0, 38.65, 1.85, .34, (.86, .87, .84), 24); disc(k, q, 0, 38.65, 1.35, .37, (.36, .42, .44), 24); [k.beam(q(1.45*math.cos(b), 38.65+1.45*math.sin(b), .4), q(1.75*math.cos(b), 38.65+1.75*math.sin(b), .4), .1, .05, IRON) for b in np.arange(12)*math.pi/6]
            k.beam(q(0, 38.65, .42), q(0, 40.1, .42), .1, .05, WHITE); k.beam(q(0, 38.65, .42), q(.85, 38.2, .42), .12, .05, WHITE)
    for j in range(36): a, b = 2*math.pi*j/36, 2*math.pi*(j+1)/36; p = lambda a, h, R=8.3: (x+R*math.cos(a), y+42.6+h, z+R*math.sin(a)); k.beam(p(a, 0), p(a, 1.05), .05, .05, IRON); [k.beam(p(a, h), p(b, h), .05, .05, IRON) for h in (.55, 1.05)]
    hood(k, x, z, y+42.7, [(7.5, 0), (6.7, 1.3), (4.2, 5.4), (2.5, 8.4), (1.8, 9.4)], ZINC, 20, .95)


# ---------------------------------------------------------------- the synagogue of Óbuda, 1821: six columns under a gable, blind arches between pairs of pilasters
def synagogue(k):
    if SYN not in k.at: return
    f = frame(*FRONT[SYN]); Q = tall(k, SYN); P, r = max(Q, key=lambda q: q[0].area); f.y = k.ground(*f(7.8, 0, 3)[::2])-.1; H = r['y']+r['h']-f.y; Y, W, RF = (.85, .79, .60), CREAM, (.31, .27, .26); C = 7.8
    for q, s in Q: k.blank(s); k.walls(q, s['y'], s['y']+s['h']-.02, Y, .04); k.walls(q, s['y'], f.y+1., W, .14)
    k.cornice(P, f.y+H-1.9, .35, .22, W); k.cornice(P, f.y+H-.75, .8, .7, W); cap = lambda s, u, w: (k.box(s, u-w/2, u+w/2, 1., 10.3, 0, .22, W), k.box(s, u-w/2-.12, u+w/2+.12, 10.3, 11.4, 0, .38, (.78, .74, .64)), k.box(s, u-w/2-.15, u+w/2+.15, 1., 1.5, 0, .32, W))
    for s in k.sides(P, f.y, 15.):
        if s.o @ f.d < -.9:      # the side to the south
            m = s.d @ f.o > 0; X = (lambda v: s.L-v) if m else (lambda v: v)
            for j in range(5): [cap(s, X(1.4+j*6.6+d), 1.0) for d in (-.62, .62)]
            for j in range(4): u = X(1.4+(j+.5)*6.6); k.arch(s, u, 3.9, 3.5, 6.4, (.80, .73, .53), W, .26, .08, 14); k.window(s, u, 4.4, 1.5, 3.4, (.16, .13, .12), W, .2, .12); disc(k, s, u, 2.5, .95, .1, W, 20); disc(k, s, u, 2.5, .72, .13, Y, 20)
            [k.window(s, X(v), 4.4, 1.5, 3.4, (.16, .13, .12), W, .2, .08) for v in (31.5, 34.8)]
        elif s.o @ f.d > .9:
            for v in np.arange(2.2, s.L-1, 4.3): p = s(v, 0, .8); k.window(s, v, 1.3, 1.2, 1.9, DARK, W, .12, .08); k.window(s, v, 5.4, 1.3, 2.5, (.16, .13, .12), W, .14, .08); k.window(s, v, 9.4, 1.1, 1.3, (.16, .13, .12), W, .12, .08)
        elif s.o @ f.o < -.9: [k.window(s, s.L*v, 4.2, 1.5, 3.8, (.24, .15, .11), W, .18, .08) or k.panel(s, s.L*v-1.7, s.L*v+1.7, 9.4, 10.8, .06, W) for v in (.17, .5, .83)]; k.window(s, s.L*.85, 1.1, 1.2, 1.9, DARK, W, .12, .16)
    F = Front(f(0, 0, -2.6)[::2], f.d, 0, f.y, f.o); [k.window(F, C+j*2.76, 8.2, 1.3, 1.5, (.14, .13, .14), W, .12, .08) for j in range(-2, 3)]; k.window(F, C, 1., 2., 4.6, (.16, .11, .09), W, .25, .1); [k.arch(F, C+m*5.5, 1., 1.3, 2.8, (.16, .11, .09), W, .16, .1) for m in (-1, 1)]; [k.box(F, *sorted((C+m*7.8, C+m*10.75)), H-3.4, H-1.9, 0, .15, W) for m in (-1, 1)]
    k.box(f, -.2, 15.8, 0, 1., -2.6, .15, STONE); steps(k, f, 1., 14.6, 0, 1., 1.6, .15, STONE, 5); top = H-2.4
    for j in range(6): u = 1.0+j*2.72; k.pillar(f, u, 1., top-1., .58, -.75, (.86, .85, .81), 14); k.box(f, u-.85, u+.85, top-.25, top, -1.55, .05, W, True); k.box(f, u-.72, u+.72, top-1.15, top-.25, -1.4, -.1, (.74, .71, .63), True)
    k.box(f, -.1, 15.7, top, H-.6, -2.6, 0, Y, True); k.box(f, -.2, 15.8, top, top+.3, -2.6, .15, W, True); k.box(f, -.6, 16.2, H-.6, H, -2.6, .55, W, True); [k.panel(f, 2.6+j*.42, 2.6+j*.42+.24, top+.75, top+1.25, .03, (.30, .27, .24)) for j in range(25) if j % 6 != 5]
    k.gable(f, C, H, 16.6, 5., Y, -3., .0, W); k.saddle(f, -.6, 16.2, -11., .5, H-.05, 5.15, RF, 'e'); k.arch(f, C, H+.9, 1.7, 2.2, W, W, .1, .06); k.panel(f, C-.4, C+.4, H+1., H+1.9, .12, DARK); [disc(k, f, C+m*1.75, H+1.5, .42, .08, DARK, 12) or [k.beam(f(C+m*(2.6+j*.75), H+.5, .06), f(C+m*(2.9+j*.7), H+1.9-j*.35, .06), .12, .1, W) for j in range(3)] for m in (-1, 1)]
    for m in (-1, 1): u = C+m*.52; k.box(f, u-.5, u+.5, H+5., H+6.7, -.9, -.45, (.72, .55, .49), True); k.turned(*(lambda p: (p[0], p[2], p[1]))(f(u, H+6.5, -.68)), [(.5, 0), (.46, .3), (.25, .55), (0, .62)], (.72, .55, .49), 10)
    c = P.centroid; rh = r['rh']; [k.turned(*(lambda p: (p[0], p[2], p[1]))(f(C, H+rh-.1, e)), [(.5, 0), (.3, .4), (.62, .9), (.6, 1.4), (.25, 1.7), (.1, 2.1)], (.45, .55, .52), 10) for e in (-13., -29.)]
    for q, s in Q:      # the bay with a gable on the north side
        if q is P: continue
        for w in k.sides(q, f.y, 4.):
            if w.o @ f.d > .9: h = s['y']+s['h']-f.y; k.gable(w, w.L/2, h, w.L+.8, 1.9, Y, -2.2, .1, W); k.box(w, -.3, w.L+.3, h-.5, h, 0, .45, W); [k.box(w, *sorted((v, v+m*.9)), 1., h-.5, 0, .2, W) for v, m in ((0, 1), (w.L, -1))]; k.arch(w, w.L/2, 5.2, 1.5, 4.6, (.16, .13, .12), W, .2, .1); k.window(w, w.L/2, .8, 1.4, 2.6, (.16, .11, .09), W, .2, .1); k.gable(w, w.L/2, 3.9, 2.4, .8, W, 0, .35)


# ---------------------------------------------------------------- St Peter and Paul, 1749: a yellow tower with three onions of copper between curved shoulders
def shoulder(k, F, u0, u1, y0, h, col, trim, e0=-.5, e1=.12):      # from the outer end u0 in a hollow curve up to u1
    n = 10; X = [u0+(u1-u0)*j/n for j in range(n+1)]; V = [y0+.4+h*(1-math.sqrt(max(1-(j/n)**2, 0)))*.9+h*.1*j/n for j in range(n+1)]
    for a, b, p, q in zip(X, X[1:], V, V[1:]): k.quad(F(a, y0-.1, e1), F(b, y0-.1, e1), F(b, q, e1), F(a, p, e1), col); k.quad(F(a, y0-.1, e0), F(b, y0-.1, e0), F(b, q, e0), F(a, p, e0), col); k.beam(F(a, p, (e0+e1)/2), F(b, q, (e0+e1)/2), e1-e0+.35, .32, trim)
def urn(k, p, s=1., col=STONE): k.turned(p[0], p[2], p[1], [(.38*s, 0), (.38*s, .4*s), (.18*s, .5*s), (.45*s, 1.*s), (.42*s, 1.3*s), (.15*s, 1.5*s), (.2*s, 1.8*s), (.05*s, 2.1*s)], col, 8)
def louvre(k, s, u, y, w, h, trim, t=.2): k.arch(s, u, y, w, h, (.16, .15, .14), trim, t, .08); [k.panel(s, u-w/2+.06, u+w/2-.06, v, v+.07, .12, (.33, .30, .27)) for v in np.arange(y+.25, y+h-w*.55, .3)]
def peter(k):
    if PETER not in k.at: return
    f = frame(*FRONT[PETER]); Q = tall(k, PETER); f.y = k.ground(*f(9.4, 0, 3)[::2])-.1; T = Q[0]; Y, W, B = (.85, .75, .50), CREAM, (.62, .57, .48); HT = T[1]['y']+T[1]['h']-f.y; H = 11.+(HT-24.); C = 9.4; D = tuple(f.o)
    for P, r in Q:
        k.blank(r); k.walls(P, r['y'], r['y']+r['h']-.02, Y, .04); k.walls(P, r['y'], f.y+.9, B, .16)
        if P is T[0]: continue
        k.cornice(P, r['y']+r['h']-.7, .7, .5, W)
        for s in k.sides(P, f.y, 5.):
            if s.o @ f.o > .9: continue
            m = s(s.L/2, 0, .5); top = r['y']+r['h']-f.y
            if any(q is not P and q.contains(Point(m[0], m[2])) for q, _ in Q): continue
            n = max(round(s.L/6.5), 1); [k.box(s, u-.4, u+.4, .9, top-.7, 0, .18, W) for u in np.linspace(.45, s.L-.45, n+1)]; [k.arch(s, (j+.5)*s.L/n, 4.4 if top > 9 else 2.6, 1.5, 3.2 if top > 9 else 2.4, (.17, .17, .17), W, .22, .08, bars=1) for j in range(n)]
    F = Front(f(0, 0, .05)[::2], f.d, 0, f.y, f.o); k.box(F, -.3, 19.1, H-.75, H, 0, .6, W); k.box(F, -.1, 18.9, H-2., H-1.75, 0, .22, W)
    for u in (.5, 1.7, 5.7, 13.1, 17.1, 18.3): k.box(F, u-.45, u+.45, .9, H-.75, 0, .2, W); k.box(F, u-.55, u+.55, H-1.7, H-.75, 0, .34, (.78, .71, .55))
    for m in (-1, 1): shoulder(k, F, C+m*9.2, C+m*2.95, H, 5.2, Y, W); urn(k, F(C+m*8.9, H+.6, -.1), 1.1); p = F(C+m*4.2, H+2.6, -.1); k.box(F, C+m*4.2-.45, C+m*4.2+.45, H+.8, H+2.6, -.5, .3, W); k.figure(p[0], p[2], p[1], 2.1, D, (.68, .63, .53), n=6); k.window(F, C+m*5.0, 4.6, 1.3, 2.4, (.17, .17, .17), W, .2, .08)
    for s in k.faces(f, C, 0, -2.75, 2.9):
        back = s.o @ f.o < -.9; y0 = H+4 if back else 0
        for m in (-1, 1): k.box(s, *sorted((m*2.9, m*2.05)), max(y0, .9), HT-1., 0, .24, W)
        k.box(s, -3.2, 3.2, 16.2, 16.9, 0, .55, W); louvre(k, s, 0, 17.6, 1.5, 3.7, W); k.box(s, -1.1, 1.1, 17.2, 17.5, 0, .3, W); disc(k, s, 0, HT-1.35, .95, .16, W, 20); disc(k, s, 0, HT-1.35, .78, .2, (.88, .89, .86), 20); k.beam(s(0, HT-1.35, .24), s(0, HT-.72, .24), .07, .05, IRON); k.beam(s(0, HT-1.35, .24), s(.42, HT-1.55, .24), .08, .05, IRON)
        z = lambda q: HT-.55+.75*max(0, math.cos(q/1.7*math.pi/2) if abs(q) < 1.7 else 0); X = np.linspace(-3.3, 3.3, 15); [k.beam(s(a, z(a), .25), s(b, z(b), .25), .75, .5, W) for a, b in zip(X, X[1:])]
        if s.o @ f.o > .9: k.window(s, 0, 7.4, 1.7, 3., (.17, .17, .17), W, .24, .1); k.gable(s, 0, 10.6, 2.6, .8, W, 0, .35); k.arch(s, 0, 11.9, 1., 1.8, (.17, .17, .17), W, .18, .1); k.box(s, -1.9, 1.9, 0, 5.6, 0, .4, B); G = k.moved(s, .4); k.arch(G, 0, .5, 1.9, 3.9, (.24, .15, .10), W, .3, .08); k.gable(G, 0, 5.6, 4.2, 1.1, W, -.3, .3); p = G(0, 6.4, .1); k.figure(p[0], p[2], p[1], 1.3, D, (.68, .63, .53), n=6)
    p = f(C, HT, -2.75); G = (.38, .53, .46); k.turned(p[0], p[2], p[1]-.1, [(3.7, 0), (3.4, .5), (2.5, 1.0), (1.9, 1.5), (2.3, 2.1), (2.55, 2.8), (2.3, 3.5), (1.4, 4.2), (1.0, 4.7), (1.0, 5.2), (1.45, 5.6), (1.6, 6.1), (1.4, 6.6), (.75, 7.1), (.55, 7.5), (.55, 7.8), (.85, 8.2), (.75, 8.7), (.3, 9.2), (.12, 9.8)], G, 16); k.spike(p[0], p[2], p[1]+9.5, 1., GOLD, .26); k.cross(p[0], p[2], p[1]+10.3, 1.5, f.d, GOLD)
    k.box(f, C-2.6, C+2.6, 0, .45, 0, 1.6, STONE); k.box(f, C-3., C+3., 0, .22, 0, 2.2, STONE)


# ---------------------------------------------------------------- the Reformed church, 1786: a slim yellow tower with a dark cap
def reformed(k):
    if REF not in k.at: return
    f = frame(*FRONT[REF]); Q = tall(k, REF); T = Q[0]; f.y = k.ground(*f(2.6, 0, 3)[::2])-.1; HT = T[1]['y']+T[1]['h']-f.y; Y, W, C = (.86, .73, .43), (.88, .80, .58), 2.6; CAP = (.24, .21, .20)
    for P, r in Q:
        k.blank(r); k.walls(P, r['y'], r['y']+r['h']-.02, Y, .04)
        if P is T[0]: continue
        k.cornice(P, r['y']+r['h']-.45, .45, .4, W); top = r['y']+r['h']-f.y
        for s in k.sides(P, f.y, 9.):
            if abs(s.o @ f.o) < .5: [k.arch(s, (j+.5)*s.L/4, 2.8, 1.2, 3., GLASS, W, .2, .08, bars=1) for j in range(4)]
    N = Front(f(0, 0, -3.95)[::2], f.d, 0, f.y, f.o); k.gable(N, 2.8, HT-12.3, 12.9, 6.1, Y, -.3, .1, W)
    for s in k.faces(f, C, 0, -2.6, 2.64):
        back = s.o @ f.o < -.9
        for m in (-1, 1): k.box(s, *sorted((m*2.64, m*1.95)), 11.4 if back else 0, HT-.8, 0, .14, W)
        for v, h, e in ((5.2, .35, .3), (11.2, .45, .4), (12.5, .3, .28)): (not back or v > 11) and k.box(s, -2.8, 2.8, v, v+h, 0, e, W)
        louvre(k, s, 0, 13.9, 1.2, 2.9, W, .16); disc(k, s, 0, HT-1.35, .68, .1, (.33, .32, .31), 18); disc(k, s, 0, HT-1.35, .5, .13, (.80, .76, .62), 18); X = np.linspace(-3., 3., 13); z = lambda q: HT-.5+.62*max(0, math.cos(q/1.4*math.pi/2) if abs(q) < 1.4 else 0); [k.beam(s(a, z(a), .2), s(b, z(b), .2), .6, .42, W) for a, b in zip(X, X[1:])]
        if back: continue
        Z = np.arange(16)*math.pi/8; c = s(0, 9., .08); [k.tri(c, s(.5*math.cos(a), 9.+.72*math.sin(a), .08), s(.5*math.cos(a+math.pi/8), 9.+.72*math.sin(a+math.pi/8), .08), DARK) for a in Z]
        if s.o @ f.o > .9: k.arch(s, 0, 3., 1.1, 1.7, DARK, W, .16, .08); k.arch(s, 0, .3, 1.5, 2.2, (.24, .16, .11), W, .2, .1); k.box(s, -1.4, 1.4, 2.6, 2.75, 0, .5, W)
    p = f(C, HT, -2.6); k.turned(p[0], p[2], p[1]-.1, [(3.9, 0), (3.1, .5), (2.1, 1.3), (1.7, 2.), (2.45, 2.7), (2.45, 3.4), (1.2, 4.1), (.85, 4.6), (.12, 8.6)], CAP, 8, math.pi/8); k.spike(p[0], p[2], p[1]+8.2, 1.7, GOLD, .28); k.box(f, C-1.4, C+1.4, 0, .3, 0, 1., STONE)
    k.box(f, -8., 13., 0, .7, 1.95, 2.25, ROCK[3], True); [k.box(f, u-.28, u+.28, 0, 1.9, 1.85, 2.4, ROCK[3], True) for u in (-8., -4.5, -.6, 5.8, 9.5, 13.)]; [k.beam(f(u, .7, 2.1), f(u, 1.6, 2.1), .06, .06, BROWN) for u in np.arange(-8., 13., .28) if not -.5 < u < 5.7]


# ---------------------------------------------------------------- the Good Shepherd, Szőlő utca: a gable without a tower, red frames round pale fields
def shepherd(k):
    if SHEPHERD not in k.at: return
    f = frame(*FRONT[SHEPHERD]); Q = tall(k, SHEPHERD); P, r = Q[0]; k.blank(r); f.y = k.ground(*f(5.8, 0, 3)[::2])-.1; H = r['y']+r['h']-f.y; C = 5.8; R, L = (.63, .37, .23), (.80, .70, .54); k.walls(P, r['y'], r['y']+r['h']-.02, L, .04); k.walls(P, r['y'], f.y+1.1, STONE, .3)
    for s in k.sides(P, f.y, 9.):
        if abs(s.o @ f.o) > .5: continue
        n = max(round(s.L/4.9), 1); k.box(s, 0, s.L, H-1.2, H-.1, 0, .35, R); [k.box(s, u-.55, u+.55, 0, H-1.2, 0, .5, R) for u in np.linspace(.55, s.L-.55, n+1)]; [k.arch(s, (j+.5)*s.L/n, 6.4, 1.1, 4.6, GLASS, R, .16, .08, bars=1) for j in range(n)]
    F = Front(f(0, 0, .05)[::2], f.d, 0, f.y, f.o); k.gable(F, C, H, 12.2, 6.6, L, -.4, .05, R); [k.box(F, *sorted((C+m*5.95, C+m*4.75)), 0, H+.2, 0, .4, R) for m in (-1, 1)]; [k.box(F, C+m*1.75-.35, C+m*1.75+.35, 1.1, H-3.6, 0, .32, R) for m in (-1, 1)]
    for u, w in ((C-3.2, 2.4), (C, 2.8), (C+3.2, 2.4)):
        for j in range(12): a, b = math.pi*j/12, math.pi*(j+1)/12; k.beam(F(u+w/2*1.12*math.cos(a), H-3.6+w/2*1.12*math.sin(a), .2), F(u+w/2*1.12*math.cos(b), H-3.6+w/2*1.12*math.sin(b), .2), .55, .36, R)
    for j in range(6):      # a stair of small arches under the edge of the gable
        for m in (-1, 1): u = C+m*(4.4-j*.72); v = H-.5+j*.86; k.arch(F, u, v, .52, 1., (.68, .56, .42), L, .1, .1, 6, sill=False); k.beam(F(u-.36, v+1.05, .16), F(u+.36, v+1.05, .16), .2, .16, R)
    for u, h in ((C-.75, 2.2), (C, 3.), (C+.75, 2.2)): k.arch(F, u, H+.4, .5, h, (.14, .14, .15), R, .12, .1)
    k.arch(F, C, 7.2, 1.7, 3.9, (.17, .18, .20), L, .2, .14, bars=2); [k.arch(F, C+m*3.2, 1.9, .9, 2.5, DARK, R, .12, .12) or k.beam(F(C+m*3.2, 5., .12), F(C+m*3.2, 5.9, .12), .09, .06, IRON) or k.beam(F(C+m*3.2-.28, 5.6, .12), F(C+m*3.2+.28, 5.6, .12), .09, .06, IRON) for m in (-1, 1)]
    for w, h, e, c in ((3.3, 5.6, .3, R), (2.7, 5.2, .4, L), (2.2, 4.8, .5, R)): k.arch(F, C, .5, w, h, c, L, .1, e, 14, sill=False)
    k.box(F, C-.85, C+.85, .5, 3.4, 0, .55, (.34, .13, .10)); k.panel(F, C-.04, C+.04, .5, 3.4, .58, DARK); disc(k, F, C, 4.1, .62, .56, GOLD, 14); steps(k, F, C-2.2, C+2.2, 0, .5, 1.9, .5, STONE, 3); p = F(C, H+6.5, -.1); k.cross(p[0], p[2], p[1], 1.6, f.d, R)


# ---------------------------------------------------------------- Holy Trinity, Vörösvári út: white wedges under slate that lean towards each other, bells hang between them
def trinity(k):
    if TRINITY not in k.at: return
    f = frame(*FRONT[TRINITY]); f.y = k.ground(*f(8, 0, 2)[::2])-.1; W, S = (.87, .87, .85), (.29, .26, .25)
    for P, r in k.at[TRINITY]: k.blank(r); k.walls(P, r['y'], r['y']+r['h']-.02, W, .03); k.walls(P, r['y'], f.y+.7, (.62, .60, .56), .1)
    prism(k, f, [(9., 0), (9., 10.3), (-.3, 6.9), (-.3, 0)], -8.9, .06, W, S); prism(k, f, [(9.3, 10.1), (9.3, 10.55), (-.8, 6.85), (-.8, 6.4)], -9.2, .45, S, S)
    prism(k, f, [(13.7, 0), (13.7, 11.4), (14.1, 11.4), (17., 3.2), (17., 0)], -7.6, -2.74, W, S); prism(k, f, [(13.6, 11.35), (13.6, 11.7), (14.2, 11.75), (17.5, 2.9), (17.1, 2.8), (14., 11.35)], -7.9, -2.5, S, S)
    k.box(f, 9., 13.7, 5.6, 6., -7.6, -3.2, W, True); k.panel(Front(f(0, 0, -7.4)[::2], f.d, 0, f.y, f.o), 9., 13.7, 0, 10.2, 0, W); [k.beam(f(9., v, -4.4), f(13.7, v, -4.4), .16, .16, BROWN) for v in (8.4, 10.2)]
    for u, s, v in ((10.4, .8, 8.3), (12.3, .6, 8.3), (11.4, .5, 10.1)): p = f(u, v-1.5*s, -4.4); k.turned(p[0], p[2], p[1], [(.95*s, 0), (.7*s, .3*s), (.5*s, 1.*s), (.2*s, 1.4*s), (0, 1.5*s)], (.38, .30, .18), 12)
    G = Front(f(0, 0, -2.98)[::2], f.d, 0, f.y, f.o); k.panel(G, 10.2, 12.6, .3, 2.7, .1, (.34, .20, .12)); [k.panel(G, 10.2+j*.3, 10.2+j*.3+.04, .3, 2.7, .13, BROWN) for j in range(9)]; k.box(G, 9., 13.7, 2.9, 3.1, 0, 1.8, BROWN, True); k.box(G, 9.2, 13.5, 3.6, 5.5, .02, .16, (.30, .19, .12)); k.box(G, 9., 13.7, 0, .3, 0, 2.6, STONE)
    s = Front(f(0, 0, -2.74)[::2], f.d, 0, f.y, f.o); disc(k, s, 14.6, 7.8, .5, .04, (.80, .80, .78), 14); k.beam(s(14.6, 4.2, .08), s(14.6, 5.6, .08), .07, .06, IRON); k.beam(s(14.2, 5.1, .08), s(15., 5.1, .08), .07, .06, IRON); k.window(s, 14.9, 2., .6, .7, DARK, BROWN, .06, .04)
    k.box(f, 2.2, 5.6, 1.9, 4.8, .05, .16, (.42, .22, .12)); [k.box(f, u-.42, u+.42, 2.1, 4.1, .16, .2, c) or disc(k, f, u, 4.3, .24, .22, (.80, .63, .28), 12) for u, c in ((2.95, (.55, .30, .14)), (3.9, (.34, .20, .30)), (4.85, (.24, .34, .30)))]; k.beam(f(1.9, 5.4, .3), f(5.9, 5.4, .3), .12, .1, IRON); k.window(f, 7.6, 1.6, .9, .7, DARK, BROWN, .08, .1)
    N = max(k.at[TRINITY], key=lambda q: q[0].area); top = N[1]['y']+N[1]['h']; c = N[0].centroid; h = Front((c.x, c.y), f.d, 0, top, f.o); k.gable(h, 0, -.2, 8.4, 8.6, (.23, .23, .22), 0, 3.4, BROWN); [k.beam(h(u, 0, 3.5), h(u, 8.4*(1-abs(u)/4.2), 3.5), .12, .1, (.46, .31, .19)) for u in (-3., -2., -1., 0, 1., 2., 3.)]; [k.beam(h(-4.2*(1-v/8.6), v, 3.5), h(4.2*(1-v/8.6), v, 3.5), .12, .1, (.46, .31, .19)) for v in (1.5, 3.2, 4.9, 6.6)]
    k.saddle(h, -4.6, 4.6, -5., 3.9, -.3, 9., S, 'e'); p = h(0, 8.6, 3.5); k.cross(p[0], p[2], p[1], 2., f.d, IRON)


# ---------------------------------------------------------------- St Eusebius, Csillaghegy, 1987: four folded sheets of green copper over a square, two sides all glass
def ozseb(k):
    if OZSEB not in k.at: return
    P, r = k.one(OZSEB); k.blank(r); y = k.ground(*CENTRE)-.1; h0, h1, h2 = 1.5, 8.6, 15.7; A = HALF; B, W = (.33, .20, .13), (.83, .82, .78); at = lambda v, h: (CENTRE[0]+v[0], y+h, CENTRE[1]+v[1]); O = A+.7
    for j in range(4):
        n, m = AX[j], AX[(j+1) % 4]; q = [at((0, 0), h2), at(n*O, h1-.35), at((n+m)*O, h0-.6), at(m*O, h1-.35)]; k.quad(*q, PATINA); k.quad(*(tuple(np.array(p)-(0, .45, 0)) for p in q), B); c = [np.array(p) for p in q]
        for v in np.arange(1, 14)/14: k.beam(tuple(c[0]+(c[1]-c[0])*v+(0, .05, 0)), tuple(c[3]+(c[2]-c[3])*v+(0, .05, 0)), .09, .1, tuple(x*.88 for x in PATINA))
        k.beam(tuple(c[0]), tuple(c[1]), .4, .3, tuple(x*.8 for x in PATINA)); d = np.array((-n[1], n[0])); d = d if d @ m > 0 else -d; s = Front(CENTRE+n*A, d, 0, y, n); glass = j < 2; F = k.moved(s, -.9 if glass else -.3)
        roofline = lambda u: h1-(h1-h0)*abs(u)/A-.5; X = np.linspace(-A+.3, A-.3, 23)
        for a, b in zip(X, X[1:]): k.quad(F(a, 0, 0), F(b, 0, 0), F(b, roofline(b), 0), F(a, roofline(a), 0), (.10, .12, .14) if glass else W)
        for m2 in (-1, 1): k.beam(s(0, h1-.6, .5), s(m2*A*1.02, h0-.75, .5), .5, .95, B)
        if glass:
            [k.beam(F(u, 0, .08), F(u, roofline(u), .08), .1, .12, B) for u in X[1:-1]]; [k.beam(F(-w, v, .08), F(w, v, .08), .08, .12, B) for v in np.arange(1.2, h1-1, 1.2) for w in (A*(1-(v+.5-h0)/(h1-h0)) if v+.5 > h0 else A,)]
            prism(k, F, [(-2.1, 0), (-2.1, 2.9), (0, 4.6), (2.1, 2.9), (2.1, 0)], 0, 1.7, (.86, .85, .82)); prism(k, F, [(-1.35, 0), (-1.35, 2.5), (0, 3.6), (1.35, 2.5), (1.35, 0)], 1.6, 1.74, (.12, .10, .09)); k.beam(F(0, 0, 1.78), F(0, 3.5, 1.78), .08, .05, (.45, .40, .34)); g = min(k.ground(*F(u, 0, 5.)[::2]) for u in (-3, 3))-y; k.box(F, -A+1, A-1, -.8, .12, 0, 1.2, STONE); steps(k, F, -5., 5., min(g, -.1), .12, 4., 1.2, STONE, 3)
        else: [k.window(F, u, 1.4, .8, 2.6, GLASS, (.62, .60, .55), .08, .06) for u in (-6., -3., 3., 6.)]
    p = at((0, 0), h2-.1); k.turned(p[0], p[2], p[1], [(.5, 0), (.35, .4), (.4, .6), (0, .9)], B, 10); k.cross(p[0], p[2], p[1]+.7, 2.2, AX[1], IRON); q = CENTRE+AX[0]*22+AX[1]*8; v = k.ground(*q); k.beam((q[0], v, q[1]), (q[0], v+4.2, q[1]), .22, .22, B); k.beam((q[0]-1.2*AX[1][0], v+3.1, q[1]-1.2*AX[1][1]), (q[0]+1.2*AX[1][0], v+3.1, q[1]+1.2*AX[1][1]), .22, .22, B)
    L = Polygon([(536.9, -10603.2), (540.3, -10605.8), (538.2, -10608.5), (536.4, -10607.1), (537.2, -10605.9), (535.6, -10604.7)]); C = (.80, .79, .76); c = L.centroid; v = k.ground(c.x, c.y)-.4; k.slab(L, v, v+15.6, C); s = frame((540.3, -10605.8), (536.9, -10603.2)); s.y = v      # the bell tower of 2003: an angle of white concrete, cut off on a slant
    prism(k, s, [(0, 15.6), (0, 15.7), (s.L, 17.6), (s.L, 15.6)], -1.9, 0, C); k.beam(s(s.L*.5, 11.2, .1), s(s.L*.5, 14.2, .1), .16, .12, IRON); k.beam(s(s.L*.5-.75, 13.2, .1), s(s.L*.5+.75, 13.2, .1), .16, .12, IRON); [k.beam(s(.4, h, -3.6), s(2.6, h, -3.6), .12, .12, IRON) for h in np.arange(1.5, 10., 1.4)]; [k.turned(p[0], p[2], p[1], [(.55, 0), (.4, .2), (.3, .65), (.1, .85), (0, .9)], (.38, .30, .18), 10) for p in (s(1.6, 10.6, -2.6), s(1.6, 12.8, -2.6))]


# ---------------------------------------------------------------- the Reformed church of Csillaghegy, 1935: dark rough stone, a tower that leans inwards on all sides
def csillag(k):
    if CSREF not in k.at: return
    f = frame(*FRONT[CSREF]); Q = tall(k, CSREF); f.y = k.ground(*f(3.7, 0, 3)[::2])-.1; C, G = 3.7, (.60, .56, .49); n = 0
    for P, r in Q:
        k.blank(r); y, top = r['y'], r['y']+r['h']-f.y; k.walls(P, y, y+r['h']-.02, ROCK[0], .03); k.cornice(P, y+r['h']-.25, .25, .5, BROWN)
        for s in k.sides(P, f.y, 1.2):
            m = s(s.L/2, 0, .5); n += 1
            if any(q is not P and q.contains(Point(m[0], m[2])) for q, _ in Q): continue
            stones(k, s, 0, s.L, -.5, top-.3, .08, n); k.box(s, 0, s.L, 2.1, 2.35, 0, .22, ROCK[4])
            if s.L < 5: continue
            for u in ((s.L/2,) if s.L < 9 else (s.L*.27, s.L*.73)):      # three lights under a flat arch, plaster below
                v = top-3.3; k.arch(s, u, v, 3.3, 2.5, (.24, .27, .29), G, .22, .12, 12); k.panel(s, u-1.65, u+1.65, v-2., v-.1, .12, (.60, .57, .48)); [k.box(s, u+m*.58-.14, u+m*.58+.14, v-2., v+2.2, .08, .24, G) for m in (-1, 1)]; k.box(s, u-1.85, u+1.85, v-.2, v, .08, .34, G); k.window(s, u, .5, 2.2, 1.2, DARK, BROWN, .1, .12)
    H, a, b = 17.2, 3.55, 2.2; t = lambda y: a+(b-a)*min(max(y, 0)/H, 1)
    for j, s in enumerate(k.faces(f, C, 0, -1.7-a, 0)):
        rows = np.linspace(-.4, H, 36)
        for i, (p, q) in enumerate(zip(rows, rows[1:])):
            rng = np.random.default_rng(100*j+i); u = -t(p)
            while u < t(p)-.05: v = min(u+rng.uniform(.6, 1.4), t(p)); v = t(p) if t(p)-v < .3 else v; c = np.array(ROCK[rng.integers(6)])*rng.uniform(.88, 1.1); k.quad(s(u, p, t(p)), s(v, p, t(p)), s(v*t(q)/t(p), q, t(q)), s(u*t(q)/t(p), q, t(q)), tuple(c)); u = v
        E = lambda y: k.moved(s, t(y)-.02); [k.window(E(v), 0, v, .7, .75, (.24, .27, .30), G, .12, .1) for v in (9.2, 12.2)]; k.arch(E(14.6), 0, 14.4, 1.7, 1.5, DARK, G, .16, .12, 10); [k.window(E(6.), u, 5.6, .75, 1.3, (.24, .27, .30), G, .14, .14) for u in (-.55, .55) if s.o @ f.o > -.9]
        for m in (-1, 0, 1): k.box(s, m*(b-.45)-.5, m*(b-.45)+.5, H-.1, H+(.5 if m else .3), b-.55, b+.12, ROCK[4], True)
    p = f(C, H-.1, -1.7-a); k.turned(p[0], p[2], p[1], [(3., 0), (0, .3)], ROCK[4], 4, math.atan2(f.d[1], f.d[0])+math.pi/4); k.cross(p[0], p[2], p[1]+.2, 2.6, f.d, IRON)
    S = (.76, .73, .65); k.box(f, 0, 7.4, -.5, .5, -1.7, .1, STONE); steps(k, f, 1.6, 5.8, 0, .5, 1.6, .1, STONE, 3); k.box(f, 0, 7.4, 4., 4.7, -1.7, .15, S, True)
    for u in (.6, 6.8): stones(k, k.moved(f, .02), u-.6, u+.6, .5, 4., 0, int(u*10)); k.box(f, u-.58, u+.58, .5, 4., -1.7, 0, ROCK[0]); k.box(f, u-.8, u+.8, 3.8, 4.1, -1.7, .25, S, True)
    X = np.linspace(-2.7, 2.7, 13); z = lambda q: 4.7+1.15*math.cos(q/2.7*math.pi/2); [k.quad(f(C+a, 4.6, .12), f(C+b, 4.6, .12), f(C+b, z(b), .12), f(C+a, z(a), .12), S) or k.beam(f(C+a, z(a), -.75), f(C+b, z(b), -.75), 2., .22, S) for a, b in zip(X, X[1:])]; k.window(Front(f(0, 0, -1.45)[::2], f.d, 0, f.y, f.o), C, .5, 2.6, 3., (.14, .10, .08), BROWN, .2, .1)


# ---------------------------------------------------------------- the Reformed church of Békásmegyer, 2000: white walls, wide roofs of red tiles, a square tower with a wooden bell floor
def bekas(k):
    if BMREF not in k.at: return
    f = frame(*FRONT[BMREF]); Q = tall(k, BMREF); f.y = k.ground(*f(2.5, 0, 3)[::2])-.1; T = Q[0]; W, WD, TL = (.88, .87, .84), (.36, .20, .13), (.70, .36, .25); HT = T[1]['y']+T[1]['h']-f.y; rng = np.random.default_rng(47)
    for P, r in Q:
        k.blank(r); k.walls(P, r['y'], r['y']+r['h']-.02, W, .04); top = r['y']+r['h']-f.y
        if P is T[0]: continue
        if r['rh'] > 1: k.cornice(P, r['y']+r['h']-.3, .28, .75, WD)
        for s in k.sides(P, f.y, 2.6):
            m = s(s.L/2, 0, .5)
            if any(q is not P and q.contains(Point(m[0], m[2])) for q, _ in Q): continue
            if top > 7: [k.window(s, u, 2.2+rng.uniform(0, 1.6), .5, 2.4, GLASS, WD, .08, .08) for u in np.arange(1.2, s.L-.8, 2.6)]
            elif top > 5.5: [k.window(s, u, v, 1.1, 1.3, GLASS, WD, .1, .08) for u in np.arange(1.4, s.L-1, 3.1) for v in (1., 3.9)]
    for s in k.faces(f, 2.5, 0, -2.5, 2.54):
        for u in (-1.7, 1.7): k.window(s, u, HT-2.7, .42, 1.6, (.20, .14, .11), WD, .06, .08)
        for j, u in enumerate((-.95, -.1, .75)): k.window(s, u, 3.9+j*.55, .42, 1.5, (.20, .14, .11), WD, .06, .08); k.window(s, u*.75+.6, .9, .42, 1.7, (.20, .14, .11), WD, .06, .08)
        k.box(s, -3.3, 3.3, HT+1.45, HT+1.75, -.6, .95, WD); [k.box(s, u-.13, u+.13, HT-.1, HT+1.5, -.3, .05, WD, True) for u in (-2.4, -.95, .95, 2.4)]; [k.box(s, *sorted((m*2.4, m*.95)), HT+.25+j*.3, HT+.38+j*.3, -.12, .04, WD) for m in (-1, 1) for j in range(4)]
        [k.beam(s(m*1.0, HT+.9, 0), s(m*2.7, HT+1.6, .85), .16, .16, WD) for m in (-1, 1)]; g = Front(s(0, 0, .35)[::2], s.d, 0, s.y, s.o); k.gable(g, 0, HT+1.6, 2.5, 2.7, (.13, .10, .09), -1.6, 0, WD); k.saddle(g, -1.55, 1.55, -2.2, .25, HT+1.55, 3.05, TL, 'e')
    k.squared(f, 2.5, HT, -2.5, [(1.9, 0), (1.9, 1.6)], (.17, .15, .14)); k.squared(f, 2.5, HT+1.7, -2.5, [(3.55, 0), (2.55, .9), (.1, 5.2)], TL); p = f(2.5, HT+6.8, -2.5); k.beam(p, (p[0], p[1]+1.5, p[2]), .07, .07, IRON); [k.beam((p[0]-.42*math.cos(a)*f.d[0], p[1]+1.2-.42*math.sin(a), p[2]-.42*math.cos(a)*f.d[1]), (p[0]+.42*math.cos(a)*f.d[0], p[1]+1.2+.42*math.sin(a), p[2]+.42*math.cos(a)*f.d[1]), .06, .06, IRON) for a in np.arange(4)*math.pi/4]
    for u0, u1, e0, e1 in ((5.1, 12.7, -4., 2.9), (-6.8, -.1, -3.2, -.4)):      # canopies on wooden posts beside the tower
        k.quad(f(u0, 4.5, e0), f(u1, 4.5, e0), f(u1, 3., e1), f(u0, 3., e1), TL); k.quad(f(u0, 4.35, e0), f(u1, 4.35, e0), f(u1, 2.85, e1), f(u0, 2.85, e1), WD); k.beam(f(u0, 2.92, e1), f(u1, 2.92, e1), .16, .2, WD); [k.beam(f(u, 0, e1-.3), f(u, 2.95, e1-.3), .18, .18, WD) for u in np.linspace(u0+.3, u1-.3, 4)]
    s = Front(f(0, 0, -3.3)[::2], f.d, 0, f.y, f.o); k.window(s, -1.6, .1, 1.2, 2.2, (.40, .22, .13), WD, .1, .08); s = Front(f(0, 0, -4.1)[::2], f.d, 0, f.y, f.o); k.window(s, 7., .1, 2., 2.3, (.40, .22, .13), WD, .1, .12)
    N = max((q for q in Q if q is not T), key=lambda q: q[0].area); c = N[0].buffer(-5).centroid if N[0].buffer(-5).area else N[0].centroid; y = N[1]['y']+N[1]['h']+N[1]['rh']*.62; x, z = c.x, c.y; k.turned(x, z, y, [(2.6, 0), (2.5, .4), (0, 4.4)], (.66, .73, .76), 8); [k.beam((x+2.55*math.cos(a), y+.4, z+2.55*math.sin(a)), (x, y+4.4, z), .1, .1, TL) for a in np.arange(8)*math.pi/4]; k.spike(x, z, y+4.3, .9, WHITE, .16)      # lantern of glass over the hall


# ---------------------------------------------------------------- the Faluház on Flórián tér, 1970: 315 m of grey panels, in 2009 painted in green and blue
def faluhaz(k):
    if FALU not in k.at: return
    P, r = k.one(FALU); k.blank(r); top = r['y']+r['h']; G, D, BL, GR, LG = (.64, .65, .64), (.38, .40, .43), (.36, .41, .55), (.40, .56, .32), (.56, .68, .47); c = P.centroid; g = float(np.median([k.ground(*P.exterior.interpolate(v, True).coords[0]) for v in np.linspace(0, 1, 40)])); H = top-g; n = 11; sh = (H-3.8)/n; base = 3.8; pick = lambda a, b: ((a*2654435761+b*40503*7+a*b*97) >> 3) % 100
    for s in k.sides(P, g, 1.5):
        long = s.L > 20; m = max(round(s.L/3.15), 1); w = s.L/m; k.panel(s, 0, s.L, -3., H-.02, .04, G)
        if s.L < 6: continue
        k.panel(s, 0, s.L, -3., base, .07, D)
        for j in range(m):
            u = (j+.5)*w; long and k.panel(s, u-w*.42, u+w*.42, .1, base-.75, .1, (.15, .18, .20)); long and j % 2 == 0 and k.box(s, u-w/2-.15, u-w/2+.15, 0, base, 0, .3, (.55, .55, .54))
            for i in range(n):
                v = base+i*sh; q = pick(int(abs(s.a[0])*3)+j//2, i); mid = long and 1 <= i <= 6 and 3 < j < m-3
                if mid and q < 62: k.panel(s, u-w/2+.04, u+w/2-.04, v+.05, v+sh-.05, .06, GR if q < 26 else BL if q < 44 else LG)
                elif not long and i < 5: k.panel(s, u-w/2, u+w/2, v, v+sh, .06, D)
                k.panel(s, u-1.08, u+1.08, v+.85, v+2.4, .09, (.83, .83, .81)); k.panel(s, u-.98, u-.05, v+.95, v+2.3, .12, (.22, .27, .31)); k.panel(s, u+.05, u+.98, v+.95, v+2.3, .12, (.27, .32, .36) if q % 3 else (.52, .53, .52))
        [k.box(s, 0, s.L, base+i*sh-.03, base+i*sh+.03, 0, .1, (.52, .53, .52)) for i in range(n)]; k.box(s, 0, s.L, base-.6, base, 0, .75 if long else .2, D); k.box(s, 0, s.L, H-.1, H+.35, -.2, .12, (.55, .56, .56))
    q = np.array(P.minimum_rotated_rectangle.exterior.coords); e = max(((a, b) for a, b in zip(q, q[1:])), key=lambda t: np.hypot(*(t[1]-t[0]))); L = float(np.hypot(*(e[1]-e[0]))); d = (e[1]-e[0])/L; f = Front(c.coords[0], d, 0, top, (d[1], -d[0]))
    for v in np.linspace(-L/2+12, L/2-12, 13):
        x, _, z = f(v, 0, 0)
        if P.buffer(-4).contains(Point(x, z)): prism(k, f, [(v-3.2, 0), (v-3.2, .6), (v, 3.4), (v+3.2, .6), (v+3.2, 0)], -3., 3., (.50, .52, .53), (.36, .38, .40))


# ---------------------------------------------------------------- the Guckler lookout on Hármashatár-hegy, 2015: a round deck of concrete, on it a cage of pale beams with two floors
def guckler(k):
    if GUCKLER not in k.at: return
    P, r = k.one(GUCKLER); k.blank(r); c = P.centroid; x, z = c.x, c.y; y = r['y']+r['h']; a0 = .5; C, N = (.76, .75, .72), 10; k.walls(P, r['y'], y, C, .03); at = lambda a, R, h: (x+R*math.cos(a0+a), y+h, z+R*math.sin(a0+a))
    ring = lambda R, h0, h1, col, n: k.turned(x, z, y+h0, [(0, 0), (R, 0), (R, h1-h0), (0, h1-h0)], col, n, a0)
    ring(6.5, 0, .4, C, 20); rail = lambda R, h, n, gap=(): [k.beam(at(2*math.pi*j/n, R, h), at(2*math.pi*j/n, R, h+1.15), .05, .05, IRON) or [k.beam(at(2*math.pi*j/n, R, h+v), at(2*math.pi*(j+1)/n, R, h+v), .06 if v > 1 else .04, .05, IRON) for v in (.15, 1.15)] for j in range(n) if j not in gap]
    rail(6.35, .4, 60, (41, 42, 43)); M = [2*math.pi*j/4 for j in range(4)]; T = [math.pi/8+2*math.pi*j/8 for j in range(8)]; m, h, b = 5.05, 9.7, .4
    for j in range(8):
        a, q = T[j], T[(j+1) % 8]; k.beam(at(a, 4.75, h), at(q, 4.75, h), .26, .38, WOOD); k.beam(at(a, 4.7, b), at(q, 4.7, b), .2, .26, WOOD); k.beam(at(a, 4.6, h-.1), at(a, .5, h+.55), .16, .28, WOOD); k.beam(at(a, 1.75, .4), at(a, 1.75, h), .24, .24, WOOD)
        for w in sorted(M, key=lambda w: abs((w-a+math.pi) % (2*math.pi)-math.pi))[:2]: k.beam(at(w, 6.1, m), at(a, 4.75, h), .24, .3, WOOD); k.beam(at(w, 6.1, m), at(a, 4.75, b), .24, .3, WOOD)
    for j in range(8): a, q = math.pi*j/4, math.pi*(j+1)/4; R = lambda v: 6.1 if v % 2 == 0 else 4.75; k.beam(at(a, R(j), m-.1), at(q, R(j+1), m-.1), .24, .34, WOOD); k.beam(at(a, R(j)-.1, m-.2), at(a, 1.7, m-.2), .16, .3, WOOD)
    O = [at(math.pi*j/4, 6. if j % 2 == 0 else 4.7, 0) for j in range(8)]; k.slab(Polygon([(p[0], p[2]) for p in O]), y+m, y+m+.14, (.70, .58, .38)); k.turned(x, z, y+h+.15, [(5.1, 0), (5.1, .16), (0, .75)], (.68, .57, .38), 8, a0+math.pi/8)
    for j in range(8):
        p, q = O[j], O[(j+1) % 8]; [k.beam((p[0], y+m+v, p[2]), (q[0], y+m+v, q[2]), .06, .06, IRON) for v in (.65, 1.2)]; [k.beam((p[0]+(q[0]-p[0])*v, y+m+.1, p[2]+(q[2]-p[2])*v), (p[0]+(q[0]-p[0])*v, y+m+1.2, p[2]+(q[2]-p[2])*v), .04, .04, IRON) for v in np.arange(0, 1, .1)]
    for j in range(16): a = j*.36; k.beam(at(a, .5, .4+j*.3), at(a, 1.6, .4+j*.3), .34, .08, WOOD)      # winding stairs
    k.drum(x, z, y+.4, .18, .18, h, WOOD, 8); a = math.atan2(-6453.5+6461.2, -4219.5+4221.6); s = Front((x+math.cos(a)*6.4, z+math.sin(a)*6.4), (-math.sin(a), math.cos(a)), 0, y, (math.cos(a), math.sin(a))); g = k.ground(*s(0, 0, 4.4)[::2])-y; steps(k, s, -1., 1., g, .4, 4.4, 0, (.72, .60, .40), 14); [k.beam(s(u, 1.5, 0), s(u, g+1.1, 4.4), .06, .06, IRON) for u in (-1., 1.)]


# ---------------------------------------------------------------- the electricity headquarters on Szentendrei út, 2008: pale stone cut by long bands of windows, a glass floor on top
def power(k):
    Q = tall(k, POWER) if POWER in k.at else []
    if not Q: return
    L, GL, F2 = (.78, .73, .64), (.13, .19, .21), (.55, .55, .52); low = [q for q in Q if q[1]['h'] < 17.5] or Q; y = min(r['y'] for _, r in low); top = max(r['y']+r['h'] for _, r in low); U = shapely.union_all([q.buffer(.1) for q, _ in Q]).buffer(-.1); U = max(shapely.get_parts(U), key=lambda q: q.area); g = k.ground(U.centroid.x, U.centroid.y); H = top-g; rng = np.random.default_rng(12)
    for P, r in Q:
        k.blank(r)
        if r not in [q[1] for q in low]: k.walls(P, top-.1, r['y']+r['h'], (.20, .28, .31), .05); [k.panel(s, u-.05, u+.05, 0, r['y']+r['h']-top, .12, (.55, .58, .58)) for s in k.sides(P, top, 2.) for u in np.arange(0, s.L, 1.8)]; k.slab(P.buffer(.7, join_style='mitre'), r['y']+r['h']-.02, r['y']+r['h']+.25, (.52, .53, .52))
    k.walls(Polygon(U.exterior), y, top+.5, L, .05); fl = H/4
    for s in k.sides(Polygon(U.exterior), g, 4.):
        [k.panel(s, 0, s.L, v, v+.03, .07, tuple(c*.9 for c in L)) for v in np.arange(.6, H, .62)]
        for i in range(4):
            v = i*fl; u = 1.4
            while u < s.L-3.:
                e = min(u+rng.uniform(5., 16.), s.L-1.4); k.panel(s, u, e, v+(.3 if i == 0 else 1.15), v+fl-1.0, .09, GL); [k.panel(s, a, a+.07, v+(.3 if i == 0 else 1.15), v+fl-1.0, .12, F2) for a in np.arange(u, e, 1.5)]; k.box(s, u, e, v+fl-1.0, v+fl-.9, 0, .16, F2); u = e+rng.uniform(1.4, 3.6)
        if 12 < s.L < 60: k.box(s, s.L*.62, s.L*.62+3.6, H-5.2, H-.6, .06, .13, (.09, .12, .13)); [k.box(s, a, a+.35, H-5.5, H-.3, 0, .3, L) for a in (s.L*.62-.35, s.L*.62+3.6)]
