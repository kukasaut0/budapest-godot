"""Overhead wires of the trolleybuses. Mapped: the streets that have them (trolley_wire=yes, 1,080 ways). Guessed: that they hang over the right-hand lane, which turns have
wires at a junction (straight on where that is possible, else every turn up to 120 degrees), and what carries them: span wires every 27 m from house to house, from lamp
masts, or from steel poles where neither is near."""
import math
from collections import defaultdict
import numpy as np, shapely
from shapely.geometry import LineString, Point
import lanes
HIGH, HALF, GAP = 5.6, .3, 27.      # height of the wires as the poles of the buses in transit_kit.gd reach it, half the distance of the two, distance of the span wires
key = lambda q: (round(float(q[0]), 1), round(float(q[1]), 1))


def unit(v): return v/max(float(np.hypot(*v)), 1e-6)
def beside(P, off):
    """the line of points P moved off metres to the right (z points south)"""
    D = np.diff(P, axis=0); D /= np.maximum(np.hypot(*D.T), 1e-6)[:, None]; N = np.column_stack([-D[:, 1], D[:, 0]]); a, b = np.vstack([N[:1], N]), np.vstack([N, N[-1:]]); m = a+b; m /= np.maximum(np.hypot(*m.T), .3)[:, None]
    return P+m*(off/np.clip((m*b).sum(1), .5, 1))[:, None]
def lane(r, back):
    """metres from the middle of the street to the wires, to the right as the driver sees it"""
    if r.get('mk') and r.get('lf'): return lanes.centres(r, back)[-1]
    return r['w']/2-min(r['w']/4, 1.9) if r['one'] else r['w']/4
def bend(a, u, b, v, n=6):
    """curve from a in direction u to b in direction v"""
    k = np.hypot(*(b-a))*.38; t = np.linspace(0, 1, n)[1:-1, None]; return (1-t)**3*a+3*(1-t)**2*t*(a+u*k)+3*(1-t)*t*t*(b-v*k)+t**3*b


def build(lp):
    """lp: the lamps, already in place (lamps.py)"""
    g = lp.g; roads = g['roads']; use = [i for i, r in enumerate(roads) if r.get('tw') and r['k'] in ('main', 'minor') and len(r['p']) > 3]
    if not use: return
    P = {i: np.reshape(roads[i]['p'], (-1, 2)) for i in use}; arms = defaultdict(int)
    for p in P.values():
        for k, q in enumerate(p): arms[key(q)] += 1 if k in (0, len(p)-1) else 2
    level = lambda r, i: (lambda s: (lambda q, v: float(np.interp(v, s, r['y']))))(np.r_[0, np.cumsum(np.hypot(*np.diff(P[i], axis=0).T))]) if r['br'] or r.get('dip') else lambda q, v: float(g['ground'](*q))
    masts = [(x, y, z) for k, x, y, z, *_ in lp.inst if k == lp.KN['mast']]; mast_t = shapely.STRtree([Point(x, z) for x, _, z in masts]); lines = []; ins, outs = defaultdict(list), defaultdict(list); spans = poles = 0
    def pair(q, y):
        """the two wires along points q (x, z) at heights y"""
        for e in (-HALF, HALF): w = beside(q, e); lp.wires.extend((a[0], u, a[1], b[0], v, b[1], .008, 0.) for a, b, u, v in zip(w, w[1:], y, y[1:]))
    def hold(p, n, r, y, reach):
        """what carries the span wire on the side n of the street: house, lamp mast, pole; its point and height"""
        nonlocal poles
        w = lp.wall(p, n, reach+8) if not r['br'] else None
        if w and w[1] > 6.6: q = p+n*w[0]; return (*q, float(g['ground'](*q))+min(w[1]-.6, 7.4))
        for k in mast_t.query(Point(p+n*reach), predicate='dwithin', distance=9):
            x, h, z = masts[k]; v = np.array([x, z])-p
            if float(v@n) > reach-1.2: return x, z, h+7.2
        for off in (.7, 1.1, 1.7) if not r['br'] else (-.5,):
            q = p+n*(reach+off); c = Point(q)
            if not shapely.contains_xy(g['WORLD'], *q) or lp.rail(q) or not r['br'] and (lp.inside(lp.drive_t, *q) or len(lp.build_t.query(c, predicate='dwithin', distance=.4)) or shapely.contains_xy(lp.hole, *q)) or not lp.free(*q, 1.2): continue
            base = y if r['br'] else float(g['ground'](*q)); lp.put('spanpole', *q, math.atan2(-n[0], -n[1]), 0, base if r['br'] else None); poles += 1; return *q, base+7.3
    for i in use:
        r, p = roads[i], P[i]; high = level(r, i); hang = HIGH-(.9 if r.get('dip') else 0); s = np.r_[0, np.cumsum(np.hypot(*np.diff(p, axis=0).T))]; cut = [k for k in range(len(p)) if k in (0, len(p)-1) or arms[key(p[k])] > 2]
        for a, b in zip(cut, cut[1:]):
            q, L = p[a:b+1], s[b]-s[a]
            if L < 3: continue
            ends = [min(9. if arms[key(e)] > 2 else 5., .32*L) if arms[key(e)] > 1 else 0. for e in (q[0], q[-1])]; l = LineString(q); v = np.unique(np.r_[ends[0], np.arange(ends[0]+18, L-ends[1]-6, 18), (s[a:b+1]-s[a])[(s[a:b+1]-s[a] > ends[0]+1) & (s[a:b+1]-s[a] < L-ends[1]-1)], L-ends[1]]); C = np.array([l.interpolate(x).coords[0] for x in v])
            offs = []
            for back in (False, True)[:1 if r['one'] else 2]:
                off = lane(r, back); m = beside(C[::-1] if back else C, off); y = [high(c, s[a]+x)+hang for c, x in zip(C, v)]; y = y[::-1] if back else y; pair(m, y); offs.append(-off if back else off)
                j = len(lines); lines.append((m[0], unit(m[1]-m[0]), y[0], m[-1], unit(m[-1]-m[-2]), y[-1], i)); e, f = (q[-1], q[0]) if back else (q[0], q[-1]); outs[key(e)].append(j); ins[key(f)].append(j)
            for x in np.arange(min(GAP/2, L/2), L, GAP):
                c, d, n = lp.frame(l, x); y = high(c, s[a]+x); A, B = hold(c, n, r, y, r['w']/2), hold(c, -n, r, y, r['w']/2); top = y+hang+.42
                if not A and not B: continue
                spans += 1; O = sorted(offs, reverse=True); row = [(*(c+n*o), top) for o in O]
                if A and B: line = [A, *row, B]
                else: line = [A, *row] if A else [*row, B]      # an arm from one side
                lp.wires += [(u[0], u[2], u[1], w[0], w[2], w[1], .007 if A and B else .02, 0.) for u, w in zip(line, line[1:])]
                for x_, z_, t in row: lp.wires += [(x_+n[0]*e, t, z_+n[1]*e, x_+n[0]*e, y+hang, z_+n[1]*e, .012, 0.) for e in (-HALF, HALF)]+[(x_-n[0]*HALF, t, z_-n[1]*HALF, x_+n[0]*HALF, t, z_+n[1]*HALF, .012, 0.)]
    turn = lambda i, j: math.degrees(math.acos(np.clip(float(lines[i][4]@lines[j][1]), -1, 1))); n = 0
    for k, I in ins.items():
        J = outs.get(k, ()); ok = [(i, j, turn(i, j)) for i in I for j in J]; ok = [(i, j, t) for i, j, t in ok if t < 120 and not (lines[i][6] == lines[j][6] and t > 90)]; far = {i for i, _, t in ok if t < 35}; near = {j for _, j, t in ok if t < 35}
        for i, j, t in ok:
            if t >= 35 and i in far and j in near: continue
            a, u, ya, b, v, yb = *lines[i][3:6], *lines[j][:3]
            if np.hypot(*(b-a)) < .05: continue
            m = np.vstack([a, bend(a, u, b, v) if t > 8 or np.hypot(*(b-a)) > 4 else np.empty((0, 2)), b]); pair(m, np.linspace(ya, yb, len(m))); n += 1
    print(f'trolleybus wires: {len(lines)} lengths, {n} joins, {spans} span wires, {poles} poles')
