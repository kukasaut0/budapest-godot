"""Rock faces along the cliffs that the map draws as lines: old quarries and natural walls, about 140 of them, 13 km.
  h = squeeze(h, x0, z0, keep)   the ground, a grid of 12.5 m from a survey that blurs every edge: the rise across a cliff is gathered into a narrow band at its line, with the same heights above and below
  Crags(g).cover                 where no tree or bush may stand
  Crags(g).draw(sink)            the face with ledges at the foot of that band and its top edge
Mapped: the lines (low side on their right), some heights and kinds of rock. Measured: how far the ground rises across the line; it decides how high a face becomes, so many are lower here than in reality.
Guessed: ledges, colours. No face where a house, a street or a path stands in the band. Gellért-hegy, Kissvábhegy, Ördög-orom and the quarry of Budafok have models of their own."""
import json, math
import numpy as np, shapely
from shapely.geometry import LineString, Point
from shapely.strtree import STRtree
import blocks
smooth = lambda t: (lambda t: t*t*(3-2*t))(np.clip(t, 0, 1)); REACH = 18.; STEP = 1.35
ROCK, WARM, TURF, SCREE = (.64, .615, .55), (.66, .60, .49), (.42, .49, .25), (.56, .53, .46)
OWN = (464994861, 464997508, 757938324, 377469737, 436156322, 377469741, 541588943, 541588944, 436156319, 436156320)      # kissvab.py, orom.py


def lines():
    """(line, tags, id) of every cliff that has no model of its own"""
    out = []
    for e in json.loads((blocks.MAP/'u.json').read_text())['elements']:
        t = e.get('tags') or {}
        if t.get('natural') != 'cliff' or e['type'] != 'way' or len(e.get('geometry') or ()) < 2 or e['id'] in OWN: continue
        q = [blocks.proj(a['lat'], a['lon']) for a in e['geometry'] if a]; a = q[0]
        if -2900 < a[0] < -1100 and 6400 < a[1] < 8200 or -900 < a[0] < 100 and 800 < a[1] < 1900 or t.get('barrier') in ('wall', 'retaining_wall'): continue      # Budafok (southbuda.py), Gellért-hegy (gellert.py)
        l = LineString(q).simplify(.3)
        if l.length > 6: out.append((l, t, e['id']))
    return out
def look(h, x0, z0, x, z):
    u, v = (np.asarray(x, float)-x0)/12.5, (np.asarray(z, float)-z0)/12.5; u, v = np.clip(u, 0, h.shape[1]-1.001), np.clip(v, 0, h.shape[0]-1.001); i, j = u.astype(int), v.astype(int); u, v = u-i, v-j
    return (h[j, i]*(1-u)+h[j, i+1]*u)*(1-v)+(h[j+1, i]*(1-u)+h[j+1, i+1]*u)*v


def right_way(l, at):
    """some lines are drawn with the low side on their left: there the measured ground decides"""
    s = np.arange(2, l.length-1, 4.) if l.length > 8 else np.array([l.length/2]); p = shapely.get_coordinates(shapely.line_interpolate_point(l, s)); a, b = (shapely.get_coordinates(shapely.line_interpolate_point(l, np.clip(s+o, 0, l.length))) for o in (-3, 3)); d = b-a; d /= np.maximum(np.hypot(*d.T), 1e-6)[:, None]; m = np.stack([d[:, 1], -d[:, 0]], 1)*REACH
    return l.reverse() if np.mean(at(p+m)-at(p-m)) < -1.5 else l
def squeeze(h, x0, z0, keep):
    import grading
    L = [c for c in lines() if x0+30 < c[0].bounds[0] and c[0].bounds[2] < x0+h.shape[1]*12.5-30 and z0+30 < c[0].bounds[1] and c[0].bounds[3] < z0+h.shape[0]*12.5-30]
    if not L: return h
    L = [(right_way(l, lambda q: look(h, x0, z0, *q.T)), t, i) for l, t, i in L]; T = STRtree([c[0] for c in L]); way = [w for w in grading.ways()]; W = STRtree([w[0].buffer(w[1]/2) for w in way]); B = [shapely.Polygon([blocks.proj(a['lat'], a['lon']) for a in e['geometry']]).buffer(0) for e in json.loads((blocks.MAP/'b.json').read_text())['elements'] if e['type'] == 'way' and 'building' in e['tags'] and len(e.get('geometry') or ()) > 3]
    B = STRtree([b for b, near in zip(B, np.isin(np.arange(len(B)), T.query(B, predicate='dwithin', distance=60)[0])) if near]); H = h.copy(); n = 0
    for l, t, _ in L:
        a, b, c, d = l.buffer(REACH+3).bounds; i, j = np.meshgrid(np.arange(math.ceil((a-x0)/12.5), int((c-x0)/12.5)+1), np.arange(math.ceil((b-z0)/12.5), int((d-z0)/12.5)+1)); i, j = i.ravel(), j.ravel(); x, z = x0+i*12.5, z0+j*12.5; P = shapely.points(x, z)
        ok = (shapely.distance(l, P) < REACH) & ~keep[j, i]; i, j, x, z, P = i[ok], j[ok], x[ok], z[ok], P[ok]
        if not len(P): continue
        s = shapely.line_locate_point(l, P); q = shapely.get_coordinates(shapely.line_interpolate_point(l, s)); f, e = (shapely.get_coordinates(shapely.line_interpolate_point(l, np.clip(s+o, 0, l.length))) for o in (-5, 5)); d = e-f; d /= np.maximum(np.hypot(*d.T), 1e-6)[:, None]; m = np.stack([d[:, 1], -d[:, 0]], 1)
        off = np.stack([x, z], 1)-q; up = (off*m).sum(1); past = np.abs((off*d).sum(1)); lo, hi = look(h, x0, z0, *(q-m*REACH).T), look(h, x0, z0, *(q+m*REACH).T); rise = hi-lo
        new = lo+rise*(.22*(up/REACH/2+.5)+.78*smooth(up/9+.5)); far = lambda S, r: (lambda k: np.where(np.isin(np.arange(len(P)), k), 0., 1.))(S.query(P, predicate='dwithin', distance=r)[0]) if len(S) else np.ones(len(P))
        w = smooth((REACH-np.abs(up))/7)*(1-smooth(past/10))*smooth((rise-1.2)/1.5)*(.5*far(W, 9)+.5*far(W, 15))*(.5*far(B, 7)+.5*far(B, 13)); w = np.where(far(W, 9)*far(B, 7) > 0, w, 0); H[j, i] += w*np.clip(new-H[j, i], -7, 7); n += int((w > .05).sum())
    print(f'cliffs: {len(L)} lines, {n} points of the ground moved, most {np.abs(H-h).max():.1f} m'); return H


class Crags:
    def __init__(s, g):
        W, G = g['WORLD'], g['ground']; s.g = g; s.runs = []; pad = W.buffer(10); road = STRtree([LineString(np.reshape(r['p'], (-1, 2))).buffer(r['w']/2+.8, quad_segs=2) for r in g['roads']]) if g['roads'] else None
        hand = None
        if not g['BLOCK']:
            import castle, smallways; hand = shapely.union_all([shapely.box(*b) for b in smallways.HAND]+[castle.plateau(g['SRC'], g['proj']).buffer(45)]); shapely.prepare(hand)
        for l, t, i in lines():
            if not l.intersects(pad): continue
            l = right_way(l, lambda q: np.array([G(*a) for a in q]))
            n = max(int(l.length/STEP), 3); S = np.linspace(0, l.length, n+1); P = shapely.get_coordinates(shapely.line_interpolate_point(l, S)); d = np.gradient(P, axis=0); k = np.ones(3)/3; d = np.stack([np.convolve(np.pad(d[:, a], 1, 'edge'), k, 'valid') for a in (0, 1)], 1); d /= np.maximum(np.hypot(*d.T), 1e-6)[:, None]; M = np.stack([d[:, 1], -d[:, 0]], 1)
            rng = np.random.default_rng(i % 2**31); O = np.arange(-9, 13.1, 1.); Y = np.array([[G(*(p+m*o)) for o in O] for p, m in zip(P, M)]); lo, hi = Y[:, 2], Y[:, 16]; D = hi-lo; run = []
            for j, (p, m) in enumerate(zip(P, M)):
                rise = max(D[j], .9); toe = next((o for o, y in zip(O[1:], Y[j, 1:]) if y > lo[j]+.16*D[j]), 0.) if D[j] > 1.2 else -.6; toe = min(max(toe-1, -7), 0.); base = float(np.interp(toe, O, Y[j])); top = max(hi[j], base+.9)+.12*min(rise, 3)
                back = next((o for o, y in zip(O, Y[j]) if o > toe+1.4 and y > top-.25), None) or min(toe+3+rise*.8, 12.); run.append([p, m, toe, base, top, back, True])
            band = shapely.points(np.array([[p+m*o for o in np.linspace(q[2]-.6, q[5]+.3, 7)] for q in run for p, m in [q[:2]]]).reshape(-1, 2)); bad = np.zeros(len(band), bool)
            for tree in (road, g['bt2']):
                if tree is not None: bad[tree.query(band, predicate='intersects')[0]] = True
            xy = shapely.get_coordinates(band)
            for on in (g.get('WAYS'), g.get('RAILS')):
                if on: bad |= on.on(xy)
            if hand is not None: bad |= shapely.contains_xy(hand, *xy.T)
            bad = bad.reshape(-1, 7).any(1); a = 0
            while a < len(run):
                if bad[a]: a += 1; continue
                b = a
                while b < len(run) and not bad[b]: b += 1
                if b-a >= 5 and np.median(D[a:b]) > 1.3: s.runs.append((run[a:b], t, rng))      # where the survey shows no rise a face would stand alone in a meadow
                a = b
        s.cover = shapely.union_all([shapely.Polygon([tuple(q[0]+q[1]*(q[2]-.8)) for q in r]+[tuple(q[0]+q[1]*(q[5]+.4)) for q in r[::-1]]).buffer(0) for r, _, _ in s.runs]) if s.runs else shapely.Polygon()
    def draw(s, k):
        G, W = s.g['ground'], s.g['WORLD']; m2 = 0; tall = []
        for run, t, rng in s.runs:
            stain = 1+.10*np.convolve(rng.normal(0, 1, len(run)+2), np.ones(3)/1.7, 'valid')      # darker and lighter from place to place
            col = WARM if 'sand' in t.get('material', '') or rng.random() < .3 else ROCK; n = len(run); V = (0., .07, .26, .30, .52, .57, .79, .84, 1.); rows = []; side = np.cumsum(rng.normal(0, .35, n)); side -= np.linspace(side[0], side[-1], n)
            for j, (p, m, toe, base, top, back, _) in enumerate(run):
                e = min(1., .15+min(j, n-1-j)*.34); H = (top-base)*e*(1+.05*math.sin(j*.9)+rng.uniform(-.05, .05)); run_ = min(max(.8, .30*H), 3.2); row = []; wob = float(np.clip(side[j], -.9, .9))*e
                for v in V: o = toe+run_*(v*.45+.55*math.floor(v*4+.01)/4)+wob*(1-v*.5)+rng.uniform(-.13, .13)*min(H, 4)/2; row.append((*(p+m*o+rng.normal(0, .09, 2)), base-.5+(H+.5)*v+rng.uniform(-.10, .10)*min(H, 3)/2))
                last = toe+run_+wob*.5; b = max(back, last+1.2)
                for f, dy in ((.2, .10), (.45, .10), (.72, .08), (1., -.35)): q = p+m*(last+(b-last)*f)+rng.normal(0, .12, 2); y = G(*q); row.append((*q, max(y+.10, y*f+row[len(V)-1][2]*(1-f)+dy+rng.uniform(-.05, .05)) if f < 1 else y+dy))
                rows.append(row)
                if W.contains(Point(p)): tall.append(H)
            for i, (a, b, q) in enumerate(zip(rows, rows[1:], run)):
                if not W.contains(Point(q[0])): continue
                for j in range(len(a)-1):
                    grass = j >= len(V)-1; c = TURF if grass else SCREE if j == 0 else (.50, .52, .38) if rng.random() < .05 else col; w = (.95 if grass else (.76 if j % 2 else .88)*float(np.clip(stain[i], .78, 1.2))*(.72 if rng.random() < .06 else 1.))+(.05 if grass else .22)*rng.random()
                    for tri in ((a[j], b[j], b[j+1]), (a[j], b[j+1], a[j+1])): z = w*(1+(.02 if grass else .10)*rng.normal()); k.tri(*[(float(u[0]), float(u[2]), float(u[1])) for u in tri], tuple(float(min(max(u*z, .02), .95)) for u in c))
        if tall: print(f'rock faces: {len(tall)*STEP:.0f} m in {len(s.runs)} pieces, half of it over {np.median(tall):.1f} m, highest {max(tall):.1f} m')
