"""Margaret Island: water tower, open-air theatre, chapel of St Michael, ruins of the two monasteries, musical fountain, the music well at the north end, Grand Hotel, baths.
Called by build_data.py for the inner city, and for the one block that holds the music well: prepare() completes the map's tags, build() adds what outlines cannot give.
Mapped: all outlines, the water tower's 57 m, the ruins' walls with their heights (2-3 m), the theatre's and the stage's roofs. From free photographs (looked at only): the tower's eight legs, balcony, tank with its row of windows, curved green roof and lantern; the chapel's rubble
walls and tower on the gable; the well's red columns, copper dome, two curved stairs and Neptune; the fountain's raised inner basin and jets; the colours of the hotel and the pool halls. Guessed: all other sizes, the place of the Franciscan church's standing wall, the broken tops of the ruins, the seats."""
import json, math
import numpy as np, shapely
from shapely.geometry import LineString, Point, Polygon, box
from kit import Front, Kit, GLASS, DARK, PALE, STONE, WHITE, COPPER, GOLD, IRON
TOWER, THEATRE, CANOPY, STAGE, CHAPEL, WELL, GRAND, SPA, POOLS, PALATINUS = 135302046, 47427584, 1330598328, 813395900, 47428762, 204319255, 196947632, 1421698057, 48456825, 47427820
RUINS = {369238644, 369238737, 369239865, 369242362, 368712748}
PLAIN = {TOWER, THEATRE, CHAPEL, GRAND, POOLS, *RUINS}      # monuments.py leaves the fronts of these alone
CONVENT, FRIARS, FOUNTAIN = box(-345, -3560, -230, -3445), Polygon([(-642.2, -3107.5), (-596.8, -3104.0), (-598.1, -3086.9), (-593.2, -3086.5), (-595.3, -3058.9), (-645.7, -3062.8)]), (-766., -2369.7, 17.7)
RUBBLE, MORTAR = (.53, .49, .43), (.62, .57, .49)


def mine(x, z): return CONVENT.contains(Point(x, z))      # streets.py leaves the walls here to ruins()


def level(g):
    """the ground grid (12.5 m) is made flat under the great basin"""
    h = g['hgt']; r = shapely.distance(Point(FOUNTAIN[:2]), g['P2']); w = np.clip((46-r)/16, 0, 1); h[:] = h*(1-w)+9.1*w


seats, drum = [], []      # outlines of the theatre and the music well: drawn whole below, not as houses
def prepare(final):
    T = {TOWER: {'height': '5', 'roof:shape': 'flat', 'building': 'service', 'building:colour': '#cfc5ab', 'roof:colour': '#b9b09a'}, 
         CHAPEL: {'height': '11.2', 'roof:height': '4.9', 'roof:shape': 'gabled', 'building:colour': '#877d6d', 'roof:colour': '#6c665f'},
         GRAND: {'building': 'apartments', 'start_date': '1873', 'roof:height': '4.6', 'roof:shape': 'hipped', 'building:colour': '#d8c79c', 'roof:colour': '#4b5054'}, 47425748: {'start_date': '1979', 'building:colour': '#e2ded4'}, SPA: {'start_date': '1979', 'building:colour': '#e2ded4'},
         POOLS: {'building:colour': '#a45a42', 'roof:colour': '#8d8a84', 'building:levels': '3', 'height': '14', 'roof:shape': 'flat'}, PALATINUS: {'start_date': '1937', 'building:colour': '#e8e2d2', 'roof:colour': '#a29d92'}}
    seats[:] = [it['g'] for it in final if it['id'] == THEATRE]; drum[:] = [it['g'] for it in final if it['id'] == WELL]; final[:] = [it for it in final if it['id'] not in RUINS | {THEATRE, WELL}]
    for it in final:
        if it['id'] in T: it['t'] = {**it['t'], **T[it['id']]}


def clear(g): return shapely.union_all([*seats, CONVENT.buffer(-12), Point(FOUNTAIN[:2]).buffer(FOUNTAIN[2]+4), Point(-367.9, -3643.9).buffer(13)])      # no trees here


def build(g):
    k = Kit(g); n0 = len(k.sink.v)
    for part in (tower, theatre, chapel, pools, well, ruins, friars, fountain) if g['CORE'] else (well,): part(k)
    if len(k.sink.v) > n0: print('island: tris', (len(k.sink.v)-n0)//3)


def ring(x, z, y, R, n, rot=0.):      # the n flat sides of a round body, u = 0 in the middle of each
    for j in range(n): v = rot+2*math.pi*j/n; d = (math.cos(v), math.sin(v)); c = R*math.cos(math.pi/n); yield Front((x+d[0]*c, z+d[1]*c), (d[1], -d[0]), 2*R*math.sin(math.pi/n), y, d)


def tower(k):
    P, r = k.one(TOWER)
    if P is None: return
    CON, x, z, y = (.80, .76, .65), -367.9, -3643.9, r['y']; GREEN = (.40, .49, .44); k.blank(r); k.cornice(P, y+4.6, .5, .4, CON)
    for f in ring(x, z, y, math.sqrt(P.area/math.pi)*1.005, 16): k.arch(f, 0, .3, 1.7, 3.2, GLASS, CON, .2)
    k.turned(x, z, y+4, [(2.5, 0), (2.5, 22)], CON, 14)
    for j in range(8):
        v = 2*math.pi*j/8+math.pi/8; c, s = math.cos(v), math.sin(v); p = lambda R, h: (x+c*R, y+h, z+s*R); k.beam(p(6.1, 4.5), p(5.2, 24.4), 1.0, 1.0, CON); k.beam(p(2.3, 13), p(5.7, 13), .5, .7, CON); k.beam(p(2.3, 19.4), p(5.5, 19.4), .5, .7, CON); k.beam(p(5.2, 22.8), p(6.9, 25.8), .5, .6, CON)
    for h, R in ((13, 5.75), (19.4, 5.45)): k.turned(x, z, y+h-.35, [(R-.35, 0), (R+.1, 0), (R+.1, .7), (R-.35, .7), (R-.35, 0)], CON, 8, math.pi/8)
    for f in ring(x, z, y, 5.35, 8): k.arch(f, 0, 19.9, 2.6, 3.7, DARK, CON, .3, -.6, 10, sill=False)
    k.turned(x, z, y, [(5.6, 23.6), (5.6, 24.4), (7.2, 25.8), (7.2, 26.3), (5.3, 26.3), (5.3, 30.0), (6.8, 31.6), (6.8, 37.6), (7.4, 37.9), (7.4, 38.5), (6.9, 38.5)], CON, 24); k.turned(x, z, y+38.45, [(7.3, 0), (5.7, 1.2), (4.3, 3.2), (3.2, 5.6), (2.7, 6.4)], GREEN, 24)
    for f in ring(x, z, y, 7.05, 24): k.balustrade(f, -f.L/2, f.L/2, 26.3, 0, 1., CON, .45)
    for f in ring(x, z, y, 5.32, 16): k.arch(f, 0, 26.7, 1.25, 2.9, GLASS, CON, .18)
    for f in ring(x, z, y, 6.82, 24): k.window(f, 0, 33.4, 1.05, 2.5, GLASS, CON, .16); k.box(f, -f.L/2, -f.L/2+.3, 31.7, 37.6, 0, .16, CON)
    k.turned(x, z, y+44.6, [(3.1, 0), (3.1, .4), (2.4, .4), (2.4, 3.0), (3.0, 3.2), (3.0, 3.6)], CON, 16); [k.arch(f, 0, 45.4, .7, 1.6, GLASS, CON, .1, .05, 6) for f in ring(x, z, y, 2.42, 12)]; k.turned(x, z, y+48.15, [(2.95, 0), (2.2, 1.0), (1.2, 2.2), (.75, 3.4), (.95, 3.6), (.3, 4.4), (.12, 5.4), (.05, 8.9)], GREEN, 16)


def under(k, i, step, r=.14, col=IRON):      # posts under a free-standing roof
    P, b = k.one(i)
    if P is None: return
    Q = P.buffer(-.5); L = (Q if Q.geom_type == 'Polygon' else max(Q.geoms, key=lambda q: q.area)).exterior
    for t in np.arange(0, L.length, step): p = L.interpolate(t); h = k.ground(p.x, p.y); k.turned(p.x, p.y, h-.3, [(r, 0), (r, b['y']-h+.3)], col, 8)


def theatre(k):
    if not seats: return
    P = seats[0]; d = np.array((-368.+374., -3644.+3575.)); d /= np.hypot(*d); a = np.array((-374., -3575.)); y = k.ground(*(a+d*20)); n = (-d[1], d[0]); aisles = shapely.union_all([LineString([a-d*8, a+(d+np.array(n)*t)*90]).buffer(.7) for t in (-.42, -.14, .14, .42)])
    for j, s in enumerate(np.arange(19, 61, 1.3)):      # rows of seats, rising towards the tower
        R = Point(a).buffer(s+1.3, 24).difference(Point(a).buffer(s, 24)).intersection(P); h = .5+j*.17
        for Q in k.polys(R):
            if Q.area < 1: continue
            k.slab(Q, y-.3, y+h, (.62, .60, .56))
        for Q in k.polys(Point(a).buffer(s+.75, 24).difference(Point(a).buffer(s+.3, 24)).intersection(P).difference(aisles)):
            if Q.area > .4: k.slab(Q, y+h+.05, y+h+.5, (.30, .36, .30))
    S = k.one(STAGE)[0]
    if S is not None: b = k.one(STAGE)[1]; h = min(k.ground(p[0], p[1]) for p in S.exterior.coords); k.slab(S.buffer(-2.2), h-.4, h+1.2, (.50, .42, .34)); under(k, STAGE, 9., .2)
    under(k, CANOPY, 8.)


def chapel(k):
    P, r = k.one(CHAPEL)
    if P is None: return
    y, Y = r['y'], r['h']; k.blank(r); d = np.array((.8, -11.)); L = float(np.hypot(*d)); d /= L; f = Front((-267.55, -3704.6), d, L, y, (-1., -.07)); m = L/2; t = 2.1
    k.walls(P, y-1, y+Y, RUBBLE, .05); k.cornice(P, y+Y-.25, .3, .25, MORTAR); k.box(f, m-t, m+t, -1, 14.6, -2*t+.6, .6, RUBBLE, True)
    for h in (5.6, 10.4, 14.3): k.box(f, m-t-.12, m+t+.12, h, h+.35, -2*t+.5, .74, MORTAR, True)
    g = k.moved(f, .6); k.arch(g, m, 0, 1.7, 3.6, DARK, MORTAR, .4, .06, 12, pointed=True, sill=False); k.gable(g, m, 4.1, 3.2, 1.3, MORTAR, 0, .25); k.arch(g, m, 6.7, .5, 1.7, GLASS, MORTAR, .18)
    for q in k.faces(f, m, 0, -t+.6, t): [k.arch(q, u, 11.4, .75, 2.1, DARK, MORTAR, .16, .05, 8, sill=False) for u in (-.55, .55)]
    k.squared(f, m, 14.65, -t+.6, [(t+.25, 0), (t-.5, 1.0), (.5, 2.5), (.5, 2.9), (.02, 3.3)], MORTAR)
    for s in k.sides(P, y, 7):
        if abs(s.o[1]) > .9: [k.arch(s, s.L*(j+.5)/3, 2.7, .7, 2.6, GLASS, MORTAR, .16, pointed=True) for j in range(3)]
        for u in (.35, s.L-.35): k.box(s, u-.35, u+.35, -1, Y*.72, 0, .7, MORTAR, True)


def pools(k):
    """the brick hall of the Hajós Alfréd baths, with rounded corners and long rows of windows"""
    P, r = k.one(POOLS)
    if P is None: return
    y, Y, BRICK = r['y'], r['h'], (.60, .35, .26); k.blank(r); k.walls(P, y-1, y+Y+.9, BRICK, .05); k.cornice(P, y+Y+.6, .35, .18, STONE); st = Y/3
    for f in k.sides(P, y, 1.2):
        if f.L < 4: k.box(f, .12, f.L-.12, 1., Y-.8, 0, .12, PALE); [k.panel(f, .3, f.L-.3, st*j+1.1, st*j+st-.9, .15, GLASS) for j in range(3)]; continue
        n = max(round(f.L/3.3), 1)
        for j in range(3): [k.window(f, f.L*(i+.5)/n, st*j+1.3, 2.3, st-2.2, GLASS, PALE, .14) for i in range(n)]
        for j in (1, 2): k.box(f, 0, f.L, st*j-.12, st*j+.16, 0, .14, STONE, True)


def rubble(k, P, h, seed):      # a ruined wall: every bit of it broken off at another height
    x0, z0, x1, z1 = P.bounds; rnd = np.random.default_rng(seed)
    for i in range(int((x1-x0)//1.7)+1):
        for j in range(int((z1-z0)//1.7)+1):
            for q in k.polys(P.intersection(box(x0+i*1.7, z0+j*1.7, x0+i*1.7+1.7, z0+j*1.7+1.7))):
                if q.area < .06: continue
                c = q.representative_point(); y = k.ground(c.x, c.y); w = .5+.5*math.sin(c.x*.23+seed)*math.cos(c.y*.19); k.slab(q, y-.5, y+max(h*(.45+.45*w+.18*rnd.random()), .4), RUBBLE if rnd.random() < .7 else MORTAR)


def ruins(k):
    """the Dominican convent: every mapped wall as rubble, with its mapped height"""
    g = k.g; seen = set()
    for n in ('b', 'f'):
        for e in json.loads((g['SRC'].parent/'city'/'osm'/f'{n}.json').read_text())['elements']:
            t = e.get('tags') or {}
            if e['type'] != 'way' or 'ruins' not in t or e['id'] in seen or len(e.get('geometry') or []) < 2: continue
            q = [g['proj'](a['lat'], a['lon']) for a in e['geometry'] if a]
            if not mine(*q[0]): continue
            seen.add(e['id']); thin = LineString(q).buffer(.42, cap_style='flat', join_style='mitre'); P = Polygon(q).buffer(0) if q[0] == q[-1] and len(q) > 3 else thin
            if P.area < 1 or P.area > 400: P = thin
            rubble(k, P, float(t.get('height', 2))*(.7 if float(t.get('height', 2)) > 1 else 1), e['id'] % 97)


def friars(k):
    """what stands of the Franciscan church: a high wall with a tall pointed window, and a stair turret"""
    a, b = np.array(FRIARS.exterior.coords[0])+(2.5, 1.2), np.array(FRIARS.exterior.coords[1])+(-2.5, 1.2); d = (b-a)/np.hypot(*(b-a)); y = k.ground(*a); f = Front(a, d, float(np.hypot(*(b-a))), y, (d[1], -d[0])); q = [(0, 7.2), (2, 9.6), (4.5, 11.8), (7, 12.4), (9.5, 11.2), (11.5, 8.4), (13, 4.2), (17, 1.6), (22, .9), (30, 1.2), (39, .7)]; rnd = np.random.default_rng(1260); us = np.unique(np.concatenate([np.arange(0, 39, .7), [39]])); q = [(u, max(float(np.interp(u, *zip(*q)))+rnd.uniform(-.38, .3), .4)) for u in us]
    for (u0, h0), (u1, h1) in zip(q, q[1:]):
        for e in (0, -1.1): k.quad(f(u0, -.5, e), f(u1, -.5, e), f(u1, h1, e), f(u0, h0, e), RUBBLE)
        k.quad(f(u0, h0, 0), f(u1, h1, 0), f(u1, h1, -1.1), f(u0, h0, -1.1), MORTAR)
    k.quad(f(0, -.5, 0), f(0, -.5, -1.1), f(0, q[0][1], -1.1), f(0, q[0][1], 0), RUBBLE)
    for g in (f, Front(f(0, 0, -1.1)[::2], f.d, f.L, y, -f.o)): k.arch(g, 6., 4.4, 1.1, 5.6, DARK, MORTAR, .3, .05, 12, pointed=True)
    p = f(15.5, 0, 1.4); k.turned(p[0], p[2], y-.5, [(1.5, 0), (1.35, 2.2), (1.15, 4), (1.15, 10.6)], RUBBLE, 8); k.turned(p[0], p[2], y+10.1, [(1.2, 0), (1.2, 2.2), (.02, 2.7)], (.62, .36, .26), 8)
    for s in k.polys(FRIARS.boundary.buffer(.45).difference(LineString([a, b]).buffer(2.4))): rubble(k, s, .75, 1260)


def fountain(k):
    x, z, R = FOUNTAIN; y = k.ground(x, z)+.12; ST, W = (.80, .75, .66), (.90, .95, .97); C = Point(x, z)
    k.slab(C.buffer(R+.5, 24).difference(C.buffer(R-.45, 24)), y-.4, y+.55, ST); k.slab(C.buffer(R+1.2, 24).difference(C.buffer(R+.5, 24)), y-.4, y+.22, ST); g = k.g; g['BASINS'] = {len(g['lakes']), len(g['lakes'])+1}; g['lakes'].append(C.buffer(R-.4, 24).difference(C.buffer(8.9, 24))); g['lake_y'].append(y+.32); g['lakes'].append(C.buffer(8.6, 24)); g['lake_y'].append(y+1.02)
    k.slab(C.buffer(9.2, 24).difference(C.buffer(8.5, 24)), y-.4, y+1.15, ST); k.slab(C.buffer(9.8, 24).difference(C.buffer(9.2, 24)), y-.4, y+.7, ST); rnd = np.random.default_rng(9)
    for j in range(26): v, w = rnd.random()*2*math.pi, rnd.random(); k.turned(x+math.cos(v)*w*.55, z+math.sin(v)*w*.55, y+.9, [(.16, 0), (.13, 5+4*(1-w)*rnd.random()), (.05, 7+5.5*(1-w)*rnd.random()), (.01, 8+6*(1-w))], W, 5)
    for j in range(8):      # eight bows of water from the rim inwards, and low jets round the middle
        v = 2*math.pi*j/8; c, s = math.cos(v), math.sin(v); pts = [(8.2-6.4*t, 1.2+4.*4*t*(1-t)) for t in np.linspace(0, 1, 9)]; [k.beam((x+c*a, y+h, z+s*a), (x+c*b, y+i, z+s*b), .09, .09, W) for (a, h), (b, i) in zip(pts, pts[1:])]
    for j in range(24): v = 2*math.pi*j/24; k.turned(x+math.cos(v)*4.4, z+math.sin(v)*4.4, y+.9, [(.1, 0), (.07, 1.3), (.01, 2.2)], W, 5)


def well(k):
    if not drum: return
    P = drum[0]
    RED, GREEN, x, z = (.40, .29, .25), (.46, .55, .50), P.centroid.x, P.centroid.y; y, H = max(k.ground(*p[:2]) for p in P.exterior.coords), 2.7; R = math.sqrt(P.area/math.pi); k.slab(P, y-1, y+H, (.88, .83, .73)); k.turned(x, z, y+H-.05, [(R+.15, 0), (R+.15, .28), (0, .28)], RED, 24); k.turned(x, z, y-.3, [(R+.25, 0), (R+.25, .6), (R, .6)], RED, 24)
    for f in ring(x, z, y, R, 24): k.beam(f(-f.L/2, H+1.2, -.1), f(f.L/2, H+1.2, -.1), .06, .06, IRON); [k.beam(f(u, H+.25, -.1), f(u, H+1.2, -.1), .04, .04, IRON) for u in np.linspace(-f.L/2, f.L/2, 5)]
    for j in range(8): v = 2*math.pi*(j+.5)/8; k.turned(x+math.cos(v)*2.7, z+math.sin(v)*2.7, y+H+.25, [(.3, 0), (.3, .3), (.2, .35), (.17, 3.5), (.3, 3.7), (.3, 3.9)], RED, 10)
    k.turned(x, z, y+H+4.1, [(2.5, .4), (2.5, 0), (3.2, 0), (3.2, .5), (3.6, .7), (3.6, 1.1), (3.2, 1.3), (3.0, 1.9)], (.90, .86, .77), 24); k.turned(x, z, y+H+6., [(3.05*math.cos(t), 2.5*math.sin(t)) for t in np.linspace(0, 1.42, 9)]+[(.45, 2.5), (.45, 2.95), (0, 2.95)], GREEN, 24); p = y+H+8.95
    k.figure(x, z, p, 1.8, (0., 1.), (.20, .21, .20)); k.beam((x-.5, p, z+.1), (x-.5, p+2.1, z+.1), .05, .05, (.20, .21, .20)); [k.beam((x-.5, p+1.8, z+.1), (x-.5+q, p+2.3, z+.1), .04, .04, GOLD) for q in (-.2, 0, .2)]
    for s in (-1, 1):      # two stairs that curve down round the drum towards the south
        n = 16
        for j in range(n): v0, v1 = (math.pi/2+s*(1.35-1.15*q/n) for q in (j, j+1)); h = H*(1-(j+.5)/n)+.1; q = Polygon([(x+math.cos(v)*a, z+math.sin(v)*a) for v, a in ((v0, R), (v1, R), (v1, R+1.7), (v0, R+1.7))]).buffer(0); k.slab(q, y-1, y+h, RED); k.beam((x+math.cos(v0)*(R+1.6), y+h, z+math.sin(v0)*(R+1.6)), (x+math.cos(v0)*(R+1.6), y+h+1., z+math.sin(v0)*(R+1.6)), .05, .05, IRON)
