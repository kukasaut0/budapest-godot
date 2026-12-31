"""Traffic lights for the running game. Mapped: which crossings have lights. The posts for cars stand already (streets.py); here each gets the phase of its
junction, and the crossings get lights for people on foot. Invented: the phases (44 s, two directions in turn). Called by citytraffic.py."""
import json, math
import lanes, numpy as np, shapely
from shapely.strtree import STRtree
from streets import WALK
LINK, REACH = 30, 45      # metres: lights nearer to each other than LINK belong to one junction; how far a post stands from its junction at most
axis = lambda ang, turn: int((ang-turn+math.pi/4) % math.pi < math.pi/2)      # which of the two directions; MIRROR: _axis in traffic.gd


def split(roads, sig):
    """streets of the car lanes cut at crossings with lights that lie away from any junction of these lanes, so that cars can wait there; the points of the cuts"""
    key = lambda p: (round(p[0], 1), round(p[1], 1)); use = [i for i, r in enumerate(roads) if r['k'] == 'main' or r['k'] == 'minor' and r['one'] and r['w'] >= 3.5]; arms = {}; V, of = [], []
    for i in use:
        q = lanes.ends(roads[i]); V.append(q); of += [(i, j) for j in range(len(q))]
        for j, p in enumerate(q): arms[key(p)] = arms.get(key(p), 0)+(1 if j in (0, len(q)-1) else 2)
    V = np.concatenate(V); fork = STRtree(shapely.points(np.array([k for k, n in arms.items() if n > 2]))); tree = STRtree(shapely.points(V)); cut, at = {}, []
    for p in sig:
        p = shapely.Point(p); k = tree.query_nearest(p, max_distance=5, all_matches=False)
        if not len(k) or len(fork.query(p, predicate='dwithin', distance=LINK)): continue
        i, j = of[k[0]]; cut.setdefault(i, set()).add(j); at.append(V[k[0]])
    out = []
    for i, r in enumerate(roads):
        n = len(r['p'])//2; J = [0, *sorted(j for j in cut.get(i, ()) if 0 < j < n-1), n-1]
        out += [r] if len(J) == 2 else [dict(r, p=r['p'][2*a:2*b+2], y=r['y'][a:b+1], **{k: r[k][a:b+1] for k in ('jd', 'h', 'a', 'b') if k in r}, **{k: [r[k][0] if a == 0 else None, r[k][1] if b == n-1 else None] for k in ('nd', 'mt') if k in r}) for a, b in zip(J, J[1:])]
    print('crossings with lights away from junctions', len(at), 'streets cut', len(out)-len(roads)); return out, np.array(at).reshape(-1, 2)


def tune(net, at):
    """nodes with lights become [x, z, 1 + second in the cycle, direction of the junction]: one phase for a whole junction, its directions along its streets"""
    N = net['nodes']; near = STRtree(shapely.points(np.array([n[:2] for n in N], float)))
    for i in np.unique(near.query(shapely.points(at), predicate='dwithin', distance=.5)[1]): N[i][2] = 1
    lit = [i for i, n in enumerate(N) if n[2]]; up = list(range(len(lit)))
    def top(i):
        while up[i] != i: up[i] = up[up[i]]; i = up[i]
        return i
    pt = shapely.points(np.array([N[i][:2] for i in lit], float)); a, b = STRtree(pt).query(pt, predicate='dwithin', distance=LINK)
    for i, j in zip(a, b): up[max(top(i), top(j))] = min(top(i), top(j))
    way = {}; own = {n: top(k) for k, n in enumerate(lit)}
    for e in net['edges']:
        if e['b'] in own and e['m'] < 2: p = e['p']; ang = math.atan2(p[-3]-p[-6], p[-1]-p[-4]); way[own[e['b']]] = way.get(own[e['b']], 0)+complex(math.cos(4*ang), math.sin(4*ang))
    for n, k in own.items(): x, z = N[lit[k]][:2]; w = way.get(k, 1); N[n] = [*N[n][:2], 1+int(abs(x*7.13+z*3.37)) % 44, round(math.atan2(w.imag, w.real)/4, 3)]
    print('junctions with lights', len(set(own.values())))


def place(dirs, roads, walls, net, source, proj, ground):
    """[[x, y, z, yaw, second in the cycle or -1 for always green, direction], ...] for cars, and for people on foot with a last number: 1 has a post of its own"""
    N = [n for n in net['nodes'] if n[2]]; J = np.array([n[:2] for n in N], float); lane = STRtree([shapely.LineString(np.reshape(e['p'], (-1, 3))[:, [0, 2]]) for e in net['edges'] if e['m'] < 2]); T = STRtree(shapely.points(J)); cars = []
    def phase(q, d, ahead):
        k = T.query(shapely.Point(q), predicate='dwithin', distance=REACH); k = [i for i in k if not ahead or (J[i]-q) @ d > -3]
        if not len(k): return (-1, 0) if len(lane.query(shapely.Point(q), predicate='dwithin', distance=6)) else (int(abs(q[0]//60*7+q[1]//60*11)) % 44, axis(math.atan2(*d), 0))      # no car drives here in the game: any phase will do
        n = N[min(k, key=lambda i: np.hypot(*(J[i]-q)))]; return n[2]-1, axis(math.atan2(*d), n[3])
    for f in dirs:
        K = json.loads((f/'inst_kinds.json').read_text())
        if 'signal' not in K: continue
        I = np.fromfile(f/'inst.bin', np.float32).reshape(-1, 8)
        for _, x, y, z, yaw in I[I[:, 0] == K.index('signal')][:, :5].astype(float): d = np.array((-math.sin(yaw), -math.cos(yaw))); cars.append([round(x, 2), round(y, 2), round(z, 2), round(yaw, 3), *phase(np.array((x, z)), d, True)])
    # where cars wait: at the post beside their lane, measured back from the end of the street piece
    C = np.array([(c[0], c[2], -math.sin(c[3]), -math.cos(c[3])) for c in cars]); posts = STRtree(shapely.points(C[:, :2])); waits = 0
    for e in net['edges']:
        if not net['nodes'][e['b']][2]: continue
        p = np.reshape(e['p'], (-1, 3))[:, [0, 2]]; l = shapely.LineString(p); best = None
        for k in posts.query(shapely.Point(p[-1]), predicate='dwithin', distance=REACH):
            q = shapely.Point(C[k, :2]); s = l.project(q); rest = l.length-s
            if s < 1 or rest < .5 or l.distance(q) > max(e['o'])+5.5: continue
            a, b = (np.array(l.interpolate(v).coords[0]) for v in (max(s-.5, 0), min(s+.5, l.length)))
            if (b-a) @ C[k, 2:] > .8*np.hypot(*(b-a)) and (best is None or rest < best): best = rest
        if best is not None: e['s'] = round(best+1., 1); waits += 1
    print('street ends where cars wait at the line', waits)
    turn = STRtree([p for f in dirs if (f/'turns.wkb').exists() for p in shapely.from_wkb((f/'turns.wkb').read_bytes()).geoms])
    post = STRtree(shapely.points(np.array([(c[0], c[2]) for c in cars]))); house = STRtree(walls); R = [r for r in roads if r['k'] in ('main', 'minor') and len(r['p']) >= 4]; L = [shapely.LineString(np.reshape(r['p'], (-1, 2))) for r in R]; road = STRtree(L); foot = []; over = []
    rail = STRtree([shapely.LineString(np.reshape(r['p'], (-1, 2))) for r in roads if r['k'] == 'tram' and len(r['p']) >= 4]); E = [shapely.LineString(np.reshape(e['p'], (-1, 3))[:, [0, 2]]) for e in net['edges']]; edge = STRtree(E)
    for e in json.loads((source/'f.json').read_text())['elements']:
        t = e.get('tags', {})
        if e['type'] != 'node' or t.get('highway') != 'crossing': continue
        lit = t.get('crossing') == 'traffic_signals' or t.get('crossing:signals') == 'yes'
        if not lit and (t.get('crossing') == 'unmarked' or t.get('crossing:markings') == 'no'): continue
        p = np.array(proj(e['lat'], e['lon'])); k = road.query_nearest(shapely.Point(p), max_distance=3, all_matches=False)
        if not len(k): continue
        r, l = R[k[0]], L[k[0]]; s = l.project(shapely.Point(p)); a, b = (np.array(l.interpolate(v).coords[0]) for v in (max(s-.5, 0), min(s+.5, l.length))); d = (b-a)/max(np.hypot(*(b-a)), 1e-6); n = np.array((-d[1], d[0])); p = np.array(l.interpolate(s).coords[0]); off, ax = phase(p, d, False) if lit else (int(abs(p[0]*7.13+p[1]*3.37)) % 44, 2)      # 2: no lights, the cars give way
        a, b = p+n*(r['w']/2+.9), p-n*(r['w']/2+.9)      # people cross here: from kerb to kerb, no tracks between, short enough for one green
        if off >= 0 and r['w'] < 17 and not len(rail.query(shapely.LineString((a, b)), predicate='dwithin', distance=1.7)) and not any(len(house.query(q, predicate='dwithin', distance=.5)) or len(turn.query(q, predicate='dwithin', distance=.1)) or any(L[m].distance(q) < R[m]['w']/2+.3 for m in road.query(q, predicate='dwithin', distance=12)) for q in map(shapely.Point, (a, b))):
            at = []
            for m in edge.query(shapely.Point(p), predicate='dwithin', distance=2):
                s_ = E[m].project(shapely.Point(p)); u, v = (np.array(E[m].interpolate(w).coords[0]) for w in (max(s_-.5, 0), min(s_+.5, E[m].length)))
                if abs((v-u) @ d) > .8*np.hypot(*(v-u)): at.append([int(m), round(max(s_-3.2, .5), 1)])
            over.append([a, p, b, off, ax, r['w']/2, at])
        if not lit: continue
        for sd in (1, -1):
            for off_ in (.6, 1.2, 1.8, 2.5, 3.2):      # off the carriageway of every street, at a corner a little farther out
                q = p+n*sd*(r['w']/2+off_)-d*sd*2.2
                if not len(turn.query(shapely.Point(q), predicate='dwithin', distance=.4)) and all(L[m].distance(shapely.Point(q)) > R[m]['w']/2+.45 for m in road.query(shapely.Point(q), predicate='dwithin', distance=12)): break
            if len(house.query(shapely.Point(q), predicate='dwithin', distance=.25)): continue
            own = post.query_nearest(shapely.Point(q), max_distance=.9, all_matches=False)
            if len(own): q = np.array((cars[own[0]][0], cars[own[0]][2]))
            foot.append([round(q[0], 2), 0., round(q[1], 2), round(math.atan2(-n[0]*sd, -n[1]*sd), 3), off, ax, int(not len(own))])
    y = ground.at([(f[0], f[2]) for f in foot]); foot = [[f[0], round(float(h)+WALK, 2), *f[2:]] for f, h in zip(foot, y) if h == h]
    print('traffic lights', len(cars), 'always green', sum(c[4] < 0 for c in cars), 'for people on foot', len(foot), 'crossed by people', sum(o[4] < 2 for o in over), 'and without lights', sum(o[4] == 2 for o in over)); h = ground.at([q for o in over for q in o[:3]]).reshape(-1, 3)
    over = [[*(round(float(v), 2) for q, y in zip(o[:3], hs) for v in (q[0], y, q[1])), *o[3:5], round(o[5], 2), o[6]] for o, hs in zip(over, h) if not np.isnan(hs).any()]; return dict(cars=cars, foot=foot, over=over)
