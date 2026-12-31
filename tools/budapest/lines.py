"""Public transport of a weekday (timetable.py) laid on the streets and tracks of the game; used by citytraffic.py.
A way from the timetable is matched to the network step by step (nearest pieces, right heading, shortest connection); where the network has a gap (tunnels, bus stations) the line falls into parts.
Trams, HÉV, metro (only above ground), boats and trains are functions of time; buses and trolleybuses get a list of lane edges and drive among the cars (traffic.gd).
Real: lines, ways, stops, departures, usual times between stops. Guessed: which vehicle runs on which line (TYPES), trains of the state railway (TRAINS: no open timetable without an account)."""
import heapq, math, pickle, time
from bisect import bisect_left, insort
from collections import defaultdict
import numpy as np, shapely
from shapely.geometry import LineString
from shapely.strtree import STRtree
import lanes, timetable
key = lambda p: (round(float(p[0]), 1), round(float(p[1]), 1))


class Graph:
    """pieces of streets or tracks between shared points, both ways; edge 2i runs along way w from point i0 to i1, 2i+1 back"""
    def __init__(s, ways, y, one, turn, snap=0.):
        s.P, s.Y, cnt = [np.reshape(p, (-1, 2)) for p in ways], [np.asarray(v, float) for v in y], defaultdict(int); s.turn = math.cos(math.radians(turn)); s.gaps = {}
        for p in s.P:
            for q in p: cnt[key(q)] += 1
            for q in (p[0], p[-1]): cnt[key(q)] += 1
        s.piece, L, a, b = [], [], [], []; nid = {}
        for w, p in enumerate(s.P):
            c = [i for i in range(len(p)) if i in (0, len(p)-1) or cnt[key(p[i])] > 1]
            for i, j in zip(c, c[1:]):
                l = LineString(p[i:j+1])
                if l.length > .05: s.piece.append((w, i, j)); L.append(l); a.append(nid.setdefault(key(p[i]), len(nid))); b.append(nid.setdefault(key(p[j]), len(nid)))
        s.line = np.array(L); s.len = shapely.length(s.line); s.tree = STRtree(L); s.one = [one[w] for w, _, _ in s.piece]
        if snap:      # ends that nearly meet (tracks cut at a border)
            xy = np.array(list(nid)); lone = np.bincount(np.array(a+b), minlength=len(xy)); e = np.flatnonzero(lone == 1); t = STRtree(shapely.points(xy[e])); q = t.query(shapely.points(xy[e]), predicate='dwithin', distance=snap); up = np.arange(len(xy)); np.minimum.at(up, e[q[0]], e[q[1]]); a, b = [int(up[v]) for v in a], [int(up[v]) for v in b]
        s.a, s.b = [], []; s.out = defaultdict(list); s.d0, s.d1 = [], []
        for i, l in enumerate(L):
            c = np.array(l.coords); u = [(c[1]-c[0]), (c[-1]-c[-2])]; u = [v/max(np.hypot(*v), 1e-9) for v in u]
            for m in (0, 1): s.a.append((a, b)[m][i]); s.b.append((b, a)[m][i]); s.out[s.a[-1]].append(2*i+m); s.d0.append(tuple(u[0] if not m else -u[1])); s.d1.append(tuple(u[1] if not m else -u[0]))
        s.near_ = {}; s.taken = {}; s.minor = np.zeros(len(L), bool)      # taken: piece -> way it is used; minor: sidings
    def cost(s, e): return s.len[e >> 1]*(s.one[e >> 1] if e & 1 else 1.)
    def nexts(s, e):
        d = s.d1[e]; n = [f for f in s.out[s.b[e]] if f != e ^ 1 and d[0]*s.d0[f][0]+d[1]*s.d0[f][1] > s.turn]; return n if n or s.turn > 0 else [e ^ 1]      # only at the end of a street may a bus turn round
    def near(s, e, far):      # edges reached from the end of e: {edge: (metres between, edge before)}
        if e in s.near_: return s.near_[e]
        got, Q = {}, [(0., f, e) for f in s.nexts(e)]; heapq.heapify(Q)
        while Q:
            d, f, p = heapq.heappop(Q)
            if f in got: continue
            got[f] = (d, p); d += s.cost(f)
            if d < far: [heapq.heappush(Q, (d, h, f)) for h in s.nexts(f) if h not in got]
        s.near_[e] = got; return got
    def match(s, way, reach, step=40., far=420., right=0., apart=False):
        """parts of the way as (edges, metres at which the way begins on the first, metres at which it ends on the last, m0, m1: from and to along the way)"""
        l = LineString(way); n = max(int(l.length/step), 1); M = np.linspace(0, l.length, n+1); pt = shapely.line_interpolate_point(l, M); q0 = shapely.get_coordinates(shapely.line_interpolate_point(l, np.maximum(M-6, 0))); q1 = shapely.get_coordinates(shapely.line_interpolate_point(l, np.minimum(M+6, l.length))); H = q1-q0; H /= np.maximum(np.hypot(*H.T), 1e-6)[:, None]
        i, j = s.tree.query(pt, predicate='dwithin', distance=reach); at = shapely.line_locate_point(s.line[j], pt[i]); f0 = shapely.get_coordinates(shapely.line_interpolate_point(s.line[j], np.maximum(at-3, 0))); f1 = shapely.get_coordinates(shapely.line_interpolate_point(s.line[j], np.minimum(at+3, s.len[j]))); d = f1-f0; d /= np.maximum(np.hypot(*d.T), 1e-6)[:, None]; dot = (d*H[i]).sum(1); off = shapely.distance(s.line[j], pt[i])
        foot = shapely.get_coordinates(shapely.line_interpolate_point(s.line[j], at))-shapely.get_coordinates(pt[i]); side = -H[i][:, 1]*foot[:, 0]+H[i][:, 0]*foot[:, 1]      # metres to the right of the way
        C = [[] for _ in M]
        for a, b, t, c, o, v in zip(i, j, at, dot, off, side):
            if c > .5: C[a].append((2*b, t, o, v))
            elif c < -.5 and s.one[b] < 50: C[a].append((2*b+1, s.len[b]-t, o, v))
        parts, B, seen = [], None, []      # seen: the points of the way with a street near them
        def close():
            if B is None or len(seen) < 4: return
            u = min(range(len(B)), key=lambda x: B[x][0]); t = []
            for m in seen[::-1]: t.append(S[m][u]); u = back[m][u]
            t.reverse(); E = [t[0][0]]
            for p, q in zip(t, t[1:]):
                if q[0] == p[0] and q[1] >= p[1]-12: continue
                R = s.near_[p[0]]; e = q[0]; chain = [e]
                while R[e][1] != p[0]: e = R[e][1]; chain.append(e)
                E += chain[::-1]
            parts.append((E, t[0][1], t[-1][1], M[seen[0]], M[seen[-1]]))
        S, back = {}, {}; emit = lambda c: (c[2]/(8. if right else 6.))**2+(.35*max(right-c[3], 0)+.8*s.minor[c[0] >> 1] if right else 0)+(.5 if c[0] & 1 and s.one[c[0] >> 1] > 2 else 0)+(1.2 if apart and s.taken.get(c[0] >> 1, c[0] & 1) != c[0] & 1 else 0)
        for k, cand in enumerate(C):
            cand = sorted(cand, key=lambda c: c[2])[:8]; new, bk = [], []
            if not cand and seen and k-seen[-1] < 4: continue
            if B is not None:
                for c in cand:
                    best = (1e9, -1)
                    for u, (v, p) in enumerate(B):
                        if c[0] == p[0] and c[1] >= p[1]-12: d = max(c[1]-p[1], 0)
                        else:
                            g = s.near(p[0], far).get(c[0])
                            if g is None: continue
                            d = s.cost(p[0])/s.len[p[0] >> 1]*(s.len[p[0] >> 1]-p[1])+g[0]+c[1]
                        w = v+abs(d-(M[k]-M[seen[-1]]))*.06
                        if d < far and w < best[0]: best = (w, u)
                    if best[1] >= 0: new.append((best[0]+emit(c), c)); bk.append(best[1])
            if new: B = new; S[k] = [c for _, c in B]; back[k] = bk; seen.append(k)
            else: close(); B = [(emit(c), c) for c in cand] or None; seen = [k] if cand else []; S[k] = cand; back[k] = [0]*len(cand)
        close()
        if apart: [s.taken.setdefault(e >> 1, e & 1) for p in parts for e in p[0]]
        return parts, l.length
    def path(s, E):      # points with heights of a chain of edges
        P, Y = [], []
        for e in E:
            w, i, j = s.piece[e >> 1]; p, y = s.P[w][i:j+1], s.Y[w][i:j+1]
            if e & 1: p, y = p[::-1], y[::-1]
            k = 1 if P else 0; P += [tuple(q) for q in p[k:]]; Y += list(y[k:])
        return np.array(P, float), np.array(Y, float)
    def grow(s, E, need, back=False):      # go on along the straightest track for some metres
        got = 0.; E = list(E)
        while got < need:
            if not back: d = s.d1[E[-1]]; n = [f for f in s.out[s.b[E[-1]]] if f != E[-1] ^ 1 and d[0]*s.d0[f][0]+d[1]*s.d0[f][1] > .8 and f not in E]
            else: d = s.d0[E[0]]; n = [f ^ 1 for f in s.out[s.a[E[0]]] if f != E[0] and d[0]*s.d1[f ^ 1][0]+d[1]*s.d1[f ^ 1][1] > .8 and f ^ 1 not in E]
            if not n: break
            f = max(n, key=lambda f: (s.d0[f][0]*d[0]+s.d0[f][1]*d[1] if not back else s.d1[f][0]*d[0]+s.d1[f][1]*d[1])-(.2 if f & 1 and s.one[f >> 1] > 1 else 0)); got += s.len[f >> 1]; E = E+[f] if not back else [f]+E
        return E, got


def day(): return pickle.load(open(timetable.SRC/'day.pkl', 'rb'))['lines']


# ---------------------------------------------------------------- what runs where
KIND = dict(combino=(6, 54), caf=(5, 34), cafl=(9, 56), ganz=(3, 27), ganz2=(6, 55), tatra=(2, 30), tw=(2, 28), cog=(2, 27), child=(5, 56), hev=(6, 106), hev3=(3, 53), m2=(5, 100), m3=(6, 117), emu=(4, 75), ic=(7, 176), ferry=(1, 12), bus=(1, 12), artic=(2, 18), trolley=(1, 12), trolley2=(2, 18))      # cars, metres; the same names in traffic.gd
TYPES = dict(combino='4 6', cafl='1 1A', caf='3 14 17 19 42 50 56 56A 61 69', ganz='2 2B 23', ganz2='47 49', cog='60', tw='52', hev3='H9', m2='M2', m3='M3')      # low-floor lines named by BKK in 2026; the rest from memory. All other trams: tatra
ARTIC = set('5 7 7E 8E 9 20E 30 30A 32 34 35 36 44 54 55 66 66B 66E 68 84E 85 85E 92 95 97E 98 99 100E 101B 101E 105 106 107 108E 110 112 114 120 123 123A 130 131 133E 136E 139 140 148 151 153 154 161E 162 168E 169E 172 173 174 181 184 195 196 196A 200E 202E 204 213 214 217E 223E 224 230 231 236 251 254E 260 272 277 279 280 281 282E 284E 287 294E 296 907 908 914 914A 923 931 934 950 950A 956 979 979A 980 996 996A'.split()); ARTIC2 = set('72 75 76 79 80 82 83'.split())
PACE = {'S': 30, 'G': 60, 'Z': 60, 'IR': 60}; SLOW = {'S10', 'S12', 'S21', 'S40', 'S42'}; FAST = {'G50', 'G70', 'G71'}      # minutes between trains of the state railway: guessed
TOP = {0: 14., 1: 20., 109: 21., 2: 32., 4: 2.6}; STOP = {0: 18., 1: 26., 109: 26., 2: 40., 4: 240.}      # metres a second, seconds at a stop


def model(v):
    if v['kind'] == 109: return 'hev3' if v['line'] == 'H9' else 'hev'
    if v['kind'] == 3: return 'artic' if v['line'] in ARTIC else 'bus'
    if v['kind'] == 11: return 'trolley2' if v['line'] in ARTIC2 else 'trolley'
    if v['kind'] == 4: return 'ferry'
    if v['kind'] == 2: return 'ic' if v['line'][:2] == 'IR' or v['line'] in ('G30', 'G43', 'Z42') else 'emu'
    return next((k for k, n in TYPES.items() if v['line'] in n.split()), 'tatra')
def clock(v):      # arrival and departure at each stop, seconds after the trip begins
    k = v['kind']; st = v['stops']; A, D = [0.], [0.]
    for i, h in enumerate(v['hop']):
        far = max(st[i+1][4]-st[i][4], 1.); h = max(h, far/TOP[k]+(14 if k != 4 else 0)+min(STOP[k], .35*h)) if k in TOP else max(h, far/14); A.append(A[-1]+h); D.append(A[-1]+(min(STOP[k], .35*h) if k in TOP else 12))
    return np.array(A), np.array(D)
_WAY = [None]*3
def spot(l, L, q, guess, wide=70.):      # metres along a line of the point nearest to q, looking only near the guess
    s = np.arange(max(guess-wide, 0), min(guess+wide, L)+.1, 2.)
    if not len(s): return min(max(guess, 0), L)
    if _WAY[0] is not l: c = shapely.get_coordinates(l); _WAY[:] = l, c, np.append(0., np.cumsum(np.hypot(*np.diff(c, axis=0).T)))      # asked for the same line many times in a row
    _, c, m = _WAY; return float(s[np.hypot(np.interp(s, m, c[:, 0])-q[0], np.interp(s, m, c[:, 1])-q[1]).argmin()])
def profile(v, l, L, m0, m1, back, ahead, front):
    """where and when on one part: [metres, arrival, departure, stop?]; back, ahead: metres of path before and behind the timetabled way"""
    A, D = clock(v); M = np.array([q[4] for q in v['stops']]); M = np.maximum.accumulate(M+np.arange(len(M))*.01); at = lambda m: back+(m-m0)*(L-back-ahead)/max(m1-m0, 1); R = []; when = lambda m: float(np.interp(m, np.column_stack([M, M+.005]).ravel(), np.column_stack([A, D]).ravel()))
    for i, q in enumerate(v['stops']):
        if m0-25 <= M[i] <= m1+25: R.append([min(spot(l, L, q[2:4], at(M[i]))+front, L-1), float(A[i]), float(D[i]), 1])
    R = [r for i, r in enumerate(R) if not i or r[0] > R[i-1][0]+5]
    if not R or R[0][0] > 60+back+front: R.insert(0, [0., when(m0), when(m0), 0])
    if R[-1][0] < L-ahead-60: R.append([L-1., when(m1), when(m1), 0])
    top = TOP.get(v['kind'], 14.); need = lambda a, b: (b[0]-a[0])/top+6*(a[3]+b[3])
    if len(R) > 1 and not R[0][3]: R[0][1] = R[0][2] = min(R[0][2], R[1][1]-need(R[0], R[1]))
    for i in range(1, len(R)):      # never faster than the vehicle can go
        late = need(R[i-1], R[i])-(R[i][1]-R[i-1][2])
        if late > 0:
            for r in R[i:]: r[1] += late; r[2] += late
    if R[0][3]: R[0][1] = R[0][2]-45
    if R[-1][3]: R[-1][2] = R[-1][1]+45
    return R


def length(P): return float(np.hypot(*np.diff(P, axis=0).T).sum())
def smooth(P, Y, g):      # no steps in the path where a bridge meets the ground: steepest slope g
    d = np.hypot(*np.diff(P, axis=0).T)*g; lo, hi = Y.copy(), Y.copy()
    for q, m in ((lo, min), (hi, max)):
        s = -1 if m is max else 1
        for i in range(1, len(q)): q[i] = m(q[i], q[i-1]+s*d[i-1])
        for i in range(len(q)-2, -1, -1): q[i] = m(q[i], q[i+1]+s*d[i])
    return (lo+hi)/2
def thin(P, Y):      # without the points that lie on a straight line, seen from above and from the side
    s = np.r_[0., np.cumsum(np.hypot(*np.diff(P, axis=0).T))]; f = lambda q: {tuple(c) for c in np.round(shapely.get_coordinates(shapely.simplify(LineString(q), .03)), 6)}; a, b = np.round(P, 6), np.round(np.column_stack([s, Y]), 6); A, B = f(P), f(np.column_stack([s, Y])); k = [tuple(u) in A or tuple(v) in B for u, v in zip(a, b)]; return np.column_stack([P, Y])[k]
def cut(P, Y, a, b):      # the path between a and b metres
    m = np.r_[0., np.cumsum(np.hypot(*np.diff(P, axis=0).T))]; a, b = max(a, 0.), min(b, m[-1]); i = (m > a+.01) & (m < b-.01); q = np.r_[a, m[i], b]; return np.column_stack([np.interp(q, m, P[:, 0]), np.interp(q, m, P[:, 1])]), np.interp(q, m, Y)
class Track:
    """the ways on tracks"""
    def __init__(s, roads, maps):
        from shapely import get_coordinates
        import json, blocks
        half = lambda r: shapely.Point(np.reshape(r['p'], (-1, 2))[len(r['p'])//4]); rail = [r for r in roads if r['k'] == 'rail']; t = STRtree([LineString(np.reshape(r['p'], (-1, 2))) for r in rail])
        tr = rail+[r for r in roads if r['k'] == 'tram' and not (r.get('rl') and len(t.query(half(r), predicate='dwithin', distance=.4)))]; mid = shapely.points([np.reshape(r['p'], (-1, 2))[len(r['p'])//4] for r in tr]); W = {'subway': [], 'light_rail': [], 'rail': []}; side = {k: [] for k in W}
        for f in 'lr':
            for e in json.loads((maps/f'{f}.json').read_text())['elements']:
                k = e.get('tags', {}).get('railway')
                if k in W and e['type'] == 'way': W[k].append(LineString([blocks.proj(a['lat'], a['lon']) for a in e['geometry'] if a])); side[k].append('service' in e['tags'])
        far = {k: (lambda t: shapely.distance(mid, np.array(v)[t.nearest(mid)]))(STRtree(v)) for k, v in W.items()}; sort = ['tram' if r['k'] == 'tram' and not r.get('rl') and not r.get('ng') else min(far, key=lambda k: far[k][i]) for i, r in enumerate(tr)]; s.G = {}
        near = {k: STRtree(v).nearest(mid) for k, v in W.items()}; yard = [k != 'tram' and side[k][near[k][i]] for i, k in enumerate(sort)]
        for name, kinds in dict(tram=('tram', 'light_rail'), hev=('light_rail', 'rail', 'tram'), metro=('subway',), train=('rail', 'light_rail')).items():
            q = [r for r, k in zip(tr, sort) if k in kinds]; m = [y for y, k in zip(yard, sort) if k in kinds]; s.G[name] = Graph([r['p'] for r in q], [r['y'] for r in q], [3. if r['k'] == 'tram' and not r.get('rl') else 1.05 for r in q], 50, .7); s.G[name].minor = np.array([m[w] for w, _, _ in s.G[name].piece], bool)
        s.used = {n: defaultdict(list) for n in s.G}
    def lay(s, v, way):
        """parts of one variant: points, heights, profile, pieces with the time at which they are passed"""
        n = {0: 'tram', 1: 'metro', 109: 'hev', 2: 'train'}[v['kind']]; G = s.G[n]; parts, L0 = G.match(way, 12. if n == 'tram' else 14., right=0. if n in ('tram', 'train') else 2., apart=n != 'tram'); far = KIND[model(v)][1]; join, out = [], []
        for E, t0, t1, m0, m1 in parts:      # go on for a vehicle's length at both ends of the line; elsewhere the path is cut where the match begins and ends
            over = G.len[E[-1] >> 1]-t1; E, back = G.grow(E, far, True) if m0 < 60 else (E, 0.); E, ahead = G.grow(E, far) if m1 > L0-60 else (E, 0.); P, Y = G.path(E); K = np.cumsum([0.]+[G.len[e >> 1] for e in E]); a, b = (0., t0+back) if m0 < 60 else (t0, 0.), (0., over+ahead) if m1 > L0-60 else (over, 0.)
            P, Y = cut(P, Y, a[0], K[-1]-b[0]); use = [(e >> 1, k-a[0]+G.len[e >> 1]/2) for e, k in zip(E, K) if G.len[e >> 1] > 6]; gap = math.dist(join[-1]['P'][-1], P[0]) if join else 1e9
            if join and m0-join[-1]['m1'] < 140 and gap < 160:      # short gaps in the network are closed straight
                q = join[-1]; base = length(q['P'])+gap; q['P'] = np.concatenate([q['P'], P]); q['Y'] = np.concatenate([q['Y'], Y]); q['use'] += [(e, k+base) for e, k in use]; q['m1'], q['ahead'] = m1, b[1]
            else: join.append(dict(P=P, Y=Y, use=use, m0=m0, m1=m1, back=a[1], ahead=b[1]))
        for q in join:
            keep = np.r_[True, np.hypot(*np.diff(q['P'], axis=0).T) > .02]; P = q['P'][keep]; Y = smooth(P, q['Y'][keep], .14 if v['line'] == '60' else .03 if n == 'train' else .07); l = LineString(P)
            if l.length < 150: continue
            R = profile(v, l, l.length, q['m0'], q['m1'], q['back'], q['ahead'], min(far/2, 27.)); S = [r[0] for r in R]; M = [(r[1]+r[2])/2 for r in R]; out.append((P, Y, R, [(e, float(np.interp(k, S, M))) for e, k in q['use']], n))
        return out
    def phase(s, parts, dep, pace, gap):
        """trains whose times are guessed: the minutes past the hour that fit best between the trains already there; all trips of the line move together"""
        best = (1e9, 0); day = dep[len(dep)//2:len(dep)//2+3]
        for d in range(0, pace*60, 60):
            bad = 0
            for *_, use, n in parts:
                for e, t in use[::3]:
                    q = s.used[n][e]
                    for x in day: i = bisect_left(q, x+d+t); bad += (i < len(q) and q[i]-x-d-t < gap)+(i > 0 and x+d+t-q[i-1] < gap)
            if bad < best[0]: best = (bad, d)
            if not bad: break
        for *_, use, n in parts:
            for e, t in use: s.used[n][e] = sorted(s.used[n][e]+[x+best[1]+t for x in dep])
        return best[1], best[0]
    def space(s, parts, dep, gap):
        """the smallest shift (seconds) that keeps this trip clear of all trips before it"""
        best = (1e9, 0)
        for d in (0, 20, -20, 40, -40, 60, -60, 80, -80, 100, 120, 150, 180):
            bad = 0
            for *_, use, n in parts:
                U = s.used[n]
                for e, t in use:
                    q = U[e]; i = bisect_left(q, dep+d+t); bad += (i < len(q) and q[i]-dep-d-t < gap)+(i > 0 and dep+d+t-q[i-1] < gap)
            if bad < best[0]: best = (bad, d)
            if not bad: break
        for *_, use, n in parts:
            for e, t in use: insort(s.used[n][e], dep+best[1]+t)
        return best[1], best[0]


def trains():      # variants in the form of the timetable; one way also serves the other direction where only one is mapped
    out = []; T = pickle.load(open(timetable.SRC/'trains.pkl', 'rb')); names = {t['line'] for t in T}
    T = [t for t in T if t['line'][0] != 'Z' or 'G'+t['line'][1:] not in names]
    for n in sorted({t['line'] for t in T}):
        q = [t for t in T if t['line'] == n]
        if len(q) == 1: q.append(dict(q[0], way=q[0]['way'][::-1], stops=q[0]['stops'][::-1]))
        for i, t in enumerate(q[:2]):
            l = LineString(t['way']); L = l.length; st = sorted((l.project(shapely.Point(p[1:])), p) for p in t['stops']); st = [(m, p) for k, (m, p) in enumerate(st) if not k or m > st[k-1][0]+300]; stops = [('', p[0], p[1], p[2], m) for m, p in st]
            if not stops or stops[0][4] > 400: stops.insert(0, ('', '', *t['way'][0], 0.))
            if stops[-1][4] < L-400: stops.append(('', '', *t['way'][-1], L))
            pace = (PACE['IR' if n[:2] == 'IR' else n[0]]*(2 if n in SLOW else 1))//(2 if n in FAST else 1); v0 = 22. if n[0] == 'S' else 27.; seed = sum(map(ord, n))*7+i*13
            out.append(dict(line=n, kind=2, shape=(n, i), xy=t['way'], stops=stops, hop=[(b[4]-a[4])/v0+70 for a, b in zip(stops, stops[1:])], dep=[60*m+int(seed*37 % 60) for m in range(270+seed % pace, 1400, pace)]))
    return out


def tracks(roads, maps, proj, hills):
    """lines for traffic.gd: dict(k: model, n: name, p: x y z ..., r: metres, arrival, departure, stop? ..., t: departures)"""
    t0 = time.time(); T = Track(roads, maps); gone = 0; moved = tight = 0
    out = [dict(v, xy=[proj(*p) for p in v['way']], stops=[(q[0], q[1], *proj(q[2], q[3]), q[4]) for q in v['stops']]) for v in day() if v['kind'] in (0, 1, 109)]+trains()
    for v in out: v['parts'] = T.lay(v, v['xy']); v['new'] = []; gone += not v['parts']
    todo = [(d, i) for i, v in enumerate(out) if v['parts'] and v['kind'] != 2 for d in v['dep']]
    for v in sorted((v for v in out if v['kind'] == 2 and v['parts']), key=lambda v: -len(v['dep'])): pace = round((v['dep'][1]-v['dep'][0])/60); d, bad = T.phase(v['parts'], v['dep'], pace, 130); v['new'] = [x+d for x in v['dep']]; tight += bad > 0
    for d, i in sorted(todo):
        v = out[i]; s, bad = T.space(v['parts'], d, {0: 42, 1: 60, 109: 90}[v['kind']]); v['new'].append(d+s); moved += s != 0; tight += bad > 0
    res, same = [], {}
    for v in out:      # variants with the same path and the same times become one
        for P, Y, R, use, n in v['parts']:
            c = thin(P, Y); a = dict(k=model(v), n=v['line'], p=[round(float(q), 2) for x, z, y in c for q in (x, y, z)], r=[round(float(q), 1) for r in R for q in r], t=[int(q) for q in v['new']]); m = same.setdefault((a['k'], a['n'], tuple(a['p']), tuple(a['r'])), a)
            if m is a: res.append(a)
            else: m['t'] += a['t']
    for a in res: a['t'].sort()
    for t in hills:      # Children's Railway: not in the timetable, every 45 minutes by day (guessed)
        L = t['l']; at, R = 0., [[1., 0., 30., 1]]
        for s in [s for s in t['s'] if 80 < s < L-80]+[L-2.]: at = R[-1][2]+(s-R[-1][0])/5.6+8; R.append([s, at, at+40, 1])
        res.append(dict(k='child', n='', p=t['p'], r=[round(q, 1) for r in R for q in r], t=list(range(32400, 61200, 2700))))
    for v in day():      # the ferry between Csepel and Soroksár
        if v['kind'] != 4: continue
        P = [proj(*p) for p in v['way']]; l = LineString(P); w = dict(v, stops=[(q[0], q[1], *proj(q[2], q[3]), q[4]) for q in v['stops']]); R = profile(w, l, l.length, 0, l.length, 0, 0, 0); res.append(dict(k='ferry', n=v['line'], p=[round(float(q), 2) for x, z in P for q in (x, 0., z)], r=[round(float(q), 1) for r in R for q in r], t=v['dep']))
    print('lines on tracks', len(res), 'trips', len(todo), 'moved', moved, 'still close', tight, 'variants without track', gone, f'{time.time()-t0:.0f} s'); return res


class Streets:
    """buses and trolleybuses on the streets"""
    def __init__(s, roads, proj):
        s.ix = [i for i, r in enumerate(roads) if r['k'] in ('main', 'minor', 'ped')]; q = [roads[i] for i in s.ix]; s.G = Graph([lanes.ends(r) for r in q], [r['y'] for r in q], [99. if r['one'] else 1. for r in q], 160, 1.); s.V, s.extra, seen = [], {}, {}
        for v in day():
            if v['kind'] not in (3, 11): continue
            if v['shape'] not in seen: seen[v['shape']] = s.G.match([proj(*p) for p in v['way']], 16.)[0]
            v['stops'] = [(q[0], q[1], *proj(q[2], q[3]), q[4]) for q in v['stops']]
            for part in seen[v['shape']]:
                if part[4]-part[3] > 250: s.V.append((v, part))
    def pieces(s): return {(s.ix[s.G.piece[e >> 1][0]], *s.G.piece[e >> 1][1:], e & 1) for _, p in s.V for e in p[0]}
    def lay(s, edges, find):
        """find: (street, point, back) -> number of the lane edge that begins or goes on there"""
        out = []
        for v, (E, t0, t1, m0, m1) in s.V:
            ids, head = [], 0.
            for k, e in enumerate(E):
                w, i, j = s.G.piece[e >> 1]; n, before = find.get((s.ix[w], i, e & 1), (-1, 0.))
                if n < 0: continue      # shorter than a metre
                if not ids: head = before+(t0 if k == 0 else 0)
                if not ids or ids[-1] != n: ids.append(n)
            L = [edges[n]['l'] for n in ids]; P = [q for n in ids for q in np.reshape(edges[n]['p'], (-1, 3))[:, [0, 2]]]; l = LineString(P); tot = l.length; R = profile(v, l, tot, m0, m1, head, max(tot-head-(m1-m0), 0), 0.)
            out.append(dict(k=model(v), n=v['line'], e=ids, r=[round(float(q), 1) for r in R for q in r], t=v['dep']))
        return out
