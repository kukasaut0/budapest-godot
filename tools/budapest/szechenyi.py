"""Szechenyi-hegy, called by monuments.py after svabhegy.py (the houses are dressed by villas.py; the television mast is in svabhegy.py).
From the map (osm/sz.q, sz2.q -> sz.json, sz2.json): footprints, platforms, signals, mileposts, buffer stops, playground pieces, masts, paths.
From articles: transmitter building 53 m high (1956-58), low one beside it (1975), station of 1948. After an aerial photo: which roofs are flat, canopies and roof
beams of the events hall, satellite dishes, height of the mast on the army site (from its shadow). Invented: all fronts, shapes of the equipment."""
import json, math
import numpy as np, shapely
from shapely.geometry import Point, LineString, Polygon
from shapely.strtree import STRtree
TALL, SLAB, LOW, STATION, HALL, BOX, SHED, COG = 135931007, 135931194, 135931006, 96821985, 96822042, 96822025, 96821983, 317775614
OWN = (TALL, SLAB, LOW, STATION, HALL, BOX, SHED, COG)
WHITE, GLASS, IRON, CONCRETE, STONE, WOOD, GREEN, ZINC, RED = (.82, .81, .77), (.02, .06, .065), (.12, .14, .13), (.56, .56, .55), (.76, .72, .62), (.44, .31, .19), (.16, .28, .20), (.50, .51, .52), (.62, .12, .09)


def build(g):
    SRC, OUT, proj, m, hgt, roads, G, rec, level = (g[k] for k in ('SRC', 'OUT', 'proj', 'meta', 'hgt', 'roads', 'G', 'rec', 'level')); beam, lathe, quad, tri, Wall, FINE = (g[k] for k in ('beam', 'lathe', 'quad', 'tri', 'Wall', 'FINE')); dice = np.random.default_rng(43); C, NX = m['cell'], int(m['nx']); H_ = np.asarray(hgt, float).reshape(-1, NX)
    import villas, svabhegy
    area = villas.quarter(SRC, proj, 'sz2.json', 2806000); shapely.prepare(area); ways, dots, made = [], [], {}
    for e in json.load(open(SRC/'sz.json'))['elements']:
        t = e.get('tags') or {}
        if e.get('geometry'): ways.append((e['id'], t, np.array([proj(a['lat'], a['lon']) for a in e['geometry'] if a])))
        elif 'lat' in e: dots.append((e['id'], t, np.array(proj(e['lat'], e['lon']))))
    at = {b['id']: i for i, b in enumerate(rec)}; count = lambda k, n=1: made.__setitem__(k, made.get(k, 0)+n); line = lambda r: LineString(np.reshape(r['p'], (-1, 2))); near = shapely.box(-7150, -300, -4300, 1500)
    rails = [line(r) for r in roads if r['k'] == 'tram' and line(r).intersects(near)]; track = shapely.union_all(rails); lanes = shapely.union_all([line(r).buffer(r['w']/2+.2) for r in roads if r['k'] not in ('tram', 'ped') and line(r).intersects(near)]); shapely.prepare(lanes); seen = STRtree(G); rt = STRtree(rails)
    def ground(x, z): a, b = (x-m['x0'])/C, (z-m['z0'])/C; i, k = int(a), int(b); a, b = a-i, b-k; return float(H_[k, i]+(H_[k, i+1]-H_[k, i])*a+(H_[k+1, i]-H_[k, i])*b if a+b <= 1 else H_[k+1, i+1]+(H_[k+1, i]-H_[k+1, i+1])*(1-a)+(H_[k, i+1]-H_[k+1, i+1])*(1-b))
    def plain(id_, h, col, rh=None, rc=None):      # a blank wall of the right height; what is on it follows
        i = at[id_]; b = rec[i]; q = np.array(G[i].exterior.coords); top = max(level(*p) for p in q); g['note'](i); g['raise_to'](i, round(top-b['y']+h, 2)); g['roof_things'](i, g['ROOFK'], None)
        if rh and b['rh'] > rh: g['steepen'](i, rh)
        b.update(c=list(col), s=1, f=1, e=[[2]*len(e) for e in b['e']], rc=list(rc) if rc else b['rc']); return i, top
    def pane(w, u, v, wd, h, col=WHITE, n=2): w.box(u-wd/2-.07, u+wd/2+.07, v-.07, v+h+.07, 0, .06, col); [quad(w.at(u-wd/2+wd*k/n+.03, v, .08), w.at(u-wd/2+wd*(k+1)/n-.03, v, .08), w.at(u-wd/2+wd*(k+1)/n-.03, v+h, .08), w.at(u-wd/2+wd*k/n+.03, v+h, .08), GLASS) for k in range(n)]
    def door(w, u, wd=1.8, h=2.5, col=WOOD): w.box(u-wd/2-.1, u+wd/2+.1, w.low, h+.1, 0, .06, WHITE); w.box(u-wd/2, u+wd/2, w.low, h, .05, .1, col); [quad(w.at(u+s*wd/4-wd*.17, .9, .115), w.at(u+s*wd/4+wd*.17, .9, .115), w.at(u+s*wd/4+wd*.17, h-.25, .115), w.at(u+s*wd/4-wd*.17, h-.25, .115), GLASS) for s in (-1, 1)]
    def sides(i, y, least=1.5):
        for a, d, o, L in g['edges'](i, least): w = Wall(a, d, o, L, y); w.low = min(level(*(a+d*L*f+o*.5)) for f in (.02, .5, .98))-y-.2; w.open = g['free'](i, a+d*L/2+o*1.2); yield w
    def coping(i, y, col, over=.12, h=.25):
        for w in sides(i, y, .4): w.box(-over, w.L+over, -h, .08, -.35, over, col, True)
    # ------------------------------------------------------------ the transmitter: tower of 1956-58 (53 m), the slab against it, the low building of 1975
    for id_, h, n in ((TALL, 53., 12), (SLAB, 53.*10/12, 10)):
        i, top = plain(id_, h, (.62, .63, .62)); fh = h/n
        for w in sides(i, top):
            if w.L < 3: continue
            k = max(int((w.L-1.)/2.4), 1); w.box(0, w.L, 0, .9, 0, .08, (.40, .41, .41))
            hidden = max([rec[j]['y']+rec[j]['h']+(rec[j]['rh'] or 0)-top for j in seen.query(Point(w.p+w.d*w.L/2+w.o*1.2), predicate='intersects') if j != i], default=-1) if not w.open else -1      # up to the roof of what stands against it
            for j in range(n):
                v = j*fh+1.15
                if v < hidden+.6: continue
                w.box(.25, w.L-.25, v-.25, v-.1, 0, .1, (.74, .75, .74)); [pane(w, w.L/2+(q-(k-1)/2)*2.4, v, 1.9, fh-2.05, (.36, .38, .39)) for q in range(k)]
            [w.box(u, u+.35, 0, h, 0, .16, (.70, .71, .70)) for u in (0, w.L-.35)]
            if id_ == SLAB and w.L > 20 and w.open: v = 5*fh+.3; w.box(w.L/2-4, w.L/2+4, v, v+3.4, 0, 1.9, (.34, .36, .37), True); quad(w.at(w.L/2-3.7, v+.8, 1.93), w.at(w.L/2+3.7, v+.8, 1.93), w.at(w.L/2+3.7, v+3., 1.93), w.at(w.L/2-3.7, v+3., 1.93), GLASS); count('sixth floor look-out')
        coping(i, top+h, (.45, .46, .46), .2, .5); c = np.array(G[i].centroid.coords[0])
        for _ in range(9 if id_ == TALL else 5):
            p = c+dice.uniform(-5, 5, 2)
            if G[i].buffer(-1.2).contains(Point(p)): hh = dice.uniform(2, 5.5); beam((p[0], top+h, p[1]), (p[0], top+h+hh, p[1]), .1, .1, ZINC, (1, 0, 0)); beam((p[0], top+h+hh*.55, p[1]), (p[0], top+h+hh*.95, p[1]), .3, .18, WHITE, (1, 0, 0))
        q = c+(np.array([1., -.6]) if id_ == TALL else np.array([0, 0])); beam((q[0]-2, top+h+1.2, q[1]), (q[0]+2, top+h+1.2, q[1]), 3., 2.4, (.52, .53, .53)); count('transmitter')
    i, top = plain(LOW, 7.4, (.70, .67, .58))
    for w in sides(i, top): [w.box(.3, w.L-.3, v-.2, v-.1, 0, .1, WHITE) or [pane(w, u, v, 2.2, 1.5, (.36, .38, .39), 3) for u in np.arange(2., w.L-1.6, 2.9)] for v in (1.1, 4.6)] if w.L > 6 and w.open else None
    coping(i, top+7.4, WHITE)
    def dish(x, z, r, az=math.radians(155), el=.55):      # azimuth from north, pointing at the satellites in the south
        y = level(x, z); f = np.array([math.sin(az)*math.cos(el), math.sin(el), -math.cos(az)*math.cos(el)]); s = np.cross(f, (0, 1, 0)); s /= np.linalg.norm(s); u = np.cross(s, f); c = np.array([x, y+r*1.05+.5, z]); P = lambda a, k: c+(s*math.cos(a)+u*math.sin(a))*r*k+f*r*.28*k*k; a = np.linspace(0, 2*math.pi, 17)
        for k0, k1 in ((0, .55), (.55, 1)): [quad(P(b, k0), P(b1, k0), P(b1, k1), P(b, k1), WHITE) for b, b1 in zip(a, a[1:])]
        beam((x, y-.2, z), tuple(c-f*.15), .28, .28, ZINC, (1, 0, 0)); [beam(tuple(P(b, 1)), tuple(c+f*r*.95), .04, .04, IRON) for b in (.5, 2.6, 4.7)]; beam(tuple(c+f*r*.9), tuple(c+f*r*1.05), .16, .16, IRON); lathe(x, z, y-.3, [(r*.6, 0), (r*.6, .42), (0, .42)], CONCRETE, 10); count('satellite dishes')
    for x, z, r in [(-5797.5+k*4.2, 652.5+k*.35, 1.3) for k in range(8)]+[(-5773.5, 640, 2.6), (-5786.5, 664, 1.7), (-5781.5, 666, 1.5)]:
        if not len(seen.query(Point(x, z).buffer(r), predicate='intersects')): dish(x, z, r)
    # ------------------------------------------------------------ terminus of the children's railway (1948): long low building with a flat roof and a canopy
    pn = np.array([-.8, .6]); i, top = plain(STATION, 4.7, (.80, .77, .68))
    for w in sides(i, top):
        if not w.open: continue
        w.box(0, w.L, w.low, .75, 0, .1, STONE); out = float(w.o@pn)
        if w.L < 4: pane(w, w.L/2, 1.2, min(1.3, w.L-.6), 1.7) if w.L > 1.8 else None; continue
        us = np.arange(1.7, w.L-1.2, 2.9)
        for k, u in enumerate(us): door(w, u) if abs(out) > .8 and w.L > 14 and k in (len(us)//2, len(us)//2-3) else pane(w, u, 1.05, 1.7, 2.2)
        if out > .8 and w.L > 14:
            w.box(.2, w.L-.2, 3.62, 3.84, 0, 2.7, WHITE, True); [w.box(u, u+.16, w.low, 3.62, 2.35, 2.51, ZINC) for u in np.arange(1., w.L-.5, 4.8)]; w.text('Széchenyihegy', w.L/2, 4.28, 7.5, 7.5/16, .13, 0)
        elif out < -.8 and w.L > 10: w.box(w.L/2-4, w.L/2+4, 3.3, 3.45, 0, 1.4, WHITE, True); w.text('Széchenyihegy', w.L/2, 4.05, 7.5, 7.5/16, .13, 0)
    coping(i, top+4.7, WHITE, .3); count('station')
    # ------------------------------------------------------------ events hall behind it: white, two storeys of glass, beams over the roof terrace, folded canopies
    i, top = plain(HALL, 7.6, (.84, .83, .79)); y = top+7.6
    for w in sides(i, top, 3.):
        if w.L > 8: [pane(w, u, v, 2.7, h_, (.34, .36, .37), 2) for v, h_ in ((.35, 2.9), (4.2, 2.6)) for u in np.arange(1.9, w.L-1.4, 3.1)]; w.box(0, w.L, 3.55, 3.9, 0, .22, WHITE)
        if w.L > 20 and w.o@pn < -.8:
            for a, b in ((2, 9), (9, 16), (16, 23)): b = min(b, w.L-.3); mid = (a+b)/2; [quad(w.at(p, 3.5, 0), w.at(q, 3.5, 0), w.at(q, hq, 6.5), w.at(p, hp, 6.5), (.66, .68, .68)) or beam(w.at(e, w.low, 6.2), w.at(e, 3.1, 6.2), .1, .1, ZINC, (1, 0, 0)) for p, q, hp, hq, e in ((a, mid, 2.9, 4.1, a+.2), (mid, b, 4.1, 2.9, b-.2))]; count('canopies')
    q = np.array(G[i].minimum_rotated_rectangle.exterior.coords); L = [math.dist(q[k], q[k+1]) for k in (0, 1)]; a, b, c = (q[0], q[1], q[2]) if L[0] > L[1] else (q[1], q[2], q[3]); W_ = math.dist(b, c)
    for k in range(5): p = a+(c-b)*k/4; r = b+(c-b)*k/4; beam((p[0], y+2.5, p[1]), (r[0], y+2.5, r[1]), .22, .3, WHITE)
    for k in range(7): p = a+(b-a)*k/6; r = p+(c-b); beam((p[0], y+2.75, p[1]), (r[0], y+2.75, r[1]), .2, .25, WHITE); [beam((v[0], y, v[1]), (v[0], y+2.5, v[1]), .2, .2, WHITE, (1, 0, 0)) for v in (p, r)]
    coping(i, y+.5, WHITE, .15, .7); p, r = np.array([-5848.5, 407.6]), np.array([-5838.5, 415.4]); v = np.array([.61, .79]); [quad((a_[0], top+3.9, a_[1]), (b_[0], top+3.9, b_[1]), (b_[0]+e[0], top+4.5, b_[1]+e[1]), (a_[0]+e[0], top+4.5, a_[1]+e[1]), (.66, .68, .68)) for a_, b_, e in ((p, r, v*2.4),)]; count('events hall')
    # ------------------------------------------------------------ signal box, engine shed, terminus of the cogwheel railway
    i, top = plain(BOX, 6.1, (.78, .75, .66))
    for w in sides(i, top): w.box(0, w.L, 2.95, 3.1, 0, .12, WHITE); pane(w, w.L/2, 3.7, w.L-.7, 1.7, WHITE, 4); pane(w, w.L*.3, 1., .9, 1.2)
    w = max(sides(i, top), key=lambda w: w.o@pn); door(w, w.L*.72, 1., 2.1, GREEN); w.text('I. torony', w.L/2, 3.36, 2.4, 2.4/16, .14, 0); e = np.array(G[i].minimum_rotated_rectangle.buffer(.6, join_style='mitre').exterior.coords); c = e[:4].mean(0); [tri((a_[0], top+6.05, a_[1]), (b_[0], top+6.05, b_[1]), (c[0], top+7.7, c[1]), (.42, .44, .45)) for a_, b_ in zip(e, e[1:])]; quad(*[(p[0], top+6.05, p[1]) for p in e[:4]], WHITE); count('signal box')
    i, top = plain(SHED, 4.7, (.74, .70, .60), 2.8, (.44, .46, .47))
    ends = [min(near_, key=lambda p: G[i].distance(Point(p))) for near_ in [[r.coords[0], r.coords[-1]] for r in rails]]; ends = [Point(p) for p in ends if G[i].distance(Point(p)) < 25]
    for w in sides(i, top, 2.):
        if 6 < w.L < 10 and w.open: w.box(w.L/2-1.7, w.L/2+1.7, w.low, 3.9, 0, .08, GREEN); [w.box(w.L/2+s, w.L/2+s+.06, w.low, 3.9, .08, .12, (.08, .16, .11)) for s in (-1.7, -.85, 0, .85, 1.64)]; [pane(w, w.L/2+s*w.L*.36, 1.5, .9, 1.6, WHITE) for s in (-1, 1)]
        elif w.open: [pane(w, u, 1.5, 1.5, 1.7, WHITE, 3) for u in np.arange(2., w.L-1.4, 3.6)]
    count('engine shed'); i, top = plain(COG, 3.7, (.80, .74, .58), 2.6, (.46, .48, .49))
    for w in sides(i, top, 3.):
        if not w.open: continue
        us = np.arange(1.6, w.L-1.1, 2.7); [door(w, u, 1.4, 2.4, GREEN) if len(us) > 4 and k == len(us)//2 else pane(w, u, 1.1, 1.3, 1.6) for k, u in enumerate(us)]; w.box(0, w.L, w.low, .6, 0, .08, STONE)
        if w.L > 15: w.text('Széchenyi-hegy, Gyermekvasút', w.L/2, 3.25, 9., 9/16, .13, 0); w.box(.2, w.L-.2, 2.78, 2.9, 0, 1.3, WHITE, True) if track.distance(Point(w.p+w.d*w.L/2)) < 9 else None
    count('cogwheel terminus')
    # ------------------------------------------------------------ platforms: the map has their edges, the strip goes away from the rails
    strips = {}
    for i_, t, q in ways:
        if t.get('railway') != 'platform_edge' or not near.contains(Point(q[0])): continue
        l = LineString(q); best = max((l.buffer(s*2.3, single_sided=True) for s in (-1, 1)), key=lambda p: track.distance(p.centroid)); strips.setdefault(int(q[0][0]//300), []).append(best)
    for key, ps in strips.items():
        a = shapely.union_all(ps).buffer(.05).difference(track.buffer(1.45)).difference(lanes).difference(shapely.union_all([G[j] for j in seen.query(shapely.union_all(ps))]).buffer(.05))
        for p in getattr(a, 'geoms', [a]):
            if p.geom_type != 'Polygon' or p.area < 8: continue
            p = shapely.segmentize(p.simplify(.1), 5.); up = lambda v: ground(*v)+.38; e = np.array(p.exterior.coords); [quad((a_[0], ground(*a_)-.3, a_[1]), (b_[0], ground(*b_)-.3, b_[1]), (b_[0], up(b_), b_[1]), (a_[0], up(a_), a_[1]), CONCRETE) for a_, b_ in zip(e, e[1:])]
            for s in shapely.constrained_delaunay_triangles(p).geoms: tri(*[(v[0], up(v), v[1]) for v in list(s.exterior.coords)[:3]], (.66, .62, .53))
            count('platform m2', int(p.area))
    # ------------------------------------------------------------ small things on the map
    def beside(q, gap):      # signals are mapped on the rail itself: put them next to it, on the free side
        l = rails[rt.nearest(Point(q))]; s = l.project(Point(q)); a, b = (np.array(l.interpolate(v).coords[0]) for v in (max(s-1, 0), min(s+1, l.length))); d = (b-a)/max(math.dist(a, b), 1e-6); n = np.array([-d[1], d[0]])
        if track.distance(Point(q)) >= 1.5: return q, d
        c = l.interpolate(s).coords[0]; return max((np.array(c)+n*k*gap for k in (-1, 1)), key=lambda p: track.distance(Point(p))-(5 if len(seen.query(Point(p).buffer(.3), predicate='intersects')) or lanes.distance(Point(p)) < .3 else 0)), d
    def sign(x, z, d, y, w_, h_, col, txt=None):
        for s in (-1, 1):
            o = np.array(d)*s; r = np.array([o[1], -o[0]]); f = Wall(np.array([x, z])-r*w_/2, r, o, w_, y); f.box(0, w_, 0, h_, -.02, .03, col, True)
            if txt: f.text(txt, w_/2, h_/2, w_*2.4, w_*2.4/16, .045, 0)
    play = ('horizontal_bar', 'monkey_bars', 'balancebeam', 'ladder', 'rope_traverse', 'bannister_bars', 'climbing_slope', 'zipwire', 'tunnel_tube')
    for i_, t, q in dots:
        if not near.contains(Point(q)): continue
        k = t.get('railway') or t.get('playground') or t.get('man_made'); x, z = map(float, q)
        if k in ('milestone', 'signal', 'buffer_stop'):
            if not len(rt.query(Point(q), predicate='dwithin', distance=6.)): continue
            p, d = beside(q, 1.95); x, z = map(float, p); y = level(x, z)
            if k != 'buffer_stop' and (len(seen.query(Point(p).buffer(.2), predicate='intersects')) or lanes.distance(Point(p)) < .2): continue
            if k == 'milestone': beam((x, y-.2, z), (x, y+.75, z), .26, .16, WHITE, (d[0], 0, d[1])); sign(x, z, d, y+.42, .24, .26, WHITE, str(t.get('inscription') or t.get('railway:position') or '')[:4] or None); count('mileposts')
            elif k == 'buffer_stop':
                x, z = map(float, q); y = level(x, z); n = np.array([-d[1], d[0]]); [beam((x+n[0]*s, y-.1, z+n[1]*s), (x+n[0]*s, y+1.05, z+n[1]*s), .18, .18, IRON, (1, 0, 0)) for s in (-.42, .42)]
                for j in range(5): a, b = (np.array([x, z])+n*(-1.+.4*(j+v)) for v in (0, 1)); beam((a[0], y+.95, a[1]), (b[0], y+.95, b[1]), .22, .26, RED if j % 2 else WHITE)
                count('buffer stops')
            elif 'semaphore' in (t.get('railway:signal:main:form'), t.get('railway:signal:shunting:form')):
                tall = 'railway:signal:main:form' in t; h_ = 6.4 if tall else 1.5; beam((x, y-.3, z), (x, y+h_, z), .16, .16, WHITE if tall else IRON, (1, 0, 0)); lathe(x, z, y-.2, [(.35, 0), (.35, .4), (0, .4)], CONCRETE, 8); n = np.array([-d[1], d[0]])
                if tall: beam((x, y+h_-.35, z), (x+n[0]*1.35, y+h_-.35, z+n[1]*1.35), .08, .26, RED); beam((x+n[0]*1.3, y+h_-.35, z+n[1]*1.3), (x+n[0]*1.42, y+h_-.35, z+n[1]*1.42), .1, .42, RED); beam((x-n[0]*.3, y+h_-1.1, z-n[1]*.3), (x-n[0]*.05, y+h_-1.1, z-n[1]*.05), .2, .34, IRON); [beam((x-.12, y+.5+v*.4, z), (x+.12, y+.5+v*.4, z), .03, .03, IRON) for v in range(13)]
                else: sign(x, z, d, y+h_-.3, .5, .5, WHITE)
                count('semaphores')
            else: beam((x, y-.2, z), (x, y+2., z), .07, .07, ZINC, (1, 0, 0)); sign(x, z, d, y+1.6, .45, .45, WHITE, t.get('inscription')); count('railway signs')
            continue
        if len(seen.query(Point(q).buffer(.6), predicate='intersects')) or lanes.distance(Point(q)) < .8 or track.distance(Point(q)) < 2: continue
        y = level(x, z); a = dice.uniform(0, 3.1); d = np.array([math.cos(a), math.sin(a)]); n = np.array([-d[1], d[0]]); P = lambda u, v, s=0.: (x+d[0]*u+n[0]*s, y+v, z+d[1]*u+n[1]*s)
        if k == 'tower' and t.get('height') == '50' and i_ != 3174248391: g['lattice'](x, z, 50., True); count('50 m towers')
        elif k == 'communications_tower': g['lattice'](x, z, 50., True); count('army mast')
        elif t.get('tower:type') == 'watchtower': [beam(P(u, -.2, s), P(u*.8, 5., s*.8), .14, .14, WOOD) for u in (-1., 1.) for s in (-1., 1.)]; beam(P(-1.1, 5.05), P(1.1, 5.05), 2.2, .12, WOOD); [beam(P(-1.05, v, s), P(1.05, v, s), .06, .1, WOOD) for v in (5.5, 6.) for s in (-1.05, 1.05)]; [beam(P(u, 5, s), P(u, 7.1, s), .1, .1, WOOD) for u in (-1., 1.) for s in (-1., 1.)]; beam(P(-1.3, 7.15), P(1.3, 7.15), 2.6, .12, ZINC); [beam(P(-1.25, .4+.4*j, -.3), P(-1.25, .4+.4*j, .3), .05, .05, WOOD) for j in range(12)]; count('watchtowers')
        elif k == 'insect_hotel': f = Wall(np.array([x, z])-d*.6, d, n, 1.2, y); f.box(0, 1.2, .4, 1.7, -.15, .15, WOOD, True); [f.box(.06+.38*u, .38+.38*u, .5+.4*v, .84+.4*v, .15, .17, ((.62, .50, .30), (.30, .21, .13), (.56, .36, .24))[(u+v) % 3]) for u in range(3) for v in range(3)]; [f.box(u, u+.08, -.2, .4, -.05, .05, WOOD) for u in (.1, 1.02)]; count('insect hotel')
        elif k in play:
            if k == 'horizontal_bar': [beam(P(u, -.2), P(u, h_), .1, .1, IRON, (1, 0, 0)) for u, h_ in ((-1.3, 2.3), (0, 2.3), (1.3, 1.7))]; beam(P(-1.3, 2.25), P(0, 2.25), .05, .05, ZINC); beam(P(0, 1.65), P(1.3, 1.65), .05, .05, ZINC)
            elif k in ('monkey_bars', 'ladder', 'climbing_slope', 'rope_traverse'): [beam(P(u, -.2, s), P(u, 2.3, s), .1, .1, WOOD) for u in (-1.5, 1.5) for s in (-.45, .45)]; [beam(P(-1.5, 2.25, s), P(1.5, 2.25, s), .08, .08, WOOD) for s in (-.45, .45)]; [beam(P(u, 2.25, -.45), P(u, 2.25, .45), .04, .04, ZINC) for u in np.linspace(-1.2, 1.2, 8)] if k == 'monkey_bars' else [beam(P(-1.5, v, -.45), P(-1.5, v, .45), .05, .05, WOOD) for v in np.arange(.35, 2.2, .35)]
            elif k in ('balancebeam', 'bannister_bars'): v = .4 if k == 'balancebeam' else 1.2; [beam(P(-1.4, v, s), P(1.4, v, s), .14 if v < 1 else .05, .14 if v < 1 else .05, WOOD if v < 1 else ZINC) or [beam(P(u, -.1, s), P(u, v, s), .1, .1, WOOD if v < 1 else IRON) for u in (-1.1, 1.1)] for s in ((0,) if v < 1 else (-.28, .28))]
            elif k == 'tunnel_tube': [beam(P(-1.2, .5+.45*math.sin(b), .45*math.cos(b)), P(1.2, .5+.45*math.sin(b), .45*math.cos(b)), .36, .05, (.20, .46, .22), (0, math.sin(b), 0)) for b in np.arange(8)*math.pi/4+.2]
            else:
                x, z = float(x), float(z); [beam(P(u, -.2, s), P(u, 3.1, 0), .12, .12, WOOD) for u in (-9., 9.) for s in (-.9, .9)]; beam(P(-9, 3.05), P(9, 2.7), .03, .03, IRON); beam(P(-3, 2.9), P(-3, 1.1), .03, .03, IRON); lathe(*(P(-3, 0)[v] for v in (0, 2)), y+.95, [(.0, 0), (.2, .08), (.2, .16), (0, .2)], IRON, 8)
            count('playground')
    # ------------------------------------------------------------ the children's railway: 760 mm gauge, no wires, diesel trains; and the two-car trains of the cogwheel railway
    r2 = [((e.get('tags') or {}), LineString([proj(a['lat'], a['lon']) for a in e['geometry'] if a])) for e in json.load(open(SRC/'r2.json'))['elements'] if len(e.get('geometry') or []) > 1]; narrow = shapely.union_all([l for t, l in r2 if t.get('gauge') == '760']); rack = shapely.union_all([l for t, l in r2 if t.get('rack') not in (None, 'no')]); shapely.prepare(narrow); shapely.prepare(rack); wide = []
    on = lambda l, s: float(np.mean([s.distance(l.interpolate(v, normalized=True)) < .8 for v in np.linspace(.05, .95, 9)]))
    for r in roads:
        if r['k'] != 'tram': continue
        if on(line(r), narrow) > .6: r.update(ng=1, w=1.7); count('narrow gauge m', int(line(r).length))
        else: wide.append(line(r))
    beds = json.load(open(OUT/'trambed.json')); [r.update(w=1.9 if r['rl'] else 1.7) for r in beds if on(line(r), narrow) > .6]; json.dump(beds, open(OUT/'trambed.json', 'w'), separators=(',', ':'))
    json.dump(roads, open(OUT/'roads.json', 'w'), separators=(',', ':')); wt = STRtree(wide); inst, names, keep = g['inst'], g['names'], g['keep']
    for j in np.flatnonzero(inst[:, 0] == names.index('tpole')):
        p = Point(float(inst[j, 1]), float(inst[j, 3]))
        if narrow.distance(p) < 7 and not len(wt.query(p, predicate='dwithin', distance=7)): keep[j] = False; count('tram poles taken away')
    tr = json.load(open(OUT/'traffic.json')); halts = [q for i_, t, q in dots if t.get('railway') in ('stop', 'halt', 'tram_stop')]+[np.array(proj(e['lat'], e['lon'])) for e in json.load(open(SRC/'sv.json'))['elements'] if 'lat' in e and (e.get('tags') or {}).get('railway') in ('stop', 'halt', 'tram_stop')]
    for t in tr['trams']:
        l = LineString(np.reshape(t['p'], (-1, 3))[:, [0, 2]]); t['k'] = 1 if on(l, narrow) > .6 else 2 if on(l, rack) > .2 else 0
        if t['k']:
            s = sorted({*t['s'], *(round(l.project(Point(q)), 1) for q in halts if l.distance(Point(q)) < 2.5)}); t['s'] = [v for k, v in enumerate(s) if k == 0 or v-s[k-1] > 60]; count(('', "children's railway lines", 'cogwheel lines')[t['k']])
    json.dump(tr, open(OUT/'traffic.json', 'w'), separators=(',', ':'))
    # ------------------------------------------------------------ people on the woodland paths, and no trunks in their way
    win = json.load(open(OUT/'norma.json')); norma = shapely.box(win['x0'], win['z0'], win['x1'], win['z1']); shut = shapely.union_all([G[j] for j in seen.query(area)]+[lanes.intersection(near), track.buffer(1.4)]+[Polygon(q).buffer(.6) for q in g['BLOCK'] if near.contains(Point(q[0]))]); tr = json.load(open(OUT/'traffic.json')); paths = []; shut = shut.buffer(.35)
    for i_, t, q in ways:
        if t.get('highway') not in ('path', 'footway', 'track') or t.get('footway') in ('sidewalk', 'crossing') or len(q) < 2: continue
        l = LineString(q)
        if not area.contains(l) or l.intersects(norma): continue
        paths.append(l.buffer(.9 if t['highway'] != 'track' else 1.4))
        l = l.difference(shut)
        for s in getattr(l, 'geoms', [l]):
            if s.length < 60: continue
            p = [s.interpolate(v).coords[0] for v in np.linspace(0, s.length, max(int(s.length/3), 2)+1)]; tr['walks'].append(dict(p=[round(float(v), 2) for a in p for v in (a[0], ground(*a)+.02, a[1])], k=0)); count('walks')
    json.dump(tr, open(OUT/'traffic.json', 'w'), separators=(',', ':')); way = shapely.union_all(paths); shapely.prepare(way); masts = shapely.union_all([Point(q).buffer(4) for i_, t, q in dots if t.get('man_made') in ('tower', 'communications_tower') and near.contains(Point(q))]+[Point(q).buffer(2) for i_, t, q in dots if t.get('playground') in play or t.get('railway') in ('milestone', 'signal', 'buffer_stop')]+[shapely.box(-5800, 636, -5764, 670)]+[p for ps in strips.values() for p in ps]); shapely.prepare(masts)
    for name in ('trees', 'shrubs'): v = np.fromfile(OUT/f'{name}.bin', np.float32).reshape(-1, 4); x, z = v[:, 0].astype(float), v[:, 2].astype(float); k = np.flatnonzero((x > -7150) & (x < -4300) & (z > -300) & (z < 1500)); bad = shapely.contains_xy(way, x[k], z[k]) | shapely.contains_xy(masts, x[k], z[k]); count(name+' cleared', int(bad.sum())); np.delete(v, k[bad], 0).tofile(OUT/f'{name}.bin')
    print('szechenyi:', made)
