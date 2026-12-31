"""Roofs of L-, T- and U-shaped houses: the outline is taken apart into rectangular wings, each with its own ridge and gable ends; where wings meet, the higher surface wins, which gives the valleys.
roof(g, slope, most, near, hips) -> (roof triangles, end wall triangles), points (x, height above the eaves, z), or None if the outline is no such shape.
near: the houses standing against it; an end wall with a neighbour is always a gable. hips: free ends slope too, as on street corners; 'half': only their upper part does, above a cut-off gable. Yards inside are allowed."""
import math
import numpy as np, shapely
from shapely import affinity
from shapely.geometry import Polygon, box


def lines(v, gap=.7):
    """close coordinates become one"""
    v = np.sort(v); out = [[v[0]]]
    for a in v[1:]:
        if a-out[-1][-1] < gap: out[-1].append(a)
        else: out.append([a])
    return [q[0] if k == 0 else q[-1] if k == len(out)-1 else float(np.mean(q)) for k, q in enumerate(out)]


def split(g):
    """wings [x0, y0, x1, y1, ridge along x?] of an outline whose walls follow the axes"""
    c = np.concatenate([np.array(r.coords) for r in (g.exterior, *g.interiors)]); X, Y = lines(c[:, 0]), lines(c[:, 1])
    if min(len(X), len(Y)) < 2 or len(X) > 11 or len(Y) > 11: return None
    cell = np.array([[box(a, d, b, e).intersection(g).area/((b-a)*(e-d)) > .85 for d, e in zip(Y, Y[1:])] for a, b in zip(X, X[1:])]); size = np.outer(np.diff(X), np.diff(Y)); todo = cell.copy(); W = []
    while todo.any() and len(W) < 7:
        best = (0,)
        for i in range(len(X)-1):
            for j in range(i+1, len(X)):
                for k in range(len(Y)-1):
                    for l in range(k+1, len(Y)):
                        if min(X[j]-X[i], Y[l]-Y[k]) < 2.6 or not cell[i:j, k:l].all(): continue
                        new = (size*todo)[i:j, k:l].sum(); best = max(best, (round(new, 3), round(float(size[i:j, k:l].sum()), 3), i, j, k, l))
        if best[0] < 4: break
        _, _, i, j, k, l = best; W.append([X[i], Y[k], X[j], Y[l], X[j]-X[i] >= Y[l]-Y[k]]); todo[i:j, k:l] = False
    if not W or shapely.union_all([box(*w[:4]) for w in W]).intersection(g).area < .92*g.area: return None
    return W


def roof(g, slope, most, near=(), hips=False):
    if len(g.interiors) > 2 or len(g.exterior.coords) > 48: return None
    c = np.array(g.exterior.coords); d = np.diff(c, axis=0); n = np.hypot(*d.T); k = int(np.argmax(n)); turn = math.atan2(d[k, 1], d[k, 0]); o = tuple(c[k]); g = affinity.rotate(g, -turn, origin=o, use_radians=True)
    a = np.abs(np.sin(2*(np.arctan2(d[:, 1], d[:, 0])-turn)))
    if (n*(a > .3)).sum() > .12*n.sum(): return None      # too many slanting walls
    W = split(g)
    if not W: return None
    others = [affinity.rotate(q, -turn, origin=o, use_radians=True) for q in near]; party = lambda a, b: sum(shapely.LineString([a, b]).buffer(.7).intersection(q).area for q in others)/(.7*math.dist(a, b)) > .4 if others else False
    if len(W) == 1 and others:      # in a closed row the ridge follows the street
        x0, y0, x1, y1, _ = W[0]; ex = party((x0, y0), (x0, y1))+party((x1, y0), (x1, y1)); ey = party((x0, y0), (x1, y0))+party((x0, y1), (x1, y1))
        if ex != ey and max(x1-x0, y1-y0) < 2.2*min(x1-x0, y1-y0): W[0][4] = ex > ey
    half = [(w[3]-w[1] if w[4] else w[2]-w[0])/2 for w in W]
    if max(half) > 8.5: return None
    W0 = [list(w) for w in W]
    for i in sorted(range(len(W)), key=lambda i: half[i]):      # a lower wing ends at the ridge of the higher one it runs into
        for j in range(len(W)):
            w, v = W[i], W[j]
            if i == j or w[4] == v[4] or half[j] < half[i]-.01 or half[j] < half[i]+.01 and j > i: continue
            lo, hi = (0, 2) if w[4] else (1, 3); p, q = (1, 3) if w[4] else (0, 2); mid = (v[lo]+v[hi])/2
            if w[q] < v[p]+.3 or w[p] > v[q]-.3: continue
            if w[lo] < mid < w[hi]:
                if w[hi] <= v[hi]+.8: w[hi] = mid
                elif w[lo] >= v[lo]-.8: w[lo] = mid
    whole = [list(w) for w in W0]
    low = .45 if hips == 'half' else 0.; s = min(slope, most/max(half)); F = []      # faces: (outline, height as (cx, cy, c0), wing); low: how much of its height a free end keeps as a gable
    for i, w in enumerate(W):
        x0, y0, x1, y1, along = w; m = (y0+y1)/2 if along else (x0+x1)/2
        a0, a1, b0, b1 = (x0, x1, y0, y1) if along else (y0, y1, x0, x1); r = (b1-b0)/2; P = (lambda a, b: (a, b)) if along else (lambda a, b: (b, a)); w0 = whole[i]; lo, hi = (0, 2) if along else (1, 3)      # a along the ridge, b across
        free = [hips and w[e] == w0[e] and not party(P(w[e], b0), P(w[e], b1)) for e in (lo, hi)]
        w = r*(1-low)
        if a1-a0 < w*(sum(free)+.05): free = [False, False]
        e0, e1 = a0+w*free[0], a1-w*free[1]; cut = lambda b: ([P(a1, b)]*bool(free[1] and low), [P(a0, b)]*bool(free[0] and low)); plane = lambda ca, cb, k: (ca, cb, k) if along else (cb, ca, k)
        (q1, q0), (q3, q2) = cut(m-w), cut(m+w); F += [(Polygon([P(a0, b0), P(a1, b0), *q1, P(e1, m), P(e0, m), *q0]), plane(0, s, -s*b0), i), (Polygon([P(a0, b1), P(a1, b1), *q3, P(e1, m), P(e0, m), *q2]), plane(0, -s, s*b1), i)]
        if free[0]: F.append((Polygon([P(a0, m-w), P(e0, m), P(a0, m+w)]), plane(s, 0, s*r*low-s*a0), i))
        if free[1]: F.append((Polygon([P(a1, m-w), P(e1, m), P(a1, m+w)]), plane(-s, 0, s*r*low+s*a1), i))
    H = lambda h, p: max(h[0]*p[0]+h[1]*p[1]+h[2], 0.); top, ends, seen, laid = [], [], [], []; back = lambda p, y: (o[0]+(p[0]-o[0])*math.cos(turn)-(p[1]-o[1])*math.sin(turn), y, o[1]+(p[0]-o[0])*math.sin(turn)+(p[1]-o[1])*math.cos(turn)); edge = g.boundary; shapely.prepare(edge)
    def put(R, h):
        for p in ([R] if R.geom_type == 'Polygon' else getattr(R, 'geoms', [])):
            if p.geom_type != 'Polygon' or p.area < .03: continue
            seen.append(p); laid.append((p, h))
            for t in shapely.constrained_delaunay_triangles(p).geoms: top.append([back(q, H(h, q)) for q in t.exterior.coords[:3]])
            r = list(shapely.geometry.polygon.orient(p).exterior.coords)
            for u, v in zip(r, r[1:]):
                hu, hv = H(h, u), H(h, v)
                if max(hu, hv) < .12 or math.dist(u, v) < .02 or not all(edge.dwithin(shapely.Point(q), .04) for q in (u, v, ((u[0]+v[0])/2, (u[1]+v[1])/2))): continue
                out = back((o[0]+v[1]-u[1], o[1]-(v[0]-u[0])), 0); out = np.subtract(out, (o[0], 0, o[1])); A, B, C, D = back(u, 0), back(v, 0), back(v, hv), back(u, hu)
                for t in ((A, B, C), (A, C, D)):
                    x = np.cross(np.subtract(t[1], t[0]), np.subtract(t[2], t[0]))
                    if np.hypot(x[0], x[2]) > 1e-6: ends.append(t if x@out < 0 else (t[0], t[2], t[1]))
    big = 200.
    for f, h, i in F:
        R = f.intersection(g)
        for e, k, j in F:
            if j == i or R.is_empty or not e.intersects(R): continue
            a, b, z = k[0]-h[0], k[1]-h[1], k[2]-h[2]; r = math.hypot(a, b)      # the other one is higher where a x + b y + z > 0
            if r < 1e-9: cut = e if z > 1e-6 or abs(z) <= 1e-6 and j < i else None
            else: ux, uy = a/r, b/r; px, py = -z*ux/r, -z*uy/r; cx, cy = R.centroid.coords[0]; t = (cx-px)*-uy+(cy-py)*ux; px -= uy*t; py += ux*t; cut = e.intersection(Polygon([(px-uy*big, py+ux*big), (px+uy*big, py-ux*big), (px+uy*big+ux*big, py-ux*big+uy*big), (px-uy*big+ux*big, py+ux*big+uy*big)]))
            if cut is not None: R = R.difference(cut)
        put(R, h)
    rest = g.difference(shapely.union_all(seen).buffer(.01)) if seen else g; put(rest, (0, 0, 0))
    steps(laid, g, H, back, o, ends)
    return top, ends


def steps(laid, whole, H, back, o, ends, least=.12):
    """walls inside the outline: where the roof of a higher wing ends above that of a lower one"""
    P = np.array([*(p for p, _ in laid), whole.buffer(1).difference(whole)], object); laid = [*laid, (None, (0, 0, 0))]; edge = whole.boundary; shapely.prepare(edge)      # the last one is the ground outside
    for i, (p, h) in enumerate(laid[:-1]):
        r = np.array(shapely.geometry.polygon.orient(p).exterior.coords); d = np.diff(r, axis=0); n = np.hypot(*d.T); ok = n > .1; u, d, n = r[:-1][ok], d[ok]/n[ok, None], n[ok]
        if not len(u): continue
        out = np.stack([d[:, 1], -d[:, 0]], 1); a, b = u+d*.01+out*.015, u+d*(n[:, None]-.01)+out*.015; L = shapely.linestrings(np.stack([a, b], 1)); ok = ~np.all([shapely.dwithin(edge, shapely.points(q), .04) for q in (u, u+d*n[:, None], u+d*n[:, None]/2)], axis=0)      # those are walls already. a hair outside the face: what lies there is the neighbour
        for k in np.flatnonzero(ok):
            for j in np.flatnonzero(shapely.intersects(P, L[k])):
                if j == i: continue
                g = laid[j][1]; m = shapely.intersection(L[k], P[j])
                for q in getattr(m, 'geoms', [m]):
                    if q.geom_type != 'LineString' or q.length < .05: continue
                    v, w = (np.array(c)-out[k]*.015 for c in (q.coords[0], q.coords[-1])); D = [H(h, c)-H(g, c) for c in (v, w)]
                    if max(D) < least: continue
                    if min(D) < 0: c = v+(w-v)*D[0]/(D[0]-D[1]); v, w = (c, w) if D[0] < 0 else (v, c)
                    A, B, C, E = back(v, H(g, v)), back(w, H(g, w)), back(w, H(h, w)), back(v, H(h, v)); face = np.subtract(back(np.array(o)+out[k], 0), (o[0], 0, o[1]))
                    for t in ((A, B, C), (A, C, E)):
                        x = np.cross(np.subtract(t[1], t[0]), np.subtract(t[2], t[0]))
                        if np.hypot(x[0], x[2]) > 1e-3: ends.append(t if x@face < 0 else (t[0], t[2], t[1]))


if __name__ == '__main__':      # measures itself: the roof must cover the outline once, without holes
    L = Polygon([(0, 0), (14, 0), (14, 6), (6, 6), (6, 12), (0, 12)]); T = Polygon([(0, 0), (18, 0), (18, 8), (12, 8), (12, 14), (7, 14), (7, 8), (0, 8)]); U = Polygon([(0, 0), (20, 0), (20, 12), (15, 12), (15, 6), (5, 6), (5, 12), (0, 12)])
    for name, p in (('L', L), ('T', T), ('U', U), ('L turned', affinity.rotate(L, 33)), ('yard', box(0, 0, 40, 30).difference(box(12, 11, 28, 20))), ('yard, hips', box(0, 0, 40, 30).difference(box(12, 11, 28, 20))), ('L, hips', L), ('box, hips', box(0, 0, 14, 8)), ('box, half', box(0, 0, 14, 8)), ('L, half', L), ('T, half', T)):
        t, e = roof(p, .68, 4.6, (), 'half' if 'half' in name else 'hips' in name); flat = [Polygon([(q[0], q[2]) for q in k]) for k in t]; print(name, 'triangles', len(t), len(e), 'outline %.2f covered %.2f laid %.2f' % (p.area, shapely.union_all(flat).area, sum(f.area for f in flat)), 'ridge %.2f' % max(q[1] for k in t for q in k))
