"""Street-name plates and house numbers, called by details.py for the core and for every block.
Real: names, house numbers, district and quarter (quarters.json, cut by mapdata.py). As on the real plates the district and quarter stand small above the name.
Guessed: which corner has a plate, and whether it hangs on a house or on a post (on the house where a front stands within a few metres of the street, else a post).
Plaques of memorials (memorials.py): place, name and inscription are mapped; size, lettering and for one in two the stone are guessed.
Left out: the range of house numbers with its arrow. Plates keep clear of shopfronts, gates, passages and hand-made fronts, or hang above the shop."""
import json, math, re
from collections import Counter, defaultdict
from pathlib import Path
import numpy as np, shapely
from shapely import STRtree
from shapely.geometry import LineString, Point, Polygon
from PIL import Image, ImageDraw
import memorials, streets
MAP = Path(__file__).resolve().parents[3]/'budapest_source/city/osm'; WIDE = 4096; W, H = 170, 64; NW, NH = 64, 32; SIZE = (.80, .30); PW, PH = 160, 112


def quarters(proj):
    """[(district, polygon)], [(quarter, polygon)]"""
    import cityground; out = []
    for f in ('districts', 'quarters'):
        l = []
        for e in json.loads((MAP/f'{f}.json').read_text())['elements']:
            g = cityground.area(e); n = e['tags'].get('name', '')
            if n and not g.is_empty: l.append((n, g))
        out.append((l, STRtree([g for _, g in l])))
    return out


class Sheet:
    """picture of all lettering: numbers first, then names, each once"""
    def __init__(s, font): s.font, s.num, s.name, s.stone = font, {}, {}, {}
    def number(s, t): return ('n', s.num.setdefault(t, len(s.num)))
    def plate(s, top, t): return ('p', s.name.setdefault((top, t), len(s.name)))
    def plaque(s, name, text, kind): return ('q', s.stone.setdefault((name, text, kind), len(s.stone)))
    def wrap(s, t, w, size, most):
        f = s.font(size); out = ['']
        for q in t.split():
            if out[-1] and f.getlength(out[-1]+' '+q) > w: out.append(q)
            else: out[-1] = (out[-1]+' '+q).strip()
        return out[:most], f
    def fit(s, t, w, size):
        while s.font(size).getlength(t) > w and size > 7: size -= 1
        return s.font(size)
    def close(s):
        s.y = max(-(-len(s.num)//(WIDE//NW))*NH, 64); s.q = max(s.y+-(-len(s.name)//(WIDE//W))*H, 64); s.h = s.q+-(-len(s.stone)//(WIDE//PW))*PH; im = Image.new('L', (WIDE, s.h), 255); d = ImageDraw.Draw(im)
        for t, k in s.num.items(): x, y = k % (WIDE//NW)*NW, k//(WIDE//NW)*NH; d.rectangle([x+1, y+1, x+62, y+30], fill=236); d.rectangle([x+2, y+2, x+61, y+29], outline=25, width=1); d.text((x+32, y+16), t, font=s.fit(t, 52, 27), fill=18, anchor='mm')
        for (top, t), k in s.name.items():
            x, y = k % (WIDE//W)*W, s.y+k//(WIDE//W)*H; d.rectangle([x+1, y+1, x+W-2, y+H-2], fill=236); d.rectangle([x+3, y+3, x+W-4, y+H-4], outline=25, width=2)
            d.text((x+W/2, y+15), top, font=s.fit(top, W-18, 15), fill=30, anchor='mm'); d.text((x+W/2, y+39), t, font=s.fit(t, W-16, 34), fill=18, anchor='mm')
        for (name, text, kind), k in s.stone.items():      # light picture, coloured by plates.gdshader: 1 marble, 2 limestone, 3 dark granite with gilt letters, 4 bronze, +4 a relief
            x, y = k % (WIDE//PW)*PW, s.q+k//(WIDE//PW)*PH; dark = kind % 4 in (3, 0); bg, ink = (105, 235) if dark else (232, 60); d.rectangle([x+1, y+1, x+PW-2, y+PH-2], fill=bg); d.rectangle([x+4, y+4, x+PW-5, y+PH-5], outline=(170 if dark else 200), width=1); top, w, mid = y+10, PW-22, x+PW/2
            for u, v in ((7, 7), (PW-9, 7), (7, PH-9), (PW-9, PH-9)): d.ellipse([x+u-2, y+v-2, x+u+2, y+v+2], fill=ink)
            if kind > 4: d.ellipse([x+10, y+18, x+66, y+94], fill=bg-22, outline=ink); d.ellipse([x+27, y+30, x+50, y+60], fill=bg+(60 if dark else -60)); d.pieslice([x+16, y+58, x+61, y+118], 200, 340, fill=bg+(48 if dark else -48)); w, mid = PW-88, x+114      # a head in an oval, nobody's portrait
            for size in (19, 16, 13, 11, 9):
                big, f = s.wrap(name, w, size, 9)
                if len(big)*size*1.15 < (62 if text else 88) and all(f.getlength(b) <= w for b in big): break
            small, h = s.wrap(text, w, 7, 5) if text else ([], None); used = len(big)*size*1.15+len(small)*8.5+(5 if text and name else 0); at = y+PH/2-used/2
            for b in big: d.text((mid, at+size*.57), b, font=f, fill=ink, anchor='mm'); at += size*1.15
            at += 5 if name else 0
            for b in small: d.text((mid, at+4), b, font=h, fill=ink, anchor='mm'); at += 8.5
        return im
    def cell(s, c):
        k = c[1]
        if c[0] == 'n': x, y = k % (WIDE//NW)*NW, k//(WIDE//NW)*NH; return x+1, y+1, x+NW-1, y+NH-1
        if c[0] == 'q': x, y = k % (WIDE//PW)*PW, s.q+k//(WIDE//PW)*PH; return x+1, y+1, x+PW-1, y+PH-1
        x, y = k % (WIDE//W)*W, s.y+k//(WIDE//W)*H; return x+1, y+1, x+W-1, y+H-1


def build(g):
    rec, G, roads, lines, idx, near, build_t, level, OUT, SRC, WORLD = (g[k] for k in ('rec', 'G', 'roads', 'lines', 'idx', 'near', 'build_t', 'level', 'OUT', 'SRC', 'WORLD')); clear, out = g['clear'], g['out']; sheet = Sheet(g['font']); Q = []; n = Counter()
    (D, DT), (T, TT) = quarters(g['proj']); GT = STRtree(G)
    def place(x, z):
        p = Point(x, z); a = next((D[k][0] for k in DT.query(p, predicate='within')), None); b = min(((T[k][1].area, T[k][0]) for k in TT.query(p, predicate='within')), default=(0, ''))[1]; return None if a is None else f'{a}, {b}' if b else a
    # ---- stretches of wall that are taken: x0, z0, x1, z1, height above which it is free again
    S = []
    for f in ('shop_spans', 'monument_spans', 'passages'):
        if (OUT/f'{f}.bin').exists(): S += [(*q[:4], (-q[4]-1000+3.27) if f == 'shop_spans' and q[4] < -500 else q[4]+.1 if f == 'passages' else 1e6) for q in np.fromfile(OUT/f'{f}.bin', np.float32).reshape(-1, 5).astype(float)]
    st = STRtree([LineString([s[:2], s[2:4]]) for s in S])
    def blocked(x, z, d, w): l = LineString([(x-d[0]*w/2, z-d[1]*w/2), (x+d[0]*w/2, z+d[1]*w/2)]); return max((S[k][4] for k in st.query(l, predicate='dwithin', distance=.25)), default=None)
    def wall(b, p0, d, o, u, up, w, h, c, L, kind=0, off=.115):
        """on a house: at u if the wall is free there, else a little further on, else above the shop"""
        best = None
        for du in (0, .5, 1., 1.6, 2.4, -.5, -1., -1.6, -2.4):
            v = u+du
            if not w/2+.1 <= v <= L-w/2-.1: continue
            x, z = p0[0]+d[0]*v, p0[1]+d[1]*v; t = blocked(x, z, d, w+.1)
            if t is None: best = (x, z, None); break
            if best is None and t < 1e5: best = (x, z, t)
        if best is None: n['no free wall'] += 1; return False
        x, z, t = best; foot = max(b['y'], level(x+o[0]*.5, z+o[1]*.5)); y = foot+up if t is None else max(foot+up, t+h/2+.12)
        if y+h/2 > b['y']+b['h']-.15: n['wall too low'] += 1; return False
        x, z = x+o[0]*off, z+o[1]*off
        if near(build_t, x+d[0]*w/3, z+d[1]*w/3, .03) or near(build_t, x-d[0]*w/3, z-d[1]*w/3, .03): n['a neighbour in the way'] += 1; return False
        n['above a shop'] += t is not None; Q.append((x, y, z, d, o, w, h, c, kind, 1.)); return True
    # ---- fronts of the houses with the street they stand on
    addr = {}
    for f in ('b', 'b2', 'd12'):
        for e in json.loads((SRC/f'{f}.json').read_text())['elements']:
            t = e.get('tags') or {}
            if 'addr:housenumber' in t: addr[e['id']] = (t.get('addr:street'), (lambda q: q if len(q) < 8 else re.split(r'[-–/ ]', q)[0][:7])(re.sub(r'\s*[;,].*', '', t['addr:housenumber'])))
    named = [i for i in idx if roads[i]['n']]; nl = [lines[i] for i in named]; nt = STRtree(nl); word = [roads[i]['n'] for i in named]
    def street_of(x, z, d):
        best = None; q = Point(x, z)
        for k in nt.query(q, predicate='dwithin', distance=26):
            l = nl[k]; s = l.project(q); a, b = l.interpolate(max(s-2, 0)), l.interpolate(min(s+2, l.length)); e = np.array([b.x-a.x, b.y-a.y]); L = np.hypot(*e)
            if L < .1 or abs(e @ np.array(d))/L < .85: continue
            w = l.distance(q)-roads[named[k]]['w']/2
            if best is None or w < best[0]: best = (w, word[k])
        return best
    ends = defaultdict(list)      # street -> places near the ends of the fronts on it
    for i, b in enumerate(rec):
        if b['part'] or b['m'] or b['h'] < 3.2: continue
        cc = np.reshape(b['r'][0], (-1, 2)); m = len(cc); E = b.get('pe') or b['e'][0]; front = []
        for k in range(m):
            p0, p1 = cc[k], cc[(k+1) % m]; L = math.dist(p0, p1)
            if L < 2.5 or E[k] not in (0, 5): continue
            d = (p1-p0)/L; o = np.array([d[1], -d[0]]); mid = (p0+p1)/2
            if G[i].contains(Point(mid+o*.3)): o = -o
            if near(build_t, *(mid+o*1.2), .1): continue
            s = street_of(*(mid+o*2), d)
            if not s: continue
            if L >= 3.5: front.append((L, s[1], p0, d, o))
            if s[0] < 5 and L >= 2.5:
                for u in (.75, L-.75): ends[s[1]].append((*(p0+d*u), b, p0, d, o, u, L))
        a = addr.get(b['id'])
        if a and front and b['h'] >= 5.5 or a and front and b['h'] >= 2.9: fr = max(front, key=lambda f: (f[1] == a[0], f[0])); up = min(2.35, b['h']-.75); n['numbers'] += wall(b, *fr[2:5], .45, up, .40, .20, sheet.number(a[1]), fr[0])
    # ---- corners: where streets of different names meet
    P = []
    for i, j in np.unique(np.sort(nt.query(nl, predicate='dwithin', distance=.8).T, axis=1), axis=0):
        if word[i] == word[j]: continue
        x = nl[i].intersection(nl[j]); x = x if not x.is_empty else shapely.shortest_line(nl[i], nl[j]).centroid
        for p in getattr(x, 'geoms', [x]): c = p.centroid; P.append((c.x, c.y, i, j))
    spots = shapely.get_parts(shapely.union_all(shapely.buffer(shapely.points(np.array([p[:2] for p in P])), 9))) if P else []
    kt = STRtree(spots); corner = defaultdict(list)
    for p in P: corner[int(kt.query(Point(p[:2]), predicate='within')[0])].append(p)
    cand = {k: (STRtree(shapely.points([v[:2] for v in l])), l) for k, l in ends.items()}; seen = defaultdict(list)
    def way(k, c):      # direction of a street at a corner
        l = nl[k]; s = l.project(Point(c)); a, b = l.interpolate(max(s-4, 0)), l.interpolate(min(s+4, l.length)); d = np.array([b.x-a.x, b.y-a.y]); return d/max(np.hypot(*d), 1e-6)
    for ps in corner.values():
        c = np.mean([p[:2] for p in ps], 0)
        if not WORLD.contains(Point(c)): continue
        need = {}
        for _, _, i, j in ps:
            for k in (i, j): need.setdefault(word[k], k)
        for t in list(need):
            r = roads[named[need[t]]]
            if t in cand:
                tr, l = cand[t]; hit = tr.query(Point(c), predicate='dwithin', distance=24); hit = sorted(hit, key=lambda k: math.dist(l[k][:2], c)); got = 0
                for k in hit:
                    x, z, b, p0, d, o, u, L = l[k]
                    if any(math.dist((x, z), q) < 9 for q in seen[t]): got += 1; continue
                    top = place(x, z)
                    if top is None: break
                    if wall(b, p0, d, o, u, min(2.98, b['h']-.6), *SIZE, sheet.plate(top, t), L): seen[t].append((x, z)); got += 1; n['on houses'] += 1
                    if got > 2: break
                if got: need.pop(t); continue
            if r['br'] or any(math.dist(c, q) < 25 for q in seen[t]): need.pop(t)
        if not need: continue
        top = place(*c); spot = None
        if top is None: continue
        for r in np.arange(3, 15, .5):      # the free place nearest to the middle of the crossing is a corner
            for a in np.arange(0, 6.28, .22):
                q = c+r*np.array([math.cos(a), math.sin(a)])
                if clear(*q, .12, .3): spot = q; break
            if spot is not None: break
        if spot is None: n['no room for a post'] += 1; continue
        top = place(*spot) or top; y = level(*spot); g['put']('signpost', *spot, 0.); n['posts'] += 1
        for e, (t, k) in enumerate(list(need.items())[:3]):
            d = way(k, c); o = np.array([d[1], -d[0]]); seen[t].append(tuple(spot)); n['on posts'] += 1
            for s in (1, -1): Q.append((spot[0]+o[0]*s*.045, y+2.62-e*(SIZE[1]+.03), spot[1]+o[1]*s*.045, d, o*s, *SIZE, sheet.plate(top, t), 0, 0.))
    # ---- plaques of memorials, on the nearest wall
    f = SRC/'g.json'; f = json.loads(f.read_text())['elements'] if f.exists() else []; E = [e for e in f or json.loads((MAP/'g.json').read_text())['elements'] if e['type'] == 'node' and memorials.mine(e['tags'])]; P = shapely.points([g['proj'](e['lat'], e['lon']) for e in E]) if E else []
    for e, p in zip(E, P):
        if not WORLD.contains(p): continue
        t = e['tags']; hit = build_t.query(p, predicate='dwithin', distance=1.6); k = memorials.kind(t, len(hit) > 0)
        if k not in memorials.FLAT: continue
        best = None
        for i in GT.query(p, predicate='dwithin', distance=2.5):
            b = rec[i]
            if b['part'] or b['h'] < 2.6: continue
            cc = np.reshape(b['r'][0], (-1, 2)); m = len(cc)
            for j in range(m):
                p0, p1 = cc[j], cc[(j+1) % m]; L = math.dist(p0, p1)
                if L < .9: continue
                dd = (p1-p0)/L; o = np.array([dd[1], -dd[0]]); mid = (p0+p1)/2
                if G[i].contains(Point(mid+o*.3)): o = -o
                q = np.array([p.x, p.y])-p0; u = min(max(q @ dd, .45), L-.45); far = math.dist(p0+dd*u, (p.x, p.y))
                if near(build_t, *(p0+dd*u+o*.9), .05): continue      # the wall between two houses
                if best is None or far < best[0]: best = (far, b, p0, dd, o, u, L)
        if best is None or best[0] > 3.5: n['plaques without a wall'] += 1; continue
        name = re.sub(r'\s*(emlék)?(tábla|táblája|dombormű|relief)\s*$', '', t.get('name', ''), flags=re.I).strip(' -–,'); text = ' '.join(t.get('inscription:hu', t.get('inscription', '')).replace('|', ' ').replace('/', ' ').split()); r = e['id'] % 97; mat = t.get('material', '')
        text = '' if text.lower().startswith(name.lower()) and len(name) > 60 else text[:230]; kd = 4 if re.search('bronze|metal|copper|iron|steel', mat) else 3 if 'granite' in mat else 2 if re.search('limestone|concrete', mat) else 1 if 'marble' in mat else 1 if r < 50 else 2 if r < 68 else 3 if r < 80 else 4
        w = (.62+.32*(r % 10)/10)*(1.15 if len(text) > 120 else 1.); n['plaques'] += wall(best[1], *best[2:5], best[5], 2.0+.1*(r % 4), w, w*PH/PW, sheet.plaque(name[:70], text, kd+(4 if k == 'relief' else 0)), best[6], kd, .05)
    # ---- triangles
    im = sheet.close(); V, A = [], []
    for x, y, z, d, o, w, h, c, kind, onwall in Q:
        x0, y0, x1, y1 = sheet.cell(c); hx, hz = d[0]*w/2, d[1]*w/2; q = [(x-hx, y-h/2, z-hz), (x+hx, y-h/2, z+hz), (x+hx, y+h/2, z+hz), (x-hx, y+h/2, z-hz)]
        lr = (x0, x1) if d[0]*o[1]-d[1]*o[0] > 0 else (x1, x0); uv = [(lr[0], y1), (lr[1], y1), (lr[1], y0), (lr[0], y0)]      # seen from the street the wall may run to the left
        for k in (0, 1, 2, 0, 2, 3): V.extend(q[k]); A.extend((*uv[k], kind, onwall, 0.))
    streets.pack(OUT, 'plates', V, A); im.save(OUT/'plates.png'); print('plates', dict(n), 'corners', len(corner), 'different names', len(sheet.name), 'numbers', len(sheet.num), 'sheet', im.size)
