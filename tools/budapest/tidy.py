"""Repairs for things the map calls buildings but that must not be built as houses. Called by build_data.py.
Ships and pontoons on the Danube become hulls with decks; canopies get posts; upper parts with nothing under them are
brought down; a building drawn inside another one is dropped."""
import math
import numpy as np, shapely
from shapely.geometry import Point, LineString, Polygon
from shapely.ops import nearest_points
from shapely.strtree import STRtree
CANOPY = ('roof', 'carport')
WHITE, GLASS, DECK, STEEL = (.80, .81, .82), (.02, .06, .09), (.30, .27, .24), (.33, .34, .35)
HULLS = [(.05, .09, .17), (.72, .73, .74), (.27, .05, .045), (.06, .11, .09), (.06, .065, .07)]
ships = []


def afloat(it, river):
    t = it['t']
    if t.get('building') in ('ship', 'houseboat', 'boat') or river.contains(it['g'].centroid) and it['g'].intersection(river).area > .5*it['g'].area: ships.append(it); return True
    return False


def after(rec, kept, ground, final):
    """Once every wall and roof height is known."""
    P = [k['g'] for k in kept]; T = STRtree(P); lo = np.array([b['y'] for b in rec]); top = lo+np.array([b['h'] for b in rec]); gone = set(); down = 0
    for i, b in enumerate(rec):
        if b['m'] and b['t'] not in CANOPY and kept[i]['t'].get('building:part') != 'roof':
            low = min(ground(*p) for p in P[i].exterior.coords); under = low; ok = False
            for k in T.query(P[i], predicate='dwithin', distance=.5):
                if k == i or lo[k] > lo[i]-.5: continue
                if P[k].intersection(P[i]).area > .08*P[i].area: under = max(under, min(top[k], lo[i])); ok |= top[k] >= lo[i]-1
                elif top[k] > lo[i]: ok = True      # hangs on its neighbour, such as a bridge between two houses
            if not ok and lo[i]-under > .5: b['h'] = round(float(b['h']+lo[i]-under), 2); b['y'] = round(float(under), 2); b['m'] = bool(under > low+1); down += 1
        if not b['part'] and not b['m']:
            for k in T.query(P[i], predicate='intersects'):
                if k == i or k in gone or rec[k]['part'] or rec[k]['m'] or P[k].area > P[i].area or (P[k].area == P[i].area and k < i): continue
                if P[k].intersection(P[i]).area > .85*P[k].area and top[k]+rec[k]['rh'] <= top[i]+max(rec[i]['rh'], .3): gone.add(k)
    for k in sorted(gone, reverse=True): del rec[k]; del kept[k]
    print('hanging parts brought down', down, 'buildings inside another dropped', len(gone))
    print('walls with windows over a low neighbour', open_walls(rec, [k['g'] for k in kept], [k['t'] for k in kept]))


BLIND = {'church', 'cathedral', 'basilica', 'chapel', 'water_tower', 'tower', 'chimney', 'silo', 'cooling_tower', 'storage_tank', 'construction', 'roof', 'industrial', 'warehouse'}
def open_walls(rec, polys, kinds):
    """a wall is a blank firewall only if the house beside it reaches near its top; a tower beside a low shop or on its own wide foot has windows there. Old tenements keep their bare firewalls.
    polys: outline of each record, kinds: its map tags"""
    T = STRtree(polys); n = 0
    for i, b in enumerate(rec):
        if b['m'] or b['h'] < 14 or b['s'] == 1 or 0 < (b['yr'] or 0) < 1945 or kinds[i].get('of') == 'church' or b['t'] in BLIND or 2 not in b['e'][0]: continue
        q = np.reshape(b['r'][0], (-1, 2)); top = b['y']+b['h']; ro = b['e'][0]
        for j, (p0, p1) in enumerate(zip(q, np.roll(q, -1, 0))):
            L = float(np.hypot(*(p1-p0)))
            if ro[j] != 2 or L < 3: continue
            m = (p0+p1)/2+np.array([p1[1]-p0[1], p0[0]-p1[0]])/L*.6; near = [k for k in T.query(Point(m), predicate='dwithin', distance=.15) if k != i]
            if near and top-max(rec[k]['y']+rec[k]['h']+rec[k]['rh'] for k in near) > max(8, .45*b['h']): ro[j] = 1; n += 1
    return n


def build(g):
    beam, props, ground, cdt, river, rec, kept = (g[k] for k in ('beam', 'props', 'ground', 'cdt', 'river', 'rec', 'kept')); V = lambda x, y, z: (float(x), float(y), float(z))
    # ---- posts under free-standing canopies
    roads = [(LineString(np.reshape(r['p'], (-1, 2))), 2. if r['k'] == 'tram' else r['w']/2+.2) for r in g['roads'] if r['k'] in ('main', 'minor', 'tram')]; rt = STRtree([l.buffer(w) for l, w in roads]); bt = STRtree(g['G']); n = 0
    for b, k in zip(rec, kept):
        if not b['m'] or (b['t'] not in CANOPY and k['t'].get('building:part') != 'roof'): continue
        P = k['g']; q = P.buffer(-min(.3, math.sqrt(P.area)*.1), join_style='mitre'); q = max(getattr(q, 'geoms', [q]), key=lambda p: p.area)
        if q.is_empty: continue
        ring = q.simplify(.4).exterior; cc = list(shapely.segmentize(ring, 7).coords)[:-1]
        for x, z in cc:
            pt = Point(x, z); y = ground(x, z)
            if not 1.5 < b['y']-y < 14 or len(rt.query(pt, predicate='within')) or sum(1 for m in bt.query(pt, predicate='within') if not g['G'][m].equals(P)): continue
            beam(V(x, y-.3, z), V(x, b['y']+.05, z), .16, .16, STEEL, (0, 0, 1)); n += 1
    print('canopy posts', n)
    # ---- ships
    def wall(ring, y0, y1, col, s0=1., s1=1., c=None):
        cc = list(shapely.segmentize(ring, 5).coords); f = lambda p, s: p if c is None else (c[0]+(p[0]-c[0])*s, c[1]+(p[1]-c[1])*s)
        for a, b in zip(cc, cc[1:]): a0, b0, a1, b1 = f(a, s0), f(b, s0), f(a, s1), f(b, s1); props.quad(V(a0[0], y0, a0[1]), V(b0[0], y0, b0[1]), V(b1[0], y1, b1[1]), V(a1[0], y1, a1[1]), col)
    def floor(p, y, col):
        for t in cdt(p): props.tri(*[V(a, y, b) for a, b in t], col)
    big = lambda p: max(getattr(p, 'geoms', [p]), key=lambda k: k.area) if not p.is_empty else None
    def gangway(P, free):      # to the quay
        a, b = nearest_points(P, river.boundary)
        if a.distance(b) < 60 and a.distance(b) > .5: u = np.array([b.x-a.x, b.y-a.y]); u /= np.hypot(*u); beam(V(a.x-u[0]*.6, free+.15, a.y-u[1]*.6), V(b.x+u[0]*1.2, ground(b.x+u[0]*1.2, b.y+u[1]*1.2)+.7, b.y+u[1]*1.2), 1.6, .18, STEEL)
    for i, s in enumerate(ships):
        P = shapely.geometry.polygon.orient(s['g'].simplify(.3), 1); P = Polygon(P.exterior); c = P.centroid.coords[0]; R = np.array(P.minimum_rotated_rectangle.exterior.coords); e = R[1]-R[0], R[2]-R[1]; d = max(e, key=lambda v: np.hypot(*v)); L = np.hypot(*d); W = min(np.hypot(*v) for v in e); d = d/L; nn = np.array([-d[1], d[0]]); C = R[:4].mean(0)
        if s['id'] == 25366511: gangway(P, 2.3); continue      # the Kossuth: its own model (landmarks.py)
        name = s['t'].get('name', ''); vessel = s['t'].get('building') in ('ship', 'boat') or 'haj' in name.lower(); hull = HULLS[s['id'] % len(HULLS)]; free = 2.3 if vessel else 1.1
        wall(P.exterior, -1.5, .35, (.20, .045, .035) if vessel else (.10, .10, .10), .93, .97, c); wall(P.exterior, .35, free, hull if vessel else (.22, .20, .18), .97, 1., c); wall(P.exterior, free, free+.18, WHITE); floor(P, free, DECK)
        def span(a, b, m):      # deckhouse between a and b (parts of the length), m metres in from the side
            q = [C+d*L*(a-.5)-nn*W, C+d*L*(b-.5)-nn*W, C+d*L*(b-.5)+nn*W, C+d*L*(a-.5)+nn*W]; return big(P.buffer(-m).intersection(Polygon(q)))
        cargo = s['t'].get('ship:type') == 'cargo_ship'; tiers = [(.10, .86, 1.0), (.24, .66, 1.9)] if vessel and L > 34 else [(.10, .86, 1.0)]
        if cargo: tiers = [(.08, .78, 1.3), (.08, .22, 2.0)]
        y = free
        for a, b, m in tiers:
            q = span(a, b, min(m, W*.2))
            if q is None or q.area < 12: continue
            wall(q.exterior, y, y+.8, WHITE); wall(q.exterior, y+.8, y+2.0, GLASS); wall(q.exterior, y+2.0, y+2.6, WHITE)
            cc = list(shapely.segmentize(q.exterior, 2.6).coords)
            for p in cc[:-1]: beam(V(p[0], y+.8, p[1]), V(p[0], y+2.0, p[1]), .16, .16, WHITE, (0, 0, 1))
            lid = big(q.buffer(.45, join_style='mitre')); wall(lid.exterior, y+2.6, y+2.78, WHITE); floor(lid, y+2.6, WHITE); floor(lid, y+2.78, (.62, .63, .63)); y += 2.78
        for a, b in zip(*(lambda r: (r, r[1:]))(list(shapely.segmentize(P.buffer(-.15).exterior, 3).coords))):      # railing
            for h in (.55, 1.05): beam(V(a[0], free+h, a[1]), V(b[0], free+h, b[1]), .045, .045, WHITE)
            beam(V(a[0], free, a[1]), V(a[0], free+1.05, a[1]), .05, .05, WHITE, (0, 0, 1))
        if vessel:      # wheelhouse, funnel, mast
            p = C+d*L*(-.35 if cargo else .08)      # on the uppermost deckhouse
            beam(V(*(p[0]-d[0]*1.6, y+1.15, p[1]-d[1]*1.6)), V(p[0]+d[0]*1.6, y+1.15, p[1]+d[1]*1.6), min(W*.42, 4.2), 2.3, WHITE); beam(V(p[0]-d[0]*1.66, y+1.45, p[1]-d[1]*1.66), V(p[0]+d[0]*1.66, y+1.45, p[1]+d[1]*1.66), min(W*.42, 4.2)+.1, .8, GLASS); beam(V(p[0], y+2.2, p[1]), V(p[0], y+6.2, p[1]), .12, .12, STEEL, (0, 0, 1))
            p = C-d*L*.16; g['drum'](p[0], p[1], y, .85, .75, 2.6, hull, 14); g['drum'](p[0], p[1], y+2.6, .78, .75, .5, (.04, .04, .04), 14)
        gangway(P, free)
    print('ships and pontoons', len(ships))
