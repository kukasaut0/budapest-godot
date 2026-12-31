"""Danube bridges outside the core. A bridge crosses several blocks, so its piers are worked out once for the whole river:
  python bridges.py      -> bridges.json {map id: kind, a, b (ends of the axis), piers (metres from a), pylons, wet}   (after mapdata.py)
draw() is called by build_data.py for each bridge that touches the block; the cut at the block's edge comes later.
Mapped: outline, kind of structure. From publications: spans and the 100 m pylons of Megyeri híd (300 m between them). Guessed: colours, depth of
girders, heights of trusses, masts of Rákóczi híd."""
import json, math
from pathlib import Path
import numpy as np, shapely
from shapely.geometry import LineString
FILE = Path(__file__).with_name('bridges.json')
# kind, span over water, rise of the deck above the straight line between its ends, truss lines (metres from the axis)
LIST = {14650971: ('stay', 110, 9., None), 197112157: ('beam', 95, 4.5, None), 132662999: ('masts', 90, 5., None), 12660368: ('truss', 93, 2., (-2.6, 2.6)), 13370661: ('truss', 98, 2., (-9.4, -3.2, 3.2, 9.4)), 13327865: ('beam', 92, 5., None),
        1584596567: ('truss', 60, 1.5, (-9., 0., 9.)), 567864058: ('beam', 70, 3., None), 567864059: ('beam', 70, 3., None), 725206195: ('beam', 50, 1., None), 902809220: ('truss', 50, 1., (-4., 4.)), 311279870: ('truss', 50, 1., (-2.8, 2.8)), 1198262216: ('truss', 45, .8, (-2., 2.))}


def cg_height(H, C, x, z):
    h = H['h']; u, v = min(max((x-float(H['x0']))/C, 0), h.shape[1]-1.01), min(max((z-float(H['z0']))/C, 0), h.shape[0]-1.01); i, j = int(u), int(v); u -= i; v -= j; return float((h[j, i]*(1-u)+h[j, i+1]*u)*(1-v)+(h[j+1, i]*(1-u)+h[j+1, i+1]*u)*v)
def axis(g):
    c = list(g.minimum_rotated_rectangle.exterior.coords); e = LineString(c[:2]).length > LineString(c[1:3]).length
    a, b = (LineString(c[1:3]).centroid, LineString([c[3], c[0]]).centroid) if e else (LineString(c[:2]).centroid, LineString(c[2:4]).centroid); a, b = np.array(a.coords[0]), np.array(b.coords[0]); return (b, a) if a[0] > b[0] else (a, b)
NEED = dict(rail=7.6, light_rail=7.2, tram=7.2, narrow_gauge=6.4, motorway=6.9, trunk=6.9, primary=6.7, secondary=6.7, tertiary=6.6, residential=6.3, unclassified=6.3, service=6., track=5.8)      # metres from what passes below up to the road on the deck: headroom and 1.8 m of girder
def top(q, ground):
    """height of the deck of an entry of bridges.json along its axis; ground(x, z)"""
    a, b = np.array(q['a']), np.array(q['b']); ha, hb = ground(*a)+.2+q.get('ea', 0), ground(*b)+.2+q.get('eb', 0)
    def y(x, z): t = min(max(float(np.dot(np.array([x, z])-a, b-a))/q['L']**2, 0), 1); return ha+(hb-ha)*t+q['rise']*4*t*(1-t)
    return y
LOOPS = {197112157: (27833777,)}      # ramps that lie inside the outline of a deck but go down from it: Árpád híd to Margaret Island, and on below the bridge
def trim(i, g):
    """outline of deck i without its ramps; the first metres, where a ramp leaves the lanes, stay on the deck"""
    if int(i) not in LOOPS: return g
    import cityground as cg; out = []
    for e in cg.elements('r'):
        if e['id'] in LOOPS[int(i)]:
            l = shapely.LineString([cg.proj(p['lat'], p['lon']) for p in e['geometry']]); far = max(((l.coords[0], l), (l.coords[-1], l.reverse())), key=lambda q: q[0][0]); out.append(shapely.ops.substring(far[1], 7, l.length).buffer(4.7, cap_style='flat'))      # it leaves the lanes at its eastern end
    return max(shapely.get_parts(g.difference(shapely.union_all(out))), key=lambda q: q.area) if out else g
def on(area, l, w): return w['br'] and l.intersection(area.buffer(1)).length > .6*l.length
def lift(q, area, W, L, T, ground):
    """how far the ends of a deck must rise so that everything below fits under it, with the least embankment. Ways that share a point with one on the deck meet it instead"""
    from scipy.optimize import linprog
    near = [j for j in T.query(area, predicate='intersects') if not W[j]['under']]; deck = {j for j in near if on(area, L[j], W[j])}; pts = {(round(x, 1), round(z, 1)) for j in deck for x, z in W[j]['p']}; y = top(q, ground); a, b = np.array(q['a']), np.array(q['b']); A, D, why = [], [], []
    for j in near:
        if j in deck or W[j]['br'] or any((round(x, 1), round(z, 1)) in pts for x, z in W[j]['p']): continue
        for l in shapely.get_parts(L[j].intersection(area)):
            if l.geom_type != 'LineString' or l.length < 1: continue
            for v in np.arange(0, l.length+4.9, 5):
                p = l.interpolate(v); t = min(max(float(np.dot(np.array([p.x, p.y])-a, b-a))/q['L']**2, 0), 1); lack = NEED.get(W[j]['k'], 4.7)+ground(p.x, p.y)-y(p.x, p.y)
                if lack > 0: A.append([-(1-t), -t, -4*t*(1-t)]); D.append(-lack); why.append((round(lack, 1), round(t*q['L']), W[j]['k'], W[j]['t'].get('name', '')))
    if not A: return []
    r = linprog([1, 1, 1.2], A_ub=A, b_ub=D, bounds=[(0, 12)]*2+[(0, 6)]); q['ea'], q['eb'] = round(float(r.x[0]), 2), round(float(r.x[1]), 2); q['rise'] = round(q['rise']+float(r.x[2]), 2); return sorted(why, reverse=True)
def make():
    import cityground as cg, flyovers, blocks
    A = [e for e in cg.elements('a') if e['type'] != 'node']; H = np.load(blocks.DATA/'city_height.npz'); ground = lambda x, z: cg_height(H, blocks.CELL, x, z); W = flyovers.ways(); paths = [LineString(w['p']) for w in W]; tree = shapely.STRtree(paths); river = shapely.union_all([cg.area(e) for e in A if e['tags'].get('natural') == 'water' and e['tags'].get('water') in ('river', 'harbour')]); out = {}
    for e in A:
        if e['id'] not in LIST or e['tags'].get('man_made') != 'bridge': continue
        kind, span, rise, lines = LIST[e['id']]; a, b = axis(cg.area(e)); L = float(np.hypot(*(b-a))); l = LineString([a, b]); wet = sorted(sorted((l.project(shapely.Point(q.coords[0])), l.project(shapely.Point(q.coords[-1])))) for q in shapely.get_parts(l.intersection(river)) if q.geom_type == 'LineString' and q.length > 12); piers, pylons = [], []; main = max(wet, key=lambda w: w[1]-w[0])
        for w0, w1 in wet:
            if kind == 'stay' and (w0, w1) == tuple(main): m = (w0+w1)/2; pylons = [m-150, m+150]; piers += [m-295, m+295]; continue
            n = max(round((w1-w0)/span), 1); piers += [w0+(w1-w0)*k/n for k in range(1, n)]+[w0-3, w1+3]
        s = 40.
        while s < L-30:      # over the banks
            if not any(w0-28 < s < w1+28 for w0, w1 in wet) and not any(abs(s-p) < 32 for p in piers) and not (pylons and pylons[0]-150 < s < pylons[1]+150): piers.append(s)
            s += 42
        out[e['id']] = dict(name=e['tags'].get('name', ''), kind=kind, rise=rise, lines=lines, a=[round(float(v), 2) for v in a], b=[round(float(v), 2) for v in b], L=round(L, 1), piers=sorted(round(p, 1) for p in piers if 4 < p < L-4), pylons=[round(p, 1) for p in pylons], wet=[[round(v) for v in w] for w in wet])
        why = lift(out[e['id']], trim(e['id'], cg.area(e)), W, paths, tree, ground); q = out[e['id']]; print(f"{q['name'] or e['id']}: ends raised {q.get('ea', 0)} and {q.get('eb', 0)} m, rise {q['rise']}", why[:3])
    FILE.write_text(json.dumps(out, indent=1, ensure_ascii=False)); [print(v['name'] or k, v['kind'], f"{v['L']:.0f} m, water {v['wet']}, {len(v['piers'])} piers, pylons {v['pylons']}") for k, v in out.items()]


CONCRETE, STEEL, RED, WHITE = (.66, .65, .62), (.46, .49, .50), (.62, .16, .12), (.88, .88, .87)
def draw(d, q, beam, cut, ground):
    """piers, trusses, pylons. d: deck of build_data.py, q: entry of bridges.json, cut(s): the pieces (o0, o1) of the deck across the axis at s"""
    a, ax = d['a'], (d['b']-d['a'])/d['L']; nrm = np.array([-ax[1], ax[0]]); y_ = lambda s: d['ha']+(d['hb']-d['ha'])*min(max(s/d['L'], 0), 1)+d['camber']*4*min(max(s/d['L'], 0), 1)*(1-min(max(s/d['L'], 0), 1))
    at = lambda s, o, y: (*(a+ax*s+nrm*o)[:1], y, *(a+ax*s+nrm*o)[1:]); side, along = (nrm[0], 0, nrm[1]), (ax[0], 0, ax[1]); thick = 3.2 if any(w[0]-5 < p < w[1]+5 for p in q['piers'] for w in q['wet']) else 2
    for s, u in ((0, -1), (d['L'], 1)):      # abutments, where an end stands above the ground
        if q.get('ea' if s == 0 else 'eb', 0) > .5:
            for o0, o1 in cut(s-u*.6):
                c = [at(s-u*.3, o, 0) for o in (o0, o1)]; lo = [(p[0], ground(p[0], p[2])-.6, p[2]) for p in c]; hi = [(p[0], y_(s)-.15, p[2]) for p in c]; beam(tuple((np.array(lo[0])+lo[1])/2), tuple((np.array(hi[0])+hi[1])/2), o1-o0, 1., CONCRETE, along)
    for s in q['piers']:
        water = any(w0-6 < s < w1+6 for w0, w1 in q['wet'])
        for o0, o1 in cut(s):
            m, w = (o0+o1)/2, max(o1-o0-3, 3)
            if water: beam(at(s, m, -4), at(s, m, y_(s)-2.6), w, thick*1.1, CONCRETE, along); beam(at(s, m, -4), at(s, m, 2.2), w+3, thick*2, CONCRETE, along)
            else: [beam(at(s, m+k*w*.36, 0), at(s, m+k*w*.36, y_(s)-1.6), 1.6, 1.6, CONCRETE, along) for k in ((-1, 1) if w < 16 else (-1, 0, 1))]
            beam(at(s, m-w/2-.4, y_(s)-2.2), at(s, m+w/2+.4, y_(s)-2.2), 2., 1.2, CONCRETE)
    if q['kind'] == 'stay' and q['pylons']:
        for n, s in enumerate(q['pylons']):
            p = cut(s); hw = max(abs(v) for o in p for v in o)+1.6 if p else 17.; top = 100.
            for k in (-1, 1):
                beam(at(s, k*(hw+2), -4), at(s, k*(hw+1), y_(s)), 5.2, 4.6, CONCRETE, along); beam(at(s, k*(hw+1), y_(s)), at(s, k*1.6, top), 4.2, 3.6, CONCRETE, along)
                for j in range(1, 12):      # 11 stays on each side and in each plane
                    for u in (-1, 1): h = 62+(top-7-62)*j/11; r = (h-y_(s))/(top-y_(s)); beam(at(s+u*(12*j+8), k*(hw-2.4), y_(s+u*(12*j+8))+.6), at(s, k*(hw+1+(1.6-hw-1)*r), h), .30, .30, WHITE)
            beam(at(s, -hw-1, y_(s)-3.4), at(s, hw+1, y_(s)-3.4), 4.4, 3.4, CONCRETE); beam(at(s, 0, top-9), at(s, 0, top+1), 4.4, 4.4, CONCRETE, along)
    if q['kind'] == 'truss' and q['wet']:
        s0, s1 = max(min(w[0] for w in q['wet'])-8, 1), min(max(w[1] for w in q['wet'])+8, d['L']-1); n = max(round((s1-s0)/8/2)*2, 2); H = 8.2 if q['L'] > 250 else 5.4; S = np.linspace(s0, s1, n+1)
        for o in q['lines']:
            for i, (s, e) in enumerate(zip(S, S[1:])):
                m, k = o, o; lo, hi = lambda t: y_(t)+.4, lambda t: y_(t)+H; up = i % 2 == 0; beam(at(s, m, lo(s)), at(e, k, lo(e)), .55, .9, STEEL); beam(at(s, m, lo(s) if up else hi(s)), at(e, k, hi(e) if up else lo(e)), .5, .5, STEEL)
                if 0 < i < n: beam(at(s, m, lo(s)), at(s, m, hi(s)), .32, .32, STEEL)
                if 0 < i < n-1: beam(at(s, m, hi(s)), at(e, k, hi(e)), .6, .7, STEEL)
        for l, r in zip(q['lines'][::2], q['lines'][1::2]) if len(q['lines']) % 2 == 0 else zip(q['lines'], q['lines'][1:]):
            for s in S[1:-1:2]: beam(at(s, l, y_(s)+H), at(s, r, y_(s)+H), .4, .45, STEEL)
    if q['kind'] == 'masts':      # tall lamp frames, red
        for w0, w1 in q['wet']:
            for s in np.arange(w0+(w1-w0)/10, w1, (w1-w0)/5):
                p = cut(s); hw = max(abs(v) for o in p for v in o) if p else 14.
                for k in (-1, 1): beam(at(s, k*(hw-.6), y_(s)), at(s, k*(hw+1.2), y_(s)+30), .9, .9, RED); beam(at(s, k*(hw+1.2), y_(s)+30), at(s, k*(hw-6.5), y_(s)+32), .45, .7, RED)


if __name__ == '__main__': make()
