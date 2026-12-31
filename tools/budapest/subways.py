"""Metro entrances and pedestrian underpasses with real stairs.
  python subways.py      -> ../budapest_source/city/osm/under.json   (once per map snapshot, after cityground.py; half a minute)
Mapped: every stair, ramp and passage of the first level below the street with its line, most numbers of steps, escalators, lifts, entrances.
Worked out: heights. Street ends lie on the ground, a stair drops 15.5 cm a step, passages stay as level as the stairs allow (least squares).
Where stairs end in a hall that is not mapped, one is laid round their feet (up to 30 m apart); a single one gets a closed landing.
The old Underground (M1): tracks, stairs and names are mapped, the stations are built from them after photographs: side platforms, green iron columns, white tiles.
Guessed: the outline of those halls, widths (few are mapped), finishes, lamps, parapets. Left out: what lies deeper (ticket halls, platforms), passages inside houses."""
import json, math, time
from collections import Counter, defaultdict
from pathlib import Path
import numpy as np, shapely, shapely.ops
from shapely.geometry import LineString, Point, Polygon, box
from shapely.strtree import STRtree
FILE = Path(__file__).resolve().parents[3]/'budapest_source'/'city'/'osm'/'under.json'
RISER, TREAD = .155, .32
HEAD = 2.75      # where the floor is this far below the street the passage is covered
SLAB = .45
WIDE = dict(steps=3., footway=4., corridor=3.4, pedestrian=5., path=2.6, cycleway=3.)


def nums(v): return [float(q) for q in v.replace(',', ';').split(';') if q.strip().lstrip('-').replace('.', '', 1).isdigit()]
def under(t):
    l = nums(t.get('level', '')); return t.get('tunnel') == 'yes' or t.get('layer', '0').startswith('-') or bool(l and max(l) < 0) or t.get('location') == 'underground'
def deep(t):
    l, y = nums(t.get('level', '')), nums(t.get('layer', '')); return (min(l) < -1 if l else bool(y and min(y) < -1))


def ids(): return {abs(q['id']) for q in json.loads(FILE.read_text())['ways']} if FILE.exists() else set()      # smallways.py does not pave these


def make():
    import blocks, osmium
    t0 = time.time(); J = lambda k: json.loads((blocks.MAP/f'{k}.json').read_text())['elements']; line = lambda e: [blocks.proj(p['lat'], p['lon']) for p in e.get('geometry', ())]
    Z = np.load(blocks.DATA/'city_height.npz'); H, hx, hz = Z['h'], float(Z['x0']), float(Z['z0'])
    def ground(x, z):
        i, j = (x-hx)/12.5, (z-hz)/12.5; a, b = int(i), int(j); u, v = i-a, j-b; return float((H[b, a]*(1-u)+H[b, a+1]*u)*(1-v)+(H[b+1, a]*(1-u)+H[b+1, a+1]*u)*v)
    every = Counter(key_ for e in J('w') if len(e.get('geometry', [])) > 1 for key_ in {(round(p[0], 1), round(p[1], 1)) for p in line(e)})
    ways = [e for e in J('w') if e['type'] == 'way' and len(e.get('geometry', [])) > 1 and e['tags'].get('area') != 'yes']; key = lambda p: (round(p[0], 1), round(p[1], 1))
    ent = {key(blocks.proj(e['lat'], e['lon'])): e['tags'] for e in J('m') if e['tags'].get('railway') == 'subway_entrance'}
    house = STRtree(hs := [shapely.make_valid(Polygon(line(e))) for e in J('b') if e['type'] == 'way' and len(e.get('geometry', [])) > 3])
    inside = lambda g: max((hs[k].intersection(g).length/g.length for k in house.query(g, predicate='intersects')), default=0.)
    low, high = [], set()      # what lies below; points that some way on the street touches
    for e in J('r'): high.update(key(p) for p in line(e)) if not under(e['tags']) and e['tags'].get('highway') else None
    for e in ways:
        t, k = e['tags'], e['tags'].get('highway'); l = nums(t.get('level', '')); half = bool(l and min(l) < 0 <= max(l))
        if k not in WIDE and k != 'service': continue
        if k == 'steps' or under(t) or half: low.append((e, k, t, line(e))) if k != 'service' and not deep(t) and t.get('tunnel') != 'building_passage' else None
        else: high.update(key(p) for p in line(e))
    below = {key(p) for e, k, t, P in low if k != 'steps' and under(t) for p in P}; S = []; n = Counter()
    for e, k, t, P in low:
        g = LineString(P)
        if g.length < .8: continue
        if k == 'steps':
            l = nums(t.get('level', '')); a, b = key(P[0]), key(P[-1]); inc = t.get('incline', '')
            if not (under(t) or (l and min(l) < 0) or a in below or b in below or a in ent or b in ent): continue      # an ordinary stair in the open
            d = -1 if inc.startswith(('down', '-')) else 1 if inc == 'up' or inc[:1].isdigit() else 1 if a in below and b not in below else -1 if b in below and a not in below else -1 if a in ent and b not in ent else 1 if b in ent else 0
            if not d: n['stairs without a direction'] += 1; continue
            if d > 0: P = P[::-1]      # from the top down
            c = t.get('step_count', ''); m = int(c) if c.isdigit() and int(c) > 1 else 0
            if not m or not .2 < g.length/m < .75: m = max(round(g.length/TREAD*(.86 if g.length > 6 else 1)), 2)
            S.append(dict(k='steps', p=P, n=m, esc=int(t.get('conveying', 'no') != 'no'), lev=l, w=nums(t.get('width', '')), id=e['id']))
        else: S.append(dict(k=k, p=P, n=0, esc=0, lev=nums(t.get('level', '')), w=nums(t.get('width', '')), id=e['id']))
    T = [np.array(line(e)) for e in J('l') if e['tags'].get('railway') == 'subway' and e['tags'].get('ref') == 'M1' and len(e['geometry']) > 1]; T.sort(key=lambda c: -LineString(c).length); M = []; lifts, stops = [], []
    while T and len(M) < 2:      # both tracks of the old Underground from end to end
        c = T.pop(0); more = True
        while more:
            more = False
            for flip in (0, 1):
                e, d = c[-1], c[-1]-c[-2]; d = d/np.hypot(*d); near = [(float(((q[1]-q[0])/np.hypot(*(q[1]-q[0])))@d), k, q) for k, o in enumerate(T) for q in (o, o[::-1]) if math.dist(q[0], e) < .3]
                if near and (b := max(near, key=lambda q: q[0]))[0] > .7: c = np.vstack([c, b[2][1:]]); T.pop(b[1]); more = True
                c = c[::-1]
        M.append(LineString(c))
    for o in osmium.FileProcessor(str(max((FILE.parents[1]).glob('*.osm.pbf'))), osmium.osm.NODE).with_filter(osmium.filter.KeyFilter('highway', 'railway')):
        t = o.tags
        if t.get('highway') == 'elevator':
            x, z = blocks.proj(o.location.lat, o.location.lon); l = nums(t.get('level', ''))
            if l and min(l) < 0 <= max(l) or not l: lifts.append([round(x, 2), round(z, 2), int(bool(l))])
        elif t.get('railway') in ('station', 'stop', 'halt') and (t.get('station') == 'subway' or t.get('subway') == 'yes') and t.get('name'):
            p = Point(blocks.proj(o.location.lat, o.location.lon))
            if M and p.distance(M[0]) < 25: stops.append((t['name'], M[0].project(p)))
    n['m of the old tracks'] = round(sum(l.length for l in M)); st1 = {}
    for name, v in sorted(stops, key=lambda q: q[1]): st1.setdefault(name, []).append(v)
    st1 = {k: float(np.mean(v)) for k, v in st1.items()}; has = {key(p) for q in S if q['k'] == 'steps' for p in q['p']}
    for a, t in ent.items():      # an entrance without a mapped stair: along the street towards the middle of its stop, as at the others
        if not M or t.get('route_ref') != 'M1' or a in has or M[0].distance(Point(a)) > 45: continue
        v = M[0].project(Point(a)); mid = min(st1.values(), key=lambda q: abs(q-v)); d = np.array(M[0].interpolate(v+4).coords[0])-np.array(M[0].interpolate(v-4).coords[0]); d = d/np.hypot(*d)*(1 if mid >= v else -1)
        if abs(mid-v) < 75: S.append(dict(k='steps', p=[a, tuple(np.array(a)+d*6.4)], n=19, esc=0, lev=[-1, 0], w=[], id=900000000000+len(S))); n['stairs laid out by rule'] += 1
    S = [q for q in S if inside(LineString(q['p'])) < .5]; node = {}; idx = lambda p: node.setdefault(key(p), len(node)); up = defaultdict(int)
    for q in S: q['i'] = [idx(p) for p in q['p']]
    root = list(range(len(node)))
    def find(a):
        while root[a] != a: root[a] = root[root[a]]; a = root[a]
        return a
    for q in S:
        for a, b in zip(q['i'], q['i'][1:]): root[find(a)] = find(b)
    N = list(node); deg = Counter(i for q in S for i in {q['i'][0], q['i'][-1]}); street = set()
    for p, i in node.items():
        if p in high: street.add(i)
        elif p in ent and (not (l := nums(ent[p].get('level', ''))) or max(l) >= 0): street.add(i)
    for q in S:      # the loose upper end of a stair stands on the street; its lower end does not, whatever is drawn there
        if q['k'] == 'steps':
            if deg[q['i'][0]] == 1: street.add(q['i'][0])
            street.discard(q['i'][-1]) if q['n']*RISER > 1.2 else None
    foot = [q for q in S if q['k'] == 'steps' and q['i'][0] in street and every[key(q['p'][-1])] < 2 and q['n']*RISER > 1.1]; e1 = STRtree(ep := [Point(k) for k in ent]); er = [t.get('route_ref', '') for t in ent.values()]
    def first(q): k = e1.query(Point(q['p'][0]), predicate='dwithin', distance=12); return any(er[i] == 'M1' for i in k) and Point(q['p'][-1]).distance(M[0]) < 45
    old = [q for q in foot if M and first(q)]; foot = [q for q in foot if q not in old]; halls, tie = [], []      # tie: nodes on one floor
    left = list(foot)
    while left:
        c = [left.pop()]; more = True
        while more: near = [q for q in left if min(math.dist(q['p'][-1], o['p'][-1]) for o in c) < 30]; more = bool(near); c += near; left = [q for q in left if q not in near]
        hull = shapely.MultiPoint([q['p'][-1] for q in c]).convex_hull.buffer(2., join_style='mitre', mitre_limit=2.) if len(c) > 1 else None
        if hull is not None and hull.area < 5000: halls.append((hull, c)); tie.append([q['i'][-1] for q in c]); n['halls'] += 1; continue
        for q in c:
            a, b = np.array(q['p'][-2]), np.array(q['p'][-1]); e = tuple(b+(b-a)/max(math.dist(a, b), .1)*3.); S.append(dict(k='footway', p=[q['p'][-1], e], n=0, esc=0, lev=[-1], w=[3.], id=-q['id'], i=[q['i'][-1], len(root)])); node[key(e)] = len(root); N.append(key(e)); root.append(len(root)); n['landings'] += 1
    for name, v in st1.items():
        mine = [q for q in old if abs(M[0].project(Point(q['p'][-1]))-v) < 75 and min(st1, key=lambda o: abs(M[0].project(Point(q['p'][-1]))-st1[o])) == name]
        loose = bool(mine); mine = mine or [q for q in S if q['k'] == 'steps' and q['i'][0] in street and q['n']*RISER > 1.1 and M[0].distance(Point(q['p'][-1])) < 45 and abs(M[0].project(Point(q['p'][-1]))-v) < 75 and any('M1' in er[i].split(';') for i in e1.query(Point(q['p'][0]), predicate='dwithin', distance=12))]      # these lead into mapped passages
        if len(mine) < 1: n['old stations without stairs'] += 1; print('   no stair for', name, round(v)); continue
        w = [M[0].project(Point(q['p'][-1])) for q in mine]; a = np.array(M[0].interpolate(v).coords[0]); b = np.array(M[1].interpolate(M[1].project(Point(a))).coords[0]); m = (a+b)/2; t = np.array(M[0].interpolate(v+9).coords[0])-np.array(M[0].interpolate(v-9).coords[0]); t /= np.hypot(*t); s_ = np.array([-t[1], t[0]]); gap = min(max(math.dist(a, b), 2.9), 4.2); e = gap/2+1.25; back = e+3.4
        halls.append((dict(name=name, m=m, t=t, gap=gap, e=e, back=back, L=19.), mine)); tie.append([q['i'][-1] for q in mine]); n['old stations'] += 1
        for q in mine if loose else ():
            f = np.array(q['p'][-1]); u, x = float((f-m)@t), float((f-m)@s_); sg = 1 if x > 0 else -1
            if abs(x) < back and abs(u) < 19: continue
            e_ = m+t*np.clip(u, -17.2, 17.2)+s_*sg*(back-.4); S.append(dict(k='footway', p=[tuple(f), tuple(e_)], n=0, esc=0, lev=[-1], w=[2.7], id=-q['id'], i=[q['i'][-1], len(root)])); node[key(e_)] = len(root); N.append(key(e_)); tie[-1].append(len(root)); root.append(len(root))
    for g in tie:
        for a, b in zip(g, g[1:]): root[find(a)] = find(b)
    for q in S:
        for a, b in zip(q['i'], q['i'][1:]): root[find(a)] = find(b)
    comp = defaultdict(list); [comp[find(q['i'][0])].append(q) for q in S]; out = []; lev = {}
    for c in comp.values():
        st = [q for q in c if q['k'] == 'steps' and q['i'][0] in street and q['n']*RISER > 1.1]
        if not st: n['parts without a stair from the street'] += 1; continue
        I = sorted({i for q in c for i in q['i']}); at = {i: k for k, i in enumerate(I)}; A, B = [], []
        def eq(i, j, v, w): r = np.zeros(len(I)); r[at[i]] = w; (r.__setitem__(at[j], -w) if j is not None else None); A.append(r); B.append(v*w)
        for i in I:
            if i in street: eq(i, None, ground(*N[i]), 30.)
        for q in c:
            P = np.array(q['p']); L = np.hypot(*np.diff(P, axis=0).T); T = max(L.sum(), .1)
            for a, b, l in zip(q['i'], q['i'][1:], L):
                if a != b: eq(a, b, q['n']*RISER*l/T, 6./max(l/T, .05)) if q['n'] else eq(a, b, 0., 4./math.sqrt(max(l, 1.)))
        for g in tie:
            if g[0] in at: [eq(a, b, 0., 30.) for a, b in zip(g, g[1:])]
        y = np.linalg.lstsq(np.array(A), np.array(B), rcond=None)[0]
        lev.update({i: max(float(y[at[i]]), .45) for i in I})      # above the river, whose surface is drawn everywhere
        for q in c:
            Y = [float(y[at[i]]) for i in q['i']]; o = [ground(*p)-v for p, v in zip(q['p'], Y)]
            if q['n'] and Y[0]-Y[-1] < .3: n['stairs that do not go down'] += 1; continue
            if max(o) > 11 or min(o) < -1.5: n['too deep or above the street'] += 1; continue
            if not q['n'] and max(o) < .6: n['paths that are not below the street'] += 1; continue
            m = [ent[k] for k in map(key, q['p']) if k in ent]; Y = [max(v, .45) for v in Y]
            out.append(dict(k=q['k'], p=[round(v, 2) for p in q['p'] for v in p], y=[round(v, 2) for v in Y], n=q['n'], esc=q['esc'], w=q['w'][0] if q['w'] and .8 <= q['w'][0] <= 12 else 0, top=int(q['i'][0] in street), ref=m[0].get('route_ref', '') if m else '', metro=int(bool(m)), id=q['id'])); n[q['k']] += 1
    rooms = []
    for h, c in halls:
        y = [lev[q['i'][-1]] for q in c if q['i'][-1] in lev]
        if not y: continue
        if isinstance(h, dict): rooms.append(dict(k='old', name=h['name'], y=round(float(np.mean(y)), 2), m=[round(float(v), 2) for v in h['m']], t=[round(float(v), 5) for v in h['t']], **{k: round(float(h[k]), 2) for k in ('gap', 'e', 'back', 'L')}))
        else: rooms.append(dict(k='hall', y=round(float(np.mean(y)), 2), p=[round(v, 2) for q in h.exterior.coords[:-1] for v in q]))
    lifts = [q for q in lifts if not any(hs[k].contains(Point(q[:2])) for k in house.query(Point(q[:2])))]
    FILE.write_text(json.dumps(dict(ways=out, halls=rooms, lifts=lifts, entrances=[[*k, t.get('route_ref', ''), t.get('name', '')] for k, t in ent.items()]), separators=(',', ':')))
    print('old stations', [(h['name'], h['y'], h['gap']) for h in rooms if h['k'] == 'old']); print(dict(n), 'lifts', len(lifts), 'entrances', len(ent), 'stairs from the street', sum(q['n'] > 0 and q['top'] for q in out), f'{time.time()-t0:.0f} s')
    d = [q['y'][0]-q['y'][-1] for q in out if q['n']]; e = [(q['y'][0]-q['y'][-1])/q['n'] for q in out if q['n']]; print('drop of a stair m', np.percentile(d, [5, 50, 95]).round(1), 'riser cm', (100*np.percentile(e, [2, 10, 50, 90, 98])).round(1))


class Subways:
    """the stairs and passages of one region; made before the streets are drawn, because pavements, trees and furniture keep clear of the openings"""
    def __init__(s, g):
        s.g = g; W = g['WORLD']; s.P = []; s.lost = []; s.n = Counter(); s.open = s.roof = Polygon(); s.J = J = json.loads(FILE.read_text()) if FILE.exists() else dict(ways=[], halls=[], lifts=[], entrances=[])
        far = W.buffer(60); cand = [dict(q, l=LineString(np.reshape(q['p'], (-1, 2)))) for q in J['ways']]; cand = [q for q in cand if q['l'].intersects(far)]
        if not cand: return
        ground = g['ground']; tr = g['TRENCH']; sunk = shapely.union_all([tr.open, tr.roof]).buffer(.5); houses = STRtree(g['G']); G = g['G']
        low = lambda r: not r['br'] or r['k'] == 'tram' and abs(r['y'][len(r['y'])//2]-ground(*r['p'][len(r['p'])//4*2:][:2])) < 1.2      # a tram on the embankment's deck is at the height of the street
        import clearway, lanes as lay; road = clearway.streets(g['roads']); lanes = [lay.area(r).buffer(-.1) if r['k'] != 'tram' and len(r['p']) > 3 else LineString(np.reshape(r['p'], (-1, 2))).buffer(2.5 if r['br'] else 1.5, cap_style='flat') for r in g['roads'] if r['k'] != 'ped' and low(r)]; drive = STRtree(lanes); st = [q for q in cand if q['n']]; near = STRtree([q['l'] for q in st])
        for q in sorted(cand, key=lambda q: (not q['n'], q['id'])):
            w = q['w'] or (1.3 if q['esc'] else WIDE.get(q['k'], 3.))
            if q['n'] and not q['w'] and not q['esc']:      # a stair beside another one, or beside an escalator, takes the room that is left
                m = q['l'].interpolate(.5, True); d = [(st[k]['l'].distance(m), st[k]) for k in near.query(m, predicate='dwithin', distance=3.6) if st[k]['id'] != q['id']]
                for a, o in d: w = min(w, max(2*(a-.85) if o['esc'] else a-.3, 1.2)) if a > .3 else w
            l = q['l']; c = np.array(l.coords); L = np.r_[0, np.cumsum(np.hypot(*np.diff(c, axis=0).T))]; y = np.array(q['y']); q.update(s=L, W=w, y=y)
            if q['top'] and q['n']: q['y'] = y = y+(ground(*c[0])-y[0])*np.interp(L, [0, L[-1]], [1, 0])      # the ground of this region, exactly
            o = s.uncovered(q)
            if o is not None and q['n']:
                best = None
                for ww in (w, w*.75, max(w*.55, 1.2)):
                    for off in (0, .5, -.5, 1., -1., 1.6, -1.6, 2.3, -2.3):
                        m = o.offset_curve(off) if off else o
                        if m.is_empty or m.geom_type != 'LineString': continue
                        p = m.buffer(ww/2+.35, cap_style='flat'); bad = sum(lanes[k].intersection(p).area for k in drive.query(p, predicate='intersects'))+sum(G[k].intersection(p).area for k in houses.query(p, predicate='intersects')); beside = sum(a for k in s.P if k['n'] and (a := k['poly'].intersection(p).area) > .8); v = (bad+.6*beside)/p.area+abs(off)*.02+(w-ww)*.03
                        if best is None or v < best[0]: best = (v, bad/p.area, off, ww)
                    if best and best[1] < .04: break
                if best is None or best[1] > .12:
                    s.n['no room for'] += 1; s.lost.append((q['id'], [round(float(v)) for v in c[0]], 'house' if any(G[k].intersection(o).length > .15*o.length for k in houses.query(o, predicate='intersects')) else 'street')); continue
                if best[2]: q['l'] = q['l'].offset_curve(best[2]); c = np.array(q['l'].coords); q['y'] = y = np.interp(np.linspace(0, 1, len(c)), np.linspace(0, 1, len(y)), y) if len(c) != len(y) else y; q['s'] = np.r_[0, np.cumsum(np.hypot(*np.diff(c, axis=0).T))]; s.n['moved aside'] += 1
                q['W'] = best[3]; o = s.uncovered(q)
            elif o is not None and any(lanes[k].intersection(o).length > .3*o.length for k in drive.query(o, predicate='intersects')): o = None      # a ramp below a street stays covered
            q['poly'] = q['l'].buffer(q['W']/2, cap_style='flat', join_style='mitre').difference(sunk); q['o'] = o.buffer(q['W']/2, cap_style='flat', join_style='mitre').difference(road.near(o, q['W']/2+.5).buffer(.15)) if o is not None else None      # the roadway is never open: it goes on over the passage
            if not q['poly'].is_empty: s.P.append(q)
        s.old = []
        for h in J['halls']:
            if h['k'] == 'old':
                m, t = np.array(h['m']), np.array(h['t']); o = np.array([-t[1], t[0]]); rect = lambda a, b: Polygon([m+t*u+o*v for u, v in ((-h['L'], a), (h['L'], a), (h['L'], b), (-h['L'], b))])
                if not W.buffer(30).contains(Point(m)): continue
                s.old.append(h); parts = [(rect(-h['e'], h['e']), h['y']-.42, 'bed'), (rect(h['e'], h['back']), h['y'], 'platform'), (rect(-h['back'], -h['e']), h['y'], 'platform')]
            else:
                P = Polygon(np.reshape(h['p'], (-1, 2)))
                if not P.intersects(far): continue
                parts = [(P, h['y'], 'hall')]
            for P, y, k in parts:
                l = LineString(P.exterior.coords); P = P.difference(sunk)
                if not P.is_empty: s.P.append(dict(k=k, n=0, esc=0, top=0, id=0, l=l, s=np.array([0., l.length]), y=np.array([y, y]), W=0, poly=P, o=None, lid=h['y']+2.72 if k != 'hall' else None))
        if not s.P: return
        s.P.sort(key=lambda q: 0 if q['n'] else 1 if q['k'] in ('hall', 'bed', 'platform') else 2)
        left = Polygon()
        for q in s.P:      # stairs were sorted first: they keep their place, passages take the rest
            q['mine'] = q['poly'].difference(left.buffer(.001) if not left.is_empty else left); left = left.union(q['mine']); q['h'] = [float(np.interp(v, q['s'], q['y'])) for v in q['s']]
        U = shapely.union_all; op = [q['o'].intersection(q['mine']) for q in s.P if q['o'] is not None]; s.all = left; s.open = U(op).buffer(.08, join_style='mitre').buffer(-.08, join_style='mitre') if op else Polygon()
        hs = [G[k].buffer(.2) for k in houses.query(s.open, predicate='intersects')]; s.open = s.open.difference(U(hs)) if hs else s.open; s.open = U([p for p in g['polys'](s.open) if p.area > .6]); s.all = s.all.buffer(.01, join_style='mitre').buffer(-.01, join_style='mitre'); s.roof = s.all.difference(s.open.buffer(.004)).buffer(-.06, join_style='mitre').buffer(.06, join_style='mitre');      # without slivers between the pieces
        s.tree = STRtree([q['mine'] for q in s.P]); shapely.prepare(s.open); shapely.prepare(s.all)
        s.n.update(stairs=sum(q['n'] > 0 for q in s.P), passages=sum(not q['n'] for q in s.P))
    def uncovered(s, q):
        """the part of a stair or ramp where the street cannot be carried over it"""
        l, S, y = q['l'], q['s'], q['y']; v = np.arange(0, l.length+.25, .25).clip(0, l.length); d = np.array([s.g['ground'](*l.interpolate(a).coords[0]) for a in v])-np.interp(v, S, y); k = np.flatnonzero(d < HEAD)
        if not len(k) or v[k[-1]]-v[k[0]] < .6: return None
        return shapely.ops.substring(l, v[k[0]], v[k[-1]])
    def floor(s, q, x, z): return float(np.interp(q['l'].project(Point(x, z)), q['s'], q['y']))
    def hall(s, q, x, z): return float(q['y'][-1]) if q['n'] else s.floor(q, x, z)
    def ceiling(s, q, x, z):      # over a stair it comes down with the steps until it meets the ceiling of the hall
        return min(s.g['ground'](x, z)-SLAB, q.get('lid') or max(s.hall(q, x, z)+3.1, s.floor(q, x, z)+HEAD-SLAB))
    def bend(s, q):
        """the upper part of a stair, where the ceiling slopes; None where it does not"""
        y = q['y'][-1]+3.1-HEAD+SLAB; Y = np.asarray(q['y'], float)
        if not q['n'] or Y[0] <= y+.05 or Y[-1] >= y: return None
        k = int(np.flatnonzero(Y <= y)[0]); v = q['s'][k-1]+(q['s'][k]-q['s'][k-1])*(Y[k-1]-y)/max(Y[k-1]-Y[k], 1e-6); return shapely.ops.substring(q['l'], 0, float(v)).buffer(q['W']/2+.2, cap_style='flat', join_style='mitre')
    def plan(s):
        """the stairs as they were built, for the walk test, and those that found no room"""
        W = s.g['WORLD']; return dict(ways=[dict(id=q['id'], n=q['n'], w=round(float(q['W']), 2), top=q['top'], walk=[round(float(v), 2) for t in np.linspace(0, 1, max(len(q['l'].coords)*3, 2)) for v in s.aside(q, t)], p=[round(float(v), 2) for c in q['l'].coords for v in c[:2]], y=[round(float(v), 2) for v in q['y']]) for q in s.P if q['n'] and W.contains(q['l'])], lost=[e for e in s.lost if W.contains(Point(e[1]))])
    def aside(s, q, t):
        """a point on the way down, half way between the middle and the wall"""
        l = q['l']; o = l.offset_curve(-q['W']/4); o = o if o.geom_type == 'LineString' and not o.is_empty else l; p = o.interpolate(t, True).coords[0]; return (*p[:2], np.interp(l.project(Point(p)), q['s'], q['y']))
    def mouth(s, q, m, nx, nz, reach=.3):
        """is this piece of wall where one steps onto the stair? The hall round a stair asks too"""
        if not q['n'] or not q['top'] or q['l'].project(Point(m)) > reach: return False
        a, b = q['l'].coords[0], q['l'].interpolate(.1).coords[0]; return abs(nx*(b[0]-a[0])+nz*(b[1]-a[1])) > .07
    def owner(s, x, z):
        k = s.tree.query(Point(x, z), predicate='dwithin', distance=.05); return s.P[min(k, key=lambda i: s.P[i]['mine'].distance(Point(x, z)))] if len(k) else None
    def draw(s, sink, rail):
        """sink: what lies below the street and has light of its own; rail: parapets and handrails"""
        g = s.g; W = g['WORLD']; ground = g['ground']
        if not s.P: return
        def face(a, b, c, d, out, col, to=sink):
            k = np.cross(np.subtract(b, a), np.subtract(c, a)); to.quad(*((a, b, c, d) if np.dot(k, out) < 0 else (a, d, c, b)), col)
        def bar(a, b, r, col, to=rail):      # a square bar
            a, b = np.array(a, float), np.array(b, float); t = (b-a)/max(np.linalg.norm(b-a), 1e-6); u = np.cross(t, (0, 1, 0)); u = u/np.linalg.norm(u)*r if np.linalg.norm(u) > .05 else np.array([r, 0, 0]); v = np.cross(t, u); C = [u+v, u-v, -u-v, -u+v]
            for i in range(4): p, q = C[i], C[(i+1) % 4]; face(tuple(a+p), tuple(b+p), tuple(b+q), tuple(a+q), p+q, col, to)
        old = [Point(e[:2]) for e in s.J['entrances'] if 'M1' in e[2].split(';') and len(e[2]) < 4]; old = shapely.union_all(old).buffer(25) if old else Polygon(); shapely.prepare(old)
        for q in s.P:
            q['old'] = q['k'] in ('bed', 'platform') or q['k'] != 'hall' and old.intersects(q['l']); V = lambda x, y, z: (float(x), float(y), float(z)); C = np.array(q['l'].coords); WALL, FLOOR, CEIL = ((.88, .87, .83), (.50, .48, .45), (.80, .79, .75)) if q['old'] else ((.70, .63, .52), (.66, .63, .57), (.62, .58, .52))
            if q['k'] == 'platform': FLOOR = (.74, .68, .57)
            if q['k'] == 'bed': WALL, FLOOR, CEIL = (.05, .05, .05), (.20, .19, .17), (.34, .31, .25)
            if q['n']:
                N = q['n']; L = q['l'].length; w = q['W']/2; S = np.linspace(0, L, N+1); Y = np.linspace(q['y'][0], q['y'][-1], N+1); pt = []
                for v in S: a, b = np.array(q['l'].interpolate(max(v-.05, 0)).coords[0]), np.array(q['l'].interpolate(min(v+.05, L)).coords[0]); t = (b-a)/max(np.hypot(*(b-a)), 1e-6); m = np.array(q['l'].interpolate(v).coords[0]); pt.append((m-np.array([-t[1], t[0]])*w, m+np.array([-t[1], t[0]])*w, t))
                for k in range(N):
                    (a, b, t), (d, c, _) = pt[k], pt[k+1]
                    if not W.contains(Point((a+c)/2)): continue
                    if k == N-1: c, d = c+t*.04, d+t*.04      # over the joint with the floor
                    y0, y1 = Y[k], Y[k+1]; col = (.30, .31, .32) if q['esc'] else tuple(np.array((.66, .64, .60))*(1-.05*(k % 2))); e = (.80, .72, .20) if q['esc'] else (.80, .78, .72) if k not in (0, N-1) else (.90, .88, .84)
                    face(V(a[0], y0, a[1]), V(b[0], y0, b[1]), V(b[0], y1, b[1]), V(a[0], y1, a[1]), (t[0], 0, t[1]), tuple(np.array(col)*.82)); u = .045/max(math.dist(a, d), .1); a1, b1 = a+(d-a)*u, b+(c-b)*u
                    face(V(a[0], y1, a[1]), V(b[0], y1, b[1]), V(b1[0], y1, b1[1]), V(a1[0], y1, a1[1]), (0, 1, 0), col); face(V(a1[0], y1, a1[1]), V(b1[0], y1, b1[1]), V(c[0], y1, c[1]), V(d[0], y1, d[1]), (0, 1, 0), col)
                    if k == 0 or True: face(V(a[0], y0+.002, a[1]), V(b[0], y0+.002, b[1]), V(b[0]-t[0]*.045, y0+.002, b[1]-t[1]*.045), V(a[0]-t[0]*.045, y0+.002, a[1]-t[1]*.045), (0, 1, 0), e)
                hop = 6 if len(C) == 2 else 1
                for side, n_ in ((0, -1), (1, 1)):      # handrails; the balustrade of an escalator
                    for k in range(0, N, hop):
                        j = min(k+hop, N); a, b = pt[k][side], pt[j][side]; t = pt[k][2]
                        if np.dot(b-a, t+pt[j][2]) < .02: continue      # the inner side of a bend folds back
                        i = np.array([-t[1], t[0]])*-n_*.09
                        if not W.contains(Point(a)): continue
                        if q['esc']: face(V(a[0]+i[0], Y[k]-.3, a[1]+i[1]), V(b[0]+i[0], Y[j]-.3, b[1]+i[1]), V(b[0]+i[0], Y[j]+.9, b[1]+i[1]), V(a[0]+i[0], Y[k]+.9, a[1]+i[1]), (i[0], 0, i[1]), (.55, .56, .57))
                        bar((a[0]+i[0], Y[k]+.92, a[1]+i[1]), (b[0]+i[0], Y[j]+.92, b[1]+i[1]), .05 if q['esc'] else .022, (.08, .08, .08) if q['esc'] else (.45, .46, .47))
                if w > 2 and not q['esc']:
                    for k in range(0, N, 6): j = min(k+6, N); a, b = (pt[k][0]+pt[k][1])/2, (pt[j][0]+pt[j][1])/2; W.contains(Point(a)) and [bar((a[0], Y[k]+.92, a[1]), (b[0], Y[j]+.92, b[1]), .025, (.45, .46, .47)), bar((a[0], Y[k]-.1, a[1]), (a[0], Y[k]+.92, a[1]), .025, (.45, .46, .47))]
            for p in g['polys'](q['mine']):
                r = p.intersection(s.roof); x0, z0, x1, z1 = p.bounds; up_ = s.bend(q); R = [r] if up_ is None else [r.intersection(up_), r.difference(up_)]
                D = 2 if q['n'] and len(C) > 2 else 8      # a bent stair in small pieces, so that its ceiling keeps to the steps
                for x in np.arange(math.floor(x0/D)*D, x1, D):
                    for z in np.arange(math.floor(z0/D)*D, z1, D):
                        cell = box(x, z, x+D, z+D)
                        if not W.contains(Point(x+D/2, z+D/2)) and not W.intersects(cell): continue
                        for P, f, up, col in ((p, lambda x, z: s.floor(q, x, z), True, FLOOR), *((r_, lambda x, z: s.ceiling(q, x, z), False, CEIL) for r_ in R)):
                            if up and q['n'] or P.is_empty: continue
                            for t in g['cdt'](P.intersection(cell).intersection(W)):
                                a, b, c = [V(u[0], f(u[0], u[1]), u[1]) for u in t]; k = np.cross(np.subtract(b, a), np.subtract(c, a)); sink.tri(*((a, b, c) if (k[1] < 0) == up else (a, c, b)), col)
                n1 = 1 if p.exterior.is_ccw else -1
                for ring in (p.exterior, *p.interiors):
                    cc = s.split(ring, q)
                    for a, b in zip(cc, cc[1:]):
                        L = math.dist(a, b); m = ((a[0]+b[0])/2, (a[1]+b[1])/2)
                        if L < .015 or not W.contains(Point(m)): continue
                        nx, nz = (b[1]-a[1])/L, -(b[0]-a[0])/L
                        if p.contains(Point(m[0]+nx*.02, m[1]+nz*.02)): nx, nz = -nx, -nz      # out of the piece
                        o = s.owner(m[0]+nx*.08, m[1]+nz*.08) if s.all.contains(Point(m[0]+nx*.08, m[1]+nz*.08)) else None; ya, yb = s.floor(q, *a), s.floor(q, *b); down = .4 if q['n'] else .02
                        if o is not None and o is not q:
                            oa, ob = s.floor(o, *a), s.floor(o, *b)
                            if oa+ob-ya-yb > .12: face(V(a[0], ya-down, a[1]), V(b[0], yb-down, b[1]), V(b[0], ob, b[1]), V(a[0], oa, a[1]), (-nx, 0, -nz), WALL)
                            continue
                        if o is q: continue
                        ga, gb = ground(*a), ground(*b); d = (ga+gb-ya-yb)/2; mouth = s.mouth(q, m, nx, nz) or o is not None and s.mouth(o, m, nx, nz)
                        if s.open.dwithin(Point(m), .06) and not s.roof.dwithin(Point(m), .05):
                            if mouth or d < .1 and not q['n']: continue
                            face(V(a[0], ya-down, a[1]), V(b[0], yb-down, b[1]), V(b[0], gb+.02, b[1]), V(a[0], ga+.02, a[1]), (-nx, 0, -nz), WALL); s.parapet(face, bar, rail, a, b, ga, gb, nx, nz, q['old'])
                            if q['old'] and d > .7: i = (nx*.012, nz*.012); face(V(a[0]-i[0], ga-.34, a[1]-i[1]), V(b[0]-i[0], gb-.34, b[1]-i[1]), V(b[0]-i[0], gb-.10, b[1]-i[1]), V(a[0]-i[0], ga-.10, a[1]-i[1]), (-nx, 0, -nz), (.36, .12, .10))      # brown tiles along the rim
                        else:
                            ta, tb = s.ceiling(q, *a), s.ceiling(q, *b)
                            if ta+tb-ya-yb > .2: face(V(a[0], ya-down, a[1]), V(b[0], yb-down, b[1]), V(b[0], tb, b[1]), V(a[0], ta, a[1]), (-nx, 0, -nz), WALL)
                            if q['old'] and q['k'] != 'bed' and ta+tb-ya-yb > 4:
                                i = (nx*.012, nz*.012)
                                for lo, hi, top_ in ((0., .24, False), (.62, .46, True), (.12, .04, True)): f = lambda p, y, t: V(p[0]-i[0], (t-lo if top_ else y+lo), p[1]-i[1]); g_ = lambda p, y, t: V(p[0]-i[0], (t-hi if top_ else y+hi), p[1]-i[1]); face(f(a, ya, ta), f(b, yb, tb), g_(b, yb, tb), g_(a, ya, ta), (-nx, 0, -nz), (.36, .12, .10))
            if q['k'] == 'hall': s.columns(q, face)
            elif not q['n'] and not q.get('lid'):      # lamps along the middle of a passage
                for v in np.arange(1.5, q['l'].length, 4.):
                    a, b = np.array(q['l'].interpolate(v-.6).coords[0]), np.array(q['l'].interpolate(v+.6).coords[0]); m = (a+b)/2
                    if not W.contains(Point(m)) or not s.roof.contains(Point(m)) or math.dist(a, b) < .5 or s.owner(*m) is not q: continue
                    t = (b-a)/math.dist(a, b); i = np.array([-t[1], t[0]])*.13; y = s.ceiling(q, *m)-.03; face(V((a-i)[0], y, (a-i)[1]), V((b-i)[0], y, (b-i)[1]), V((b+i)[0], y, (b+i)[1]), V((a+i)[0], y, (a+i)[1]), (0, -1, 0), (1., 1., .97))
        for h in s.old: s.station(h, face, bar, sink)
        for p in g['polys'](s.all.buffer(.35, join_style='mitre', mitre_limit=2.)):      # a dark shell behind it all, so that no crack lets the light in
            y = min(min(q['y']) for q in s.P if q['mine'].intersects(p))-.6; DARK = (.10, .10, .10)
            for t in g['cdt'](p.simplify(.1).intersection(W)): face(*[(float(u[0]), y, float(u[1])) for u in (*t, t[2])], (0, 1, 0), DARK)
            for ring in (p.simplify(.1).exterior, *p.simplify(.1).interiors):
                cc = list(shapely.segmentize(ring, 6).coords)
                for a, b in zip(cc, cc[1:]):
                    m = Point((a[0]+b[0])/2, (a[1]+b[1])/2)
                    if W.contains(m) and math.dist(a, b) > .02: v = (b[1]-a[1], 0, a[0]-b[0]); w_ = (float(a[0]), y, float(a[1])), (float(b[0]), y, float(b[1])), (float(b[0]), ground(*b)-.38, float(b[1])), (float(a[0]), ground(*a)-.38, float(a[1])); face(*w_, v, DARK)
        edge = s.roof.boundary.intersection(s.open.buffer(.03)); n = 0
        for l in [e for e in getattr(edge, 'geoms', [edge]) if e.geom_type == 'LineString' and e.length > .15]:      # where the street begins to cover the stair
            cc = list(shapely.segmentize(l, 1.5).coords)
            for a, b in zip(cc, cc[1:]):
                L = math.dist(a, b); m = Point((a[0]+b[0])/2, (a[1]+b[1])/2)
                if L < .1 or not W.contains(m): continue
                nx, nz = (b[1]-a[1])/L, -(b[0]-a[0])/L; q = s.owner(m.x, m.y)
                if q is None or any(s.mouth(s.P[k], (m.x, m.y), nx, nz, 1.2) for k in s.tree.query(m, predicate='dwithin', distance=.1)): continue
                if s.open.contains(Point(m.x+nx*.05, m.y+nz*.05)): nx, nz = -nx, -nz      # towards the covered side
                elif not s.open.contains(Point(m.x-nx*.05, m.y-nz*.05)): continue
                ga, gb = ground(*a), ground(*b); V = lambda x, y, z: (float(x), float(y), float(z)); n += 1; face(V(a[0], s.ceiling(q, *a), a[1]), V(b[0], s.ceiling(q, *b), b[1]), V(b[0], gb+.02, b[1]), V(a[0], ga+.02, a[1]), (-nx, 0, -nz), (.74, .72, .67)); s.parapet(face, bar, rail, a, b, ga, gb, nx, nz, q['old'])
        print('metro entrances and subways:', dict(s.n), 'open m2 %.0f, covered m2 %.0f' % (s.open.area, s.roof.area))
    def split(s, ring, q):
        """corners of an outline and every place where a neighbour or the opening begins or ends, at most 1.5 m apart"""
        R = LineString(ring.coords); at = [R.project(Point(c)) for c in ring.coords[:-1]]+[0., R.length]
        up = s.bend(q)
        for g in [s.open.boundary]+([up.boundary] if up is not None else [])+[s.P[k]['mine'].buffer(.02, join_style='mitre').boundary for k in s.tree.query(R, predicate='dwithin', distance=.1) if s.P[k] is not q]:
            for e in shapely.get_parts(R.intersection(g)): at += [R.project(Point(c)) for c in ((e.coords[0], e.coords[-1]) if e.geom_type in ('Point', 'LineString') and not e.is_empty else ())]
        at = np.unique(np.round(at, 3)); out = [at[0]]
        for v in at[1:]:
            if v-out[-1] > .01: out += list(np.linspace(out[-1], v, max(math.ceil((v-out[-1])/1.5), 1)+1)[1:])
        return [R.interpolate(v).coords[0] for v in out]
    def columns(s, q, face):
        """pillars of dark granite under a ring of lamps, as below Astoria; lamps alone where it is narrow"""
        W = s.g['WORLD']; P = q['mine']; c = np.array(P.minimum_rotated_rectangle.exterior.coords)[:4]; a, b = c[1]-c[0], c[2]-c[1]; a, b = (a, b) if np.hypot(*a) > np.hypot(*b) else (b, a); la, lb = np.hypot(*a), np.hypot(*b); o = c.mean(0); a, b = a/max(la, .1), b/max(lb, .1); I = P.buffer(-2.6); V = lambda x, y, z: (float(x), float(y), float(z)); n = 0
        for i in range(-12, 13):
            for j in range(-12, 13):
                x, z = o+a*(i+.5)*7.5+b*(j+.5)*7.5; p = Point(x, z)
                if not I.contains(p) or not W.contains(p): continue
                y0, y1 = s.floor(q, x, z), s.ceiling(q, x, z); n += 1; C = [(math.cos(k*math.pi/5), math.sin(k*math.pi/5)) for k in range(11)]
                for (u, v), (e, f) in zip(C, C[1:]): face(V(x+u*.45, y0, z+v*.45), V(x+e*.45, y0, z+f*.45), V(x+e*.45, y1, z+f*.45), V(x+u*.45, y1, z+v*.45), (u+e, 0, v+f), (.14, .13, .125))
                for k in range(20):
                    u, v, e, f = (g(r*math.pi/10) for r in (k, k+1) for g in (math.cos, math.sin)); h = y1-.34; face(V(x+u*.5, h, z+v*.5), V(x+e*.5, h, z+f*.5), V(x+e*1.25, h+.12, z+f*1.25), V(x+u*1.25, h+.12, z+v*1.25), (0, -1, 0), (1., 1., .97) if k % 2 else (.12, .12, .12)); face(V(x+u*1.25, h+.12, z+v*1.25), V(x+e*1.25, h+.12, z+f*1.25), V(x+e*1.25, y1, z+f*1.25), V(x+u*1.25, y1, z+v*1.25), (u+e, 0, v+f), (.12, .12, .12))
        if n < P.area/90:
            for i in range(-14, 15):
                for j in range(-14, 15):
                    x, z = o+a*i*4.5+b*j*4.5; y = s.ceiling(q, x, z)-.03
                    if P.buffer(-.8).contains(Point(x, z)) and W.contains(Point(x, z)): face(V(x-a[0]*.6-b[0]*.13, y, z-a[1]*.6-b[1]*.13), V(x+a[0]*.6-b[0]*.13, y, z+a[1]*.6-b[1]*.13), V(x+a[0]*.6+b[0]*.13, y, z+a[1]*.6+b[1]*.13), V(x-a[0]*.6+b[0]*.13, y, z-a[1]*.6+b[1]*.13), (0, -1, 0), (1., 1., .97))
    def station(s, h, face, bar, sink):
        """a stop of the old Underground: columns, beams, rails, lamps, benches and name boards"""
        W = s.g['WORLD']; m, t = np.array(h['m']), np.array(h['t']); o = np.array([-t[1], t[0]]); y, L, e, back = h['y'], h['L'], h['e'], h['back']; at = lambda u, v, w: (float(m[0]+t[0]*u+o[0]*v), float(y+w), float(m[1]+t[1]*u+o[1]*v)); GREEN, WOOD, BROWN = (.13, .22, .17), (.55, .36, .18), (.36, .12, .10)
        if not W.contains(Point(m)): return
        lid = min(2.72, min(s.g['ground'](*np.array(at(u, v, 0))[[0, 2]]) for u in (-L, 0, L) for v in (-back, 0, back))-SLAB-y)
        for u in np.arange(-L+1, L, 2.): bar(at(u, -back, lid-.06), at(u, back, lid-.06), .06, GREEN, sink)
        for v in (-e-.9, 0, e+.9):
            low = -.42 if v == 0 else 0; bar(at(-L, v, lid-.17), at(L, v, lid-.17), .09, GREEN, sink)
            for u in np.arange(-L+1, L, 4.): bar(at(u, v, low), at(u, v, lid-.2), .12, GREEN, sink); bar(at(u, v, lid-.42), at(u, v, lid-.24), .2, GREEN, sink); bar(at(u, v, low), at(u, v, low+.12), .17, GREEN, sink)
        for c in (-h['gap']/2, h['gap']/2):
            for r in (-.72, .72): bar(at(-L, c+r, -.34), at(L, c+r, -.34), .045, (.42, .40, .38), sink)
        for g in (-1, 1):
            face(at(-L, g*e, .004), at(L, g*e, .004), at(L, g*(e+.45), .004), at(-L, g*(e+.45), .004), (0, 1, 0), (.24, .23, .22))      # rough edge
            for u in np.arange(-L+2, L-1, 4.): face(at(u-.6, g*(e+2.1), lid-.02), at(u+.6, g*(e+2.1), lid-.02), at(u+.6, g*(e+2.3), lid-.02), at(u-.6, g*(e+2.3), lid-.02), (0, -1, 0), (1., 1., .97))
            shut = lambda u, w: all(not s.all.contains(Point(*np.array(at(u+k*w, g*(back+.3), 0))[[0, 2]])) for k in (-1, -.5, 0, .5, 1)); out = (-o[0]*g, 0, -o[1]*g)
            free = [u for u in np.arange(-L+2.5, L-2, 1.) if shut(u, 1.7)]; names = [min(free, key=lambda f: abs(f-a)) for a in (-9, 7)] if free else []
            for u in sorted(set(names)): s.board(face, at, h['name'], u, g*(back-.02), g, out, BROWN)
            for a in (-13, -3, 12):
                b = [u for u in free if abs(u-a) < 3]
                if not b: continue
                u = b[0]
                for k in range(3): bar(at(u-.9, g*(back-.35-k*.13), .45), at(u+.9, g*(back-.35-k*.13), .45), .03, WOOD, sink); bar(at(u-.9, g*(back-.28), .58+k*.14), at(u+.9, g*(back-.28), .58+k*.14), .03, WOOD, sink)
                for k in (-.7, .7): bar(at(u+k, g*(back-.3), 0), at(u+k, g*(back-.3), .9), .03, (.1, .1, .1), sink); bar(at(u+k, g*(back-.62), 0), at(u+k, g*(back-.62), .44), .03, (.1, .1, .1), sink)
    def board(s, face, at, name, u, v, g, out, col):
        """the name in a frame of brown tiles; letters as strips of a small picture"""
        from PIL import Image, ImageDraw, ImageFont
        f = ImageFont.truetype(str(Path(__file__).resolve().parents[3]/'budapest_source'/'fonts'/'BarlowCondensed-SemiBold.ttf'), 26); T = name.upper(); w = int(f.getlength(T))+8; im = Image.new('L', (w, 34), 0); ImageDraw.Draw(im).text((w/2, 17), T, 255, f, anchor='mm'); A = np.array(im) > 110; c = .013; hw = max(w*c/2+.12, .8); q = lambda a, b, y0, y1, k, col: face(at(u+a, v-g*k, y0), at(u+b, v-g*k, y0), at(u+b, v-g*k, y1), at(u+a, v-g*k, y1), out, col)
        q(-hw-.1, hw+.1, 1.28, 2.02, .002, col); q(-hw, hw, 1.38, 1.92, .006, (.90, .88, .82)); sg = g      # read from the platform
        for r in range(34):
            d = np.flatnonzero(np.diff(np.r_[0, A[r].astype(int), 0]))
            for a, b in zip(d[::2], d[1::2]): y0 = 1.65+(17-r-1)*c; xa, xb = (a-w/2)*c, (b-w/2)*c; q(*((xa, xb) if sg < 0 else (-xb, -xa)), y0, y0+c, .010, col)
    def parapet(s, face, bar, rail, a, b, ga, gb, nx, nz, old):
        """a wall of stone round the opening; at the old Underground a kerb with an iron railing"""
        h, th = (.22, .22) if old else (.95, .26); V = lambda x, y, z: (float(x), float(y), float(z)); A, B = (a[0]+nx*th, a[1]+nz*th), (b[0]+nx*th, b[1]+nz*th); c, t = ((.62, .60, .55), (.66, .64, .59)) if old else ((.60, .585, .55), (.68, .665, .63))
        face(V(a[0], ga, a[1]), V(b[0], gb, b[1]), V(b[0], gb+h, b[1]), V(a[0], ga+h, a[1]), (-nx, 0, -nz), c, rail); face(V(A[0], ga-.3, A[1]), V(B[0], gb-.3, B[1]), V(B[0], gb+h, B[1]), V(A[0], ga+h, A[1]), (nx, 0, nz), c, rail); face(V(a[0], ga+h, a[1]), V(b[0], gb+h, b[1]), V(B[0], gb+h, B[1]), V(A[0], ga+h, A[1]), (0, 1, 0), t, rail)
        L = math.dist(a, b); d = ((b[0]-a[0])/L, (b[1]-a[1])/L); y = (ga+gb)/2
        for p, g_, e in ((a, ga, -1), (b, gb, 1)):      # ends, seen where the wall stops
            P, Q = p, (p[0]+nx*th, p[1]+nz*th); face(V(P[0], g_-.3, P[1]), V(Q[0], g_-.3, Q[1]), V(Q[0], g_+h, Q[1]), V(P[0], g_+h, P[1]), (d[0]*e, 0, d[1]*e), c, rail)
        if old:
            IRON = (.72, .50, .14);      # ochre
            m = lambda p, y: (p[0]+nx*th/2, y, p[1]+nz*th/2); bar(m(a, ga+1.05), m(b, gb+1.05), .03, IRON); bar(m(a, ga+.35), m(b, gb+.35), .016, IRON); k = max(round(L/.14), 1)
            for i in range(k): u = (i+.5)/k; p = (a[0]+(b[0]-a[0])*u, a[1]+(b[1]-a[1])*u); g_ = ga+(gb-ga)*u; bar(m(p, g_+.35), m(p, g_+1.05), .009, IRON)
            bar(m(a, ga+h), m(a, ga+1.12), .032, IRON)


if __name__ == '__main__': make()
