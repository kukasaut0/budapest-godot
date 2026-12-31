"""Which tree stands where. In this order: what the map says of a single tree (genus, species, taxon, leaf type, height); avenues whose trees are
known (AVENUES); street trees: one type for a whole street, by lot with the shares of the tree registers; woods, parks, gardens, cemeteries and
banks by lot with shares of their own (guessed). Sources: welovebudapest.com 2024-08-29, 2026-07-08 and 2026-08-02 (avenues); index.hu
2016-06-07 (the eight commonest types); a thesis on the registers of the XI district (stud.mater.uni-mate.hu/13129: on main roads ash 18.8 %,
pagoda tree 9.1 %, maple about 7 %; in side streets maple 13.5 %, then lime and ash); mdpi.com/2223-7747/14/2/228 (4,676 trees with globe crowns, most in the XVIII, none in the V).
The type goes into the size of the tree in trees.bin: 8 * type + size."""
import json, re, zlib
import numpy as np, shapely
from shapely.geometry import LineString, Point, Polygon
from shapely.ops import polygonize
from shapely.strtree import STRtree
CODES = ('lime', 'plane', 'locust', 'column', 'spruce', 'shrub', 'maple', 'ash', 'chestnut', 'fruit', 'pine', 'birch', 'willow', 'oak', 'globe', 'cypress'); K = {n: i for i, n in enumerate(CODES)}
HEIGHT = (9.4, 10.8, 8.8, 14., 12.5, 1.7, 8.8, 10.4, 10.2, 5., 12., 10.5, 9.5, 13., 4.6, 5.6)      # of the models at size 1, tree_kit.gd
WORDS = [('column', 'italica|pyramidalis|fastigiata|cypress oak'), ('globe', 'globos|umbraculifera|nana'), ('spruce', 'picea|abies|pseudotsuga|cedrus|sequoia|metasequoia|larix|luc|jegenyefeny|cédrus|mamutfeny|ezüstfeny'), ('pine', 'pinus|pine|feny'),
         ('cypress', 'taxus|thuja|cupress|juniper|chamaecyp|ciprus|tiszafa|tuja'), ('plane', 'platan|platán'), ('lime', 'tilia|hárs|corylus|ficus|catalpa|liriodendron|magnolia'), ('maple', 'acer|juhar|sapindal'), ('chestnut', 'aesculus|castanea|geszteny'),
         ('locust', 'robini|sophora|styphnolob|gleditsia|albizia|koelreut|ceratonia|akác|fabace'), ('willow', 'salix|fűz'), ('birch', 'betula|nyír'), ('oak', 'quercus|fagus|carpinus|tölgy|bükk|gyertyán'),
         ('ash', 'fraxinus|celtis|juglans|ulmus|ailanthus|morus|ginkgo|gingko|populus|maclura|kőris|ostorfa|dió|eper|nyár|szil(?!v)'), ('fruit', 'prunus|malus|pyrus|cydonia|mespilus|chaenomeles|sambucus|punica|crataegus|sorbus|meggy|cseresznye|alma|körte|szilva|pear|apple|cherry|barack')]
WORDS = [(K[n], re.compile(w)) for n, w in WORDS]
#          type, size compared with a common street tree
AVENUES = {'Andrássy út': ('ash', 1.15), 'Kodály körönd': ('plane', 1.9), 'Stefánia út': ('ash', 1.35), 'Városligeti fasor': ('chestnut', 1.05), 'Tóth Árpád sétány': ('fruit', 1.05), 'Hamvas Béla sétány': ('plane', 1.8), 'Gitár utca': ('plane', 1.8), 'Szilágyi Erzsébet fasor': ('chestnut', 1.25)}
MAIN = dict(ash=.36, locust=.17, maple=.10, lime=.15, plane=.08, chestnut=.05, column=.04, globe=.02, fruit=.03)
SIDE = dict(maple=.19, lime=.20, ash=.21, locust=.09, globe=.12, fruit=.11, chestnut=.03, column=.03, birch=.01, plane=.01)
PARK = dict(lime=.16, maple=.17, ash=.17, plane=.10, chestnut=.08, oak=.08, locust=.08, fruit=.05, pine=.05, spruce=.02, birch=.03, column=.01)
YARD = dict(fruit=.36, ash=.12, spruce=.09, cypress=.10, pine=.05, birch=.05, maple=.08, lime=.05, locust=.05, chestnut=.02, willow=.01, globe=.02)
GRAVE = dict(cypress=.24, chestnut=.14, lime=.18, pine=.14, spruce=.08, maple=.10, ash=.08, birch=.04)
HILLS = dict(oak=.66, ash=.10, maple=.11, lime=.07, fruit=.03, pine=.03); PLAIN = dict(locust=.36, ash=.32, oak=.18, pine=.08, maple=.06); BANK = dict(willow=.42, ash=.42, column=.08, maple=.08)


WIDE = (3.0, 4.2, 3.1, 1.55, 2.5, 1.05, 3.3, 3.5, 3.8, 2.4, 3.0, 2.1, 4.2, 4.2, 1.35, .95)      # radius of the crowns at size 1


def named(t):
    s = ' '.join(str(t.get(k, '')) for k in ('species', 'taxon', 'genus', 'species:hu', 'genus:hu', 'taxon:hu', 'name')).lower()
    return next((k for k, w in WORDS if s.strip() and w.search(s)), None)
def pick(share, u):
    n = list(share); c = np.cumsum([share[k] for k in n]); return np.array([K[k] for k in n])[np.minimum(np.searchsorted(c/c[-1], u), len(n)-1)]
def noise(x, z, step):      # one number for a patch of ground
    a, b = np.floor(x/step), np.floor(z/step); return np.modf(np.abs(np.sin(a*127.1+b*311.7)*43758.5453))[0]


def rows(g):
    """mapped rows of trees: [(x, z, tags)], one tree every 7.5 m as in landuse.py"""
    from smallways import extra
    out = []
    for e in extra(g, 'u'):
        if e['tags'].get('natural') != 'tree_row' or len(e.get('geometry') or []) < 2: continue
        l = LineString([g['proj'](a['lat'], a['lon']) for a in e['geometry'] if a]); t = dict(e['tags'], _row=e['id'])
        if l.length > 5 and l.intersects(g['WORLD']): out += [(*l.interpolate(v).coords[0], t) for v in np.arange(0, l.length, 7.5)]
    return out


def assign(g, T):
    """[(x, z, size)] -> the numbers for trees.bin"""
    from smallways import source
    if not len(T): return np.zeros(0)
    P = np.array([t[:2] for t in T], float); s = np.array([t[2] for t in T], float); n = len(P); x, z = P.T; q = shapely.points(P); u = np.modf(np.abs(np.sin(x*12.9898+z*78.233)*43758.5453))[0]; v = np.modf(u*91.7)[0]; code = np.full(n, -1); fir = s < 0; s = np.abs(s)
    W = g['WORLD'].buffer(30); shapely.prepare(W); y = np.array([g['ground'](*p) for p in P]); hills = (x < -900) & (y > 45)
    # ---- where it stands
    A = json.loads((source(g)/'a.json').read_text())['elements']; needle, mixed, one = [], [], []
    for e in A:
        t = e.get('tags') or {}
        if t.get('natural') == 'tree' and e['type'] == 'node': one.append((g['proj'](e['lat'], e['lon']), t)); continue
        if t.get('leaf_type') in ('needleleaved', 'mixed') and (t.get('natural') == 'wood' or t.get('landuse') == 'forest') and e['type'] == 'way' and len(e.get('geometry') or []) > 3:
            r = Polygon([g['proj'](a['lat'], a['lon']) for a in e['geometry'] if a]).buffer(0)
            if r.intersects(W): (needle if t['leaf_type'] == 'needleleaved' else mixed).append(r)
    def within(R): R = [r for r in R if not r.is_empty]; m = np.zeros(n, bool); m[STRtree(R).query(q, predicate='within')[0] if R else []] = True; return m
    parts = lambda G: list(shapely.get_parts(G)); wood = within(parts(g['wood_u'])); park = within(parts(g['green_u'])) & ~wood
    L = g.get('LAND'); low = L.is_low(P) if L else y > 32; E = [(p, t) for p, t, _ in L.E] if L else []; grave = within([p for p, t in E if t.get('landuse') == 'cemetery']); fruit = within([p for p, t in E if t.get('landuse') in ('orchard', 'vineyard')])
    code = np.where(low, pick(YARD, u), pick(PARK, u)); code[park] = pick(PARK, u)[park]; code[grave] = pick(GRAVE, u)[grave]
    # ---- woods: patches of one type; planted pines on the dry hills
    w1 = np.where(hills, pick(HILLS, u), pick(PLAIN, np.where(v < .7, noise(x, z, 140.), u))); w1 = np.where(hills & (noise(x+31, z, 170.) < .09), K['pine'], w1); code[wood] = w1[wood]; s[wood & hills] *= 1.12
    m = within(mixed); code[m & (v < .4)] = K['pine']; m = within(needle); code[m] = np.where(u < .8, K['pine'], K['spruce'])[m]; code[fruit] = K['fruit']; s[fruit] = np.clip(s[fruit]*1.3, .7, 1.1)
    s[park] *= np.where(u < .3, 1.35, 1.05)[park]
    wet = np.zeros(n, bool); banks = [r for r in [g['river'], *g['lakes']] if not r.is_empty]
    if banks: wet = shapely.dwithin(q, shapely.union_all(banks), 13) & (y < 14) & ((x < 0) | park | wood)
    code[wet & ~fruit] = pick(BANK, u)[wet & ~fruit]
    # ---- streets
    R = [r for r in g['roads'] if r['k'] != 'tram' and r.get('mk') != 2 and len(r['p']) >= 4]; lines = [LineString(np.reshape(r['p'], (-1, 2))) for r in R]; D = json.loads((g['HOME'].parent/'city'/'osm'/'districts.json').read_text())['elements']
    if R:
        i, j = STRtree([l.buffer(r['w']/2+4.6, quad_segs=2) for l, r in zip(lines, R)]).query(q, predicate='within'); d = shapely.distance(q[i], np.array(lines, object)[j])-np.array([r['w'] for r in R])[j]/2
        o = np.lexsort((d, i)); i, j = i[o], j[o]; first = np.unique(i, return_index=True)[1]; i, j = i[first], j[first]; many = {}
        few = {k for k, r in enumerate(R) if r['k'] == 'minor' and not r['n']}      # nameless service roads
        for a, b in zip(i, j):
            if wood[a] or b in few: continue
            r = R[b]; name = r['n'] or f'{b}'; known = AVENUES.get(name)
            if known: code[a] = K[known[0]]; s[a] = max(s[a], .85)*known[1]; continue
            h = zlib.crc32(name.encode())
            if name not in many: many[name] = int(pick(MAIN if r['k'] == 'main' else SIDE, np.array([h % 9973/9973]))[0])
            c = many[name] if v[a] < .84 else int(pick(MAIN if r['k'] == 'main' else SIDE, np.array([u[a]]))[0]); code[a] = c
            s[a] = max(s[a], .85)      # by the street crowns are pruned: a small tree would hang into the faces
            if c == K['globe']: s[a] = .85+.35*u[a]
            if c == K['fruit']: s[a] = .9+.3*u[a]
    for e in D:      # globe crowns: most in the XVIII, none in the V, hardly any in the II and VII
        name = (e.get('tags') or {}).get('name', '')
        if name.startswith(('V. ', 'II. ', 'VII. ')):
            G = shapely.union_all(list(polygonize(shapely.union_all([LineString([g['proj'](a['lat'], a['lon']) for a in m['geometry'] if a]) for m in e['members'] if m.get('geometry') and m.get('role') != 'inner'])))); m = within([G]) & (code == K['globe']); code[m] = K['maple']
    code[fir] = K['spruce']
    # ---- rows of the map: all trees of a row are alike
    ROW = rows(g)
    if ROW:
        h_, i = STRtree([Point(r[:2]) for r in ROW]).query_nearest(q, max_distance=.6, all_matches=False)[::-1]; street = set(int(a) for a in (np.unique(STRtree([l.buffer(r['w']/2+4.6, quad_segs=2) for l, r in zip(lines, R) if r['n']]).query(q, predicate='within')[0]) if any(r['n'] for r in R) else ()))
        for k, a in zip(h_, i):
            t = ROW[k][2]; c = named(t); h = np.array([t['_row'] % 9973/9973]); leaf = t.get('leaf_type')
            if c is None and leaf == 'needleleaved': c = K[('spruce', 'pine', 'cypress')[t['_row'] % 3]]
            if c is None and int(a) not in street: c = int(pick(MAIN, h)[0])
            if c is not None: code[a] = c
            m = g['num'](t.get('height'))
            if m and 1.5 < m < 45: s[a] = m/HEIGHT[code[a]]
        print('trees in mapped rows', len(i))
    # ---- single trees of the map
    if one:
        t_, i = STRtree([Point(p) for p, _ in one]).query_nearest(q, max_distance=.6, all_matches=False)[::-1]; hits = 0
        for k, a in zip(t_, i):
            t = one[k][1]; c = named(t); hits += c is not None
            if c is None and t.get('leaf_type') == 'needleleaved' and code[a] not in (K['spruce'], K['pine'], K['cypress']): c = K[('spruce', 'pine', 'cypress')[int(u[a]*2.99)]]
            if c is None and t.get('leaf_type') == 'broadleaved' and code[a] in (K['spruce'], K['pine'], K['cypress']): c = K['maple']
            if c is not None: code[a] = c
            h = g['num'](t.get('height'))
            if h and 1.5 < h < 45: s[a] = h/HEIGHT[code[a]]
            elif t.get('denotation') in ('natural_monument', 'landmark'): s[a] = max(s[a], 1.9)
        print('trees with a type from the map', hits)
    print('tree types', {CODES[k]: int((code == k).sum()) for k in np.unique(code)}); s = np.clip(s, .25, 4.2); tall = np.array([t[3] if len(t) > 3 else 0 for t in T], float); r = np.array([t[4] if len(t) > 4 else 0 for t in T], float); i = np.flatnonzero(tall > 0)
    s = np.round(s*50)/50      # a whole number of fiftieths: bake_city.gd varies the height a little by lot
    if len(i):      # measured height and width (crowns.py)
        H, W_ = np.array(HEIGHT), np.array(WIDE); low = np.isin(code, [K['globe'], K['fruit'], K['cypress'], K['shrub']]) & (tall > 1.7*H[code]); code[low] = pick({k: v for k, v in PARK.items() if k not in ('fruit', 'pine', 'spruce')}, noise(x, z, 55.)*.6+u*.4)[low]
        tiny = (tall > 0) & (tall < 5) & ~wood & np.isin(code, [K['plane'], K['oak'], K['column'], K['willow'], K['chestnut']]); code[tiny] = pick(dict(fruit=.6, maple=.2, globe=.1, locust=.1), v)[tiny]
        up = (tall[i]+.4)/H[code[i]]; side = np.clip(r[i]/W_[code[i]], up/1.38, up/.72); side = np.clip(side, .25, 5.); s[i] = (np.floor(side*50)+.05+.9*np.clip((up/side-.7)/.7, 0, 1))/50      # its place between two fiftieths tells how much taller than wide
    return code*8+s
