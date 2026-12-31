"""Where each carriageway lies beside the line of the map, worked out once for the whole city, so that roads go on in each other without a step.
The map draws one line per piece of road and does not say where in the road it lies. Drawn alone, each about its own middle, a road that gains a lane grows on both sides and all its
lines jump. Here the lanes that go on are matched at every join, and the pieces are moved sideways (as little as possible, MOST metres at most) until they line up.
  L = table()      {id of the way: dict(p, h, a, b, nd, mt)}: see lanes.py; ways that stay as they are are not in it
  python roadplan.py [test]      writes ../budapest_source/city/roadplan.json, or tests itself
Real: lanes and turn lanes of the map, where roads split. Guessed: a new lane opens on the right unless the turn lanes say otherwise, over OPEN metres.
Bridges, tunnels, what flyovers.py lifts and the places made by hand stay as mapped; their neighbours follow them. After kerbs.py and flyovers.py."""
import json, math, sys, time
from collections import defaultdict
from pathlib import Path
import numpy as np, shapely
from scipy.sparse import coo_matrix
from scipy.sparse.linalg import splu
from shapely.geometry import LineString
from shapely.strtree import STRtree
import kerbs, lanes, roadsmooth
FILE = Path(__file__).resolve().parents[3]/'budapest_source/city/roadplan.json'
OPEN, NARROW, MOST, LEAST = 30., 20., 3.5, .05      # metres: over which a lane opens; over which other widths change; farthest from the mapped line; less than this is left as it is


def keys(p): return list(map(tuple, np.round(p, 1).tolist()))
def key(p): return keys([p])[0]


class Way:
    """a carriageway along its mapped line; sideways positions are metres to the right of that line, as seen along the way"""
    def __init__(s, id, p, t, cls, w=None, fixed=False):
        s.id, s.p, s.t, s.base, s.fixed = id, np.asarray(p, float), t, cls.replace('_link', ''), fixed; s.link = 'link' in cls; s.one = t.get('oneway') == 'yes'; s.big = s.base in lanes.MARKED
        s.w = round(w if w else kerbs.width(t, cls, math.hypot(*s.p[0])), 1); s.r = dict(w=s.w, one=s.one, **lanes.layout(t, s.base, s.w, s.one)); s.g = lanes.grid(s.r); s.n = len(s.g)-1; s.at = lanes.along(s.p); s.len = float(s.at[-1]); s.m = [0., 0.]; s.end = [None, None]; s.push = np.zeros(len(s.p)); s.held = [0., 0.]; s.free = [False, False]
    def way_out(s, e): d = s.p[1]-s.p[0] if e == 0 else s.p[-2]-s.p[-1]; return d/max(np.hypot(*d), 1e-6)      # direction from end e (0, 1) into the way
    def seen(s, sg):
        """lane edges, number of the divider (None: one way), lanes ahead: as seen by who drives along the way (sg 1) or against it (-1)"""
        return (s.g, None if s.one else s.r['lb'], s.r['lf']) if sg > 0 else (-s.g[::-1], None if s.one else s.r['lf'], s.r['lb'])


def extra_left(w, sg):
    """how many lanes at the left are only for turning left, at the right for turning right"""
    v = [set(q.split(';')) for q in (w.r.get('tf' if sg > 0 else 'tb') or '').split('|')]; L, Rt = {'left', 'slight_left', 'sharp_left', 'reverse'}, {'right', 'slight_right', 'sharp_right'}; l = r = 0
    while l < len(v) and v[l] and v[l] <= L: l += 1
    while r < len(v)-l and v[-1-r] and v[-1-r] <= Rt: r += 1
    return l, r


def match(a, sa, b, sb, side=0):
    """lanes that go on from a into b: (first edge in a, first edge in b, how many lanes, guessed?), or None if one of them has no lanes drawn.
    side: where another branch leaves or joins, -1 at the left of the narrower one, 1 at its right: the lanes on that side are for the other"""
    if not (a.r.get('mk') and b.r.get('mk')): return None
    A, B = a.seen(sa), b.seen(sb); na, nb = a.n, b.n; small, large, S, G = (a, b, A, B) if na <= nb else (b, a, B, A); D = large.n-small.n; guess = False
    if S[1] is not None and G[1] is not None: k = min(max(G[1]-S[1], 0), D)
    elif (S[1] is None) != (G[1] is None) and D: return None      # a one-way street that goes on both ways: about one middle
    else:
        l, r = extra_left(large, sa if large is a else sb); l, r = (D, 0) if side < 0 else (0, D) if side > 0 else (l, r); k = min(l, D); guess = D > 0 and l == r == 0
        if r and k+r > D: k = max(D-r, 0)
    return (0, k, small.n, guess) if small is a else (k, 0, small.n, guess)


def beside(node, W, a, b):
    """match(side=): a and b are the ends that go on in each other, seen in the direction from a to b"""
    A, B = W[a[0]], W[b[0]]
    if not (A.one and B.one) or A.n == B.n: return 0
    x = a if A.n < B.n else b; u = W[x[0]].way_out(x[1]); right = np.array([-u[1], u[0]])*(1 if x is b else -1); S = [float(W[q[0]].way_out(q[1]) @ right) for q in node if q not in (a, b) and q[1] == x[1] and W[q[0]].one and W[q[0]].way_out(q[1]) @ u > .25]
    return 0 if not S or min(S) < 0 < max(S) else int(np.sign(S[0]))


def pairs(node, W):
    """which two ends go on in each other: [((way, end), (way, end), alone)]"""
    E = [q for q in node if q[1] < 2]; inner = [q for q in node if q[1] == 2]; out = []
    if len(E) == 2 and not inner and E[0][0] != E[1][0]: return [(E[0], E[1], True)] if W[E[0][0]].way_out(E[0][1]) @ W[E[1][0]].way_out(E[1][1]) < -.5 else []
    C = []
    for x in range(len(E)):
        for y in range(x):
            a, b = W[E[x][0]], W[E[y][0]]; c = a.way_out(E[x][1]) @ b.way_out(E[y][1])
            if a is b or c > -.82 or a.big != b.big: continue
            if a.one and b.one and E[x][1] == E[y][1]: continue      # two that both arrive
            C.append((c+.0-(.15 if a.t.get('name') and a.t.get('name') == b.t.get('name') else 0)-(.1 if a.base == b.base and a.link == b.link else 0)-(.1 if a.one == b.one else 0), x, y))
    used = set()
    for c, x, y in sorted(C):
        if x in used or y in used: continue
        used |= {x, y}; rest = [q for q in node if q not in (E[x], E[y])]; out.append((E[x], E[y], not any(W[i].big for i, _ in rest) or not W[E[x][0]].big and not rest))
    return out


def splits(node, W):
    """a two-way road and its two halves: (road, half that leads away, half that arrives), each (way, end), or None"""
    E = [q for q in node if q[1] < 2]
    if len(E) != 3 or len(node) != 3: return None
    T = [q for q in E if not W[q[0]].one]; O = [q for q in E if W[q[0]].one]
    if len(T) != 1 or len(O) != 2 or not all(W[q[0]].big for q in E) or O[0][1] == O[1][1]: return None
    away, home = sorted(O, key=lambda q: q[1]); t, a, b = W[T[0][0]], W[away[0]], W[home[0]]; f = -t.way_out(T[0][1])
    da, db = a.way_out(0), b.way_out(1)
    if f @ da < .45 or f @ db < .45: return None
    n = np.array([-f[1], f[0]]); far = [np.array(LineString(q.p if e == 0 else q.p[::-1]).interpolate(min(20., q.len*.4)).coords[0])-q.p[0 if e == 0 else -1] for q, e in ((a, 0), (b, 1))]
    return (T[0], away, home) if (far[0]-far[1]) @ n > .3 else None      # we drive on the right: the half that leads away lies to the right


def slips(node, W):
    """a road whose lanes are shared out between two one-way roads, or that gathers theirs: (road, the one at the left, the one at the right, which of them goes on)"""
    E = [q for q in node if q[1] < 2]
    if len(E) != 3 or len(node) != 3 or not all(W[q[0]].one and W[q[0]].big and W[q[0]].r.get('mk', 0)+(W[q[0]].n == 1) for q in E): return None
    for e in (0, 1):
        C = [q for q in E if q[1] == e]; O = [q for q in E if q[1] != e]
        if len(C) != 1 or W[C[0][0]].n != W[O[0][0]].n+W[O[1][0]].n: continue
        c = W[C[0][0]]; f = -c.way_out(e)      # away from the road c
        if any(f @ W[q[0]].way_out(q[1]) < .7 for q in O): return None
        right = np.array([-f[1], f[0]])*(1 if e == 1 else -1)      # as seen by the drivers
        far = [float((np.array(LineString(W[i].p if k == 0 else W[i].p[::-1]).interpolate(min(20., W[i].len*.4)).coords[0])-W[i].p[0 if k == 0 else -1]) @ right) for i, k in O]
        return None if abs(far[0]-far[1]) < .3 else (C[0], *(q for _, q in sorted(zip(far, O))), max(O, key=lambda q: f @ W[q[0]].way_out(q[1])-.1*W[q[0]].link+.02*W[q[0]].n))
    return None


def solve(W, N, say=print):
    """moves the ways and works out the edges at their ends; W: [Way]"""
    row, col, val, rhs = [], [], [], []; P, S, L = [], [], []; count = defaultdict(int)
    def eq(terms, v, weight):
        for c, x in terms: row.append(len(rhs)); col.append(c); val.append(x*weight)
        rhs.append(v*weight)
    for i, w in enumerate(W):
        if w.fixed: eq([(2*i, 1.)], 0., 100.); eq([(2*i+1, 1.)], 0., 100.); continue
        q = .25*math.sqrt(min(w.len, 200.)/20); eq([(2*i, 1.)], 0., q); eq([(2*i+1, 1.)], 0., q); eq([(2*i, 1.), (2*i+1, -1.)], 0., 40./max(w.len, 8.))
    for k, node in N.items():
        if len(node) < 2: continue
        if (s := splits(node, W)): S.append((k, s)); count['splits'] += 1; continue
        if (s := slips(node, W)): L.append((k, s)); count['slip roads that take lanes'] += 1; c, l, r = s[:3]; P.append((c, s[3], True, (0 if s[3] == l else W[l[0]].n, 0, W[s[3][0]].n, False), 1, 0)); continue
        for a, b, alone in pairs(node, W): P.append((a, b, alone, None, 0, beside(node, W, a, b)))
    J = []
    for a, b, alone, given, slip, side in P:
        i, j = a[0], b[0]; sa, sb = 1 if a[1] == 1 else -1, 1 if b[1] == 0 else -1; m = given
        if slip and sa < 0: sa, sb = 1, 1      # seen by the drivers, who come from the slip road here
        m = m or match(W[i], sa, W[j], sb, side)
        if m: ca, cb = (float(W[q].seen(s)[0][o:o+m[2]+1].mean()) for q, s, o in ((i, sa, m[0]), (j, sb, m[1]))); count['lanes open on the right by guess'] += m[3]
        else: ca = cb = 0.
        # sideways as seen in the direction of travel
        eq([(2*i+a[1], sa), (2*j+b[1], -sb)], cb-ca, 10. if alone else 2.); J.append((a, b, sa, sb, m, alone, slip))
    n = 2*len(W); M = coo_matrix((val, (row, col)), (len(rhs), n)).tocsr(); x = splu((M.T@M).tocsc()).solve(M.T@np.array(rhs)); far = np.abs(x) > MOST
    for i in np.flatnonzero(far)[:12]: say('  held back: way', W[i//2].id, W[i//2].t.get('name', ''), 'wanted %.1f m' % x[i])
    x = np.clip(x, -MOST, MOST); count['held back'] = int(far.sum())
    for i, w in enumerate(W): w.m = [0., 0.] if w.fixed else [float(x[2*i]), float(x[2*i+1])]
    # ---- at each join both pieces are as wide as the narrower one, and the lines of the other one meet its lines
    for a, b, sa, sb, m, alone, slip in J:
        A, B = W[a[0]], W[b[0]]
        if not alone or slip: continue
        s, g, es, eg, ss, sg = (A, B, a[1], b[1], sa, sb) if A.w <= B.w or B.fixed is False and A.fixed else (B, A, b[1], a[1], sb, sa)
        if g.fixed and not s.fixed: s, g, es, eg, ss, sg = g, s, eg, es, sg, ss
        if g.fixed: continue
        ks, kg = (m[0], m[1]) if m and s is A else (m[1], m[0]) if m else (0, 0); lo, hi = ss*s.m[es]-s.w/2, ss*s.m[es]+s.w/2      # the edges, as seen in the direction of travel
        if m: X, Y = s.seen(ss)[0][ks:ks+m[2]+1]+ss*s.m[es], g.seen(sg)[0][kg:kg+m[2]+1]; scale = float((Y[-1]-Y[0])/(X[-1]-X[0])); shift = float(Y[0]-scale*X[0])      # position -> place in the layout of g
        else: scale = g.w/s.w; shift = -scale*(lo+hi)/2
        if sg < 0: lo, hi, shift = -hi, -lo, -shift
        g.end[eg] = (lo, hi, scale, shift, OPEN if m and g.n != s.n else NARROW)
    # ---- halves of a road start side by side
    for k, (t, a, b) in S:
        T, A, B = W[t[0]], W[a[0]], W[b[0]]; st = 1 if t[1] == 1 else -1; g, d, _ = T.seen(st); mid = float(g[d])+st*T.m[t[1]]; hw = T.w/2; off = st*T.m[t[1]]
        for q, e, lo, hi, ahead in ((A, 0, mid, off+hw, T.seen(st)[2]), (B, 1, -mid, -off+hw, T.n-T.seen(st)[2])):      # both as seen by their own drivers: the divider is at their left
            if q.fixed: continue
            wide = min(hi-lo, q.w); q.free[e] = True; hi = lo+wide; base = q.m[e]; part = A if q is B else B; need = (lo+hi)/2-base
            v, q.held[e] = apart(q, e, part, max(need, 0.)); q.push = np.maximum(q.push, v) if need > 0 else q.push+need*np.clip(1-(q.at if e == 0 else q.len-q.at)/OPEN, 0, 1)
            if abs(q.w-(hi-lo)) > .02 or q.n == ahead: scale = q.w/(hi-lo) if q.n == ahead or q.w-(hi-lo) < 1. else 1.; lo, hi = lo-need, hi-need; q.end[e] = (lo, hi, scale, (-scale*(lo+hi)/2 if scale != 1. else -q.w/2-lo), OPEN)
    for k, (c, l, r, go) in L:
        C, A, B = W[c[0]], W[l[0]], W[r[0]]; g = C.g+C.m[c[1]]; mid = float(g[A.n])
        for q, e, lo, hi, sg in ((A, l[1], C.m[c[1]]-C.w/2, mid, -1), (B, r[1], mid, C.m[c[1]]+C.w/2, 1)):      # each as wide as its lanes of the common road
            if q.fixed: continue
            need = 0. if (l if q is A else r) == go else (lo+hi)/2-q.m[e]; q.free[e] = True
            v, q.held[e] = apart(q, e, B if q is A else A, abs(need)); v = v*sg
            if need*sg > 0: q.push = np.where(np.abs(v) > np.abs(q.push), v, q.push)
            else: q.push = q.push+need*np.clip(1-(q.at if e == 0 else q.len-q.at)/OPEN, 0, 1)
            z = q.w/(hi-lo); q.end[e] = (lo-need, hi-need, z, -z*(lo+hi-2*need)/2, OPEN)
    # a half may be a few metres long: what is left of its shift runs out in the piece that follows
    nxt = {}
    for a, b, *_ in J: nxt[a], nxt[b] = b, a
    for _ in range(4):
        new = []
        for i, w in enumerate(W):
            for e in (0, 1):
                r = float(w.push[-e]); o = nxt.get((i, e))
                if abs(r) < .05 or w.free[e] or not o: continue
                q = W[o[0]]
                if q.fixed or not q.one or o[1] == e or abs(float(q.push[-o[1]])) >= abs(r)-.01: continue
                new.append((q, o[1], r))
        for q, e, r in new: v = r*np.clip(1-(q.at if e == 0 else q.len-q.at)/max(abs(r)*10, 1.), 0, 1); q.push = np.where(np.abs(v) > np.abs(q.push), v, q.push)
        count['shifts carried on'] += len(new)
    say('ways %d, joins %d, %s' % (len(W), len(J), ', '.join(f'{k} {v}' for k, v in count.items())))


def apart(q, e, other, need):
    """how far q moves aside at each of its points: need at end e, then less as its mapped line parts from that of the other half; and how much it is still held to the width it has at that end"""
    o = LineString(other.p); d = shapely.distance(shapely.points(q.p), o); d = np.maximum.accumulate(d if e == 0 else d[::-1]); d = d if e == 0 else d[::-1]; gap = (q.w+other.w)/2
    return need*np.clip(1-d/gap, 0, 1), np.clip(1-d/gap, 0, 1)


def shape(w):
    """the finished line of a way: every point moved to the middle of what is drawn there"""
    s = w.at; f = s/max(w.len, 1e-6); m = w.m[0]*(1-f)+w.m[1]*f; lo, hi = m-w.w/2, m+w.w/2; one, zero = np.ones(len(s)), -m; scale, shift = one.copy(), zero.copy(); both = w.end[0] and w.end[1]
    for e in (0, 1):
        q = w.end[e]
        if not q: continue
        u = s if e == 0 else w.len-s; reach = max(min(q[4], w.len*(.5 if both else 1.)), .5); t = np.maximum(np.clip(1-u/reach, 0, 1), w.held[e])
        lo = lo+(q[0]-(w.m[e]-w.w/2))*t; hi = hi+(q[1]-(w.m[e]+w.w/2))*t; scale = scale+(q[2]-1)*t; shift = shift+(q[3]+w.m[e])*t
    return (lo+hi)/2+w.push, (hi-lo)/2, scale*lo+shift, scale*hi+shift


def refine(w, step=5.):
    """points at most step apart, with every point of the map kept"""
    t = np.unique(np.concatenate([np.linspace(a, b, max(int(math.ceil((b-a)/step)), 1)+1) for a, b in zip(w.at, w.at[1:])])); p = np.stack([np.interp(t, w.at, w.p[:, k]) for k in (0, 1)], 1); w.p, w.at = p, t; w.push = np.zeros(len(t))


def finish(W, N):
    """{id: dict(p, h, a, b, nd, mt)} of the ways that change"""
    M = []
    for w in W:
        d = np.diff(w.p, axis=0); d /= np.maximum(np.hypot(*d.T), 1e-6)[:, None]; t = np.r_[d[:1], d[:-1]+d[1:], d[-1:]]; t /= np.maximum(np.hypot(*t.T), 1e-6)[:, None]; n = np.stack([-t[:, 1], t[:, 0]], 1); c = np.r_[1., np.maximum((d[:-1]*t[1:-1]).sum(1), .6), 1.]; M.append((t, n/c[:, None], *shape(w)))      # at a bend the edges stay as far from the line as before
    go_on = {}
    V = {}      # where each junction goes: to the crossing of the lines that run through it
    for k, node in N.items():
        A = []; b = []
        if any(W[i].fixed for i, _ in node): continue      # what stays as mapped holds the junction
        for i, e in node:
            w = W[i]; t, n, c = M[i][:3]
            if e < 2 and (w.free[e] or len(node) > 2 and (i, e) not in go_on.setdefault(k, {q for x in pairs(node, W) for q in x[:2]})): continue
            j = 0 if e == 0 else -1 if e == 1 else int(np.argmin(np.hypot(*(w.p-np.array(k)).T))); u = n[j]/np.hypot(*n[j]); A.append(u); b.append(c[j]*np.hypot(*n[j]) if e == 2 else c[j])
        if A and np.abs(b).max() > .02: V[k] = np.linalg.lstsq(np.array(A), np.array(b), rcond=.15)[0]
    out = {}
    for i, w in enumerate(W):
        t, n, c, h, a, b = M[i]; v = [V.get(key(w.p[e]), np.zeros(2)) for e in (0, -1)]
        if w.fixed: continue
        flat = np.abs(c).max() < LEAST and np.abs(h-w.w/2).max() < LEAST; ks = keys(w.p); joint = np.array([len(N.get(z, ())) > 1 for z in ks]); moved = max(np.hypot(*V[z]) if z in V else 0. for z in ks) > LEAST; mt = [None, None]
        if flat and not moved: continue
        for e in (0, 1):
            node = N.get(key(w.p[-e]), ())
            if len(node) == 2 and all(q[1] < 2 for q in node) and node[0][0] != node[1][0]:
                (x, ex), (y, ey) = node; u = W[x].way_out(ex)-W[y].way_out(ey); u = u*(1 if (x == i) == (e == 0) else -1); q = np.hypot(*u); mt[e] = [round(float(-u[1]/q), 4), round(float(u[0]/q), 4)] if q > 1.4 else None
        p = w.p+n*c[:, None]; nd = [None, None]; on = [(j, V[z]) for j, z in enumerate(ks) if 0 < j < len(ks)-1 and z in V and len(N.get(z, ())) > 1]; gone = np.ones(len(p), bool)
        for j, u in on:      # a crossing on the way: the same point for all who pass it
            go = float(t[j] @ u); p[j] = w.p[j]+u; gone &= ~((w.at-w.at[j])*np.sign(go) > 0) | (np.abs(w.at-w.at[j]) > abs(go)+.3) | joint
        p, h, a, b, t, n, c = (q[gone] for q in (p, h, a, b, t, n, c)); w.at, w.p, joint = w.at[gone], w.p[gone], joint[gone]
        for e in (0, 1):
            j = -e; old = w.p[j]; to = old+v[e]; go = t[j]*float(t[j] @ v[e]); keep = np.ones(len(p), bool); own = old+n[j]*c[j]+go
            if np.hypot(*(own-to)) > .05 or w.free[e]: nd[e] = [round(float(q), 2) for q in to]+([1] if w.free[e] else [])
            else: own = to
            back = go @ t[j]*(1 if e == 0 else -1)
            if back > .01:      # the end moves into the way: points it passes go
                s = w.at if e == 0 else w.len-w.at; keep = s > back+.3; keep[j] = True; keep[-1-j if e else -1] = True
            p[j] = own; p, h, a, b, t, n, c, joint = (q[keep] for q in (p, h, a, b, t, n, c, joint)); w.at = w.at[keep]; w.p = w.p[keep]
        q = thin(p, h, a, b, joint); p, h, a, b = p[q], h[q], a[q], b[q]
        out[w.id] = dict(p=np.round(p, 2).ravel().tolist(), h=np.round(h, 3).tolist(), a=np.round(a, 3).tolist(), b=np.round(b, 3).tolist(), **({'nd': nd} if nd != [None, None] else {}), **({'mt': mt} if mt != [None, None] else {}))
    return out


def thin(p, h, a, b, keep):
    """leaves points out where nothing bends, but never a junction and never for more than 7 m"""
    out = [0]; s = lanes.along(p); Q = np.column_stack([p, h, a, b])
    for i in range(1, len(p)-1):
        j = out[-1]; k = i+1; f = (s[j+1:k]-s[j])/max(s[k]-s[j], 1e-9); off = np.abs(Q[j+1:k]-(Q[j]+(Q[k]-Q[j])*f[:, None])).max()
        if keep[i] or off > .012 or s[k]-s[j] > 7.: out.append(i)
    return out+[len(p)-1]


def hand():
    import blocks, castle, smallways
    return shapely.union_all([shapely.box(*b) for b in smallways.HAND]+[castle.plateau(blocks.HOME, blocks.proj).buffer(45)])


def main():
    import blocks
    t0 = time.time(); src = FILE.parent/'osm'; R = [e for e in json.load(open(src/'r.json'))['elements'] if e['type'] == 'way' and 'aerialway' not in e['tags'] and len(e.get('geometry') or ()) > 1]
    lifted = {q['id'] for n in ('fly', 'dip') for q in json.load(open(src/f'{n}.json')) if q['f'] == 'r'}; odd = lambda t: t.get('tunnel', 'no') != 'no' or t.get('bridge', 'no') != 'no'
    keep = {e['id'] for e in R if 'highway' not in e['tags'] or e['tags'].get('area') == 'yes' or odd(e['tags']) or e['id'] in lifted}; S = roadsmooth.smooth([(e['id'], e['geometry']) for e in R], blocks.proj, keep); W = []; made = hand(); shapely.prepare(made); seen = set()
    for e in R:
        t = e['tags']; cls = t.get('highway', ''); base = cls.replace('_link', '')
        if base not in kerbs.SMALL+kerbs.BIG or t.get('area') == 'yes' or t.get('tunnel') in ('yes', 'building_passage') or e['id'] in seen: continue
        p = np.array(S.get(e['id']) or [blocks.proj(q['lat'], q['lon']) for q in e['geometry']], float); p = p[np.r_[True, np.hypot(*np.diff(p, axis=0).T) > .02]]
        if len(p) < 2 or LineString(p).length < 1: continue
        seen.add(e['id']); W.append(Way(e['id'], p, t, cls, fixed=e['id'] in keep or made.intersects(LineString(p))))
    out = plan(W); FILE.write_text(json.dumps(out, separators=(',', ':'))); m = np.array([max(map(abs, w.m)) for w in W]); print('roads planned %d of %d, moved over 0.3 m: %d, over 1 m: %d; %.0f s' % (len(out), len(W), (m > .3).sum(), (m > 1).sum(), time.time()-t0))


def plan(W, say=print):
    N = defaultdict(list)      # the points of the map, and who has them: (way, 0 its start, 1 its end, 2 on the way)
    for i, w in enumerate(W):
        for j, q in enumerate(keys(w.p)): N[q].append((i, 0 if j == 0 else 1 if j == len(w.p)-1 else 2))
    for w in W:
        if not w.fixed: refine(w)
    solve(W, N, say); return finish(W, N)


def fresh():
    src = FILE.parent; need = [Path(__file__), Path(lanes.__file__), Path(roadsmooth.__file__), Path(kerbs.__file__), *(src/'osm'/f'{n}.json' for n in ('r', 'fly', 'dip'))]
    if not FILE.exists() or any(p.stat().st_mtime > FILE.stat().st_mtime for p in need): main()


_table = None
def table():
    global _table
    if _table is None: _table = {int(k): v for k, v in json.load(open(FILE)).items()}
    return _table


def test():
    quiet = lambda *a: None; T = lambda **k: {k_.replace('_', ':'): str(v) for k_, v in k.items()}; W = lambda i, p, t, c='primary': Way(i, p, t, c)
    def ends(o, i, e): q = o[i]; p = np.reshape(q['p'], (-1, 2)); return p[e], q['h'][e]
    # a lane opens at the right of a one-way road: the left kerb and the lines run straight on
    o = plan([W(1, [(0, 0), (60, 0)], T(oneway='yes', lanes=2)), W(2, [(60, 0), (160, 0)], T(oneway='yes', lanes=3))], quiet); a, b = (dict(o[i], w=w, lf=n, lb=0, one=True, mk=1) for i, w, n in ((1, 6.8, 2), (2, 9.9, 3)))
    assert abs(o[1]['h'][-1]-o[2]['h'][0]) < .01 and np.allclose(o[1]['p'][-2:], o[2]['p'][:2], atol=.02); y = lambda r, s, k: np.interp(s, lanes.along(r['p']), np.reshape(r['p'], (-1, 2))[:, 1])+lanes.lines_at(r, s)[k]
    assert abs(y(a, 60., 0)-y(b, 0., 0)) < .02 and abs(y(b, 0., 0)-y(b, 90., 0)) < .5, (y(a, 60., 0), y(b, 0., 0), y(b, 90., 0)); left = lambda i, k: o[i]['p'][2*k+1]-o[i]['h'][k]; assert abs(left(1, -1)-left(2, -1)) < .5
    # a road splits: its halves start at the divider and do not overlap
    c = [W(1, [(0, 0), (80, 0)], T(lanes=4)), W(2, [(80, 0), (100, 3), (130, 7), (200, 7)], T(oneway='yes', lanes=2)), W(3, [(200, -7), (130, -7), (100, -3), (80, 0)], T(oneway='yes', lanes=2))]; o = plan(c, quiet); A, B = (lanes.area(dict(o[i], w=6.8)) for i in (2, 3)); x = A.intersection(B).area; assert x < 14, x; assert o[2]['p'][1] > 2.5 and o[3]['p'][-1] < -2.5 and o[2]['nd'][0] == o[3]['nd'][1]
    # a slip road leaves with the right lane
    c = [W(1, [(0, 0), (80, 0)], T(oneway='yes', lanes=3)), W(2, [(80, 0), (200, 0)], T(oneway='yes', lanes=2)), W(3, [(80, 0), (120, 6), (160, 20)], T(oneway='yes', lanes=1), 'primary_link')]; o = plan(c, quiet); assert o[3]['p'][1]-o[2]['p'][1] > 3, (o[3]['p'][:2], o[2]['p'][:2])
    # a bend between two pieces: one point, one mitre
    o = plan([W(1, [(0, 0), (60, 0)], T(lanes=2)), W(2, [(60, 0), (100, 30)], T(lanes=3, lanes_forward=2, lanes_backward=1))], quiet); assert np.allclose(o[1]['p'][-2:], o[2]['p'][:2], atol=.02) and np.allclose(o[1]['mt'][1], o[2]['mt'][0]); print('roadplan ok')


if __name__ == '__main__': test() if sys.argv[1:] == ['test'] else main()
