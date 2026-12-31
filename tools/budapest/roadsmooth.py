"""Streets as they are laid out, not as they are clicked into the map: the corners of the map's polylines become curves and its small zigzags go.
  S = smooth(ways, proj, keep)      used by build_data.py; {id: points} for the ways it changed
Nothing moves where three or more arms meet, nor on bridges, ramps and tunnels (`keep`: ids that stay as mapped). No point of a street moves more than
about MOST metres. Where one way ends and the next begins (only a tag changes there) both are rounded as one. Widths of curves are rules, not measured.
  python roadsmooth.py               tests itself"""
import math
from collections import Counter
import numpy as np

MOST, ZIG, LONG, SHARP, PER = 1.0, .4, 25., 100., 3.      # m off a corner; m off a zigzag; longest run into a curve; a turn that stays a corner; degrees a piece


def key(p): return (round(p[0], 1), round(p[1], 1))


def straighten(p, fixed):
    """zigzags: where the line turns one way and at once the other, the points go towards the line between their neighbours, but never far"""
    first = p; p = p.copy(); d = np.diff(p, axis=0); side = np.sign(d[:-1, 0]*d[1:, 1]-d[:-1, 1]*d[1:, 0]); zz = np.zeros(len(side), bool); other = side[1:]*side[:-1] < 0; zz[1:] |= other; zz[:-1] |= other
    for _ in range(3):
        a, b, c = p[:-2], p[1:-1], p[2:]; d = c-a; t = np.clip(((b-a)*d).sum(1)/np.maximum((d*d).sum(1), 1e-9), 0, 1)[:, None]; u, v = b-a, c-b
        gentle = (u*v).sum(1) > .94*np.hypot(*u.T)*np.hypot(*v.T)      # under 20 degrees
        q = b+(a+d*t-b)*.5*(gentle & zz & ~fixed[1:-1])[:, None]; off = q-first[1:-1]; n = np.hypot(*off.T)[:, None]; p[1:-1] = first[1:-1]+off*np.minimum(1, ZIG/np.maximum(n, 1e-9))
    return p


def curve(a, v, b):
    """the curve that takes the place of the corner a-v-b: points from the side of a to the side of b, or None"""
    u, w = v-a, b-v; lu, lw = math.hypot(*u), math.hypot(*w)
    if lu < .05 or lw < .05: return None
    u, w = u/lu, w/lw; turn = math.acos(max(-1., min(1., float(u@w))))
    if not math.radians(2) < turn < math.radians(SHARP): return None
    d = min(lu/2, lw/2, LONG, 2*MOST/math.sin(turn/2)); P, Q = v-u*d, v+w*d
    n = 2*max(1, math.ceil(math.degrees(turn)/PER/2))      # even, so that the middle is one of the points
    t = np.linspace(0, 1, n+1)[:, None]; return (1-t)**2*P+2*t*(1-t)*v+t**2*Q


def smooth(ways, proj, keep=()):
    """ways: [(id, [map points])], every street of the map, also those that stay as they are: their nodes hold the others"""
    P = {i: np.array([proj(q['lat'], q['lon']) for q in g], float) for i, g in ways if len(g) > 1}
    arms = Counter(); held = set(); ends = {}
    for i, p in P.items():
        for j, q in enumerate(p): arms[key(q)] += 1 if j in (0, len(p)-1) else 2
        if i in keep: held.update(map(key, p))
        else:
            for end, nxt in ((0, 1), (-1, -2)): ends.setdefault(key(p[end]), []).append((i, nxt))
    held.update(k for k, n in arms.items() if n > 2)
    S = {}
    for i, p in P.items():
        if i in keep or len(p) < 2: continue
        S[i] = straighten(p, np.array([key(q) in held for q in p])) if len(p) > 2 else p
    out = {}
    for i, p in S.items():
        raw = P[i]; q = [p[0]]
        for j in range(1, len(p)-1):
            c = None if key(raw[j]) in held else curve(p[j-1], p[j], p[j+1])
            q += [p[j]] if c is None else list(c)
        q.append(p[-1])
        for end in (0, -1):      # a way that goes on in exactly one other way: each takes its half of the curve between them
            k = key(raw[end])
            if k in held or arms[k] != 2 or len(ends.get(k, ())) != 2: continue
            other = [e for e in ends[k] if e[0] != i]
            if not other: continue
            j, nxt = other[0]; c = curve(S[j][nxt], raw[end], p[1 if end == 0 else -2])
            if c is None: continue
            half = list(c[len(c)//2:])
            if end == 0: q[:1] = half
            else: q[-1:] = half[::-1]
        q = np.array(q); q = q[np.r_[True, np.hypot(*np.diff(q, axis=0).T) > .02]]
        if len(q) > 1 and (len(q) != len(raw) or np.abs(q-raw).max() > .01): out[i] = [tuple(v) for v in q.tolist()]
    return out


if __name__ == '__main__':
    import shapely
    xy = lambda a, b: (a, b); g = lambda *p: [dict(lat=a, lon=b) for a, b in p]
    S = smooth([(1, g((0, 0), (30, 0), (30+28, 10)))], xy); l = shapely.LineString(S[1]); assert S[1][0] == (0, 0) and len(S[1]) > 5 and l.distance(shapely.Point(30, 0)) <= MOST+1e-6
    d = np.diff(np.array(S[1]), axis=0); a = np.degrees(np.arctan2(d[1:, 1], d[1:, 0])-np.arctan2(d[:-1, 1], d[:-1, 0])); assert np.abs(a).max() < 6, a      # no corner is left
    A = smooth([(1, g((0, 0), (30, 0))), (2, g((30, 0), (58, 10)))], xy); assert np.allclose(A[1][-1], A[2][0]) and A[1][-1] != (30, 0)      # two ways, one curve
    B = smooth([(1, g((0, 0), (30, 0), (60, 10))), (2, g((30, 0), (30, -20)))], xy); assert 1 not in B or (30., 0.) in B[1]      # a junction stays
    z = smooth([(1, g((0, 0), (10, .3), (20, -.3), (30, .3), (40, 0)))], xy)[1]; assert max(abs(y) for x, y in z if 10 < x < 30) < .15, z
    assert smooth([(1, g((0, 0), (30, 0), (30, 30)))], xy, {1}) == {}; print('roadsmooth ok')
