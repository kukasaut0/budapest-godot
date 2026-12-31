"""The houses round Kissvábhegy and in the Sashegy and Svábhegy neighbourhoods, called by monuments.py. The general facade rules dress every older house as a Pest tenement, which is
wrong on these hills of villas and small blocks of flats. Here each house gets its own front: storeys of 3 m counted down from the eaves
(so a slope shows cellars and garages, not cut windows), windows, balconies on the valley side, a door, eaves, a garden path.
From the map: footprints, storeys, roof kinds, years, the three round houses and the ten-storey blocks. Invented: every front.
Writes villas_v/c.bin (always drawn) and villafine_v/c.bin (small pieces, drawn nearby)."""
import json, math
import numpy as np, shapely
from shapely.geometry import Point, LineString, Polygon
from shapely.strtree import STRtree
KISSVAB = shapely.box(-3745, -1015, -3015, -155); FH = 3.0
import meshio, svabhegy, szechenyi
KEEP = (116915979, *svabhegy.OWN, *szechenyi.OWN)      # built by sashegy.py, svabhegy.py and szechenyi.py
SKIP = ('church', 'chapel', 'water_tower', 'dome', 'kiosk', 'roof')
KNOWN = {121242447: dict(f=4, rc=[.24, .25, .27], c=[.82, .78, .67]), 121242446: dict(f=2), 121242454: dict(f=2), 121242472: dict(f=3), 121242476: dict(f=2), 1239683403: dict(f=3), 316560663: dict(f=3), 317508795: dict(f=2),      # convent and school on Szechenyi-hegy: storeys assumed
         304418457: dict(f=2, rc=[.46, .48, .49], c=[.74, .71, .62])}      # the observatory's main building: grey metal roof on the aerial photo, two storeys assumed
ROUND = (250715107, 250715108, 250715109)      # Kissvábhegyi körházak
WHITE, WOOD, DARK, STEEL, ZINC, GLASS = (.86, .86, .85), (.42, .28, .17), (.20, .16, .13), (.20, .21, .22), (.50, .51, .52), (.05, .115, .125)
WALLS = {'inter': [(.72, .64, .46), (.70, .61, .45), (.62, .60, .54), (.74, .70, .60), (.65, .55, .44), (.58, .62, .54)], 'old': [(.72, .61, .42), (.68, .55, .43), (.74, .66, .46), (.56, .60, .48), (.62, .46, .38)],
         'late': [(.74, .70, .62), (.70, .63, .49), (.67, .56, .44), (.74, .62, .48), (.60, .55, .48)], 'flat': [(.68, .67, .62), (.58, .57, .53), (.68, .60, .46), (.52, .53, .52), (.70, .62, .50)], 'white': [(.78, .78, .75), (.74, .72, .67), (.64, .66, .66)]}
ROOFS = [(.50, .27, .19), (.44, .24, .18), (.55, .33, .23), (.36, .25, .21), (.42, .30, .24), (.33, .32, .32)]
PANELS = [(.62, .34, .22), (.34, .42, .46), (.66, .56, .34), (.44, .48, .38), (.80, .80, .78)]


def quarter(src, proj, f='sh2.json', i=2714524):
    """the mapped outline of a neighbourhood"""
    from shapely.ops import polygonize
    e = next(e for e in json.load(open(src/f))['elements'] if e['id'] == i)
    return shapely.union_all(list(polygonize(shapely.union_all([LineString([proj(p['lat'], p['lon']) for p in m['geometry'] if p]) for m in e['members'] if m.get('geometry') and m['type'] == 'way']))))


def build(g):
    SRC, OUT, rec, G, level, proj = (g[k] for k in ('SRC', 'OUT', 'rec', 'G', 'level', 'proj')); beam, lathe, quad, tri, Wall, FINE = (g[k] for k in ('beam', 'lathe', 'quad', 'tri', 'Wall', 'FINE')); edges, free, reach, note, raise_to, steepen = (g[k] for k in ('edges', 'free', 'reach', 'note', 'raise_to', 'steepen'))
    mark = {k: len(g[k]) for k in ('VV', 'CC', 'FV', 'FC')}; tags, shops = {}, []
    AREA = shapely.union_all([KISSVAB, quarter(SRC, proj), quarter(SRC, proj, 'sv2.json', 2806878), shapely.box(-7150, -1400, -6400, 100), quarter(SRC, proj, 'sz2.json', 2806000), *(quarter(SRC, proj, 'sz2.json', i) for i in (2788020, 2806937, 2787965)), shapely.box(-5700, 1400, -4600, 2050)])      # the box: observatory and Anna-ret, just outside the neighbourhood's outline
    mapped = list({(e['type'], e['id']): e for f in ('kv', 'sh', 'sv', 'sz', 'om') for e in json.load(open(SRC/f'{f}.json'))['elements']}.values()); shapely.prepare(AREA)
    for e in mapped: tags[e['id']] = e.get('tags') or {}
    for e in json.load(open(SRC/'s.json'))['elements']:
        if 'lat' in e and AREA.contains(Point(proj(e['lat'], e['lon']))): shops.append(Point(proj(e['lat'], e['lon'])))
    num = lambda v: float(str(v).split(';')[0].replace(',', '.')) if v and str(v).split(';')[0].replace(',', '.').replace('.', '', 1).isdigit() else None
    streets_ = [LineString(np.reshape(r['p'], (-1, 2))) for r in g['roads'] if r['k'] not in ('tram',) and LineString(np.reshape(r['p'], (-1, 2))).distance(AREA) < 40]; st = STRtree(streets_); made, bare = {}, []; stats = dict(windows=0, balconies=0, garages=0, doors=0, paths=0)

    memo = {}; slow = g['level']
    def level(x, z):
        k = (round(float(x), 1), round(float(z), 1))
        if k not in memo: memo[k] = slow(*k)
        return memo[k]
    fences = [LineString([proj(a['lat'], a['lon']) for a in e['geometry'] if a]) for e in mapped if (e.get('tags') or {}).get('barrier') in ('fence', 'wall', 'hedge') and len(e.get('geometry') or []) > 1]; fences = [f for f in fences if f.distance(AREA) < 5]; ft = STRtree(fences)
    near = lambda a, b: abs(a-b) <= .01+1e-5*abs(b); sized = {}      # roads by number of points: comparing each street with every road took a minute
    for r in g['roads']:
        if r['k'] != 'tram': sized.setdefault(len(r['p']), []).append(r)
    half = [next(r['w']/2 for r in sized[2*len(s.coords)] if near(r['p'][0], s.coords[0][0]) and near(r['p'][1], s.coords[0][1])) for s in streets_]

    def pane(w, u, v, wd, h, dice, look):
        """one window: light frame, glass, sill, sashes, sometimes a blind or shutters"""
        fr = look['frame']; n = 1 if wd < 1.0 else 2 if wd < 2.1 else 3; P = w.at; stats['windows'] += 1
        quad(P(u-wd/2, v, .05), P(u+wd/2, v, .05), P(u+wd/2, v+h, .05), P(u-wd/2, v+h, .05), fr)
        for k in range(n): a, b = u-wd/2+.07+k*(wd-.07)/n, u-wd/2+(k+1)*(wd-.07)/n; quad(P(a, v+.07, .075), P(b, v+.07, .075), P(b, v+h-.07, .075), P(a, v+h-.07, .075), GLASS)
        w.box(u-wd/2-.10, u+wd/2+.10, v-.08, v, 0, .16, look['sill'])
        if look['blind'] and dice.random() < .38: d = h*dice.choice([.25, .4, .6, .95]); w.box(u-wd/2+.04, u+wd/2-.04, v+h-d, v+h-.03, .07, .11, look['blind'])
        if look['shutter'] and wd < 1.9:
            for s in (-1, 1): a, b = sorted((u+s*(wd/2+.04), u+s*(wd/2+.04+wd*.45))); w.box(a, b, v, v+h, 0, .07, look['shutter'])
        if look['trim']:
            for s in (-1, 1): a, b = sorted((u+s*wd/2, u+s*(wd/2+.13))); w.box(a, b, v, v+h, 0, .07, look['trim'])
            w.box(u-wd/2-.2, u+wd/2+.2, v+h, v+h+.16, 0, .11, look['trim'])
    def balcony(w, u0, u1, v, dep, look, dice):
        """slab, parapet (solid, panels, glass or bars) and the balcony door behind it"""
        kind = look['parapet']; stats['balconies'] += 1; w.box(u0, u1, v-.18, v, 0, dep, look['slab'], True); quad(w.at(u0, v-.18, 0), w.at(u1, v-.18, 0), w.at(u1, v-.18, dep), w.at(u0, v-.18, dep), look['slab'])
        def side_(a, b, h, t, col):      # three sides of the balcony, at depth, as thin walls
            w.box(u0, u1, v+a, v+b, dep-t, dep, col, True); [w.box(*sorted((u, u+s*t)), v+a, v+b, 0, dep, col) for u, s in ((u0, 1), (u1, -1))]
        if kind == 'solid': side_(-.02, .95, 1, .12, look['wall']); w.box(u0-.03, u1+.03, .95+v, 1.0+v, dep-.16, dep+.03, ZINC)
        elif kind == 'panel': side_(.10, .88, 1, .05, look['panel']); side_(.95, 1.0, 1, .05, STEEL)
        elif kind == 'glass': side_(.08, .90, 1, .03, (.42, .52, .54)); side_(.95, 1.0, 1, .05, STEEL)
        else:
            col = WOOD if kind == 'wood' else STEEL; side_(.95, 1.02, 1, .07, col); side_(.06, .11, 1, .05, col); m = max(int((u1-u0)/(.17 if kind == 'wood' else .13)), 2); old = FINE[0]; FINE[0] = True; t = .10 if kind == 'wood' else .022
            for k in range(m+1): a = u0+.03+(u1-u0-.06)*k/m; quad(w.at(a-t/2, v+.08, dep-.03), w.at(a+t/2, v+.08, dep-.03), w.at(a+t/2, v+.97, dep-.03), w.at(a-t/2, v+.97, dep-.03), col)
            FINE[0] = old
        if dice.random() < .4: a = dice.uniform(u0+.5, max(u1-.5, u0+.51)); w.box(a-.4, a+.4, v+.98, v+1.18, dep-.02, dep+.18, (.40, .22, .14)); w.box(a-.42, a+.42, v+1.16, v+1.36, dep-.05, dep+.22, [(.20, .34, .12), (.62, .14, .16), (.24, .36, .14)][dice.integers(3)])

    def roundhouse(i):
        """three cylinders of five storeys round a stair core; the roof was once a terrace"""
        b = rec[i]; ring = np.array(shapely.geometry.polygon.orient(Polygon(np.reshape(b['r'][0], (-1, 2))), 1).exterior.coords)[:-1]; mid = np.array(G[i].centroid.coords[0]); ang = np.arctan2(*(ring-mid).T[::-1]); far = np.hypot(*(ring-mid).T); lobes = []
        tip = np.array([ring[k] for k in range(len(ring)) if far[k] > far.max()-1.6]); dirs = []
        for a in sorted(np.arctan2(*(tip-mid).T[::-1])):
            for d in dirs:
                if abs(math.remainder(a-d[0], 2*math.pi)) < .9: d.append(a); break
            else: dirs.append([a])
        for d in dirs:
            c0 = math.atan2(np.mean(np.sin(d)), np.mean(np.cos(d))); p = ring[(np.abs(np.remainder(ang-c0+math.pi, 2*math.pi)-math.pi) < .62) & (far > far.max()*.55)]; A = np.column_stack([2*p, np.ones(len(p))]); s = np.linalg.lstsq(A, (p**2).sum(1), rcond=None)[0]; lobes.append((s[:2], math.sqrt(s[2]+s[0]**2+s[1]**2), c0))
        wallc = (.72, .69, .62); note(i); b['pe'] = b['e'][0]; b['e'] = [[2]*len(e) for e in b['e']]; b['c'] = list(wallc); b['s'] = 1; g['roof_things'](i, g['ROOFK'], None); top = b['y']+b['h']; band = (.62, .60, .56)
        for c, R, c0 in lobes:
            seen = lambda t, r=1.: not any(np.hypot(*(c+np.array([math.cos(t), math.sin(t)])*(R+r)-o[0])) < o[1]+.6 for o in lobes if o[0] is not c)
            arcs = [t for t in np.arange(0, 2*math.pi, math.pi/36) if seen(t, .5)]
            def shell(y0, y1, r0, r1, col, span=None):
                for t in np.arange(0, 2*math.pi, math.pi/36):
                    if (span is None and not seen(t+.04, .3)) or (span is not None and abs(math.remainder(t+.0436-c0, 2*math.pi)) > span): continue
                    a, e = [(math.cos(x), math.sin(x)) for x in (t, t+math.pi/36)]; f = lambda q, r, y: (c[0]+q[0]*r, y, c[1]+q[1]*r)
                    quad(f(a, r1, y0), f(e, r1, y0), f(e, r1, y1), f(a, r1, y1), col); quad(f(a, r0, y1), f(e, r0, y1), f(e, r1, y1), f(a, r1, y1), col); quad(f(a, r0, y0), f(e, r0, y0), f(e, r1, y0), f(a, r1, y0), col)
            shell(top-.1, top+.35, R-.2, R+.22, band); shell(top+1.25, top+1.32, R-.1, R, STEEL)      # roof edge and the rail of the terrace
            for t in np.arange(0, 2*math.pi, math.pi/12):
                if seen(t, .4): q = (c[0]+math.cos(t)*(R-.05), c[1]+math.sin(t)*(R-.05)); beam((q[0], top+.3, q[1]), (q[0], top+1.3, q[1]), .05, .05, STEEL)
            for k in range(7):
                y = top-.45-FH*(k+1)
                for t in np.arange(0, 2*math.pi, math.pi/8):
                    if not seen(t, 1.3): continue
                    o = np.array([math.cos(t), math.sin(t)]); d = np.array([-o[1], o[0]]); q = c+o*R; gl = level(*(q+o*.6))
                    if y+.9 < gl+.3 or any(G[i].contains(Point(q+d*s_+o*.15)) for s_ in (-.8, 0, .8)): continue      # not where the cylinders run into the core
                    w = Wall(q-d*1.2-o*.10, d, o, 2.4, y); loggia = abs(math.remainder(t-c0, 2*math.pi)) < .45; dd = np.random.default_rng(int(abs(q[0])*31+k*7)); look = dict(frame=WOOD, sill=ZINC, blind=(.80, .78, .70), shutter=None, trim=None)
                    pane(w, 1.2, .12 if loggia and y > gl+1 else .85, 1.7, 2.15 if loggia and y > gl+1 else 1.45, dd, look)
                if y > max(level(*(c+np.array([math.cos(c0+s), math.sin(c0+s)])*(R+1))) for s in (-.5, 0, .5))+1.2 and k < 5: shell(y-.12, y+.06, R-.1, R+1.35, band, .62); shell(y+.06, y+.98, R+1.23, R+1.35, wallc, .62); stats['balconies'] += 1
        lathe(mid[0], mid[1], top, [(2.1, 0), (2.1, 2.5), (2.3, 2.5), (2.3, 2.75), (0, 2.8)], wallc, 16); street = streets_[int(st.nearest(Point(mid)))]; q = street.interpolate(street.project(Point(mid))); aim = math.atan2(q.y-mid[1], q.x-mid[0])
        gaps = [math.atan2(math.sin(a[2]+math.pi/3), math.cos(a[2]+math.pi/3)) for a in lobes]; t = min(gaps, key=lambda x: abs(math.remainder(x-aim, 2*math.pi))); o = np.array([math.cos(t), math.sin(t)]); d = np.array([-o[1], o[0]]); r = next(r for r in np.arange(0, 14, .1) if not G[i].contains(Point(mid+o*r)))
        w = Wall(mid+o*r-d*1.1, d, o, 2.2, max(level(*(mid+o*(r+.8))), b['y'])); quad(w.at(.2, 0, .08), w.at(2., 0, .08), w.at(2., 2.3, .08), w.at(.2, 2.3, .08), GLASS); w.box(.1, .2, 0, 2.4, 0, .14, WOOD); w.box(2., 2.1, 0, 2.4, 0, .14, WOOD); w.box(-.4, 2.6, 2.4, 2.6, 0, 1.6, band, True); [w.box(.7, 1.5, v, v+1.6, .02, .08, GLASS) for v in np.arange(3.6, top-w.y-2, FH)]; stats['doors'] += 1

    def house(i):
        b = rec[i]; t = tags.get(b['id'], {}); P = G[i]; area = P.area; dice = np.random.default_rng(b['id'] % 100003); flat = b['shape'] == 'flat'; lv = num(t.get('building:levels')) or b['f'] or 2; kind = t.get('building', b['t']); tower = lv >= 9; shed = area < 60 or kind in ('garage', 'garages', 'toilets', 'industrial')
        if shed: style = 'shed'
        elif tower: style = 'tower'
        elif flat: style = 'white' if area < 210 or dice.random() < .3 else 'flat'
        else: style = ['inter', 'old', 'late'][int(np.searchsorted([.45, .68] if area < 300 else [.40, .50], dice.random()))]
        note(i); b.update(KNOWN.get(b['id'], {})); lv = KNOWN[b['id']]['f'] if b['id'] in KNOWN else lv; pal = WALLS['flat' if style in ('tower', 'shed') else style]; wallc = tuple(b['c']) if b['c'] else pal[dice.integers(len(pal))]; roofc = tuple(b['rc']) if b['rc'] else ROOFS[dice.choice(6, p=[.3, .22, .2, .12, .1, .06])]
        cc = np.array(P.exterior.coords if P.geom_type == 'Polygon' else max(P.geoms, key=lambda q: q.area).exterior.coords); gs = [level(*p) for p in cc]; lift = min(max(gs)-min(gs), 9)
        if not tower: raise_to(i, round(max((max(lv, 1)*FH+.45 if not shed else 2.75)+lift*(.7 if lift > 1.5 else 1), max(gs)-b['y']+2.3), 2))      # 3 m storeys above the high side of the slope, whose eaves stay above the ground
        cap = max(4.6, .75*math.sqrt(area/math.pi)) if b['shape'] in ('cone', 'pyramidal') else 4.6
        if not flat and b['rh'] > cap:      # a lower roof, and what stands on it with it
            eave = b['y']+b['h']
            for j in g['IT'].query(P, predicate='contains'):
                if int(g['inst'][j, 0]) in g['ROOFK'].values() and g['inst'][j, 2] > eave: g['inst'][j, 2] = eave+(g['inst'][j, 2]-eave)*cap/b['rh']
            steepen(i, cap)
        b['pe'] = b['e'][0]; b['e'] = [[2]*len(e) for e in b['e']]; b['c'] = list(wallc); b['s'] = 1; g['roof_things'](i, ['turret']+(['vent', 'lift', 'hvac', 'fan', 'stack', 'aerial', 'rooflight', 'roofdome'] if not flat else []), None)
        if not flat: b['rc'] = list(roofc)
        look = {'inter': dict(frame=WHITE if dice.random() < .6 else WOOD, blind=(.82, .80, .72), shutter=None, trim=None, parapet=['solid', 'bars'][dice.integers(2)]),
                'old': dict(frame=WHITE, blind=None, shutter=[(.22, .34, .26), (.34, .22, .15), (.36, .42, .44)][dice.integers(3)] if dice.random() < .7 else None, trim=WHITE, parapet=['bars', 'wood'][dice.integers(2)]),
                'late': dict(frame=WOOD if dice.random() < .6 else WHITE, blind=(.78, .74, .66), shutter=None, trim=None, parapet=['wood', 'solid', 'bars'][dice.integers(3)]), 'flat': dict(frame=WHITE if dice.random() < .7 else DARK, blind=(.82, .81, .76), shutter=None, trim=None, parapet=['panel', 'solid', 'bars', 'panel'][dice.integers(4)]),
                'white': dict(frame=DARK if dice.random() < .5 else WHITE, blind=None, shutter=None, trim=None, parapet=['glass', 'solid', 'bars'][dice.integers(3)]), 'tower': dict(frame=WHITE, blind=(.80, .79, .74), shutter=None, trim=None, parapet='panel'), 'shed': dict(frame=WHITE, blind=None, shutter=None, trim=None, parapet='bars')}[style]
        look.update(sill=ZINC, slab=(.70, .70, .68), wall=wallc, panel=PANELS[dice.integers(len(PANELS))]); base = tuple(v*.72 for v in (.80, .78, .74)) if style != 'white' else (.58, .57, .55)
        ww = {'inter': 1.55, 'old': 1.15, 'late': 1.5, 'flat': 2.1, 'white': 2.3, 'tower': 1.9, 'shed': .8}[style]; wh = {'old': 1.65, 'white': 1.5, 'shed': .6}.get(style, 1.42); bay = ww+{'old': 1.7, 'white': 1.3, 'flat': 1.25, 'tower': 1.2}.get(style, 1.6)
        E = list(edges(i, 1.2, .05)); top = b['y']+b['h']; walls = []
        for a, d, o, L in E:
            w = Wall(a, d, o, L, b['y']); mid = a+d*L/2; walls.append((w, L, mid, o, free(i, mid+o*.9) and not len(g['drive_t'].query(LineString([a+o*.45, a+d*L+o*.45]), predicate='intersects')), level(*(mid+o*9))))
        if not walls: return
        road = lambda q: min(streets_[k].distance(Point(q)) for k in st.query_nearest(Point(q)))
        openw = [k for k, v in enumerate(walls) if v[4]]
        if not openw: return
        longs = [k for k in openw if walls[k][1] >= (2.6 if shed else 3.4)] or openw; door = min(longs, key=lambda k: road(walls[k][2]+walls[k][3]*2)-min(walls[k][1], 12)*.25); view = min([k for k in longs if walls[k][1] > 4.2] or longs, key=lambda k: walls[k][5]-.02*walls[k][1])
        if style not in ('shed',): made_ = made.setdefault(style, []); made_.append(b['id'])
        else: made.setdefault('shed', []).append(b['id'])
        for k, (w, L, mid, o, ok, _) in enumerate(walls):
            T = top-w.y; gl = [level(*(w.p+w.d*L*f+o*.5))-w.y for f in np.linspace(0, 1, 5)]; at = lambda u: float(np.interp(u/L, np.linspace(0, 1, 5), gl)); lowest = min(gl)
            # eaves: a sloping lip of tiles with a gutter, or the coping of a flat roof
            if not flat and not shed:
                s = min(b['rh']/max(min(shapely.maximum_inscribed_circle(P, .5).length*.97, 8.5), 1), .9); e = .55 if style != 'inter' else .42; quad(w.at(0, T+.03, 0), w.at(L, T+.03, 0), w.at(L+e, T+.03-e*s, e), w.at(-e, T+.03-e*s, e), roofc); quad(w.at(0, T-.20, 0), w.at(L, T-.20, 0), w.at(L+e, T-.05-e*s, e), w.at(-e, T-.05-e*s, e), WOOD if style != 'inter' else WHITE); w.box(-e, L+e, T-.06-e*s, T+.05-e*s, e, e+.11, ZINC)
            else: w.box(-.06, L+.06, T+(.70 if not shed else -.12), T+(.82 if not shed else .02), -.12, .10, ZINC, True)
            if not ok or L < 1.4: continue
            for q0, q1 in zip(np.linspace(0, L, 5), np.linspace(0, L, 5)[1:]): v0, v1 = at(q0), at(q1); quad(w.at(q0, v0-.4, .04), w.at(q1, v1-.4, .04), w.at(q1, v1+.55, .04), w.at(q0, v0+.55, .04), base)      # plinth follows the ground
            if L > 4 and k % 2 == 0 and not shed: w.box(.16, .27, at(.2)+.1, T-.25, 0, .12, ZINC)      # rain pipe
            taken = []; hit = lambda u0, u1, v0, v1: any(u0 < q[1] and u1 > q[0] and v0 < q[3] and v1 > q[2] for q in taken)
            if shed:
                u = L/2
                if k == door:
                    gw = min(L-.6, 2.6); n = max(int(L/3.1), 1) if kind == 'garages' else 1
                    if kind != 'toilets' and T-at(u) > 1.9 and L > 2.4:
                        for j in range(n): c = L*(j+.5)/n; gate(w, c, at(c)+.03, min(gw, L/n-.5), min(2.15, T-at(c)-.2), dice)
                    elif T-at(u) > 2: doorway(w, u, at(u)+.03, .95, look, False)
                elif L > 2.4 and T-at(u) > 1.9 and dice.random() < .6: pane(w, u, T-1.05, min(.9, L*.4), .55, dice, look)
                continue
            if k == door:
                n = max(int((L-1)/bay), 1); u = L*(int(n/2)+.5)/n if n > 1 else L/2; lowu = at(u); dw = 1.0 if lv < 3 else 1.5; doorway(w, u, lowu+.06, dw, look, True); taken.append((u-dw/2-.45, u+dw/2+.45, lowu, lowu+2.85)); stats['doors'] += 1; bare.append((w, u, k == door))
            gsite = L > 6.2 and k != view and road(mid+o*4) < 24 and k in (door, *sorted(openw, key=lambda j: road(walls[j][2]))[:2]) and not stats.get(('g', i)) and dice.random() < (.75 if lv < 4 else .5)
            if gsite:
                for u in (1.95, L-1.95):
                    if not hit(u-1.6, u+1.6, at(u), at(u)+2.6) and T-at(u) > 5: gate(w, u, at(u)+.04, 2.6, 2.2, dice); taken.append((u-1.55, u+1.55, at(u)-.5, at(u)+2.5)); stats[('g', i)] = 1; stats['garages'] += 1; bare.append((w, u, False)); break
            n = int((L-.7)/bay) if L > 2.5 else (1 if L > 1.7 else 0); n = max(n, 1) if L > 1.7 else 0; ux = [L*(j+.5)/n for j in range(n)]; floors = [T-.38-FH*(f+1) for f in range(int((T-lowest)/FH)+1)]
            rows = [v for v in floors if v+.55 > lowest-.4]
            # balconies towards the valley; flats have them on every floor
            if L > 4 and n and (k == view or (style in ('flat', 'tower') and k in openw and L > 7 and dice.random() < .5) or (style == 'late' and L > 6 and dice.random() < .35)):
                m = n if style in ('flat', 'white') and dice.random() < .5 else max(1, min(n, int(round(n*.45)))) if n > 2 else 1; j0 = dice.integers(0, n-m+1); u0, u1 = max(ux[j0]-bay/2+.12, .15), min(ux[j0+m-1]+bay/2-.12, L-.15); dep = reach(w, u0, u1, 1.35 if style != 'white' else 1.7)
                for v in rows:
                    if v < max(at(u0), at(u1))+1.6 or hit(u0, u1, v-.3, v+1) or not free(i, w.p+w.d*(u0+u1)/2+o*(dep+.5)) or dep < .8: continue
                    balcony(w, u0, u1, v, dep, look, dice)
                    for j in range(j0, j0+m): wd = min(ww, 2.2); pane(w, ux[j], v+.10, wd, 2.15, dice, look); taken.append((ux[j]-wd/2-.05, ux[j]+wd/2+.05, v, v+2.5))
            for f, v in enumerate(rows):
                for j, u in enumerate(ux):
                    wd = min(ww*(1. if (j+f*0) % 3 != 2 or style in ('tower', 'flat', 'old') else .62), L-.5); h = wh; s = v+(.92 if style != 'old' else .78); g0 = max(at(max(u-wd/2, 0)), at(min(u+wd/2, L)))
                    if s < g0+.35:      # half sunk in the slope: a cellar window, or none
                        if v+2.2 > g0+.35 and v+2.2 < T-.4 and not hit(u-.5, u+.5, v+1.7, v+2.3): pane(w, u, v+1.72, .85, .5, dice, dict(look, shutter=None, trim=None)); taken.append((u-.5, u+.5, v+1.7, v+2.3))
                        continue
                    if hit(u-wd/2-.05, u+wd/2+.05, s-.05, s+h+.05): continue
                    pane(w, u, s, wd, h, dice, look)
            if style == 'tower':
                for v in floors: w.box(0, L, v-.08, v, 0, .05, (.62, .62, .60))      # panel joints
            if style in ('flat', 'late', 'tower') and L > 5 and k != door and dice.random() < .5: q = dice.uniform(1, L-1); v = rows[0]+.4 if rows else 1; hit(q-.5, q+.5, v, v+.6) or w.box(q-.4, q+.4, v, v+.55, .06, .38, (.78, .78, .77))      # air conditioner
        c = P.representative_point(); rtop = top
        if flat and area > 190 and not shed:      # head of the stairs, and a pergola on some of the newer ones
            r = 1.5; a = walls[view][0].d; Q = np.array([c.x, c.y]); w = Wall(Q-a*r, a, np.array([a[1], -a[0]]), 2*r, rtop); w.box(0, 2*r, 0, 2.5, -2*r, 0, wallc, True); w.box(-.15, 2*r+.15, 2.5, 2.65, -2*r-.15, .15, ZINC, True); quad(w.at(-.15, 2.65, -2*r-.15), w.at(2*r+.15, 2.65, -2*r-.15), w.at(2*r+.15, 2.65, .15), w.at(-.15, 2.65, .15), (.46, .45, .43)); quad(w.at(1., 0, .02), w.at(1.9, 0, .02), w.at(1.9, 2.0, .02), w.at(1., 2.0, .02), STEEL)
        if t.get('name') and kind in ('hospital', 'school', 'yes', 'apartments') and 'Romos' not in t['name']:
            w, L, *_ = walls[door]; T = top-w.y; wd = min(L*.8, 9.); w.text(t['name'][:48], L/2, T-.30 if not flat else T+.35, wd, wd/16, .13, 0)
        if style == 'old' and area < 260: veranda(i, walls, view, look, roofc, dice)

    def gate(w, u, v, wd, h, dice):
        col = [(.80, .80, .78), (.44, .32, .22), (.40, .42, .42), (.30, .36, .32)][dice.integers(4)]; w.box(u-wd/2-.08, u+wd/2+.08, v, v+h+.08, 0, .05, WHITE); w.box(u-wd/2, u+wd/2, v, v+h, .04, .08, col); [w.box(u-wd/2, u+wd/2, v+h*q/4-.015, v+h*q/4+.015, .07, .10, tuple(x*.7 for x in col)) for q in (1, 2, 3)]
    def doorway(w, u, v, wd, look, canopy):
        P = w.at; col = WOOD if look['frame'] != DARK else DARK; w.box(u-wd/2-.09, u+wd/2+.09, v, v+2.25, 0, .07, look['frame']); quad(P(u-wd/2, v, .09), P(u+wd/2, v, .09), P(u+wd/2, v+2.15, .09), P(u-wd/2, v+2.15, .09), col); quad(P(u-wd*.28, v+1.1, .10), P(u+wd*.28, v+1.1, .10), P(u+wd*.28, v+1.95, .10), P(u-wd*.28, v+1.95, .10), GLASS); w.box(u-wd/2-.35, u+wd/2+.35, v-.35, v, 0, reach(w, u-wd, u+wd, 1.1), (.64, .63, .60))
        if canopy: w.box(u-wd/2-.45, u+wd/2+.45, v+2.45, v+2.57, 0, reach(w, u-wd, u+wd, 1.1), look['slab'], True); w.box(u+wd/2+.25, u+wd/2+.38, v+1.75, v+1.98, 0, .14, STEEL)
    def veranda(i, walls, view, look, roofc, dice):
        """a glazed wooden veranda in the garden"""
        w, L, mid, o, ok, _ = walls[view]; wd = min(L-1.2, 4.2); u = L/2; dep = 2.4
        if wd < 2.6 or reach(w, u-wd/2, u+wd/2, dep+.6) < dep or not all(free(i, w.p+w.d*(u+s*wd/2)+o*q) for s in (-1, 1) for q in (1., dep+.6)): return
        g0 = min(level(*(w.p+w.d*(u+s*wd/2)+o*dep)) for s in (-1, 1))-w.y; v = max(level(*(mid+o*.6))-w.y, g0)+.15; P = w.at; col = look['shutter'] or WHITE
        w.box(u-wd/2, u+wd/2, g0-.4, v+.75, 0, dep, look['wall'], True); quad(P(u-wd/2, v+2.6, 0), P(u+wd/2, v+2.6, 0), P(u+wd/2, v+2.35, dep+.25), P(u-wd/2, v+2.35, dep+.25), ZINC); w.box(u-wd/2-.05, u+wd/2+.05, v+2.2, v+2.38, 0, dep+.06, col, True); n = max(int(wd/.75), 3)
        quad(P(u-wd/2, v+.75, dep-.03), P(u+wd/2, v+.75, dep-.03), P(u+wd/2, v+2.2, dep-.03), P(u-wd/2, v+2.2, dep-.03), GLASS); [quad(P(u+s*(wd/2-.03), v+.75, 0), P(u+s*(wd/2-.03), v+.75, dep), P(u+s*(wd/2-.03), v+2.2, dep), P(u+s*(wd/2-.03), v+2.2, 0), GLASS) for s in (-1, 1)]
        [w.box(u-wd/2+wd*k/n-.04, u-wd/2+wd*k/n+.04, v+.75, v+2.2, dep-.05, dep+.03, col) for k in range(n+1)]; g['solid']([P(u+s*wd/2, 0, q)[::2] for s, q in ((-1, .1), (1, .1), (1, dep), (-1, dep))]); stats['verandas'] = stats.get('verandas', 0)+1

    def path(w, u, main):
        """paving from the door (or garage) to the street"""
        q = w.p+w.d*u+w.o*.9; s = streets_[int(st.nearest(Point(q)))]; e = s.interpolate(s.project(Point(q))); e = np.array([e.x, e.y]); L = math.dist(q, e)
        if not 3 < L < 34: return None
        l = LineString([q, e]); hits = [k for k in g['build_t'].query(l, predicate='intersects')]
        if hits: return None
        d = (e-q)/L; keepw = half[int(st.nearest(Point(q)))]+1.7; L -= keepw
        if L < 1.5: return None
        o = np.array([d[1], -d[0]]); wd = .7 if main else 1.35; n = max(int(L/1.2), 1); col = (.60, .59, .56) if main else (.52, .51, .49); stats['paths'] += 1
        for k in range(n):
            a, b = q+d*L*k/n, q+d*L*(k+.94)/n; y = [level(*(p+o*s_*wd))+.045 for p, s_ in ((a, -1), (a, 1), (b, 1), (b, -1))]; c = tuple(v*(1-.06*(k % 2)) for v in col); quad(*[((p+o*s_*wd)[0], yy, (p+o*s_*wd)[1]) for (p, s_), yy in zip(((a, -1), (a, 1), (b, 1), (b, -1)), y)], c)
        l = LineString([q, q+d*(L+1.6)])      # a gate where the path meets the fence
        for f in ft.query(l, predicate='intersects'):
            x = l.intersection(fences[f]); x = x if x.geom_type == 'Point' else x.representative_point(); s_ = fences[f].project(x); a, b = fences[f].interpolate(max(s_-.5, 0)), fences[f].interpolate(min(s_+.5, fences[f].length)); f_ = np.array([b.x-a.x, b.y-a.y]); f_ /= max(np.hypot(*f_), 1e-6)
            if abs(f_@d) > .8: continue
            c = np.array([x.x, x.y]); hw = wd+.12; col = [WOOD, STEEL, DARK, (.24, .32, .27)][int(abs(c[0]*7+c[1]*3)) % 4]; W = Wall(c-f_*hw, f_, d, 2*hw, level(*c)); stats['gates'] = stats.get('gates', 0)+1
            for u in (-.14, 2*hw+.14): W.box(u-.14, u+.14, -.3, 1.65, -.14, .14, (.58, .56, .51), True); W.box(u-.18, u+.18, 1.65, 1.72, -.18, .18, ZINC, True)
            W.box(0, 2*hw, .10, 1.45, -.07, .07, col, True); [W.box(2*hw*(j+.5)/7-.02, 2*hw*(j+.5)/7+.02, .14, 1.41, -.085, .085, tuple(v*.6 for v in col), True) for j in range(7)]; break
        return LineString([q, q+d*L]).buffer(wd+.35)

    todo = [i for i, b in enumerate(rec) if AREA.contains(G[i].centroid) and not b['part'] and not b['m'] and (G[i].area < 2000 or b['id'] in KNOWN) and b['t'] not in SKIP and b['id'] not in KEEP and not any(G[i].distance(s) < 8 for s in shops)]
    print('villas: left as they were', [(rec[i]['id'], rec[i]['n'], round(G[i].area)) for i, b in enumerate(rec) if AREA.contains(G[i].centroid) and i not in set(todo)])
    for i in todo:
        if rec[i]['id'] in ROUND: roundhouse(i)
        else: house(i)
    bushes = []; dice = np.random.default_rng(77)
    for i in todo:      # planting along the walls
        for a, d, o, L in edges(i, 3.):
            if dice.random() < .45 or not free(i, a+d*L/2+o*1.6): continue
            for u in np.arange(.8, L-.6, dice.uniform(1.1, 2.4)):
                p = a+d*(u+dice.uniform(-.3, .3))+o*dice.uniform(.95, 1.5)
                if dice.random() < .6: bushes.append((*p, dice.uniform(.32, .72)))
    way = [p for p in (path(*b) for b in bare) if p is not None]; gone = {}
    if way:
        way = shapely.union_all(way+[Polygon([(w.p+w.d*(u+a)+w.o*q)[k_] for k_ in (0, 1)] for a, q in ((-1.5, -.2), (1.5, -.2), (1.5, 3), (-1.5, 3))) for w, u, _ in bare]); shapely.prepare(way)
        for f in ('trees', 'shrubs'):
            v = np.fromfile(OUT/f'{f}.bin', np.float32).reshape(-1, 4); k = shapely.contains_xy(way, v[:, 0].astype(float), v[:, 2].astype(float)); gone[f] = int(k.sum()); v = v[~k]
            if f == 'shrubs':
                q = np.array(bushes); q = q[~shapely.contains_xy(way, q[:, 0], q[:, 1])]; q = q[[j for j, p in enumerate(q) if not len(g['drive_t'].query(Point(p[:2]), predicate='dwithin', distance=2)) and not len(g['ped_t'].query(Point(p[:2]), predicate='dwithin', distance=1.2)) and not len(g['build_t'].query(Point(p[:2]), predicate='dwithin', distance=.7)) and not len(g['walks'].query(Point(p[:2]), predicate='dwithin', distance=.8))]]
                v = np.concatenate([v, np.array([(x, level(x, z)-.05, z, s) for x, z, s in q], np.float32)]); gone['planted'] = len(q)
            v.tofile(OUT/f'{f}.bin')
    for n, a, c in (('villas', 'VV', 'CC'), ('villafine', 'FV', 'FC')):      # into their own layers: homes are not floodlit
        v, k = g[a][mark[a]:], g[c][mark[c]:]; del g[a][mark[a]:]; del g[c][mark[c]:]; k = np.asarray(k, np.float32).reshape(-1, 3); q = (k[:, 0] > .055) & (k[:, 0] < .23) & (k[:, 1] > k[:, 0]*1.3); k[q, 0] = np.maximum(k[q, 1]/1.38, .19)      # dark greens must not pass for glass, which props.gdshader knows by its colour
        meshio.save_mesh(OUT, n, v, k); stats[n] = len(v)//3
    print('villas: houses', len(todo), {k: len(v) for k, v in made.items()}, {k: v for k, v in stats.items() if isinstance(k, str)}, 'cleared for paths', gone)
