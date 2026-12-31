"""How wide a street is, on which sides it has a pavement and what it is paved with.
Real, from the map: mapped widths, lanes, parking, surfaces, sidewalk tags, and pavements mapped as lines of their own.
Guessed: widths that nobody mapped (small streets by a rule that misses the 1579 mapped ones by 1.1 m on average, 1.7 m before), and that a
paved street without any note has a pavement on both sides. Unpaved streets have none unless the map says so.
Run by build.py and blocks.py before everything else (about 20 s): writes ../budapest_source/city/kerbs.json for the whole city, so that both
sides of a block's edge agree:  python tools/budapest/kerbs.py"""
import json, math, re, sys
import shapely.ops
from pathlib import Path
import numpy as np, shapely
from shapely.geometry import LineString, Polygon
from shapely.strtree import STRtree
import lanes as lane
WIDTH = dict(motorway=14, trunk=13, primary=13, secondary=10.5, tertiary=8.5, unclassified=7, residential=6.5, living_street=6, pedestrian=6)
SMALL = ('residential', 'living_street', 'unclassified', 'road'); BIG = ('motorway', 'trunk', 'primary', 'secondary', 'tertiary')
SOFT = dict(compacted=0, unpaved=0, gravel=0, fine_gravel=0, pebblestone=0, dirt=1, ground=1, grass=1, sand=1, earth=1, mud=1)      # 0 gravel, 1 bare earth
EDGE, EDGE_PAVED, EDGE_SOFT = 1+112+128*2., 1+112+128*3., 1+112+128*4.      # kinds of road.gdshader for the sloping edge of a street without a kerb: beside grass, beside paving, and that of an unpaved street
FILE = Path(__file__).resolve().parents[3]/'budapest_source/city/kerbs.json'


def num(v): m = re.match(r'\s*([\d.]+)', str(v or '')); return float(m[1]) if m and m[1].strip('.') else None
def soft(t): return SOFT.get(t.get('surface', '').split(':')[0].split(';')[0])


def width(t, cls, d):
    """metres between the kerbs; d: how far from the centre of the city the street begins"""
    one = t.get('oneway') == 'yes'; lanes = num(t.get('lanes')); base = cls.replace('_link', ''); pk = [t.get('parking:'+s) or t.get('parking:both') for s in ('left', 'right')]
    more = lane.extra(t, one); n = sum(p in ('lane', 'street_side') for p in pk); q = sum(p in ('half_on_kerb', 'on_kerb', 'shoulder') for p in pk)
    if num(t.get('width')): w = num(t['width'])
    elif base in SMALL and 'link' not in cls:
        if soft(t) is not None: w = 3.6
        elif n+q: w = 3.4+1.9*n+1.2*q if one else 4.5+1.4*n+.8*q
        elif lanes: w = 4.3 if lanes < 2 else 5.8 if lanes < 3 else lanes*3.1+.6
        else: w = (5.7 if one else 5.5) if d < 5000 else (5.0 if one else 4.7)
        if more: w = max(w, (2.9 if one else 5.6)+more)
    elif lanes: w = 4.5+(more or 2.*n) if one and lanes < 2 else lanes*3.1+.6+more      # one lane: 43 measured streets, error 1.4 m instead of 1.6, no bias
    else: w = WIDTH.get(base, 6.5)*(.62 if one else 1)*(.8 if 'link' in cls else 1)+more*.6
    return min(max(w, 2.8), 24)


def tagged(t):
    """[left, right]: True, False, 'line' (drawn as a way of its own) or None where the map says nothing"""
    word = dict(yes=True, no=False, none=False, separate='line'); a = t.get('sidewalk'); out = {None: [None, None], 'both': [True, True], 'left': [True, False], 'right': [False, True]}.get(a) or [word.get(a)]*2
    if t.get('sidewalk:both') in word: out = [word[t['sidewalk:both']]]*2
    for k, s in enumerate(('left', 'right')):
        if t.get('sidewalk:'+s) in word: out[k] = word[t['sidewalk:'+s]]
    return list(out)


def usual(t, cls):
    """width of a pavement that nobody measured"""
    base = cls.replace('_link', ''); return 0. if base in ('motorway', 'trunk') or soft(t) is not None else 3.0 if base in BIG else 1.8


def lonely(t, l, hw, walls):
    """[left, right]: hardly a house stands along that side of a fast road; there it has a verge and no pavement. A guess from photos of the Budafok riverside road and Szentendrei ut"""
    if not lane.quick(t, t['highway'].replace('_link', '')) or t.get('bridge', 'no') != 'no' or l.length < 8: return False, False
    v = np.arange(min(6, l.length/2), l.length, 12.); a, b = (shapely.get_coordinates(shapely.line_interpolate_point(l, np.clip(v+d, 0, l.length))) for d in (-.5, .5)); d = b-a; d /= np.maximum(np.hypot(*d.T), 1e-6)[:, None]; n = np.stack([-d[:, 1], d[:, 0]], 1); m = (a+b)/2
    return tuple(len(np.unique(walls.query(shapely.points(m+n*sg*(hw+10)), predicate='dwithin', distance=10)[0])) < .2*len(v) for sg in (-1, 1))


def main():
    import blocks
    src = FILE.parent/'osm'; load = lambda n: json.load(open(src/(n+'.json')))['elements']; xy = lambda e: [blocks.proj(p['lat'], p['lon']) for p in e['geometry']]
    R = [(e, LineString(xy(e))) for e in load('r') if e['type'] == 'way' and e['tags'].get('highway', '').replace('_link', '') in SMALL+BIG and e['tags'].get('area') != 'yes' and len(e['geometry']) > 1]; R = [q for q in R if q[1].length > .5]
    L = np.array([l for _, l in R], object); T = [e['tags'] for e, _ in R]; hw = np.array([width(t, t['highway'], math.hypot(*l.coords[0]))/2 for t, l in zip(T, L)]); length = shapely.length(L)
    G = [Polygon(xy(e)) for e in load('b') if e['type'] == 'way' and len(e.get('geometry', ())) > 3]; walls = STRtree([g for g in G if g.area > 25])
    F = [(e, LineString(xy(e))) for e in load('w') if e['tags'].get('footway') == 'sidewalk' and e['type'] == 'way' and len(e['geometry']) > 1 and not any(e['tags'].get(k, 'no') != 'no' for k in ('tunnel', 'bridge', 'covered', 'indoor')) and '-' not in e['tags'].get('layer', '')]; F = [q for q in F if q[1].length > 1]
    # a point every 4 m on the mapped pavements, and the street each belongs to
    STEP = 4.; S = [np.arange(min(STEP/2, l.length/2), l.length, STEP) for _, l in F]; of = np.repeat(np.arange(len(F)), [len(s) for s in S]); s = np.concatenate(S); fl = np.array([l for _, l in F], object)
    at = lambda l, v: shapely.get_coordinates(shapely.line_interpolate_point(l, v)); way = lambda l, v, n: (lambda d: d/np.maximum(np.hypot(*d.T), 1e-6)[:, None])(at(l, np.minimum(v+.4, n))-at(l, np.maximum(v-.4, 0)))
    P = at(fl[of], s); D = way(fl[of], s, shapely.length(fl[of])); pt = shapely.points(P); a, b = STRtree(L).query(pt, predicate='dwithin', distance=17)
    v = shapely.line_locate_point(L[b], pt[a]); q = at(L[b], v); d = way(L[b], v, length[b]); o = P[a]-q; side = o[:, 1]*d[:, 0]-o[:, 0]*d[:, 1]; dist = np.hypot(*o.T); ok = (np.abs((D[a]*d).sum(1)) > .82) & (np.abs(side) > .85*dist); a, b, v, side, dist = a[ok], b[ok], v[ok], side[ok], dist[ok]
    k = np.lexsort((dist-hw[b], a)); a, b, v, side, dist = a[k], b[k], v[k], side[k], dist[k]; first = np.unique(a, return_index=True)[1]; a, b, v, side, dist = a[first], b[first], v[first], side[first], dist[first]
    gap = np.full(len(P), 99.); gap[a] = dist-hw[b]      # from the kerb to the middle of the pavement
    wall = np.zeros(len(P), bool); wall[np.unique(walls.query(pt, predicate='dwithin', distance=3.2)[0])] = True
    far = (gap > 2.3) & ~(wall & (gap < 6.5))      # beyond a strip of grass; before a facade the pavement fills the whole width
    got = {}
    for r, sd, g in zip(b, side > 0, gap[a]): got.setdefault((r, int(sd)), []).append(g)
    out = {}; n = np.zeros(4); bare = 0.
    for r, (e, l) in enumerate(R):
        t = T[r]; say = tagged(t); base = usual(t, t['highway']); w = []; empty = lonely(t, l, hw[r], walls)
        for sd in (0, 1):      # left, right
            g = got.get((r, sd), []); full = len(g)*STEP > .45*l.length
            if full: m = float(np.median(g)); w.append(0. if m > 2.3 and np.mean(np.array(g) > 2.3) > .5 and say[sd] is not True and base < 2.5 else round(min(max(2*m, 1.5), 4.), 1))
            else: w.append(0. if say[sd] is False or say[sd] is None and (base == 0 or empty[sd]) else base or 1.5); bare += l.length/1000 if empty[sd] and say[sd] is None and base else 0
            n[(0 if w[-1] == 0 else 1)+(2 if full else 0)] += l.length/1000
        if w != [base, base]: out[e['id']] = w
    # dual carriageways: grass or tracks in the middle, no pavement
    one = np.array([t.get('oneway') == 'yes' and t['highway'].replace('_link', '') in BIG for t in T]); I = np.flatnonzero(one & (length > 12)); M = at(L[I], length[I]/2); DM = way(L[I], length[I]/2, length[I]); a, b = STRtree(L[I]).query(shapely.points(M), predicate='dwithin', distance=28); ok = a != b; a, b = a[ok], b[ok]
    v = shapely.line_locate_point(L[I][b], shapely.points(M[a])); q = at(L[I][b], v); d = way(L[I][b], v, length[I][b]); o = q-M[a]; left = o[:, 1]*DM[a][:, 0]-o[:, 0]*DM[a][:, 1] < -3; twin = np.unique(a[left & ((d*DM[a]).sum(1) < -.85)]); c = 0
    for r in I[twin]:
        if tagged(T[r])[0] is None and (r, 0) not in got: w = out.get(R[r][0]['id'], [usual(T[r], T[r]['highway'])]*2); c += w[0] > 0; out[R[r][0]['id']] = [0., w[1]]
    lines = []
    for i in range(len(F)):
        j = np.flatnonzero(of == i) if False else slice(*np.searchsorted(of, (i, i+1))); f = far[j]; e, l = F[i]; m = len(f)
        if m > 4: f = np.convolve(np.pad(f.astype(float), 2, 'edge'), np.ones(5)/5, 'valid') > .5      # no short pieces
        k = 0
        while k < m:
            if not f[k]: k += 1; continue
            z = k
            while z < m and f[z]: z += 1
            if (z-k)*STEP >= 8 or z-k == m: q = shapely.ops.substring(l, 0 if k == 0 else S[i][k]-STEP/2, l.length if z == m else S[i][z-1]+STEP/2); lines.append(dict(id=e['id'], p=[round(u, 2) for p in q.coords for u in p], w=round(min(max(num(e['tags'].get('width')) or 1.5, 1.), 4.), 1), sf=e['tags'].get('surface', '')))
            k = z
    print('fast roads without houses: %.0f km of sides with a verge' % bare); FILE.write_text(json.dumps(dict(sides=out, lines=lines), separators=(',', ':')))
    print('streets %d, sides without a pavement %.0f km (%.0f km because it runs apart), with one %.0f km; middle strips %d; pavements beyond a strip of grass %.0f km in %d pieces' % (len(R), n[0]+n[2], n[2], n[1]+n[3], c, sum(LineString(np.reshape(q['p'], (-1, 2))).length for q in lines)/1000, len(lines)))


def fresh():
    """write the table again if the map or this file is newer (build.py has a step for it, blocks.py calls this)"""
    if not FILE.exists() or any(p.stat().st_mtime > FILE.stat().st_mtime for p in (Path(__file__), *(FILE.parent/'osm'/f'{n}.json' for n in 'rwb'))): main()


_table = None
def table():
    global _table
    if _table is None: d = json.load(open(FILE)); _table = {int(k): v for k, v in d['sides'].items()}, d['lines']
    return _table
def verge(im, mask):
    """grass between the carriageway and the pavement or the gardens, wherever the ground is not paved"""
    from PIL import Image
    a = np.asarray(im)[:, :, :3].astype(int); free = np.abs(a-(126, 121, 112)).sum(2) >= 24; im.paste((108, 130, 72, 255), mask=Image.fromarray(np.where(free, np.asarray(mask), 0).astype(np.uint8))); return im
def sides(i, t, cls): return table()[0].get(i) or [usual(t, cls)]*2


if __name__ == '__main__': sys.argv = sys.argv[:1]; main()
