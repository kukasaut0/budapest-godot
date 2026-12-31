"""What the map holds only a few dozen or hundred of: lamps of the airfields, outdoor lifts, mouths of caves, gantries over tracks and in substations, aircraft on display, rides cut through the woods.
Mapped (g.json, mapdata.py): every place, the kind of an airfield lamp, the outline of a gantry, the name of an aircraft. Guessed: which way a lift, a cave or an aircraft faces, heights
of gantries (7.6 m over tracks, 10 m in substations), the paint of the aircraft, whether a lift is glazed, width of the rides (5 m). Lifts inside houses and beside stairs of the metro are left out."""
import json, math
import numpy as np, shapely
from shapely.geometry import LineString, Point, Polygon
from shapely.strtree import STRtree
KINDS = ['avl_w', 'avl_b', 'avl_y', 'avl_r', 'liftout', 'liftout2', 'cave']
LAMP = dict(txe='avl_b', als='avl_w', rwe='avl_w', rgl='avl_y')
GREY, STEEL, TYRE, GLASS = (.55, .57, .57), (.62, .65, .67), (.13, .13, .14), (.10, .14, .17)
PLANES = {'MiG–21': 'mig21', 'MiG-21': 'mig21', 'MiG–23': 'mig23', 'L–39': 'l39', 'Mi-24': 'mi24', 'Mi–8': 'mi8'}


def mine(t): return t.get('aeroway') == 'navigationaid' or t.get('highway') == 'elevator' or t.get('natural') == 'cave_entrance' or t.get('historic') == 'aircraft' or t.get('man_made') == 'cutline' or t.get('power') in ('catenary_portal', 'portal') or t.get('natural') == 'shrub'      # shrubs: gardens.py
def place(s, p, shape, t, build_t):
    """single models, called by extras.py"""
    x, z = p.x, p.y; g = s.g; h = int(abs(x)*131+abs(z)*37)
    if t.get('aeroway') == 'navigationaid':
        k = LAMP.get(t.get('navigationaid')) or (('avl_r', 'avl_w')[h % 2] if t.get('navigationaid') == 'papi' else None)
        if k: s.put.append((k, x, z, 0., None)); s.n['airfield lamps'] += 1
    elif t.get('highway') == 'elevator':
        if t.get('indoor') in ('yes', 'room') or t.get('room') == 'elevator' or len(build_t.query(p, predicate='dwithin', distance=.9)): return
        if any(abs(q[0]-x) < 3 and abs(q[1]-z) < 3 for q in g['SUBWAYS'].J['lifts']): return      # details.py
        if s.lift_near is None:
            f = [q for q in json.loads((s.source/'m.json').read_text())['elements'] if q['type'] == 'node' and q['tags'].get('railway') == 'subway_entrance'] if (s.source/'m.json').exists() else []; s.lift_near = STRtree([Point(g['proj'](q['lat'], q['lon'])) for q in f] or [Point(0, 9e9)])
        if len(s.lift_near.query(p, predicate='dwithin', distance=60)): return
        top = max((float(v) for v in str(t.get('level', '0')).replace(',', ';').split(';') if v.strip().lstrip('-').replace('.', '', 1).isdigit()), default=0.); j = s.wt.query_nearest(p, max_distance=12, all_matches=False); yaw = 0.
        if len(j): l = s.ways[j[0]][0]; q = l.interpolate(l.project(p)); yaw = math.atan2(q.x-x, q.y-z) if q.distance(p) > .3 else 0.
        for i in s.wt.query(p, predicate='dwithin', distance=8):      # mapped on the edge of a street: beside it
            l, w = s.ways[i][:2]; q = l.interpolate(l.project(p)); d = q.distance(p)
            if d < w/2+1.5: u = ((x-q.x)/d, (z-q.y)/d) if d > .2 else (math.cos(yaw), -math.sin(yaw)); x, z = q.x+u[0]*(w/2+1.5), q.y+u[1]*(w/2+1.5)
        if len(build_t.query(Point(x, z), predicate='dwithin', distance=.9)) or len(s.tt.query(Point(x, z), predicate='dwithin', distance=2.6)): return
        s.put.append(('liftout2' if top >= 1 else 'liftout', x, z, yaw, None)); s.n['lifts'] += 1
    elif t.get('natural') == 'cave_entrance':
        if len(build_t.query(p, predicate='dwithin', distance=1.5)) or any(l.dwithin(p, 1.) for l in g['lakes']): return
        G = g['ground']; d = np.array([G(x-4, z)-G(x+4, z), G(x, z-4)-G(x, z+4)]); n = float(np.hypot(*d))
        if n < .9: s.n['caves on level ground left out'] += 1; return      # a shaft or a mapping in a cellar
        s.put.append(('cave', x, z, math.atan2(*d), None, .85+(h % 5)*.12)); s.n['caves'] += 1


def rides(g):
    """strips without trees"""
    from smallways import extra
    L = [LineString(g['ln'](e['geometry'])) for e in extra(g, 'g') if e['type'] == 'way' and e['tags'].get('man_made') == 'cutline' and len(e['geometry']) > 1]; L = [l for l in L if l.intersects(g['WORLD'])]
    return shapely.union_all([l.buffer(2.5, cap_style='flat', quad_segs=2) for l in L]) if L else Polygon()


# ---------------------------------------------------------------- geometry
def bar(k, a, b, w, h, col):
    """a box from a to b, w wide and h high"""
    a, b = np.array(a, float), np.array(b, float); d = b-a; d /= max(np.linalg.norm(d), 1e-9); u = np.cross(d, (0, 1, 0)) if abs(d[1]) < .95 else np.array([1., 0, 0]); u /= np.linalg.norm(u); v = np.cross(u, d); c = [(u*x*w+v*y*h)/2 for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    for i in range(4): j = (i+1) % 4; k.quad(*[tuple(map(float, q)) for q in (a+c[i], a+c[j], b+c[j], b+c[i])], col)
    for e in (a, b): k.quad(*[tuple(map(float, e+q)) for q in c], col)
def gantry(k, ground, p, q, H, col):
    """two lattice masts and a truss"""
    p, q = np.array(p, float), np.array(q, float); L = float(np.hypot(*(q-p))); d = (q-p)/L; y = max(ground(*(p+(q-p)*v)) for v in (0, .25, .5, .75, 1))+H; at = lambda u, h: (*(p+d*u),)[:1]+(h,)+(*(p+d*u),)[1:]
    for u in (0, L):
        g0 = ground(*(p+d*u))-.4
        for o in (-.22, .22): bar(k, at(u+o, g0), at(u+o, y+.1), .10, .10, col)
        n = max(int((y-g0)/.9), 2)
        for i in range(n): a, b = g0+(y-g0)*i/n, g0+(y-g0)*(i+1)/n; s = 1 if i % 2 else -1; bar(k, at(u-.22*s, a), at(u+.22*s, b), .05, .05, col)
    for h in (y, y-.6): bar(k, at(-.3, h), at(L+.3, h), .12, .12, col)
    n = max(int(L/.9), 2)
    for i in range(n): s = i % 2; bar(k, at(L*i/n, y-.6*s), at(L*(i+1)/n, y-.6*(1-s)), .06, .06, col)
def body(k, P, R, col, n=12, belly=None, glass=()):
    """a round hull: R = [(along, radius, height of the middle)]"""
    for i, ((s0, r0, h0), (s1, r1, h1)) in enumerate(zip(R, R[1:])):
        for j in range(n):
            a, b = math.tau*j/n, math.tau*(j+1)/n; m = (a+b)/2; c = GLASS if i in glass and math.cos(m) > .25 else belly if belly and math.cos(m) < -.5 else col
            k.quad(P(s0, r0*math.sin(a), h0+r0*math.cos(a)), P(s0, r0*math.sin(b), h0+r0*math.cos(b)), P(s1, r1*math.sin(b), h1+r1*math.cos(b)), P(s1, r1*math.sin(a), h1+r1*math.cos(a)), c)
def slab(k, P, pts, t, col):
    """a flat piece: pts = [(along, across, height)], t thick"""
    up = [P(s, a, h+t/2) for s, a, h in pts]; lo = [P(s, a, h-t/2) for s, a, h in pts]
    for i in range(1, len(pts)-1): k.tri(up[0], up[i], up[i+1], col); k.tri(lo[0], lo[i+1], lo[i], col)
    for i in range(len(pts)): j = (i+1) % len(pts); k.quad(up[i], up[j], lo[j], lo[i], col)
def jet(k, P, kind, col, belly):
    L, r, hc, wing, tail, fin = dict(mig21=(14.5, .62, 1.75, ((.40, .4, 0), (.76, 3.55, -.15), (.82, 3.55, -.15), (.80, .4, 0)), 1.9, 2.5), mig23=(16.7, .78, 1.95, ((.36, .6, .3), (.62, 5.2, .1), (.67, 5.2, .1), (.62, .6, .3)), 2.7, 2.6), l39=(12.1, .56, 1.5, ((.38, .4, -.3), (.44, 4.7, -.1), (.53, 4.7, -.1), (.60, .4, -.3)), 2.1, 2.2))[kind]
    snout = [(0, .42*r/.62, hc), (.02, .72*r, hc), (.14, .92*r, hc)] if kind == 'mig21' else [(0, .03, hc-.15), (.06, .35*r, hc-.1), (.16, .8*r, hc)]
    body(k, P, [(s*L, q, h) for s, q, h in snout+[(.30, r, hc), (.72, r, hc), (.94, .74*r, hc+.02), (1., .62*r, hc+.02)]], col, belly=belly); body(k, P, [(.965*L, .60*r, hc), (.97*L, .05, hc)], TYRE)
    if kind == 'mig21': body(k, P, [(-.035*L, .02, hc), (.03*L, .30, hc)], (.30, .42, .30))
    cab = .30 if kind == 'l39' else .24; body(k, P, [((cab-.10)*L, .06, hc+r*.8), ((cab-.05)*L, .36, hc+r*.85), ((cab+.03)*L, .38, hc+r*.9), ((cab+.14)*L, .10, hc+r*.9)], GLASS, 10)
    for s in (-1, 1):
        slab(k, P, [(a*L, s*b, hc+h) for a, b, h in wing], .10, col); slab(k, P, [(.84*L, s*.4, hc+.1), (.955*L, s*tail, hc+.05), (.995*L, s*tail, hc+.05), (.97*L, s*.4, hc+.1)], .07, col); y = P(0, 0, 0)[1]
        bar(k, P(.58*L, s*1.35, .3), P(.55*L, s*.8, hc-.3), .10, .10, STEEL); bar(k, P(.58*L-.32, s*1.35, .33), P(.58*L+.32, s*1.35, .33), .20, .62, TYRE)
        if kind == 'mig23': bar(k, P(.22*L, s*.95, hc), P(.55*L, s*.95, hc), .55, .95, col)
    bar(k, P(.20*L, 0, .3), P(.21*L, 0, hc-.4), .10, .10, STEEL); bar(k, P(.20*L-.25, 0, .27), P(.20*L+.25, 0, .27), .16, .5, TYRE); f = [(.70*L, hc+r*.8), (.90*L, hc+r+fin), (1.02*L, hc+r+fin), (.985*L, hc+r*.6)]
    for o in (-.04, .04): k.quad(*[P(a, o, h) for a, h in f], col)
    k.quad(P(.75*L, .06, hc+r+.62), P(.815*L, .06, hc+r+.62), P(.815*L, .06, hc+r+1.25), P(.75*L+.3, .06, hc+r+1.25), (.60, .10, .08)) if kind != 'l39' else None
def heli(k, P, kind, col, belly):
    L, r, hc, R, H = dict(mi8=(18.2, 1.22, 1.95, 10.6, 4.55), mi24=(17.5, .98, 2.0, 8.6, 4.15))[kind]
    body(k, P, [(0, .25*r, hc-.35), (.03*L, .75*r, hc-.15), (.09*L, r, hc), (.42*L, r, hc), (.56*L, .55*r, hc+.45), (.62*L, .32*r, hc+.65), (.93*L, .20*r, hc+.95), (.97*L, .16*r, hc+1.)], col, belly=belly, glass=(0, 1)); body(k, P, [(.12*L, .15, hc+r+.25), (.17*L, .55, hc+r+.28), (.38*L, .62, hc+r+.30), (.47*L, .15, hc+r+.2)], col, 10)
    if kind == 'mi24': body(k, P, [(.02*L, .1, hc+.55), (.06*L, .45, hc+.65), (.12*L, .30, hc+.8), (.15*L, .52, hc+1.05), (.22*L, .15, hc+1.1)], GLASS, 10); [slab(k, P, [(.36*L, s*.8, hc+.1), (.38*L, s*3.2, hc-.55), (.44*L, s*3.2, hc-.55), (.45*L, s*.8, hc+.1)], .16, col) for s in (-1, 1)]
    else:
        for s in (-1, 1):
            for j in range(5): a = .13*L+j*1.05; k.quad(*[P(a+u, s*(r+.015), hc+.25+v) for u, v in ((0, 0), (.5, 0), (.5, .5), (0, .5))], GLASS)
    c = .28*L; bar(k, P(c, 0, hc+r+.3), P(c, 0, H), .30, .30, STEEL)
    for j in range(5):
        a = math.tau*j/5+.3; e = lambda q, o, dr: P(c+q*math.cos(a)-o*math.sin(a), q*math.sin(a)+o*math.cos(a), H-dr)
        k.quad(e(.3, -.05, 0), e(R*.55, -.22, .12), e(R*.55, .22, .12), e(.3, .05, 0), (.22, .23, .22)); k.quad(e(R*.55, -.22, .12), e(R, -.22, .65), e(R, .22, .65), e(R*.55, .22, .12), (.22, .23, .22))
    f = [(.90*L, hc+.95), (.97*L, hc+2.7), (1.01*L, hc+2.7), (.985*L, hc+1.)]
    for o in (-.06, .06): k.quad(*[P(a, o, h) for a, h in f], col)
    for j in range(3): a = math.tau*j/3; k.quad(P(.99*L, .22, hc+2.6), P(.99*L+1.7*math.cos(a), .22, hc+2.6+1.7*math.sin(a)), P(.99*L+1.7*math.cos(a+.16), .22, hc+2.6+1.7*math.sin(a+.16)), P(.99*L+.1, .22, hc+2.6), (.22, .23, .22))
    for s in (-1, 1): bar(k, P(.42*L, s*1.9, .4), P(.40*L, s*.8, hc-.4), .12, .12, STEEL); bar(k, P(.42*L-.4, s*1.9, .42), P(.42*L+.4, s*1.9, .42), .26, .82, TYRE)
    bar(k, P(.10*L, 0, .3), P(.10*L, 0, hc-.8), .12, .12, STEEL); bar(k, P(.10*L-.28, 0, .3), P(.10*L+.28, 0, .3), .30, .58, TYRE)


STANDS = []      # bandstands that the map holds as plain houses
def stands(final):
    keep = []
    for it in final: (STANDS if it['t'].get('leisure') == 'bandstand' and it['t'].get('building') == 'yes' and 'name' not in it['t'] and 15 < it['g'].area < 160 and not it['part'] else keep).append(it)
    final[:] = keep
def bandstands(g):
    """three steps, six or more white posts with braces, a wide roof and a small one above it: after a photograph of the one on Pestujhelyi ter"""
    from kit import Kit
    k = Kit(g); WOOD, PAVE, TIN = (.86, .86, .83), (.46, .44, .42), (.52, .54, .55)
    for it in STANDS:
        P = shapely.geometry.polygon.orient(it['g'], 1); c = P.centroid
        if not g['WORLD'].contains(c): continue
        y = max(g['ground'](*q) for q in P.exterior.coords); x, z = c.x, c.y; R = math.sqrt(P.area/math.pi); C = np.array(P.simplify(.4).exterior.coords)[:-1]; m = len(C) if 5 <= len(C) <= 10 else 6; a0 = math.atan2(C[0][1]-z, C[0][0]-x); n = m
        for j in range(3): k.turned(x, z, y, [(R*(1.08-.09*j), -.5 if j == 0 else .16*j), (R*(1.08-.09*j), .16*(j+1)), (R*(.99-.09*j) if j < 2 else .01, .16*(j+1))], PAVE, n, a0)
        f = y+.48; r = R*.80; H = 2.75; at = lambda i, q, h: (x+q*math.cos(a0+2*math.pi*i/n), f+h, z+q*math.sin(a0+2*math.pi*i/n))
        for i in range(n):
            bar(k, at(i, r, 0), at(i, r, H), .17, .17, WOOD); bar(k, at(i, r, H-.1), at(i+1, r, H-.1), .12, .2, WOOD)
            for s in (-1, 1): p, q = np.array(at(i, r, H-.75)), np.array(at(i+s, r, H-.75)); e = p+(q-p)*.17; bar(k, p, (e[0], f+H-.15, e[2]), .09, .09, WOOD)
            bar(k, at(i, R*1.12, H+.02), at(i, r*.42, H+.92), .09, .12, WOOD); bar(k, at(i, r*.40, H+.8), at(i, r*.40, H+1.25), .09, .09, WOOD); bar(k, at(i, R*1.14, H+.06), at(i+1, R*1.14, H+.06), .10, .14, WOOD)
        k.turned(x, z, f+H, [(R*1.14, .10), (r*.40, .98)], TIN, n, a0); k.turned(x, z, f+H, [(r*.40, .93), (R*1.14, .05)], WOOD, n, a0)
        k.turned(x, z, f+H, [(r*.64, 1.22), (.02, 1.72)], TIN, n, a0); k.turned(x, z, f+H, [(.02, 1.66), (r*.64, 1.17)], WOOD, n, a0); k.turned(x, z, f+H+1.68, [(.05, 0), (.05, .5), (.26, .52), (.05, .56), (.01, 1.35)], WOOD, 8); print('bandstand', it['id'], n, 'sides', round(R, 1))
def draw(g, sink):
    """gantries and aircraft"""
    from smallways import extra
    W, ground = g['WORLD'], g['ground']; n = m = 0
    for e in extra(g, 'g'):
        t = e['tags']
        if t.get('power') in ('catenary_portal', 'portal') and e['type'] == 'way' and len(e['geometry']) > 1:
            c = [g['proj'](a['lat'], a['lon']) for a in e['geometry']]; r = shapely.minimum_rotated_rectangle(LineString(c)); q = np.array(r.exterior.coords) if r.geom_type == 'Polygon' else None
            if q is None: p0, p1 = np.array(c[0]), np.array(c[-1])
            else: a, b = q[1]-q[0], q[2]-q[1]; p0, p1 = ((q[0]+q[3])/2, (q[1]+q[2])/2) if np.hypot(*a) >= np.hypot(*b) else ((q[0]+q[1])/2, (q[2]+q[3])/2)
            L = float(np.hypot(*(p1-p0)))
            if 3 < L < 70 and W.contains(Point((p0+p1)/2)): gantry(sink, ground, p0, p1, 7.6 if t['power'] == 'catenary_portal' else 10., (.40, .42, .41) if t.get('material') != 'concrete' else (.60, .59, .56)); n += 1
        elif t.get('historic') == 'aircraft':
            kind = PLANES.get(t.get('name')) or ('mig21' if t.get('model') == 'MiG-21' else None)
            if not kind or t.get('level', '0') != '0': continue
            if e['type'] == 'node': c = np.array(g['proj'](e['lat'], e['lon'])); a = (int(c[0]//150)*37+int(c[1]//150)*53) % 628/100; d = np.array([math.cos(a), math.sin(a)])      # those that stand together look the same way
            else: r = np.array(shapely.minimum_rotated_rectangle(Polygon([g['proj'](a['lat'], a['lon']) for a in e['geometry']])).exterior.coords); a, b = r[1]-r[0], r[2]-r[1]; d = a if np.hypot(*a) > np.hypot(*b) else b; d = d/np.hypot(*d); c = r[:4].mean(0)
            if not W.contains(Point(c)): continue
            y = ground(*c); r = np.array([-d[1], d[0]]); half = 7.; P = lambda s, a, h: (float(c[0]+d[0]*(s-half)+r[0]*a), float(y+h), float(c[1]+d[1]*(s-half)+r[1]*a)); h = e['id'] % 3
            (heli if kind[:2] == 'mi' and kind != 'mig21' and kind != 'mig23' else jet)(sink, P, kind, ((.35, .39, .29), (.62, .65, .66), (.44, .43, .33))[h], (.50, .60, .66)); m += 1
    if n or m: print('gantries', n, 'aircraft on display', m)
