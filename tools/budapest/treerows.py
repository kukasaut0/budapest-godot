"""Street trees in a strip of grass beside the kerb, as in most of the outer districts. The measured trees (crowns.py) show where: a row of them close
to the kerb, with room for a pavement behind. Mapped: the street. Measured: the trees. Guessed: that the strip is grass, its width within what the trees and
houses allow, and that it is paved at crossings and bus stops. In streets of tenements (floor area over 1.5 times the ground) trees stand in pits."""
import json, math
import numpy as np, shapely
from shapely.geometry import Point, Polygon
from shapely.ops import unary_union
from shapely.strtree import STRtree
import crowns, smallways

PATH = 1.8; DENSE = 1.5; KERB = .27      # the pavement behind a strip, floor area over ground area, kerbstone


def find(g, idx, roads, thin, side, gap):
    """{street: (width of the strip on its right, on its left)}, 0 = none on that side"""
    C = crowns.near(g['WORLD'].bounds); out = {}
    if not len(C) or not len(g['G']): return out
    pt = shapely.points(C[:, :2]); T = STRtree(pt); H = STRtree(g['G']); B = g['rec']; where = STRtree(shapely.points([b['r'][0][:2] for b in B])); floors = np.array([b['a']*max(1., b['h']/3.3) for b in B])
    for i in idx:
        r, l = roads[i], thin[i]; hw = r['w']/2
        if i in gap or r['k'] == 'ped' or r.get('mk') == 2 or l.length < 30 or not any(side[i]) or (r.get('pk') or {}).get('o') in ('perpendicular', 'diagonal'): continue
        j = T.query(l, predicate='dwithin', distance=hw+4.2)
        if len(j) < 3: continue
        s = l.project(pt[j]); d = l.distance(pt[j]); a, b = (shapely.get_coordinates(l.interpolate(q)) for q in (np.maximum(s-.5, 0), np.minimum(s+.5, l.length))); t = b-a; o = C[j, :2]-(a+b)/2; left = t[:, 0]*o[:, 1]-t[:, 1]*o[:, 0] > 0; ok = (d > hw-.8) & (s > 3) & (s < l.length-3)
        row = [ok & left, ok & ~left]
        if max(m.sum() for m in row) < max(3, l.length/26): continue
        c = l.interpolate(.5, normalized=True)
        if floors[where.query(c, predicate='dwithin', distance=60)].sum() > DENSE*math.pi*60**2: continue
        v = []; at = np.arange(5, l.length-4, 9.); p, q = (shapely.get_coordinates(l.interpolate(e)) for e in (np.maximum(at-.5, 0), np.minimum(at+.5, l.length))); n = (q-p)/np.maximum(np.hypot(*(q-p).T), 1e-6)[:, None]; n = np.column_stack([-n[:, 1], n[:, 0]])
        for k, sg in ((0, 1), (1, -1)):
            if not side[i][k] or row[k].sum() < max(3, l.length/26): v.append(0.); continue
            w = float(np.clip(np.median(d[row[k]])-hw+.8, 1.5, 2.6))
            for w in (w, 1.5):      # the houses must leave room for the pavement
                shut = np.zeros(len(at), bool); shut[H.query(shapely.points((p+q)/2+n*sg*(hw+w+PATH/2)), predicate='dwithin', distance=PATH/2+.3)[0]] = True
                if shut.mean() < .12: break
            v.append(round(w, 2) if shut.mean() < .12 else 0.)
        if any(v): out[i] = tuple(v)
    return out


def paved(g):
    """where the strip is interrupted: crossings, stops, and the ways that lead across it"""
    P = []
    for n, r in (('f', 2.4), ('g', 7.)):
        for e in smallways.extra(g, n):
            t = e.get('tags') or {}
            if e['type'] == 'node' and (t.get('highway') in ('crossing', 'bus_stop') or t.get('public_transport') == 'platform' or t.get('railway') in ('tram_stop', 'crossing')): p = Point(g['proj'](e['lat'], e['lon'])); P += [p.buffer(2.4 if t.get('highway') == 'crossing' or t.get('railway') == 'crossing' else r+4)] if g['WORLD'].buffer(20).contains(p) else []
    return unary_union(P) if P else Polygon()


def beside(l, hw, sides, v, wide, bridge):
    """pavement, kerbstone and crossings of the strip of a street; sides: width of the pavement right and left, wide: what streets.py makes of it"""
    out = []
    for sg, q, w in ((1, sides[0], v[0]), (-1, sides[1], v[1])):
        if not q: continue
        if not w: out.append(l.buffer(sg*(hw+wide(q)), single_sided=True, quad_segs=4)); continue
        band = l.buffer(sg*(hw+w), single_sided=True, quad_segs=4); out += [l.buffer(sg*(hw+w+min(wide(q), PATH)), single_sided=True, quad_segs=4).difference(band), l.buffer(sg*(hw+KERB), single_sided=True, quad_segs=4)]
        if bridge.intersects(band): out.append(band.intersection(bridge))
    return unary_union(out) if out else Polygon()


def lawn(g, rows, roads, thin, taken):
    """the grass itself"""
    if not rows: return Polygon()
    band = unary_union([thin[i].buffer(sg*(roads[i]['w']/2+w), single_sided=True, quad_segs=4) for i, v in rows.items() for sg, w in ((1, v[0]), (-1, v[1])) if w]); shapely.prepare(band); ways = [b for q in (g['WAYS'].W if g.get('WAYS') else ()) for b in [q['l'].buffer(q['w']/2+.05, cap_style='flat')] if band.intersects(b)]
    return band.difference(unary_union([taken, *ways])).buffer(-.2, quad_segs=2).buffer(.2, quad_segs=2)
