"""Shopping centres, supermarkets, car dealers, sports halls and warehouses: buildings too deep to be lit by windows all round.
kind() tells which a mapped house is, dress() gives it walls and height, build() draws entrance, glass, sign panels, canopies and loading doors.
Mapped: outline, use, shop kind, some heights, the entrances (4 in 10) and the car parks. From free photographs, only looked at: the pattern of the centres (blank clad walls, glass only in parts, a dark glazed
ground floor, coloured panels) and the round glass front of Duna Plaza. Colours of the known chains from general knowledge; panels are blank, no names or signs of firms.
Guessed: which wall is the front where no entrance is mapped (car park before it, else the street), size of the glass, loading doors at the back, heights without a mapped one."""
import math, re
import numpy as np, shapely
from shapely.geometry import LineString, Point, Polygon
from shapely.geometry.polygon import orient
from kit import Front, Kit
import facts, smallways
DEEP = 24.      # metres between the walls: no room of a dwelling, school or office lies 12 m from a window
BOX = {'supermarket', 'doityourself', 'furniture', 'car', 'car_parts', 'trade', 'wholesale', 'hardware', 'garden_centre', 'electronics', 'department_store', 'tyres', 'motorcycle', 'sports', 'general', 'building_materials', 'kitchen', 'bathroom_furnishing', 'tiles', 'flooring', 'boat', 'truck', 'car_repair'}
SPORT = {'sports_hall', 'sports_centre', 'riding_hall', 'ice_rink'}; TRADE = ('retail', 'commercial', 'supermarket', 'shop', 'mall')
OLD = re.compile(r'templom|kolostor|m[úu]zeum|k[öo]nyvt|iskola|gimn|k[óo]rh[áa]z|klinika|palota|f[üu]rd[őo]|[óo]voda|b[öo]lcs|p[áa]lyaudvar|sz[íi]nh|kultur|m[űu]vel|irod|hotel|sz[áa]ll|[ée]tterem|hivatal|lev[ée]lt|cirkusz|k[öo]z[öo]ss|egyetem|v[áa]s[áa]rcsarnok|s[öo]rgy|ganz|l[óo]vas[úu]t|remiz|zsinag|kast[ée]ly|villa|h[áa]z$', re.I)
GAMES = re.compile(r'sport|uszoda|ar[ée]na|j[ée]g|torna|tenisz|kézilabda|birk[óo]z|asztalitenisz', re.I)
MALL = re.compile(r'bev[áa]s[áa]rl[óo]|pl[áa]za|plaza|center|korz[óo]|mall|udvar|shopland|shopmark|k[öo]ki|[áa]rk[áa]d|campona|p[óo]lus', re.I)
CHAIN = [(r'ikea', '#1c4a86', (.90, .74, .10), (.90, .74, .10)), (r'auchan', '#c58a78', (.62, .20, .17), (.60, .14, .14)), (r'tesco', '#d3d3cd', (.16, .27, .50), (.66, .13, .14)), (r'lidl', '#dcdcd6', (.13, .26, .52), (.88, .76, .14)), (r'aldi', '#cfd0cd', (.13, .19, .36), (.16, .40, .62)),
         (r'spar', '#d9d8d0', (.62, .14, .14), (.12, .38, .22)), (r'penny', '#d6d2c6', (.64, .12, .14), (.84, .72, .16)), (r'obi', '#d8d6d0', (.82, .40, .12), (.82, .40, .12)), (r'praktiker', '#d5d5cf', (.14, .28, .55), (.88, .76, .14)), (r'bauhaus', '#d4d2cc', (.66, .13, .13), (.66, .13, .13)),
         (r'metro', '#8f9aa8', (.11, .19, .40), (.88, .76, .14)), (r'm[öo]belix|xxx|kika|coop|cba|pr[íi]ma', '#d8d4cc', (.66, .13, .13), (.66, .13, .13)), (r'm[öo]max|jysk|decathlon', '#c9ccd0', (.12, .24, .46), (.12, .24, .46))]
WALLS = ['#d6d5cf', '#c4c6c6', '#b7bcc0', '#d9d2c0', '#a9adb0', '#c9c1ae', '#dcdcd8', '#9aa3a8']; BANDS = [(.62, .15, .14), (.14, .27, .50), (.15, .38, .24), (.80, .62, .14), (.20, .22, .24), (.78, .40, .12), (.45, .47, .48), (.33, .36, .40)]
STONES = ['#c6b9a4', '#cfccc4', '#a8aaa8', '#b9876f', '#d8d6d0', '#bfb09a']; SIGNS = [(.64, .12, .14), (.86, .86, .83), (.12, .24, .46), (.13, .40, .24), (.12, .12, .13), (.86, .70, .12), (.42, .16, .44), (.82, .40, .12)]
PANE, BLUE, NIGHT, FRAME, SMOKE, PLINTH, DOOR = (.33, .385, .41), (.33, .41, .47), (.12, .145, .165), (.40, .42, .43), (.24, .25, .26), (.38, .37, .35), (.50, .52, .53)
MARKET = {32800779}      # Fehérvári út: a new market hall
hand = None; LIT = []      # stretches of corners: glass, signs


def dice(*q): return (hash(tuple(int(v) for v in q))*2654435761 % 2**32 >> 7) % 1000/1000.
def depth(g): return 2*shapely.maximum_inscribed_circle(g, .5).length
def rgb(h): return tuple(int(h[i:i+2], 16)/255 for i in (1, 3, 5))


def kind(g, t, bt, lv, i, named, land):
    """None, 'hall', 'sport', 'shop' or 'mall'. land: use of the ground here"""
    if i in named and i not in facts.F or g.area < 420: return None
    y = re.search(r'(1[6-9]|20)\d\d', t.get('start_date', '')); name = t.get('name', ''); shop = t.get('shop', '')
    if y and int(y[0]) < 1950 or t.get('heritage') or i not in MARKET and OLD.search(name) and not MALL.search(name): return None
    tall = num(t.get('height')) or 0; a = g.area; est = num(t.get('est')) or 0
    if shop == 'mall' or bt == 'mall' or bt in TRADE and MALL.search(name) and a > 2500: return 'mall' if (lv >= 2 or tall > 9.5 or a > 14000) and a > 1500 else 'shop'
    if lv > 2 or tall > 15 and bt in TRADE: return 'mall' if bt == 'retail' and lv <= 4 and a > 2500 and depth(g) > 32 else None
    if bt in ('yes', *TRADE) and (shop in BOX or bt == 'supermarket' or i in MARKET): return 'shop'
    if bt in SPORT or bt == 'yes' and (t.get('leisure') in SPORT or GAMES.search(name)): return 'sport' if a > 600 and depth(g) > 16 else None
    if bt == 'yes' and name and land in ('industrial', 'railway', 'farmyard') and a > 700: return 'hall'      # works.py leaves the named ones out
    if bt not in ('yes', *TRADE) or a < 700: return None
    d = depth(g)
    if bt != 'yes': return 'shop' if d > 15 and (est <= 3.5 or d > DEEP) else None
    if d < DEEP or g.interiors and a < 6000: return None
    return 'hall' if land in ('industrial', 'commercial', 'retail', 'military', 'railway', 'farmyard', '') and a > 1500 else 'sport' if est <= 3.5 else None


def num(v):
    try: return float(str(v).replace('m', '').replace(',', '.').strip())
    except (TypeError, ValueError): return None


class Ground:
    """use of the ground under a point"""
    def __init__(s, g):
        s.p, s.k = [], []
        for e in smallways.extra(g, 'u'):
            k = (e.get('tags') or {}).get('landuse')
            if e['type'] == 'node' or k not in ('industrial', 'commercial', 'retail', 'military', 'railway', 'farmyard', 'residential', 'education', 'allotments'): continue
            p = g['rel_poly'](e) if e['type'] == 'relation' else g['way_poly'](e)
            if p is not None and not p.is_empty: s.p.append(shapely.make_valid(p)); s.k.append(k)
        s.tree = shapely.STRtree(s.p)
    def __call__(s, c):
        j = [int(j) for j in s.tree.query(c, predicate='within')]; return s.k[min(j, key=lambda j: s.p[j].area)] if j else ''


def colours(t, i, kind):
    for r, w, b, s in CHAIN:
        if re.search(r'\b('+r+')', t.get('name', '')+' '+t.get('brand', ''), re.I): return w, b, s
    return (STONES[i*13 % len(STONES)] if kind == 'mall' else WALLS[i*31 % len(WALLS)]), BANDS[i*7 % len(BANDS)], SIGNS[i*5 % len(SIGNS)]
def dress(g, t, i, kind, lv):
    """wall height where none is mapped, and the tags that give the walls their colour"""
    a = g.area; t = dict(t); w = colours(t, i, kind)[0]; t.setdefault('roof:shape', 'flat')
    if not t.get('building:colour'): t['building:colour'] = w
    return t, (max(lv, 2)*5.2 if kind == 'mall' else (4.9 if a < 1600 else 6.4 if a < 5000 else 8.2)*max(lv/1.6, 1))


# ---------------------------------------------------------------- drawing
def build(g):
    global LIT
    k = Kit(g); n0 = len(k.sink.v); LIT = []; todo = [(it, r) for it, r in zip(g['kept'], g['rec']) if r.get('big')]
    if not todo: return
    parks = [g['way_poly'](e) for e in smallways.extra(g, 'u') if e['type'] == 'way' and (e.get('tags') or {}).get('amenity') == 'parking' and e['tags'].get('parking') not in ('underground', 'multi-storey', 'rooftop')]; parks = shapely.STRtree([p for p in parks if p is not None and not p.is_empty])
    doors = [(Point(g['proj'](e['lat'], e['lon'])), e['tags']['entrance']) for e in smallways.extra(g, 'e') if e['type'] == 'node' and (e.get('tags') or {}).get('entrance') in ('main', 'yes', 'shop', 'service')]; dtree = shapely.STRtree([d[0] for d in doors])
    others = shapely.STRtree([it['g'] for it in g['kept']])
    for it, r in todo:
        P = orient(max(k.polys(it['g']), key=lambda p: p.area), 1); t = it['t']; i = it['id']; k.blank(r); y, H = r['y'], r['h']; col = colours(t, i, r['big']); S = []
        for s in k.sides(P, y, 5.):
            free = all(P.buffer(1).contains(others.geometries[j]) or others.geometries[j].area < 60 for j in others.query(Point(s(s.L/2, 0, 4)[::2]).buffer(3.2), predicate='intersects') if others.geometries[j] is not it['g'])
            look = LineString([s(s.L/2, 0, 1)[::2], s(s.L/2, 0, 34)[::2]]); park = len(parks.query(look, predicate='intersects')) > 0; street = len(g['rtree'].query(LineString([s(s.L/2, 0, 1)[::2], s(s.L/2, 0, 26)[::2]]), predicate='intersects')) > 0
            line = LineString([s(0, 0)[::2], s(s.L, 0)[::2]]); E = [(float((np.array([doors[j][0].x, doors[j][0].y])-s.a) @ s.d), doors[j][1]) for j in dtree.query(line, predicate='dwithin', distance=1.6)]
            S.append((s, free, park, street, E, s.L*(1.7 if park else 1. if street else .35)*(free+.05)*(3. if any(e[1] in ('main', 'shop') for e in E) else 1.6 if any(e[1] == 'yes' for e in E) else 1.)))
        if S: F = max(S, key=lambda q: q[5]); m = [e[0] for e in F[4]]; print('front of', i, r['big'], *np.round(F[0](m[0] if m else F[0].L/2, 0)[::2], 1), *np.round(F[0].o, 2))
        if S: (centre if r['big'] == 'mall' else shop)(k, P, y, H, i, t, r, S, col, it['g'].area)
    k.sink.mark(n0, .3); [k.sink.marks.append(q) for q in LIT]      # plain walls, but glass lit from within and bright signs
    print('big shops', len(todo), 'tris', (len(k.sink.v)-n0)//3)


def glass(k, s, a, b, y0, y1, e, col, step=1.5, rows=0, bar=FRAME):
    """a field of panes with uprights and rails"""
    m = len(k.sink.v); k.panel(s, a, b, y0, y1, e, col); LIT.append((m, len(k.sink.v), .22)); n = max(round((b-a)/step), 1)
    for j in range(n+1): u = a+(b-a)*j/n; k.box(s, u-.035, u+.035, y0, y1, e, e+.09, bar)
    for j in range(rows+2): v = y0+(y1-y0)*j/(rows+1); k.panel(s, a, b, v-.04, v+.04, e+.06, bar)
def door(k, s, u, h=2.4, w=2.2, e=.1):
    k.panel(s, u-w/2, u+w/2, .05, h, e+.03, (.17, .21, .24)); [k.box(s, u+x-.04, u+x+.04, .05, h, e, e+.12, SMOKE) for x in (-w/2, 0, w/2)]; k.box(s, u-w/2, u+w/2, h, h+.12, e, e+.12, SMOKE)
def sign(k, s, a, b, y0, y1, e, col, mark):
    """a blank coloured panel with a lighter field"""
    m = len(k.sink.v); k.box(s, a, b, y0, y1, e, e+.22, col, True); LIT.append((m, len(k.sink.v), .26)); k.panel(s, a+(b-a)*.1, b-(b-a)*.1, y0+(y1-y0)*.34, y1-(y1-y0)*.34, e+.24, mark); LIT.append((len(k.sink.v)-6, len(k.sink.v), .26))
def joints(k, s, H, y0=.6, step=6., row=0.):
    [k.panel(s, u-.02, u+.02, y0, H-.05, .06, FRAME) for u in np.linspace(0, s.L, max(round(s.L/step), 1)+1)[1:-1]]
    if row: [k.panel(s, 0, s.L, v-.015, v+.015, .06, FRAME) for v in np.arange(y0+row, H-.4, row)]
def loading(k, s, n, H):      # roller doors with a rubber frame, a bumper and a small roof
    h = min(3.3, H-.9); w = min(5., (s.L-1)/max(n, 1))
    for j in range(n):
        u = s.L/2+(j-(n-1)/2)*w; k.box(s, u-1.75, u+1.75, .9, h+.45, .04, .5, SMOKE); k.panel(s, u-1.4, u+1.4, 1., h+.1, .52, DOOR); [k.panel(s, u-1.4, u+1.4, v, v+.03, .53, FRAME) for v in np.arange(1.5, h, .5)]; k.box(s, u-1.5, u+1.5, .7, .95, .04, .62, (.09, .09, .09))
    k.box(s, s.L/2-n*w/2, s.L/2+n*w/2, h+.6, h+.78, .04, 1.9, FRAME)
def trolleys(k, s, u):      # a shelter of bent tubes with rows of trolleys
    for a in (-2.4, 0, 2.4): k.box(s, u+a-.04, u+a+.04, 0, 2.2, 2.1, 2.18, FRAME, True); k.box(s, u+a-.04, u+a+.04, 0, 2.35, .3, .38, FRAME, True)
    k.quad(s(u-2.6, 2.36, .2), s(u+2.6, 2.36, .2), s(u+2.6, 2.2, 2.5), s(u-2.6, 2.2, 2.5), (.60, .65, .67))
    for e in (.75, 1.55):
        k.box(s, u-2.1, u+2.1, .42, .95, e-.24, e+.24, (.44, .46, .47)); k.box(s, u-2.2, u+2.15, .98, 1.03, e-.27, e+.27, (.62, .14, .14))


def shop(k, P, y, H, i, t, r, S, col, a):
    wall, band, mark = col; hb = min(max(H*.15, .6), 1.4); cars = t.get('shop') in ('car', 'motorcycle', 'truck'); d = dice(i)
    if d < .8 or cars: k.walls(P, y+H-hb, y+H+.4, band, .14); B = P.buffer(.14, join_style='mitre'); k.flat(B.difference(P.buffer(-.3)), y+H+.4, band); k.flat(B.difference(P), y+H-hb, SMOKE)
    k.walls(P, y-.6, y+.45, PLINTH, .08); F = max(S, key=lambda q: q[5]); s = F[0]; top = H-hb-.15
    for q in S:
        if q[0].L > 9 and q is not F: joints(k, q[0], H-hb)
    m = [u for u, e in F[4] if e in ('main', 'shop')] or [u for u, e in F[4] if e == 'yes']; w = min(max(math.sqrt(a)*.36, 6.), 34., s.L*(.9 if cars else .75)); u = m[0] if m else s.L*(.5 if a > 5000 else .28 if dice(i, 1) < .5 else .72); u = min(max(u, w/2+.4), s.L-w/2-.4) if s.L > w+.9 else s.L/2; h = min(top, 4.4 if H < 8 else 5.4); w = min(w, s.L-.6)
    if w < 3: return
    glass(k, s, u-w/2, u+w/2, .15, h, .1, PANE, 1.6, 1 if h > 3.4 else 0); c = min(max(m[0] if m else u, u-w/2+1.4), u+w/2-1.4); door(k, s, c)
    if a > 5000:      # hypermarkets: a gate higher than the roof
        g = min(w*.75, 20.); z = H+1.8; k.box(s, u-g/2-1.1, u-g/2, 0, z, .1, 3.2, band, True); k.box(s, u+g/2, u+g/2+1.1, 0, z, .1, 3.2, band, True); k.box(s, u-g/2, u+g/2, h+.6, z, .1, 3., rgb(wall), True); sign(k, s, u-g*.38, u+g*.38, h+1.1, z-.5, 3.02, mark, (.86, .86, .83)); k.flat(Polygon([s(u-g/2, 0, .1)[::2], s(u+g/2, 0, .1)[::2], s(u+g/2, 0, 3)[::2], s(u-g/2, 0, 3)[::2]]), y+h+.6, (.52, .53, .53))
    else:
        g = min(w, 14.); k.box(s, c-g/2 if c-g/2 > 0 else 0, min(c+g/2, s.L), h+.05, h+.32, .1, 2.3, band); [k.pillar(s, x, 0, h, .09, 2.1, FRAME, 8) for x in np.arange(max(c-g/2, 0)+.4, min(c+g/2, s.L), 4.4)] if g > 6 else None
        b = min(max(w*.4, 3.), 9., s.L*.7); x = min(max(c, b/2+.2), s.L-b/2-.2); sign(k, s, x-b/2, x+b/2, H-hb+.05, H+1.1, .16, mark, (.86, .86, .83))
    if t.get('shop') == 'supermarket' or a > 5000:
        x = u-w/2-3.4 if u-w/2 > 6.4 else u+w/2+3.4
        if 2.8 < x < s.L-2.8: trolleys(k, s, x)
    rest = [q for q in S if q is not F and q[1]]
    if cars: [glass(k, q[0], .8, q[0].L-.8, .3, h, .1, PANE, 2.4, 0) for q in rest if q[3] and q[0].L > 8]
    back = [q for q in rest if q[0].L > 9 and not (cars and q[3])]
    if back and a > 700: q = min(back, key=lambda q: q[5]/q[0].L-(.3 if q[0].o @ s.o < -.5 else 0)); loading(k, q[0], int(min(max(a/2600, 1), 7, (q[0].L-2)/4.4)), H); back = [b for b in back if b is not q]
    if H > 4.4 and dice(i, 2) < .7:
        for q in back: n = max(int(q[0].L/6), 1); w2 = q[0].L/n; [glass(k, q[0], j*w2+.8, (j+1)*w2-.8, top-1.1, top-.2, .06, PANE, 1.5) for j in range(n) if n > 1 and dice(i, j, 5) < .8]


def bends(P):
    """stretches of the outline that follow a curve: lists of corners"""
    c = np.array(P.exterior.coords)[:-1, :2]; n = len(c); d = np.roll(c, -1, 0)-c; L = np.hypot(*d.T); a = np.arctan2(d[:, 1], d[:, 0]); turn = np.degrees((np.diff(np.append(a, a[0]))+math.pi) % (2*math.pi)-math.pi); soft = (np.abs(turn) > 2.5) & (np.abs(turn) < 34) & (L < 13) & (np.roll(L, -1) < 13); out = []; seen = set()      # turn[j]: between side j and the next
    for j in range(n):
        if soft[j] and not soft[j-1]:
            m = j
            while soft[m % n] and m-j < n and np.sign(turn[m % n]) == np.sign(turn[j]): m += 1
            if m-j >= 3 and abs(sum(turn[q % n] for q in range(j, m))) > 35: out.append([c[q % n] for q in range(j, m+2)]); seen |= {q % n for q in range(j, m+1)}
    return out, [(c[j], c[(j+1) % n]) for j in sorted(seen)]


def centre(k, P, y, H, i, t, r, S, col, a):
    wall, _, mark = col; n = max(round(H/5.2), 1); f = min(4.3, H-.8); B = P.buffer(.12, join_style='mitre'); k.walls(P, y+H-.35, y+H+.3, FRAME, .12); k.flat(B.difference(P.buffer(-.3)), y+H+.3, FRAME); round_, edges = bends(P); F = max(S, key=lambda q: q[5]); on = lambda s: any(np.hypot(*(np.array(p)-s.a)) < .3 or np.hypot(*(np.array(q)-(s.a+s.d*s.L))) < .3 for p, q in edges)
    for c in round_:      # curved walls are glass from the ground to the roof
        for p, q in zip(c, c[1:]):
            L = float(np.hypot(*(q-p)))
            if L < .1: continue
            s = Front(p, (q-p)/L, L, y); m = len(k.sink.v); k.panel(s, 0, L, 0, H+.5, .16, BLUE); LIT.append((m, len(k.sink.v), .22)); [k.panel(s, 0, L, v-.14, v+.14, .2, (.72, .74, .74)) for v in np.linspace(0, H, n+1)[1:]]; m = max(round(L/1.6), 1); [k.box(s, L*j/m-.03, L*j/m+.03, 0, H, .16, .25, SMOKE) for j in range(m+1)]
    for j, q in enumerate(S):
        s, free, park, street, E, _ = q
        if on(s) or not free and s.L < 12: continue
        joints(k, s, H, f, 6., 2.6 if H < 14 else 5.2); show = free and (park or street or q is F)
        if show and s.L > 7:      # glazed ground floor between piers
            m = max(round((s.L-1)/7.5), 1); w = (s.L-1)/m
            for x in range(m): glass(k, s, .5+x*w+.35, .5+(x+1)*w-.35, .15, f-.7, .08, NIGHT if dice(i, j, x) < .7 else PANE, 1.8)
            k.box(s, .3, s.L-.3, f-.55, f-.2, .05, .95, SMOKE)
            if s.L > 34 and H > 8:      # upright fields of glass
                m = max(round(s.L/58), 1); w = s.L/m; b = min(w*.24, 12.)
                for x in range(m):
                    if q is F and m > 1 and x == m//2: continue
                    glass(k, s, (x+.5)*w-b/2, (x+.5)*w+b/2, f, H-.5, .1, BLUE, 1.6, n-1)
            for x in range(int(s.L/13)):      # panels of the shops inside
                if dice(i, j, x, 7) < .62 and H > f+4: c = 6.5+x*13+dice(i, j, x)*3-1.5; c = min(c, s.L-3); p = SIGNS[int(dice(i, j, x, 9)*len(SIGNS))]; v = f+.8+(H-f-4)*(.75 if dice(i, x) < .7 else .2); sign(k, s, c-2.3, c+2.3, v, v+2., .1, p, (.86, .86, .83) if p != SIGNS[1] else SIGNS[0])
        elif free and s.L > 22 and H > 5: loading(k, s, int(min((s.L-6)/5, 5)), 5.)
    s = F[0]; m = [u for u, e in F[4] if e == 'main'] or [u for u, e in F[4]]; g = min(max(math.sqrt(a)*.11, 9.), 22., s.L*.6)
    if on(s): return
    u = min(max(m[0] if m else s.L/2, g/2+.3), s.L-g/2-.3); v = H*.8 if H > 9 else H+1.2; k.box(s, u-g/2-.8, u-g/2, 0, v, .05, 2.3, SMOKE, True); k.box(s, u+g/2, u+g/2+.8, 0, v, .05, 2.3, SMOKE, True); k.box(s, u-g/2, u+g/2, v-1., v, .05, 2.3, SMOKE, True); glass(k, s, u-g/2, u+g/2, .1, v-1., 1.7, PANE, 1.7, max(round(v/3)-1, 1)); [door(k, s, u+x, 2.5, 2.4, 1.75) for x in (-2.1, 2.1)]; k.box(s, u-g/2-.4, u+g/2+.4, 3., 3.25, 1.7, 4.4, FRAME); sign(k, s, u-g*.36, u+g*.36, v+.1, v+min(2.4, H*.2), 1.4, mark, (.86, .86, .83))
