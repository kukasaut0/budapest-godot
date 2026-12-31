"""Doors of houses. Mapped (e.json, mapdata.py): 16,700 entrances with their place and kind. Guessed: for houses without one, a door in the wall towards the street
or the nearest path, one for about every 20 m of a long block of flats; a garage door for every 3 m of a row of garages; all forms and colours.
Writes door_spans.bin: stretches of walls (x0, z0, x1, z1, kind + height over the foot of the wall / 10), which bake_city.gd finds on its walls and facade_detail.gd
draws. Kinds: 2 entrance of a block, 3 door of a house, 4 garage, 5 plain service door. Called by build_data.py, after the streets."""
import json, math, collections, numpy as np, shapely
from shapely.geometry import LineString, Point
from shapely.strtree import STRtree
WIDE = {2: 1.9, 3: 1.1, 4: 2.5, 5: 1.1}; NONE = ('church', 'cathedral', 'basilica', 'chapel', 'synagogue', 'monastery', 'roof', 'carport', 'greenhouse', 'ruins', 'construction', 'container', 'shed', 'tent', 'silo', 'storage_tank', 'transformer_tower', 'grandstand', 'service', 'hut', 'static_caravan', 'toilets', 'kiosk', 'stadium')


def build(g, source, hand):
    rec, ground = g['rec'], g['ground']; W = []; n = collections.Counter(); out = []
    for i, b in enumerate(rec):
        if b.get('big'): continue      # bigshops.py
        if b['y']-min(ground(*b['r'][0][k:k+2]) for k in range(0, len(b['r'][0]), 2)) > 1.2: continue      # begins higher up
        q = np.reshape(b['r'][0], (-1, 2))
        for p0, p1, ro in zip(q, np.roll(q, -1, 0), b['e'][0]):
            L = float(np.hypot(*(p1-p0)))
            if L > 1.5: W.append((i, p0, (p1-p0)/L, L, ro))
    if not W: np.zeros((0, 5), np.float32).tofile(g['OUT']/'door_spans.bin'); return
    lines = np.array([LineString([w[1], w[1]+w[2]*w[3]]) for w in W], object); tree = STRtree(lines); of = np.array([w[0] for w in W])
    held = {}      # the spans taken on each wall
    def door(k, u, kind):
        i, p, d, L, _ = W[k]; w = min(WIDE[kind], L-.3); u = min(max(u, w/2+.12), L-w/2-.12); b = rec[i]; c = p+d*u
        if w < .9: return False
        if kind == 4 or any(m == 4 for _, _, m in held.get(k, ())):      # a garage door gives way to the doors beside it, and a guessed door to a garage
            for a, r, _ in sorted(held.get(k, ())):
                if abs(u-a) < (w+r)/2+.15: u = a+((w+r)/2+.15)*(1 if u >= a else -1)
            if not w/2+.1 < u < L-w/2-.1 or any(abs(u-a) < (w+r)/2+.1 for a, r, _ in held.get(k, ())): return False
            c = p+d*u
        held.setdefault(k, []).append((u, w, kind))
        up = min(max(ground(*c)+.12-b['y'], 0), 3.9)
        if up+2.35 > b['h']: up = max(b['h']-2.4, 0)
        out.append((*(c-d*w/2), *(c+d*w/2), kind+up/10)); return True
    has = set(); inside = g['WORLD']; shapely.prepare(inside)
    for e in sorted(json.load(open(source/'e.json'))['elements'], key=lambda e: e['tags'].get('amenity') == 'parking_entrance') if (source/'e.json').exists() else ():
        x, z = g['proj'](e['lat'], e['lon']); p = Point(x, z); t = 'garage' if e['tags'].get('amenity') == 'parking_entrance' else e['tags'].get('entrance')
        if not inside.contains(p): continue
        k = tree.query(p, predicate='dwithin', distance=.9)
        if not len(k): n['mapped, no wall there'] += 1; continue
        k = min(k, key=lambda j: (lines[j].distance(p)+(.5 if W[j][4] == 2 else 0))); i = W[k][0]; b = rec[i]; has.add(i) if t != 'garage' or b['t'] in ('garage', 'garages') else None      # not the wall between two houses
        if b['id'] in hand or t == 'shop': n['mapped, by hand or a shop'] += 1; continue
        big = (b['f'] or 1) >= 3 or b['a'] > 350; kind = 3 if t == 'home' else 5 if t in ('service', 'emergency', 'exit', 'secondary', 'fire_exit') else 4 if t in ('garage', 'parking') else 2 if big else 3
        n['mapped'] += door(k, lines[k].project(p), kind)
    ways = [LineString(np.reshape(r['p'], (-1, 2))) for r in g['roads'] if r['k'] != 'tram']+[q['l'] for q in (g['WAYS'].W if g.get('WAYS') else ())]; far = np.full(len(W), 99.)
    if ways:
        m = shapely.points([w[1]+w[2]*w[3]/2+np.array([w[2][1], -w[2][0]])*1.2 for w in W]); a, dist = STRtree(ways).query_nearest(m, max_distance=90, all_matches=False, return_distance=True); far[a[0]] = dist      # from a step before the wall
    first = np.searchsorted(of, np.arange(len(rec))); last = np.searchsorted(of, np.arange(len(rec)), side='right')
    for i, b in enumerate(rec):
        if i in has or first[i] == last[i] or b['part'] or b['id'] in hand or b['t'] in NONE or b['s'] == 6: continue
        K = [k for k in range(first[i], last[i]) if W[k][4] not in (2, 4)]
        if not K: continue
        if b['t'] in ('garage', 'garages'):
            K = [k for k in K if W[k][3] > 2.6]
            if not K: continue
            k = min(K, key=lambda k: far[k]-W[k][3]*(.6 if b['t'] == 'garages' else 0)); m = max(int(W[k][3]/3.05), 1) if b['t'] == 'garages' else 1
            for j in range(m): n['garages'] += door(k, W[k][3]*(j+.5)/m, 4)
            continue
        if b['a'] < 38: continue
        street = [k for k in K if W[k][4] in (0, 5)]
        if b['s'] == 1 and any(W[k][3] > 9 for k in street): continue      # facade_detail.gd gives old fronts a gateway
        k = min(K, key=lambda k: far[k]-min(W[k][3], 24)*.55); L = W[k][3]; big = (b['f'] or 1) >= 3 or b['a'] > 420; m = max(int(L/21+.5), 1) if big and (b['f'] or 1) >= 3 else 1; h = b['id']*2654435761 % 2**32 >> 9
        for j in range(m): n['guessed'] += door(k, L*(j+.5)/m if m > 1 or L < 5 else L*(.3, .5, .5, .7)[h % 4], 2 if big else 3)
    np.asarray(out, np.float32).reshape(-1, 5).tofile(g['OUT']/'door_spans.bin'); print('doors', dict(n))
