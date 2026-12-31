"""usage: shops.py <osm_dir> <data_dir> <font.ttf>      run after traffic.py and before details.py
A shopfront for every mapped shop, cafe, restaurant, pharmacy, bank ... (osm/s.q -> s.json), on the street wall nearest to its
mapped spot, with a sign saying what it is (kinds, never names), and terraces where outdoor seating is mapped.
Writes shops.bin/json (geometry), shop_spans.bin (which stretch of which wall is taken) and shops.png (rooms, displays, words)."""
import math
import io, json, sys, re, math
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
sys.path.insert(0, str(Path(__file__).parent)); OUT = Path(sys.argv[2]); FONT = sys.argv[3]
names = json.load(open(OUT/'inst_kinds.json')); CAFE = names.index('cafe'); inst = np.fromfile(OUT/'inst.bin', np.float32).reshape(-1, 8); inst = inst[inst[:, 0] != CAFE]; inst.tofile(OUT/'inst.bin')      # guessed terraces out
from citymap import *
import meshio
from region import seed
BAKERY, COFFEE, FOOD, BAR, GROCER, CLOTHES, SHOES, BOOKS, BEAUTY, PHARMA, JEWEL, FLOWER, TECH, OFFICE, HOME, VACANT = range(16)
WORDS = {'bakery': ('PÉKSÉG', BAKERY), 'pastry': ('CUKRÁSZDA', BAKERY), 'confectionery': ('ÉDESSÉG', BAKERY), 'chocolate': ('CSOKOLÁDÉ', BAKERY), 'ice_cream': ('FAGYLALT', BAKERY), 'cafe': ('KÁVÉZÓ', COFFEE), 'coffee': ('KÁVÉ', COFFEE), 'tea': ('TEAHÁZ', COFFEE),
 'restaurant': ('ÉTTEREM', FOOD), 'fast_food': ('GYORSÉTTEREM', FOOD), 'pub': ('SÖRÖZŐ', BAR), 'bar': ('BÁR', BAR), 'nightclub': ('KLUB', BAR), 'wine': ('BOROZÓ', BAR), 'alcohol': ('ITALBOLT', BAR), 'beverages': ('ITALOK', BAR), 'casino': ('KASZINÓ', BAR),
 'convenience': ('ÉLELMISZER', GROCER), 'supermarket': ('SZUPERMARKET', GROCER), 'general': ('VEGYESBOLT', GROCER), 'deli': ('CSEMEGE', GROCER), 'butcher': ('HENTES', GROCER), 'greengrocer': ('ZÖLDSÉG-GYÜMÖLCS', FLOWER), 'farm': ('TERMELŐI BOLT', FLOWER), 'health_food': ('BIOBOLT', GROCER), 'cheese': ('SAJTBOLT', GROCER), 'nutrition_supplements': ('VITAMIN', PHARMA), 'herbalist': ('GYÓGYNÖVÉNY', PHARMA),
 'clothes': ('RUHA', CLOTHES), 'fabric': ('MÉTERÁRU', CLOTHES), 'tailor': ('VARRODA', CLOTHES), 'second_hand': ('HASZNÁLTRUHA', CLOTHES), 'charity': ('ADOMÁNYBOLT', CLOTHES), 'boutique': ('BUTIK', CLOTHES), 'shoes': ('CIPŐ', SHOES), 'bag': ('TÁSKA', SHOES), 'shoemaker': ('CIPÉSZ', SHOES), 'leather': ('BŐRÁRU', SHOES),
 'books': ('KÖNYVESBOLT', BOOKS), 'stationery': ('PAPÍR-ÍRÓSZER', BOOKS), 'copyshop': ('FÉNYMÁSOLÁS', BOOKS), 'newsagent': ('ÚJSÁG', BOOKS), 'music': ('HANGLEMEZ', BOOKS), 'musical_instrument': ('HANGSZER', BOOKS), 'library': ('KÖNYVTÁR', BOOKS), 'art': ('GALÉRIA', JEWEL), 'frame': ('KÉPKERET', JEWEL), 'toys': ('JÁTÉK', HOME), 'craft': ('KÉZMŰVES', JEWEL),
 'hairdresser': ('FODRÁSZ', BEAUTY), 'beauty': ('SZÉPSÉGSZALON', BEAUTY), 'cosmetics': ('KOZMETIKA', BEAUTY), 'massage': ('MASSZÁZS', BEAUTY), 'tattoo': ('TETOVÁLÁS', BEAUTY), 'perfumery': ('ILLATSZER', BEAUTY), 'chemist': ('DROGÉRIA', BEAUTY), 'hairdresser_supply': ('FODRÁSZKELLÉK', BEAUTY), 'pharmacy': ('GYÓGYSZERTÁR', PHARMA), 'optician': ('OPTIKA', PHARMA), 'medical_supply': ('GYÓGYÁSZATI BOLT', PHARMA), 'hearing_aids': ('HALLÓKÉSZÜLÉK', PHARMA),
 'jewelry': ('ÉKSZER', JEWEL), 'watches': ('ÓRÁS', JEWEL), 'gift': ('AJÁNDÉK', JEWEL), 'antiques': ('ANTIKVITÁS', JEWEL), 'pawnbroker': ('ZÁLOGHÁZ', JEWEL), 'florist': ('VIRÁG', FLOWER), 'garden_centre': ('KERTÉSZET', FLOWER), 'electronics': ('ELEKTRONIKA', TECH), 'mobile_phone': ('MOBILTELEFON', TECH), 'computer': ('SZÁMÍTÓGÉP', TECH), 'electronics_repair': ('SZERVIZ', TECH), 'photo': ('FOTÓ', TECH), 'hifi': ('HANGTECHNIKA', TECH),
 'bank': ('BANK', OFFICE), 'bureau_de_change': ('PÉNZVÁLTÓ', OFFICE), 'post_office': ('POSTA', OFFICE), 'estate_agent': ('INGATLAN', OFFICE), 'travel_agency': ('UTAZÁSI IRODA', OFFICE), 'travel_agent': ('UTAZÁSI IRODA', OFFICE), 'insurance': ('BIZTOSÍTÓ', OFFICE), 'ticket': ('JEGYIRODA', OFFICE), 'lottery': ('LOTTÓ', OFFICE), 'tobacco': ('DOHÁNYBOLT', VACANT), 'funeral_directors': ('KEGYELETI IRODA', OFFICE), 'theatre': ('SZÍNHÁZ', OFFICE), 'cinema': ('MOZI', OFFICE),
 'furniture': ('BÚTOR', HOME), 'interior_decoration': ('LAKBERENDEZÉS', HOME), 'hardware': ('VASÁRU', HOME), 'doityourself': ('BARKÁCSBOLT', HOME), 'houseware': ('HÁZTARTÁSI BOLT', HOME), 'variety_store': ('APRÓCIKK', HOME), 'lighting': ('LÁMPA', HOME), 'kitchen': ('KONYHA', HOME), 'paint': ('FESTÉK', HOME), 'bicycle': ('KERÉKPÁR', HOME), 'sports': ('SPORTBOLT', HOME), 'pet': ('ÁLLATELEDEL', HOME), 'pet_grooming': ('KUTYAKOZMETIKA', BEAUTY), 'laundry': ('MOSODA', HOME), 'dry_cleaning': ('TISZTÍTÓ', CLOTHES), 'key_cutter': ('KULCSMÁSOLÁS', HOME), 'glaziery': ('ÜVEGES', HOME), 'bed': ('MATRAC', HOME), 'carpet': ('SZŐNYEG', HOME), 'curtain': ('FÜGGÖNY', HOME), 'car_repair': ('AUTÓSZERVIZ', HOME), 'car_parts': ('AUTÓALKATRÉSZ', HOME), 'tyres': ('GUMISZERVIZ', HOME), 'vacant': ('KIADÓ', VACANT)}
OTHER = ('ÜZLET', HOME); LIST = sorted({w for w, _ in WORDS.values()} | {OTHER[0]}); assert len(LIST) <= 128
BIG = {'supermarket': 9, 'restaurant': 6.2, 'bank': 7, 'post_office': 7, 'furniture': 6.5, 'pharmacy': 5.4, 'clothes': 5, 'books': 5, 'cafe': 5, 'pub': 5, 'library': 6, 'theatre': 6, 'cinema': 6}
SMALL = {'tobacco': 2.9, 'bureau_de_change': 2.9, 'key_cutter': 2.7, 'lottery': 2.7, 'shoemaker': 2.7, 'watches': 2.9, 'ice_cream': 3.0}
LATE = {'restaurant', 'fast_food', 'pub', 'bar', 'nightclub', 'cafe', 'convenience', 'casino', 'theatre', 'cinema', 'supermarket', 'ice_cream'}
rng = np.random.default_rng(seed(37)); by = defaultdict(list); lost = Counter(); addr = {}
for f in ('b', 'b2'):
    for e in json.load(open(SRC/f'{f}.json'))['elements']:
        if 'addr:street' in (e.get('tags') or {}): addr[e['id']] = e['tags']['addr:street']
seen = set(); FR = {}
for e in json.load(open(SRC/'s.json'))['elements']:
    t = e['tags']; p = e.get('center', e); lv = str(t.get('level', '0')).split(';')
    if '0' not in lv or t.get('indoor') in ('yes', 'room') or 'lat' not in p: lost['other floor'] += 1; continue
    kind = t.get('shop') or t.get('amenity') or t.get('craft') or t.get('office')
    if kind in ('doctors', 'dentist', 'clinic', 'lawyer', 'notary', 'mall', 'vending_machine', 'erotic', 'car') or (e['type'] != 'node' and t.get('building') and kind not in WORDS): lost['no shopfront'] += 1; continue
    x, z = proj(p['lat'], p['lon']); pt = Point(x, z)
    if not WORLD.contains(pt): continue
    c = build_t.query_nearest(pt, max_distance=7, all_matches=True); c = [int(i) for i in c if i < len(rec) and not rec[i]['part'] and not rec[i].get('big') and not rec[i]['m'] and rec[i]['h'] > 4.4]
    if not c: lost['no building'] += 1; continue
    i = max(c, key=lambda i: rec[i]['a']); FR.setdefault(i, fronts(i)); best = None
    for w in FR[i]:
        L, p0, d, o, k = w; u = float((np.array([x, z])-p0) @ d); dist = math.hypot(max(-u, 0, u-L), float((np.array([x, z])-p0) @ o))
        if L > 4.5 and (best is None or dist < best[0]): best = (dist, k, u)
    if best is None or best[0] > 45: lost['no street wall'] += 1; continue
    word, cat = WORDS.get(kind, OTHER); key = (i, best[1], word, round(best[2]))
    if key in seen: continue
    seen.add(key); by[i, best[1]].append(dict(u=best[2], w=BIG.get(kind, SMALL.get(kind, 3.9)), word=word, cat=cat, late=kind in LATE, seat=t.get('outdoor_seating') in ('yes', 'terrace', 'sidewalk', 'street', 'pedestrian_zone'), kind=kind, dist=best[0], id=e['id']))
V, C = [], []      # position; uv, uv2 (kind, seed), rgba
def tri(q, uv, kind, seed, col):
    for k in (0, 1, 2, 0, 2, 3): V.append(q[k]); C.append((*uv[k], kind, seed, *col))
def words_uv(w): k = LIST.index(w); x, y = k % 4*512, 2048+k//4*64; return x, y
FRAME = [(.10, .13, .11), (.17, .10, .06), (.08, .08, .085), (.34, .32, .28), (.09, .12, .19), (.24, .08, .07)]
BOARD = {BAKERY: [(.34, .20, .09), (.62, .55, .42)], COFFEE: [(.13, .08, .055), (.10, .17, .13)], FOOD: [(.28, .06, .05), (.12, .11, .10), (.40, .31, .15)], BAR: [(.07, .13, .09), (.11, .07, .05)], GROCER: [(.10, .27, .12), (.44, .08, .06)], CLOTHES: [(.07, .07, .075), (.55, .52, .47)], SHOES: [(.23, .13, .08), (.10, .10, .11)], BOOKS: [(.09, .15, .26), (.29, .10, .08)], BEAUTY: [(.40, .22, .27), (.09, .09, .10), (.55, .51, .49)], PHARMA: [(.06, .28, .17), (.60, .62, .60)], JEWEL: [(.09, .08, .15), (.24, .18, .08)], FLOWER: [(.12, .26, .11)], TECH: [(.08, .18, .36), (.10, .10, .11)], OFFICE: [(.09, .19, .34), (.12, .13, .15)], HOME: [(.36, .23, .07), (.17, .22, .26)], VACANT: [(.27, .17, .10)]}
spans, chairs, placed = [], [], Counter()
def shop(wall, a, w, s, b):
    L, p0, d, o, _ = wall; m = p0+d*(a+w/2); y = max(b['y'], level(*(m+o*.7))-.02); sd = float(np.random.default_rng(s['id'] % 2**32).random()); r = np.random.default_rng((s['id'] % 2**32, 5)); fr = FRAME[int(r.integers(6))]; bd = BOARD[s['cat']][int(r.integers(len(BOARD[s['cat']])))]
    ends = [level(*(p0+d*(a+q)+o*.4)) for q in (.1, w-.1)]; low = min(ends+[y])-y-.25
    P = lambda u, h, out: (p0[0]+d[0]*(a+u)+o[0]*out, y+h, p0[1]+d[1]*(a+u)+o[1]*out)
    left = (d[0]*o[1]-d[1]*o[0]) > 0      # does u run to the right for somebody in the street?
    def face(u0, u1, h0, h1, z, uv, kind, col): q = [P(u0, h0, z), P(u1, h0, z), P(u1, h1, z), P(u0, h1, z)]; tri(q, uv, kind, sd, col)
    def solid(u0, u1, h0, h1, z0, z1, col):
        uv = [(0, 0)]*4; k = (*col, 1.); face(u0, u1, h0, h1, z1, uv, 0, k)
        for h, side in ((h0, 0), (h1, 1)): tri([P(u0, h, z0), P(u1, h, z0), P(u1, h, z1), P(u0, h, z1)], uv, 0, sd, k)
        for u in (u0, u1): tri([P(u, h0, z0), P(u, h0, z1), P(u, h1, z1), P(u, h1, z0)], uv, 0, sd, k)
    # glass: uv = metres from the left as seen from the street
    ux = lambda u: u if left else w-u
    stone = (.30, .28, .24); col = (w/10, (s['cat']+.5)/32, 1. if s['late'] or r.random() < .30 else 0., 1.); face(.14, w-.14, .06, 2.62, .035, [(ux(.14), .06), (ux(w-.14), .06), (ux(w-.14), 2.62), (ux(.14), 2.62)], 1, col)
    n = max(1, round((w-.28)/1.45)); pw = (w-.28)/n; door = int(r.integers(n))
    for k in range(n):
        x0 = .14+k*pw
        if k != door: solid(x0, x0+pw, low, .48, 0, .11, stone if r.random() < .5 else fr); solid(x0, x0+pw, .48, .53, 0, .15, fr)
        else: solid(x0, x0+pw, low, .07, 0, .20, stone); solid(x0+.10, x0+.16, .07, 2.12, 0, .07, fr); solid(x0+pw-.16, x0+pw-.10, .07, 2.12, 0, .07, fr); solid(x0+.10, x0+pw-.10, .07, .30, 0, .06, fr); solid(x0+pw-.26, x0+pw-.23, .85, 1.35, .05, .12, (.42, .36, .22))
        if k: solid(x0-.03, x0+.03, .07, 2.62, 0, .08, fr)
    solid(.14, w-.14, 2.12, 2.18, 0, .08, fr)      # transom
    for u in (0, w-.14): solid(u, u+.14, low, 2.66, 0, .15, fr)
    solid(0, w, 2.62, 3.16, 0, .17, bd); solid(-.04, w+.04, 3.16, 3.23, 0, .24, fr)
    lw = min(w-.3, 3.3); lh = lw/8; lh = min(lh, .40); lw = lh*8; X, Y = words_uv(s['word']); u0, u1 = w/2-lw/2, w/2+lw/2; e = [X+1, X+511] if left else [X+511, X+1]
    face(u0, u1, 2.89-lh/2, 2.89+lh/2, .178, [(e[0], Y+63), (e[1], Y+63), (e[1], Y+1), (e[0], Y+1)], 2, (*bd, 1.))
    if s['cat'] == PHARMA and s['kind'] == 'pharmacy' or r.random() < .26:      # sign hanging out over the pavement
        u = .3; cx, cy = s['cat'] % 8*256, 1536+s['cat']//8*256; g = (.05, .35, .16) if s['kind'] == 'pharmacy' else bd
        if s['kind'] == 'pharmacy': cx, cy = 0, 4032
        solid(u-.02, u+.02, 2.98, 3.02, .15, .95, (.03, .03, .03)); solid(u-.035, u+.035, 2.36, 2.94, .33, .91, g)
        for q, z0, z1 in ((u-.037, .35, .89), (u+.037, .89, .35)):
            f = (z0, z1) if left else (z1, z0); s1 = 62 if s['kind'] == 'pharmacy' else 254
            tri([P(q, 2.38, f[0]), P(q, 2.38, f[1]), P(q, 2.92, f[1]), P(q, 2.92, f[0])], [(cx+2, cy+s1), (cx+s1, cy+s1), (cx+s1, cy+2), (cx+2, cy+2)], 4, sd, (*g, 1. if s['kind'] == 'pharmacy' else .5))
    if r.random() < (.45 if s['cat'] in (BAKERY, COFFEE, FOOD, FLOWER) else .16):      # awning
        c = [(.42, .07, .06), (.08, .22, .13), (.62, .56, .44), (.09, .13, .28)][int(r.integers(4))]; st = 1. if r.random() < .5 else 0.
        tri([P(.1, 2.60, .18), P(w-.1, 2.60, .18), P(w-.1, 2.28, 1.25), P(.1, 2.28, 1.25)], [(0, 0), (w, 0), (w, 1), (0, 1)], 3, sd, (*c, st)); tri([P(.1, 2.28, 1.25), P(w-.1, 2.28, 1.25), P(w-.1, 2.08, 1.25), P(.1, 2.08, 1.25)], [(0, 1), (w, 1), (w, 1.2), (0, 1.2)], 3, sd, (*c, st))
        for u in (.12, w-.12): solid(u-.012, u+.012, 2.26, 2.29, .15, 1.24, (.05, .05, .05))
    spans.append((*(p0+d*a), *(p0+d*(a+w)), -(1000.+y))); placed[s['kind']] += 1
    if s['seat']:
        got = 0
        for q in np.arange(1.2, max(w, 5)+2.4, 2.4):
            for off in (1.75, 2.6, 4.2):
                c = p0+d*(a+q)+o*off
                if (on(walk_t, *c) or on(ped_t, *c)) and not near(drive_t, *(c+o*.7), .5) and clear(*c, 1.0): grid[int(c[0]//6), int(c[1]//6)].append((*c, 1.0)); chairs.append((CAFE, c[0], level(*c), c[1], math.atan2(*o)+rng.uniform(-.12, .12), 0., 1., rng.random())); got += 1; break
            if got >= 5: break
PASS = np.fromfile(OUT/'passages.bin', np.float32).reshape(-1, 5).astype(float)      # openings of passages.py
DRIVE = np.fromfile(OUT/'door_spans.bin', np.float32).reshape(-1, 5).astype(float) if (OUT/'door_spans.bin').exists() else np.zeros((0, 5)); DRIVE = DRIVE[(DRIVE[:, 4] >= 4) & (DRIVE[:, 4] < 5)]      # garage doors of doors.py
def openings(P, wall, L): return [sorted(((q[:2]-wall[1])@wall[2], (q[2:4]-wall[1])@wall[2])) for q in P[np.hypot(*((P[:, :2]+P[:, 2:4])/2-wall[1]-wall[2]*L/2).T) < L/2+1] if max(abs((q[:2]-wall[1])@wall[3]), abs((q[2:4]-wall[1])@wall[3])) < .3]
for (i, k), S in by.items():
    wall = next(w for w in FR[i] if w[4] == k); L = wall[0]; b = rec[i]; m = 1.4 if L > 8 else .6; room = L-2*m; hole = openings(PASS, wall, L); gate = L > 9 and b['f'] >= 2 and not hole; hole += openings(DRIVE, wall, L); y_top = b['y']+b['h']
    S.sort(key=lambda s: s['dist'])
    while S and sum(max(2.6, min(s['w'], 3.0))+.12 for s in S)+(2.9 if gate and L > 13 else 0) > room+.12: lost['wall full'] += 1; S.pop()
    if not S: continue
    items = [dict(s) for s in S]
    if gate and (L > 13 or sum(3.0 for s in S)+2.9 < room): items.append(dict(u=L/2, w=2.9, gate=1))
    over = sum(s['w']+.12 for s in items)-.12-room
    if over > 0:      # everybody gives way in proportion
        slack = sum(max(s['w']-2.6, 0) for s in items if 'gate' not in s); f = min(over/max(slack, 1e-6), 1.)
        for s in items:
            if 'gate' not in s: s['w'] -= max(s['w']-2.6, 0)*f
    items.sort(key=lambda s: s['u']); pos = m; at = []
    for s in items: a = max(pos, s['u']-s['w']/2); at.append(a); pos = a+s['w']+.12
    end = L-m
    for j in range(len(items)-1, -1, -1): at[j] = min(at[j], end-items[j]['w']); end = at[j]-.12
    for s, a in zip(items, at):
        if 'gate' in s: p, d = wall[1], wall[2]; spans.append((*(p+d*a), *(p+d*(a+s['w'])), 1.)); continue
        if any(a < q1+.35 and a+s['w'] > q0-.35 for q0, q1 in hole): lost['passage'] += 1; continue
        c = wall[1]+wall[2]*(a+s['w']/2)+wall[3]*.7
        if math.dist(c, (746.9, -343.1)) < 40 and abs((c[0]-746.9)*.772-(c[1]+343.1)*.635) < 4: continue      # the Klauzál hall's front is modelled
        if any(abs((c[0]-a[0])*(z[1]-a[1])-(c[1]-a[1])*(z[0]-a[0]))/math.dist(a, z) < 3 and math.dist(c, ((a[0]+z[0])/2, (a[1]+z[1])/2)) < math.dist(a, z)/2+1
               for a, z in (((563.8, 598.9), (603.3, 587.7)), ((388.5, 445.0), (396.2, 464.6)), ((260.7, -31.8), (291.7, -8.3)), ((-461.7, -304.6), (-431.7, -309.2)), ((-427.4, -306.0), (-424.1, -281.6)))): continue      # modelled fronts
        if y_top-level(*c) < 3.5: lost['too low'] += 1; continue
        foot = LineString([wall[1]+wall[2]*(a+q)+wall[3]*.15 for q in (.08, s['w']-.08)])
        if len(drive_t.query(foot, predicate='intersects')) or len(build_t.query(foot, predicate='intersects')) or len(tram_t.query(foot, predicate='dwithin', distance=1.35)): lost['in the way'] += 1; continue
        shop(wall, a, s['w'], s, b)
np.asarray(spans, np.float32).tofile(OUT/'shop_spans.bin'); np.concatenate([inst, np.asarray(chairs, np.float32).reshape(-1, 8)]).tofile(OUT/'inst.bin')
v, c = np.asarray(V, np.float32).reshape(-1, 3), np.asarray(C, np.float32).reshape(-1, 8); t = v.reshape(-1, 3, 3).mean(1); key = np.floor(t[:, [0, 2]]/250).astype(int); order = np.lexsort(key.T[::-1]); cut = np.flatnonzero(np.any(np.diff(key[order], axis=0), 1))+1; off = 0; idx = []
with io.BytesIO() as f:
    for part in np.split(order, cut) if len(v) else []:
        sel = (part[:, None]*3+np.arange(3)).ravel(); u, inv = np.unique(np.concatenate([v[sel], c[sel]], 1), axis=0, return_inverse=True)
        for q in (u[:, :3], u[:, 3:5], u[:, 5:7], u[:, 7:]): f.write(np.ascontiguousarray(q, np.float32).tobytes())
        f.write(inv.ravel().astype(np.int32).tobytes()); idx.append([*map(int, key[part[0]]), off, len(u), len(sel)]); off += len(u)*44+len(sel)*4
    meshio.save_bytes(OUT/'shops.bin', f.getvalue())
json.dump(idx, open(OUT/'shops.json', 'w')); print('shopfronts', sum(placed.values()), 'tris', len(v)//3, 'terrace tables', len(chairs), 'left out', dict(lost), '\nmost common', placed.most_common(8))
# ---- picture sheet: 16 back walls (512 x 384), 16 window displays (256 x 256), words (512 x 64)
im = Image.new('RGBA', (2048, 4096), (0, 0, 0, 0)); d = ImageDraw.Draw(im); r = np.random.default_rng(4); R = lambda a, b: int(r.integers(a, b)); pick = lambda *a: a[R(0, len(a))]
def shelves(x, y, x0, x1, ys, item, wood='#6b4a2e'):
    for h in ys:
        q = x0
        while q < x1-6: q += item(x+q, y+h)
        d.rectangle([x+x0, y+h, x+x1, y+h+5], fill=wood)
def boxes(cols, w, h, gap=2):
    def f(X, Y): a, b = R(*w), R(*h); d.rectangle([X, Y-b, X+a, Y], fill=pick(*cols)); return a+gap
    return f
def bottle(cols): return lambda X, Y: (d.rectangle([X, Y-26, X+9, Y], fill=(k := pick(*cols))), d.rectangle([X+3, Y-38, X+6, Y-26], fill=k), 13)[2]
def loaf(X, Y): a = R(24, 44); d.ellipse([X, Y-20, X+a, Y+8], fill=pick('#b8742e', '#c98a3f', '#9c5c22', '#d6a35c')); return a+3
def lamps(x, y, n, c='#ffe7b0'): [(d.line([(x+(k+.5)*512/n, y), (x+(k+.5)*512/n, y+60)], fill='#222222', width=2), d.ellipse([x+(k+.5)*512/n-16, y+54, x+(k+.5)*512/n+16, y+82], fill=c)) for k in range(n)]
def table(X, Y, c='#5a3a22'): d.rectangle([X, Y-52, X+70, Y-46], fill=c); d.rectangle([X+32, Y-46, X+38, Y], fill='#222222'); [d.rectangle([q, Y-72, q+20, Y-30], fill=c) or d.rectangle([q, Y-30, q+3, Y], fill=c) or d.rectangle([q+17, Y-30, q+20, Y], fill=c) for q in (X-26, X+76)]
def dress(X, Y): a = R(10, 20); d.rectangle([X, Y, X+a, Y+R(60, 100)], fill=pick('#7a2430', '#2a3a5a', '#d8d0c0', '#222226', '#4f6a4a', '#b88a4a', '#8a5a78')); return a+2
WALL = ['#e2cfa8', '#59443a', '#8a4a38', '#3a2a22', '#dedcd2', '#d9d4ca', '#cbb89a', '#a88a62', '#e6dcd8', '#eef2ee', '#4a3f52', '#c9d6b8', '#dfe5ea', '#d6dade', '#cfc4ae', '#8d8a84']; BK = ['#7a2222', '#22406a', '#2f5a3a', '#c8b48a', '#8a5a2a', '#403050', '#d8d2c4', '#b04a2a']
for c in range(16):
    x, y = c % 4*512, c//4*384; d.rectangle([x, y, x+511, y+383], fill=WALL[c])
    if c == BAKERY: shelves(x, y, 30, 480, (110, 165, 220), loaf); d.rectangle([x, y+270, x+511, y+383], fill='#7d5a38'); d.rectangle([x+20, y+282, x+490, y+330], fill='#d9e2e0'); shelves(x, y, 30, 480, (322,), loaf)
    elif c == COFFEE: lamps(x, y, 5); shelves(x, y, 60, 300, (130, 180), boxes(['#e8e2d4', '#c8a878', '#a83a2a', '#2a2a2a'], (12, 26), (14, 34))); d.rectangle([x+330, y+96, x+480, y+186], fill='#1f2622'); [d.line([(x+345, y+112+k*14), (x+R(400, 465), y+112+k*14)], fill='#e8e4d8', width=3) for k in range(5)]; d.rectangle([x+30, y+250, x+330, y+383], fill='#3c281c'); d.rectangle([x+80, y+210, x+150, y+250], fill='#9aa0a2'); table(x+390, y+380)
    elif c == FOOD: lamps(x, y, 4); [d.rectangle([x+40+k*160, y+110, x+130+k*160, y+190], fill=pick('#c8a45a', '#3a4a5a', '#d8cdb8'), outline='#2a1a12', width=6) for k in range(3)]; [table(x+50+k*160, y+382) for k in range(3)]; d.rectangle([x, y+262, x+511, y+268], fill='#5a2a20')
    elif c == BAR: lamps(x, y, 6, '#ffb860'); shelves(x, y, 40, 470, (140, 200, 258), bottle(['#2f5a34', '#8a4a1a', '#d8c890', '#5a1a1a', '#d0d8d8']), '#1f140e'); d.rectangle([x, y+290, x+511, y+383], fill='#5a321a'); d.rectangle([x, y+284, x+511, y+292], fill='#a8743a')
    elif c in (GROCER, PHARMA, HOME): shelves(x, y, 12, 500, (100, 158, 216, 274, 332, 378), boxes({GROCER: ['#c23a2a', '#e0b030', '#3a7a3a', '#2a5a9a', '#e8e4da', '#d87a2a'], PHARMA: ['#ffffff', '#cfe4d8', '#9ac4b0', '#e8d8a8', '#a8c8e0'], HOME: ['#a86a32', '#4a6a7a', '#d8cdb8', '#8a2f2a', '#5a5a5a', '#c89a3a']}[c], (14, 34) if c != HOME else (20, 56), (22, 46)), '#c8c8c4')
    elif c == CLOTHES: [(d.rectangle([x+20, y+h, x+490, y+h+4], fill='#333333'), [None for q in iter(lambda s=[24]: s.__setitem__(0, s[0]+dress(x+s[0], y+h+4)) or (s[0] > 470), True)]) for h in (90, 230)]
    elif c == SHOES: shelves(x, y, 20, 490, (110, 170, 230, 290, 350), lambda X, Y: (d.polygon([(X, Y), (X, Y-20), (X+12, Y-20), (X+20, Y-10), (X+38, Y-6), (X+38, Y)], fill=pick('#2a1a12', '#7a4a22', '#1a1a1c', '#a82a2a', '#d8cdb8')), 48)[1], '#e8e0d0')
    elif c == BOOKS: shelves(x, y, 8, 504, (80, 138, 196, 254, 312, 370), boxes(BK, (5, 13), (34, 50), 1), '#5a3a20')
    elif c == BEAUTY: [(d.rounded_rectangle([x+40+k*160, y+90, x+140+k*160, y+250], 10, fill='#c4d4da', outline='#c8a45a', width=5), d.rounded_rectangle([x+58+k*160, y+276, x+122+k*160, y+350], 12, fill='#241c20'), d.rectangle([x+86+k*160, y+350, x+94+k*160, y+383], fill='#999999')) for k in range(3)]; shelves(x, y, 20, 490, (268,), boxes(['#e8b8c0', '#ffffff', '#5a3a4a'], (8, 14), (10, 22), 14))
    elif c == JEWEL: [(d.rectangle([x+30+k*120, y+80, x+120+k*120, y+180], fill=pick('#1c2438', '#5a4a2a', '#8a9a8a', '#a8583a'), outline='#c8a040', width=7)) for k in range(4)]; d.rectangle([x, y+270, x+511, y+383], fill='#2a1f18'); d.rectangle([x+16, y+240, x+496, y+290], fill='#b8c4c8'); [d.ellipse([x+q, y+264, x+q+10, y+274], fill='#e8c860') for q in range(30, 480, 24)]
    elif c == FLOWER: [(d.polygon([(X-14, Y), (X+14, Y), (X+20, Y-40), (X-20, Y-40)], fill='#6a7a7a'), [d.ellipse([X+R(-34, 26), Y-R(44, 96), X+R(-20, 40), Y-R(36, 60)], fill=pick('#3a6a2a', '#4f8a3a', '#d83a4a', '#f0c840', '#e87ab0', '#f4f0ea')) if False else d.ellipse([(a := X+R(-34, 20)), (b := Y-R(52, 100)), a+16, b+16], fill=pick('#3a6a2a', '#4f8a3a', '#2f5a24', '#d83a4a', '#f0c840', '#e87ab0', '#f4f0ea')) for _ in range(26)]) for Y in (y+170, y+275, y+380) for X in range(x+45, x+500, 70)]
    elif c == TECH: [(d.rectangle([x+20+k*125, y+90, x+130+k*125, y+158], fill='#101418'), d.rectangle([x+25+k*125, y+95, x+125+k*125, y+150], fill=pick('#3a8ad0', '#40b090', '#d08040', '#7a50c0'))) for k in range(4)]; shelves(x, y, 20, 490, (230, 290, 350), boxes(['#22262a', '#e8eaec', '#5a6068', '#2a6ab0'], (16, 40), (18, 40), 6), '#b8bcc0')
    elif c == OFFICE: d.rectangle([x+30, y+90, x+250, y+190], fill='#2a5a8a'); d.rectangle([x+300, y+80, x+470, y+200], fill='#f4f4f0'); [d.rectangle([x+312+k*52, y+92, x+356+k*52, y+188], fill=pick('#c8d4dc', '#e0c8a0', '#a8c0a8')) for k in range(3)]; d.rectangle([x+20, y+280, x+490, y+383], fill='#8a6a48'); [(d.rectangle([x+80+k*150, y+240, x+130+k*150, y+274], fill='#1a1c20')) for k in range(3)]
    else: d.rectangle([x, y+200, x+511, y+383], fill='#7a766e'); d.rectangle([x+300, y+250, x+360, y+380], fill='#a89a80')
back = im.crop((0, 0, 2048, 1536)).filter(ImageFilter.GaussianBlur(.8)); im.paste(back, (0, 0))
for c in range(16):
    x, y = c % 8*256, 1536+c//8*256; base = y+250
    if c == BAKERY: [(d.ellipse([x+10+k*80, base-46, x+84+k*80, base+6], fill='#8a5a2c'), [d.ellipse([x+14+k*80+q*14, base-62-R(0, 14), x+40+k*80+q*14, base-34], fill=pick('#c98a3f', '#b8742e', '#e0b26a')) for q in range(4)]) for k in range(3)]
    elif c == COFFEE: d.rectangle([x+30, base-60, x+110, base], fill='#4a2f1e'); d.ellipse([x+45, base-100, x+95, base-58], fill='#f0ece2'); d.ellipse([x+88, base-92, x+112, base-68], outline='#f0ece2', width=6); [d.ellipse([x+160+R(-24, 24), base-R(60, 130), x+190+R(-24, 24), base-R(30, 60)], fill='#3f6a34') if False else d.ellipse([(a := x+R(140, 200)), (b := base-R(50, 130)), a+30, b+24], fill=pick('#3f6a34', '#2f5228', '#558544')) for _ in range(16)]; d.polygon([(x+160, base-44), (x+210, base-44), (x+202, base), (x+168, base)], fill='#b0603a')
    elif c == FOOD: d.rectangle([x+20, base-130, x+100, base], fill='#22262a'); [d.line([(x+30, base-118+k*13), (x+R(60, 92), base-118+k*13)], fill='#f0ece2', width=4) for k in range(8)]; d.rectangle([x+130, base-20, x+240, base-14], fill='#f2efe6'); d.rectangle([x+180, base-14, x+190, base], fill='#444444'); [d.polygon([(q-9, base-58), (q+9, base-58), (q+2, base-36), (q-2, base-36)], fill='#e4ecee') or d.line([(q, base-36), (q, base-20)], fill='#e4ecee', width=3) for q in (x+155, x+215)]
    elif c == BAR: [d.rectangle([x+10+k*27, base-54, x+28+k*27, base], fill=(q := pick('#2f5a34', '#8a4a1a', '#5a1a1a', '#c8a850'))) or d.rectangle([x+15+k*27, base-82, x+23+k*27, base-54], fill=q) for k in range(9)]
    elif c == GROCER: [[d.ellipse([x+8+k*62+q % 4*13, base-34-q//4*12, x+24+k*62+q % 4*13, base-18-q//4*12], fill=['#d83a2a', '#e8a020', '#6aa030', '#e8d040'][k]) for q in range(12)] and d.rectangle([x+4+k*62, base-22, x+60+k*62, base], fill='#a87a48') for k in range(4)]
    elif c == CLOTHES: [(d.ellipse([q-9, base-172, q+9, base-148], fill='#e0d4c4'), d.polygon([(q-24, base-140), (q+24, base-140), (q+15, base-90), (q+30, base-24), (q-30, base-24), (q-15, base-90)], fill=k), d.rectangle([q-2, base-24, q+2, base], fill='#888888')) for q, k in ((x+48, '#7a2430'), (x+128, '#d8cdb0'), (x+208, '#26344e'))]
    elif c == SHOES: [(d.rectangle([x+8+k*62, base-h, x+58+k*62, base], fill='#e8e2d6'), d.polygon([(x+12+k*62, base-h), (x+12+k*62, base-h-26), (x+26+k*62, base-h-26), (x+36+k*62, base-h-12), (x+55+k*62, base-h-7), (x+55+k*62, base-h)], fill=pick('#3a2214', '#161618', '#a82a2a', '#8a5a2a'))) for k, h in enumerate((30, 70, 46, 86))]
    elif c == BOOKS: [d.rectangle([x+6+k*41, base-(h := R(46, 78)), x+40+k*41, base], fill=pick(*BK)) or d.rectangle([x+12+k*41, base-h+10, x+34+k*41, base-h+18], fill='#f0e8d0') for k in range(6)]
    elif c == BEAUTY: d.rectangle([x+20, base-150, x+110, base-10], fill='#e8c8c8'); d.ellipse([x+42, base-124, x+88, base-66], fill='#4a2a24'); d.ellipse([x+50, base-110, x+80, base-68], fill='#e8c0a0'); [d.rectangle([x+136+k*24, base-R(24, 64), x+152+k*24, base], fill=pick('#ffffff', '#d87a90', '#3a3034', '#c8a45a')) for k in range(5)]
    elif c == PHARMA: d.rectangle([x+48, base-130, x+78, base-40], fill='#1c9a4a'); d.rectangle([x+18, base-100, x+108, base-70], fill='#1c9a4a'); [d.rectangle([x+130+k % 4*28, base-32-k//4*30, x+154+k % 4*28, base-4-k//4*30], fill=pick('#ffffff', '#a8d0bc', '#a8c8e0', '#e8d8a8')) for k in range(10)]
    elif c == JEWEL: [(d.polygon([(q-22, base), (q+22, base), (q+16, base-52), (q+7, base-78), (q-7, base-78), (q-16, base-52)], fill='#20202a'), d.arc([q-13, base-72, q+13, base-30], 0, 180, fill='#f0cc60', width=4), d.ellipse([q-4, base-34, q+4, base-26], fill='#d8f0f8')) for q in (x+44, x+128, x+212)]
    elif c == FLOWER: [(d.polygon([(q-16, base), (q+16, base), (q+22, base-40), (q-22, base-40)], fill='#7a8a8a'), [d.ellipse([(a := q+R(-34, 20)), (b := base-R(56, 120)), a+17, b+17], fill=pick('#3a6a2a', '#4f8a3a', '#2f5a24', '#d83a4a', '#f0c840', '#e87ab0')) for _ in range(26)]) for q in (x+44, x+128, x+212)]
    elif c == TECH: [d.rounded_rectangle([x+14+k*48, base-74, x+48+k*48, base-6], 5, fill='#14161a') or d.rectangle([x+18+k*48, base-68, x+44+k*48, base-14], fill=pick('#3a8ad0', '#40b090', '#d08040')) for k in range(5)]
    elif c == OFFICE: [d.rectangle([x+10+k*82, base-150, x+78+k*82, base-46], fill='#f4f4ee', outline='#2a5a8a', width=5) or [d.line([(x+20+k*82, base-134+q*14), (x+68+k*82, base-134+q*14)], fill='#8a8a88', width=4) for q in range(6)] for k in range(3)]
    elif c == HOME: d.ellipse([x+16, base-60, x+90, base], fill='#4a6a7a'); d.rectangle([x+44, base-84, x+62, base-60], fill='#4a6a7a'); d.polygon([(x+120, base-110), (x+180, base-110), (x+196, base-66), (x+104, base-66)], fill='#e8c878'); d.rectangle([x+146, base-66, x+154, base], fill='#5a4630'); d.rectangle([x+206, base-50, x+246, base], fill='#a8522a')
    else: [d.rectangle([x+k*64, y+8+R(0, 14), x+63+k*64, base+5], fill=pick('#b8a888', '#ada080', '#c4b698')) for k in range(4)]
f = lambda s: ImageFont.truetype(FONT, s)
for k, w in enumerate(LIST):
    s = 56
    while f(s).getlength(w) > 490: s -= 1
    assert k//4*64+2048 < 4032; d.text((k % 4*512+256, 2048+k//4*64+33), w, font=f(s), fill='#ffffff', anchor='mm')
d.rectangle([0, 4032, 63, 4095], fill='#0a5a2a'); d.rectangle([24, 4040, 40, 4088], fill='#ffffff'); d.rectangle([8, 4056, 56, 4072], fill='#ffffff')
im.save(OUT/'shops.png')
