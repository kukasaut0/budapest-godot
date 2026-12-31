"""Open streams, canals and drains: a bed cut into the ground with sloping banks and water. Called by build_data.py after smallways.py.
Mapped: the course, some widths, where they run in a pipe. Guessed: other widths, the depth, the shape of the banks. Every road, track, path and
house crosses on solid ground with a concrete front, as over a culvert. Ditches, and drains that the map calls intermittent, are shallow and dry, with grass to the bottom;
that they carry no water on the day of the visit is a guess."""
import json, math
import numpy as np, shapely
from shapely.geometry import LineString, Point, Polygon
from shapely.strtree import STRtree
SIZE = dict(stream=(2.2, 1.3), canal=(9., 1.8), drain=(1.1, .8), river=(6., 1.8), ditch=(.5, .55))      # width of the water, depth of the bed
GREEN, WEEDS, TURF, MUD, FRONT = (.33, .37, .19), (.205, .30, .06), (.22, .335, .075), (.33, .29, .21), (.56, .55, .52)


class Streams:
    def __init__(s, g):
        from smallways import ours, source
        W = ours(g).buffer(-.01); s.g = g; s.L = []; s.dry = set(); s.open = Polygon(); num = g['num']; parts = []
        for e in json.load(open(source(g)/'u.json'))['elements']:
            t = e['tags']; k = t.get('waterway')
            if k not in SIZE or e['type'] != 'way' or len(e['geometry']) < 2 or t.get('tunnel', 'no') != 'no' or t.get('covered') == 'yes' or '-' in t.get('layer', ''): continue
            l = LineString(g['ln'](e['geometry'])).simplify(.25)
            if not l.intersects(W) or l.length < 4: continue
            w, d = SIZE[k]; m = num(t.get('width')); w = min(max(m*.7, .8), 14) if m else w; dry = k == 'ditch' or k == 'drain' and t.get('intermittent') == 'yes'; s.L.append((l, min(w, 1.2) if dry else w, .55 if dry else d)); s.dry.add(l.wkb) if dry else None
        s.L = [q for q in s.L if q[0].difference(g['river']).length > 3]
        if not s.L: return
        near = shapely.union_all([l.buffer(w/2+d*1.3+1) for l, w, d in s.L]); shapely.prepare(near)
        solid = [LineString(np.reshape(r['p'], (-1, 2))).buffer(r['w']/2+(3.4 if r['k'] == 'main' else 2.2)) for r in g['roads']]+[q['l'].buffer(2.6) for q in (g['RAILS'].T if g.get('RAILS') else ())]+list(g['WAYS'].tree.geometries if g.get('WAYS') else ())+[b.buffer(.8) for b in g['G']]+[g['river'].buffer(1.5)]+[p.buffer(.6) for p in g['lakes']]+[g['TRENCH'].open.buffer(1), g['TRENCH'].roof.buffer(1)]
        solid = shapely.union_all([p for p in solid if near.intersects(p)]); shapely.prepare(solid)
        s.T = STRtree([l for l, _, _ in s.L]); s.bed = shapely.union_all([l.buffer(w/2, quad_segs=2) for l, w, _ in s.L])
        o = shapely.union_all([l.buffer(w/2+d*1.3, quad_segs=2) for l, w, d in s.L]).difference(solid).intersection(W).buffer(-.3, quad_segs=1).buffer(.3, quad_segs=1).simplify(.05)
        s.open = shapely.union_all([p for p in g['polys'](o) if p.area > 12 and p.intersection(s.bed).area > 1.5]); s.bed = s.bed.intersection(s.open); shapely.prepare(s.open)
    def level(s, x, z):
        """height of the bed, from the nearest stream, evened out along its course"""
        p = Point(x, z); k = int(s.T.nearest(p)); l, w, d = s.L[k]; v = l.project(p); g = s.g['ground']; return min(np.mean([g(*l.interpolate(min(max(v+o, 0), l.length)).coords[0]) for o in (-24, -12, 0, 12, 24)]), g(x, z)+.1)-d
    def draw(s, sink, water):
        """banks and fronts into sink, the surface into water"""
        if s.open.is_empty: print('streams: none'); return
        g = s.g; polys = g['polys']; ground = g['ground']; seen = {}; edge = shapely.boundary(s.bed); shapely.prepare(edge)
        def lev(x, z):
            k = (round(x, 2), round(z, 2))
            if k not in seen: seen[k] = s.level(x, z)
            return seen[k]
        def tri(t, col, to=None):
            k = np.cross(np.subtract(t[1], t[0]), np.subtract(t[2], t[0])); (to or sink).tri(*(t if k[1] < 0 else (t[0], t[2], t[1])), col)
        bed = shapely.segmentize(s.bed, 6); bank = s.open.difference(s.bed)
        dry = lambda t: s.L[int(s.T.nearest(Point(np.mean([q[:2] for q in t], 0))))][0].wkb in s.dry
        for p in polys(bank):
            for t in g['cdt'](shapely.segmentize(p, 6)):
                low = [edge.dwithin(Point(q[:2]), .02) for q in t]; v = [(q[0], lev(q[0], q[1]) if o else ground(q[0], q[1])+.01, q[1]) for q, o in zip(t, low)]; tri(v, TURF if dry(t) else GREEN)
        for p in polys(bed):
            for t in g['cdt'](p):
                if dry(t): tri([(q[0], lev(q[0], q[1]), q[1]) for q in t], WEEDS); continue
                tri([(q[0], lev(q[0], q[1]), q[1]) for q in t], MUD); tri([(q[0], lev(q[0], q[1])+.3, q[1]) for q in t], (0, 0, 0), water)
        n = 0
        for p in polys(s.open):      # upright fronts where the bed ends at something solid
            for r in (p.exterior, *p.interiors):
                c = list(shapely.segmentize(r, 6).coords)
                for a, b in zip(c, c[1:]):
                    low = [edge.dwithin(Point(q), .02) for q in (a, b)]
                    if not any(low) or math.dist(a, b) < .05: continue
                    ga, gb = ground(*a), ground(*b); ya, yb = (lev(*q)-.05 if o else y for q, o, y in zip((a, b), low, (ga, gb))); n += 1
                    sink.quad((a[0], ya, a[1]), (b[0], yb, b[1]), (b[0], gb+.06, b[1]), (a[0], ga+.06, a[1]), FRONT); sink.quad((a[0], ya, a[1]), (a[0], ga+.06, a[1]), (b[0], gb+.06, b[1]), (b[0], yb, b[1]), FRONT)
        print('ditches km %.1f' % (sum(l.intersection(s.open).length for l, _, _ in s.L if l.wkb in s.dry)/1000), end='; '); print('streams: km %.1f, bed m2 %.0f, cut open m2 %.0f, fronts %d' % (sum(l.intersection(s.open).length for l, _, _ in s.L)/1000, s.bed.area, s.open.area, n))
