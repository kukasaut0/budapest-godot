"""Paintings on fire walls. Mapped (g.json): 48 places, some with a name. Guessed: that the picture fills the nearest blank wall, and the picture itself: they are
works of living artists, so none is copied; each wall gets a pattern of its own, only the one of Rubik's cube shows a cube. Called by build_data.py."""
import json, math, re
from collections import Counter
import numpy as np, shapely
from shapely.geometry import LineString, Point, Polygon, box
from shapely.strtree import STRtree
import memorials, meshio, smallways
KIND = ('mural', 'graffiti', 'painting', 'street_art')
PAL = [((.56, .50, .40), (.50, .09, .05), (.62, .30, .04), (.05, .22, .30), (.02, .06, .13), (.12, .34, .33)), ((.60, .56, .48), (.05, .16, .40), (.62, .40, .05), (.52, .12, .16), (.16, .36, .52), (.03, .05, .12)),
       ((.52, .56, .54), (.05, .26, .16), (.36, .46, .10), (.62, .46, .12), (.50, .16, .05), (.02, .08, .08)), ((.62, .52, .46), (.40, .06, .18), (.60, .26, .22), (.14, .10, .32), (.62, .44, .16), (.04, .03, .10))]
ROUND = lambda x, y, r, a=0, b=2*math.pi, n=28: Polygon([(x, y)]*(abs(b-a) < 6.2)+[(x+r*math.cos(a+(b-a)*i/n), y+r*math.sin(a+(b-a)*i/n)) for i in range(n+(abs(b-a) < 6.2))])


def rays(L, H, P, r):
    x, y, R = L*r.uniform(.3, .7), H*r.uniform(.15, .4), 2*math.hypot(L, H); n = int(r.integers(9, 14))*2
    out = [(Polygon([(x, y), (x+R*math.cos(a), y+R*math.sin(a)), (x+R*math.cos(a+math.tau/n), y+R*math.sin(a+math.tau/n))]), P[1+k % 2]) for k in range(n) for a in [k*math.tau/n+.05]]
    q = min(L, H); out += [(ROUND(x, y, q*.24), P[0]), (ROUND(x, y, q*.17), P[3])]
    return out+[(Polygon([(0, -1), *[(u, H*(h+.07*math.sin(u/L*w+s))) for u in np.linspace(0, L, 24)], (L, -1)]), P[c]) for h, w, s, c in ((.22, 7, r.uniform(0, 6), 5), (.12, 9, r.uniform(0, 6), 4))]


def facets(L, H, P, r):
    from scipy.spatial import Delaunay
    c = max(min(L, H)/4, 1.6); g = np.array([(x+r.uniform(-.38, .38)*c, y+r.uniform(-.38, .38)*c) for x in np.arange(-c, L+2*c, c) for y in np.arange(-c, H+2*c, c)]); out = []
    for t in Delaunay(g).simplices: m = g[t].mean(0); k = P[1+int((m[0]/L*2.2+m[1]/H*2.6+r.uniform(0, 1.3)) % 5)]; s = r.uniform(.72, 1.2); out.append((Polygon(g[t]), tuple(min(v*s, .8) for v in k)))
    return out


def waves(L, H, P, r):
    out = []; n = int(r.integers(6, 9)); s, w = r.uniform(0, 6), r.uniform(4, 8)
    for k in range(n, 0, -1): h = H*k/n; out.append((Polygon([(0, -1), *[(u, h+H*.055*math.sin(u/L*w+s+k*.7)+H*.03*math.sin(u/L*w*2.3+k)) for u in np.linspace(0, L, 40)], (L, -1)]), P[k*2 % 5+(k % 2)]))
    return out+[(ROUND(L*r.uniform(.2, .8), H*.86, min(L, H)*.09), P[0])]


def tiles(L, H, P, r):
    n = max(int(round(H/max(min(L, H)/3.2, 1.5))), 2); c = H/n; out = []
    for i in range(int(L/c)+2):
        for j in range(n):
            x, y = i*c, j*c; a, b, d = (P[int(k)] for k in r.permutation(6)[:3]); k = int(r.integers(0, 6)); q = int(r.integers(0, 4)); ox, oy = x+c*(q in (1, 2)), y+c*(q > 1); out.append((box(x, y, x+c, y+c), a)); z = box(x, y, x+c, y+c)
            if k < 2: out += [(ROUND(ox, oy, c).intersection(z), b), (ROUND(ox, oy, c*.55).intersection(z), d)]
            elif k == 2: out += [(ROUND(x+c/2, y+c/2, c*.42), b), (ROUND(x+c/2, y+c/2, c*.2), d)]
            elif k == 3: out.append((Polygon([(ox, oy), (x+c-(ox-x), oy), (ox, y+c-(oy-y))]), b))
            elif k == 4: out += [(ROUND(x+c/2, y, c*.5).intersection(z), b), (ROUND(x+c/2, y+c/2, c*.5).intersection(box(x, y+c/2, x+c, y+c)), d)]
    return out


def cube(L, H, P, r):      # Rubik's cube, seen over a corner
    out = [(ROUND(L/2, H/2, min(L, H)*.62), P[4])]; s = min(L, H)*.38; X, Y = L/2, H*.5; ax = (math.cos(math.radians(30))*s, .5*s); col = [(.62, .03, .03), (.70, .55, .02), (.03, .12, .42), (.02, .30, .08), (.68, .68, .66), (.70, .22, .02)]
    for f, (e1, e2) in enumerate((((ax[0], ax[1]), (0, -s)), ((-ax[0], ax[1]), (0, -s)), ((ax[0], ax[1]), (-ax[0], ax[1])))):
        at = lambda a, b: (X+e1[0]*a+e2[0]*b, Y+e1[1]*a+e2[1]*b); out.append((Polygon([at(0, 0), at(1, 0), at(1, 1), at(0, 1)]), (.012, .012, .014)))
        for i in range(3):
            for j in range(3): a, b, c, d = (i+.09)/3, (i+.91)/3, (j+.09)/3, (j+.91)/3; out.append((Polygon([at(a, c), at(b, c), at(b, d), at(a, d)]), col[int(r.integers(0, 6))]))
    return out


def prepare(g, rec):
    """chooses the walls and makes them blank: [(house, corner, direction, outwards, length, id, name)]"""
    out = []; used = set(); G = [Polygon(np.reshape(b['r'][0], (-1, 2))) for b in rec]; T = STRtree(G)
    for e in smallways.extra(g, 'g'):
        t = e['tags']
        if e['type'] != 'node' or t.get('artwork_type') not in KIND or not memorials.mine(t) or re.search('üvegablak|sgraffito', t.get('name', ''), re.I) or t.get('indoor') == 'yes': continue
        p = Point(g['proj'](e['lat'], e['lon'])); best = None
        for i in T.query(p, predicate='dwithin', distance=4.5):
            b = rec[i]; q = np.reshape(b['r'][0], (-1, 2))
            if b['m'] or b['part'] or b['h'] < 4.5 or b['t'] in ('church', 'roof'): continue
            for k, (p0, p1) in enumerate(zip(q, np.roll(q, -1, 0))):
                L = float(np.hypot(*(p1-p0))); c = b['e'][0][k]
                if L < 5 or (i, k) in used: continue
                w = LineString([p0, p1]).distance(p)+(0 if c in (1, 2) else 2.5)-min(L, 30)*.01
                if best is None or w < best[0]: best = (w, i, k, p0, (p1-p0)/L, L)
        if best is None or best[0] > 4: continue
        _, i, k, p0, d, L = best; o = np.array([d[1], -d[0]]); m = p0+d*L/2; o = -o if G[i].contains(Point(m+o*.3)) else o; used.add((i, k)); rec[i]['e'][0][k] = 2; out.append((i, p0, d, o, L, e['id'], t.get('name', '')))
    return out


def draw(walls, rec, sink, ground):
    n = Counter()
    for i, p0, d, o, L, no, name in walls:
        b = rec[i]; r = np.random.default_rng(no % 2**32); y0 = max(min(ground(*(p0+d*u+o*.5)) for u in (.5, L/2, L-.5)), b['y'])+.35; H = b['y']+b['h']-.45-y0; w = L-.5
        if H < 3.5: n['wall too low'] += 1; continue
        if w > 2.2*H: w = 2.2*H if r.random() < .6 else w
        off = (L-w)/2; P = PAL[int(r.integers(0, 4))]; f = cube if 'rubik' in name.lower() else (rays, facets, waves, tiles)[int(r.integers(0, 4))]; frame = box(0, 0, w, H); left = frame; n[f.__name__] += 1
        for q, c in reversed([(frame, P[0]), *f(w, H, P, r)]):      # from the top layer down, each only where nothing lies on it
            s = q.buffer(0).intersection(left)
            if s.is_empty: continue
            left = left.difference(s)
            for z in shapely.get_parts(s):
                if z.geom_type != 'Polygon' or z.area < .004: continue
                for t in meshio.triangles(z):
                    v = [(p0[0]+d[0]*(off+u)+o[0]*.035, y0+h, p0[1]+d[1]*(off+u)+o[1]*.035) for u, h in t]; m = np.cross(np.subtract(v[1], v[0]), np.subtract(v[2], v[0])); v = v if m[0]*o[0]+m[2]*o[1] < 0 else [v[0], v[2], v[1]]; sink.tri(*v, (max(c[0], .21) if c[1] > 1.2*c[0] else c[0], *c[1:]))      # props.gdshader takes colours without red for glass
    print('murals', dict(n))
