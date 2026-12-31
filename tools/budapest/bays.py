"""Parking bays mapped one by one (amenity=parking_space): asphalt, their painted lines, the sign of bays for disabled drivers and the cars in them.
Real: place, outline, direction and kind of every bay. Guessed: which bays are taken, and that the lines are white. Called by smallways.py and grounds.py."""
import json, math
import numpy as np, shapely
from shapely.geometry import LineString, Polygon
from shapely.strtree import STRtree
SOFT = set('grass grass_paver gravel fine_gravel ground dirt earth sand unpaved compacted'.split()); BLUE, PALE = (.045, .13, .36), (.80, .80, .78)


class Bays:
    def __init__(s, g, area, file):
        E = [e for e in json.load(open(file))['elements'] if e['type'] == 'way' and e['tags'].get('amenity') == 'parking_space'] if file.exists() else []; s.p, s.b = [], []; houses = STRtree(g['G'])
        for e in E:
            t = e['tags']; p = g['way_poly'](e)
            if p is None or not p.is_valid or p.is_empty or not 5 < p.area < 400 or t.get('level', '0') not in ('0', '') or t.get('parking') in ('underground', 'multi-storey', 'rooftop') or t.get('covered', 'no') != 'no' and t.get('indoor', 'no') != 'no' or not p.intersects(area): continue
            if any(g['G'][i].intersection(p).area > .4*p.area for i in houses.query(p, predicate='intersects')): continue
            c = np.array(p.minimum_rotated_rectangle.exterior.coords)[:4]; a, b = c[1]-c[0], c[2]-c[1]; m = c.mean(0)
            if np.hypot(*a) < np.hypot(*b): a, b = b, a
            L, W = float(np.hypot(*a)), float(np.hypot(*b)); a, b = a/L, b/max(W, .01); n = max(round(g['num'](t.get('capacity')) or 1), 1); n = n if n > 1 else max(round(L/2.6), 1) if L > 7.2 and W > 3.8 else max(round(L/5.6), 1); kind = t.get('parking_space', ''); soft = t.get('surface', '').split(':')[0] in SOFT
            across = n > 1 and L/n < 4.2      # a row of bays drawn as one: the cars stand across it
            for k in range(min(n, 60)):
                q = m+a*L*((k+.5)/n-.5); d, u, l, w = (b, a, W, L/n) if across else (a, b, L/n, W)
                if l < 3.4 or w < 1.6: continue
                s.b.append((*q, *d, l, w, kind, soft)); s.p.append(shapely.Polygon([q+d*l/2+u*w/2, q-d*l/2+u*w/2, q-d*l/2-u*w/2, q+d*l/2-u*w/2]))
        s.p = np.array(s.p, object); s.t = STRtree(s.p)
    def hard(s): return [p for p, b in zip(s.p, s.b) if not b[7]]
    def on(s, lines, m=.5):
        """which of the lines (cars) reach into a bay"""
        out = np.zeros(len(lines), bool)
        if len(s.p) and len(lines): out[s.t.query(lines, predicate='dwithin', distance=m)[0]] = True
        return out
    def paint(s, line):
        """line(points, width, colour) of grounds.py"""
        done = set(); n = 0
        for (x, z, dx, dz, l, w, kind, soft), p in zip(s.b, s.p):
            if soft: continue
            c, d = np.array((x, z)), np.array((dx, dz)); u = np.array((-dz, dx)); E = [(c+u*w/2*q-d*l/2, c+u*w/2*q+d*l/2) for q in (-1, 1)]
            for q in (-1, 1):      # an end is painted where another bay follows in the same line, as with bays along the kerb
                f = c+d*q*(l/2+.6)
                if any(i for i in s.t.query(shapely.Point(f), predicate='within') if abs(s.b[i][2]*dx+s.b[i][3]*dz) > .95): E.append((c+d*q*l/2-u*w/2, c+d*q*l/2+u*w/2))
            for a, b in E:
                m = (a+b)/2; k = [(round(m[0]*2.5)+i, round(m[1]*2.5)+j) for i in (-1, 0, 1) for j in (-1, 0, 1)]
                if any((*q, abs(np.dot(b-a, d)) > 1) in done for q in k): continue
                done.add((*k[4], abs(np.dot(b-a, d)) > 1)); line([a, b], .11, PALE); n += 1
            if kind == 'disabled':
                r = min(w*.36, .85); line([c-d*r, c+d*r], r*2, BLUE, .008); P = lambda a_, b_: c+d*a_*r+u*b_*r      # wheelchair: head, back, seat and leg, wheel
                line([P(.72, -.12), P(.52, -.12)], r*.22, PALE, .016); line([P(.45, -.12), P(-.05, -.08), P(-.08, .32), P(-.52, .42)], r*.13, PALE, .016); line([P(-.28+.36*math.cos(t), -.08+.36*math.sin(t)) for t in np.linspace(1.9, 5.6, 9)], r*.10, PALE, .016)
        return n
    def cars(s, rng):
        """x, z and direction of the cars that stand in the bays; near each other bays fill alike"""
        out = []
        for x, z, dx, dz, l, w, kind, soft in s.b:
            f = .35+.6*((math.floor(x/70)*.618034+math.floor(z/70)*.754878) % 1); r = rng.random(3)
            if r[0] < (f*.45 if kind in ('disabled', 'charging') else f) and l > 4: q = 1 if r[1] < .7 else -1; o = (r[2]-.5)*min(l-4.3, .6) if l > 4.3 else 0; out.append((x+dx*o, z+dz*o, dx*q, dz*q))
        return out
