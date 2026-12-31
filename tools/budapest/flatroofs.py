"""Flat roofs and the roofs of halls: what they are covered with (prepare) and what stands on them (clutter).
Called by build_data.py after the houses are made, and by streets.py. The covering is one number per house, 'rk', which the roof mesh carries in the alpha of its colour
(roof.gdshader): 0-59 felt in strips, 60 gravel, 61 plants, 64-123 plastic sheets, 124-243 ribbed metal, 252 ribbed metal on a sloping hall; the steps of 1.5 degrees are the direction of the strips.
Mapped: outline, use, year and, for about 200 roofs, the material. Measured: colour of about 12,000 roofs wide enough for the 10 m points of a satellite (satroofs.py), 'rs'; the covering follows
from brightness and plants. Smaller flat roofs take over what a measured roof of the same use close by has. Guessed: everything else, by use, size and year."""
import json, math, numpy as np, shapely
from pathlib import Path
from shapely.strtree import STRtree
KINDS = ('rooflight', 'roofdome', 'hvac', 'fan', 'stack', 'aerial')
ON_ROOF = ('chimney', 'dormer', 'vent', 'lift', 'turret', *KINDS)
HOME = {'apartments', 'residential', 'dormitory', 'house', 'detached', 'semidetached_house', 'terrace', 'bungalow'}
WORK = {'industrial', 'warehouse', 'manufacture', 'hangar', 'supermarket', 'sports_hall', 'riding_hall', 'depot', 'train_shed', 'storage', 'factory', 'works', 'farm_auxiliary', 'barn', 'transportation'}
TRADE = {'office', 'commercial', 'retail', 'hotel', 'hospital', 'government', 'university', 'public', 'civic', 'train_station', 'museum', 'theatre', 'sports_centre', 'clinic', 'mall', 'college'}
SHED = {'garage', 'garages', 'shed', 'carport', 'service', 'hut', 'kiosk', 'container', 'transformer_tower', 'toilets', 'roof'}
FELT, GRAVEL, PLANTS, SHEET, METAL = range(5)
MAT = {'metal': METAL, 'metal_sheet': METAL, 'steel': METAL, 'zinc': METAL, 'tar_paper': FELT, 'bitumen': FELT, 'asphalt': FELT, 'concrete': FELT, 'gravel': GRAVEL, 'pebbles': GRAVEL, 'grass': PLANTS, 'plants': PLANTS, 'plastic': SHEET, 'membrane': SHEET}


def dice(b, n): return np.random.default_rng((abs(int(b['id'])), abs(int(b['r'][0][0]*2)), abs(int(b['r'][0][1]*2)), n))


def frame(b):
    """direction of the longer side along the walls, middle and size of the outline in that direction"""
    p = np.reshape(b['r'][0], (-1, 2)); e = np.roll(p, -1, 0)-p; L = np.hypot(*e.T); t = np.arctan2(e[:, 1], e[:, 0]); s = (L*np.exp(4j*t)).sum(); a = np.angle(s)/4 if abs(s) > 1e-6 else 0.
    d = np.array([math.cos(a), math.sin(a)]); n = np.array([-d[1], d[0]]); u, v = p @ d, p @ n
    if np.ptp(u) < np.ptp(v): d, n = n, -d; u, v = p @ d, p @ n
    return d, n, d*(u.min()+u.max())/2+n*(v.min()+v.max())/2, float(np.ptp(u)), float(np.ptp(v))


def use(b):
    t, a = b['t'], b['a']
    if t in WORK or b['s'] == 6 or b.get('big') == 'shop' or t == 'retail' and a > 2500: return 'work'
    if t in TRADE or b.get('big') or b['s'] in (2, 3): return 'trade'
    if t in SHED or a < 60: return 'shed'
    if t in HOME or b.get('pn'): return 'home'
    return 'home' if t == 'yes' and b['h'] > 8 else 'other'


def cover(b, r):
    u, a, yr = use(b), b['a'], b['yr']; new = yr >= 1990 or b['s'] == 3; q = r.random()
    if b['mat'] in MAT and not (b['mat'] == 'metal' and u == 'work'): return MAT[b['mat']]
    if u == 'work': return METAL if q < (.72 if a > 300 else .5) else SHEET if q < .82 else FELT
    if u == 'trade': return (SHEET if q < .5 else GRAVEL if q < .9 else PLANTS if q < .94 else FELT) if new else FELT if q < .55 else GRAVEL if q < .85 else SHEET
    if u == 'shed': return FELT if q < .7 else METAL
    if u == 'home' and new: return GRAVEL if q < .42 else SHEET if q < .72 else PLANTS if q < .82 else FELT
    return FELT if q < .78 else GRAVEL if q < .92 else SHEET


SEEN = Path(__file__).resolve().parents[3]/'budapest_source'/'city'/'osm'/'satroofs.json'; SHARE = (1.07, 1.03, .95, 1.09, 1.08)      # how much of its colour each covering shows on the average (roof.gdshader), measured from above with the same method (above.gd)
def seen(b, m):
    """covering and colour (shares of light) of a flat roof from what was measured: red, green, blue, plants"""
    c = np.array(m[:3])/1000; Y = float(c@[.2126, .7152, .0722]); k = cover(b, dice(b, 11)); u = use(b)
    if b['mat'] in MAT and not (b['mat'] == 'metal' and u == 'work'): k = MAT[b['mat']]
    elif m[3] > 38 and Y < .16: k = PLANTS
    elif Y > .28: k = k if k in (METAL, SHEET) else METAL if u == 'work' else SHEET
    elif Y > .16: k = k if k != PLANTS and (k != FELT or Y < .21) else GRAVEL if u != 'work' else METAL
    else: k = k if k == METAL and (Y > .10 or c[0] > 1.35*c[2]) or k == GRAVEL and Y > .11 else FELT
    return k, np.clip(c*1.04/SHARE[k], .012, .80)      # 1.04: a little shade from what stands on the roof


def slope(b, m):
    """tiles or sheets of a large sloping roof: the measured colour, a little stronger, because the points of a satellite take in some street and haze"""
    c = np.array(m[:3])/1000; Y = float(c@[.2126, .7152, .0722]); c = Y+(c-Y)*1.25; tile = c[0] > 1.3*c[2]
    if tile and c.max()-c.min() < .056: c = Y+(c-Y)*.056/max(c.max()-c.min(), 1e-3)      # roof.gdshader takes stronger colours for tiles, the others for sheets
    elif not tile and c.max()-c.min() > .044 and c[1] < 1.15*c[0]: c = Y+(c-Y)*.044/(c.max()-c.min())
    b['rs'] = [round(float(v), 3) for v in np.clip(c*(1.03 if tile else 1.02), .012, .70)]


def prepare(rec):
    n = [0]*5; got = json.loads(SEEN.read_text()) if SEEN.exists() else {}; M = {}; mid = np.array([np.reshape(b['r'][0], (-1, 2)).mean(0) for b in rec]) if rec else np.zeros((0, 2)); near = {}
    for i, b in enumerate(rec):
        m = got.get(str(b['id']))
        if m and b['shape'] == 'flat' and not b['m'] and b['a'] > 110: M[i] = seen(b, m); near.setdefault(use(b), []).append(i)
        elif m and b['shape'] in ('gabled', 'hipped', 'mansard') and not b['m']: slope(b, m)
    for u, l in list(near.items()): near[u] = (np.array(l), STRtree(shapely.points(mid[l])))
    for i, b in enumerate(rec):
        if i in M or b['shape'] != 'flat' or b['a'] <= 110 or b['rc'] or b['mat'] or use(b) not in near: continue
        l, t = near[use(b)]; q = t.query(shapely.Point(*mid[i]), predicate='dwithin', distance=600)
        if len(q): o = l[q]; o = o[np.argsort(np.hypot(*(mid[o]-mid[i]).T))[:5]]; M[i] = M[int(o[int(dice(b, 14).integers(len(o)))])]
    print('roof colours measured: %d flat, %d sloping; %d taken over from a neighbour' % (sum(len(l) for l, _ in near.values()), sum('rs' in b for b in rec), len(M)-sum(len(l) for l, _ in near.values())))
    for i, b in enumerate(rec):
        if b['shape'] in ('gabled', 'hipped') and use(b) == 'work' and b['a'] > 90 and b['mat'] in ('', 'metal', 'metal_sheet', 'eternit') and dice(b, 11).random() < .85: b['rk'] = 252      # sloping halls
        if b['shape'] != 'flat': continue
        if i in M: k, c = M[i]; b['rs'] = [round(float(v), 3) for v in c]
        else: k = cover(b, dice(b, 11))
        n[k] += 1
        if k in (GRAVEL, PLANTS): b['rk'] = 60 if k == GRAVEL else 61; continue
        d, v, _, L, W = frame(b); a = math.degrees(math.atan2(*(v if k == METAL else d)[::-1])) % 180      # the ribs of a hall run across it, felt along the house
        b['rk'] = int(round(a/1.5)) % 120+124 if k == METAL else int(round((a % 90)/1.5)) % 60+(64 if k == SHEET else 0)
    print('flat roofs: felt %d, gravel %d, plants %d, plastic %d, metal %d' % tuple(n))


def clutter(rec, polys, put):
    """polys: the outlines with their courtyards, in the order of rec"""
    idx = [i for i, b in enumerate(rec) if b['shape'] == 'flat' and b['a'] > 110 and b['h'] > 2.8 and not b['m'] and not (b['part'] and b['rh']) and 'own' not in b and b['t'] not in ('church', 'chapel', 'cathedral', 'basilica', 'synagogue', 'temple', 'mosque', 'shrine', 'roof', 'greenhouse', 'construction', 'garages', 'garage', 'grandstand', 'ruins', 'bridge')]
    tree = STRtree(polys); tops = np.array([b['y']+b['h'] for b in rec]); done = {}
    for i in idx:
        b, P = rec[i], polys[i]; r = dice(b, 12); d, n, c, L, W = frame(b); top = b['y']+b['h']; u, a = use(b), b['a']; yaw = math.atan2(d[0], d[1]); want = []      # yaw: the models lie along z
        def row(kind, us, vs, turn=0., room=1.6): want.extend((kind, s, t, yaw+turn, room) for s in np.atleast_1d(us) for t in np.atleast_1d(vs))
        spread = lambda m, gap=0.: (np.arange(m)+.5)/m*L-L/2+gap
        if u == 'home':
            m = max(round(L/19), 1); at = spread(m); high = b['h'] > 15.5
            if high and W > 7.5: row('lift', at, 0., 0., 2.6)
            k = 5.2 if high else 3.4; v = min(W*.2, 2.6)
            if L > 12: row('stack', np.concatenate([at-k, at+k]), [-v, v] if W > 9 else 0., 0., 1.1)
            row('aerial', at[::2]+2.9, min(W*.12, 1.6), r.uniform(0, 3), .8)
        elif u == 'work':
            q = r.random(); big = a > 450
            if big and q < .42:
                if W > 24: m = max(int(L/12), 1); rows = max(int(W/22), 1); row('rooflight', spread(m), (np.arange(rows)+.5)/rows*W-W/2, math.pi/2, 4.6)
                else: row('rooflight', spread(max(int(L/10.5), 1)), 0., 0., 4.6)
            elif big and q < .74: s = max(9., math.sqrt(a/150)); row('roofdome', spread(max(int(L/s), 1)), (np.arange(max(int(W/s), 1))+.5)/max(int(W/s), 1)*W-W/2, 0., 1.4)
            m = min(int(a/900)+1, 12); row('fan', spread(m, 3.1), r.uniform(-.3, .3)*W, 0., 1.)
            if a > 1500: row('hvac', spread(min(int(a/2600)+1, 8), -5.8), W*.24*(1 if r.random() < .5 else -1), 0., 3.)
        elif u == 'trade':
            if b['h'] > 12 and W > 7.5: row('lift', spread(max(round(L/45), 1), -4.), 0., 0., 2.6)
            m = int(np.clip(a/420, 1, 14)); two = m > 3 and W > 14; e = spread((m+1)//2 if two else m, 4.); e = e[np.abs(e) < L*.42] if L > 30 else e[:1]; row('hvac', e, [-W*.2, W*.2] if two else W*.17, 0. if r.random() < .6 else math.pi/2, 2.9)
            row('fan', spread(min(int(a/260)+1, 12), 1.4), W*r.uniform(-.34, -.26), 0., 1.); row('vent', spread(min(int(a/600)+1, 6), -2.2), W*r.uniform(.3, .36), 0., 1.4)
        else:
            m = min(int(a/170)+1, 8); row('stack', spread(m), W*.16, 0., 1.1)
            if a > 300: row('fan', spread(min(int(a/300)+1, 6), 2.6), -W*.2, 0., 1.)
        if not want: continue
        X = np.array([c+d*s+n*t for _, s, t, _, _ in want]); pts = shapely.points(X); room = np.array([w[4] for w in want]); inner = P.boundary; ok = shapely.contains(P, pts) & (shapely.distance(inner, pts) > room)
        near = tree.query(P); near = [j for j in near if j != i and tops[j] > top+.4]      # higher parts of the same house stand on this roof
        for j in near: ok &= shapely.distance(polys[j], pts) > room
        for (k, _, _, w, _), q, o in zip(want, X, ok):
            if o: put(k, float(q[0]), float(q[1]), w, top, 0., float(r.uniform(.94, 1.06)) if k not in ('lift', 'rooflight') else 1., float(r.random())); done[k] = done.get(k, 0)+1
    print('on', len(idx), 'flat roofs:', done)
