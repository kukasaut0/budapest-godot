"""usage: details.py <osm_dir> <data_dir> <font.ttf>      run after build_data.py and traffic.py
Small things for the inner city: mapped street furniture (osm/m.q -> m.json), street-name plates and house numbers with
their real texts, pigeons, and the picture sheet with posters and signs. Writes detail.bin, detail_kinds.json, plates.bin/json,
plates.png, details.png. The poster columns guessed by streets.py are replaced by the mapped ones."""
import json, math, sys, re, meshio
from pathlib import Path
from collections import Counter, defaultdict
import numpy as np, shapely
from shapely.geometry import Point, LineString, Polygon, box
from shapely.strtree import STRtree
from PIL import Image, ImageDraw, ImageFont
sys.path.insert(0, str(Path(__file__).parent)); import streets
SRC, OUT, FONT = Path(sys.argv[1]), Path(sys.argv[2]), sys.argv[3]
WALK, ROAD = streets.WALK, streets.ROAD
KINDS = ['liftout', 'ticket', 'postbox', 'phone', 'recycle', 'water', 'clock', 'locker', 'charger', 'busstop', 'tramstop', 'cabinet', 'flagpole', 'info', 'planter', 'block', 'column', 'citylight', 'billboard',
         'bikeshare', 'yield', 'stop', 'zebra', 'hydrant', 'lid', 'metro', 'metrostair', 'pigeon', 'metrosign', 'metrolift', 'signpost', 'busstopb', 'zebrab']
HALF = dict(liftout=1.2, ticket=.25, postbox=.3, phone=.5, recycle=1.9, water=.3, clock=.2, locker=1.4, charger=.25, busstop=.2, busstopb=.25, tramstop=.2, cabinet=.6, flagpole=.15, info=.6, planter=.55, block=.5, column=.75, citylight=.7, billboard=2.6, bikeshare=2.6, hydrant=.2, metro=.2, metrosign=.2, metrolift=1.2, signpost=.12)      # free space needed
font = lambda s: ImageFont.truetype(FONT, s)
inst = np.fromfile(OUT/'inst.bin', np.float32).reshape(-1, 8); names = json.load(open(OUT/'inst_kinds.json')); inst = inst[inst[:, 0] != names.index('column')]; inst.tofile(OUT/'inst.bin')      # before citymap reads it
from citymap import *
from region import CORE, seed
rng = np.random.default_rng(seed(23)); HILLS = [json.load(open(OUT/f'{n}.json')) for n in ('hill', 'sas', 'orom')] if CORE else []      # these have their own boards (kissvab.py, sashegy.py, orom.py)
M = json.load(open(SRC/'m.json'))['elements']; F = json.load(open(SRC/'f.json'))['elements']
import subways
SUB = json.loads(subways.FILE.read_text()) if subways.FILE.exists() else dict(ways=[], lifts=[])
SUB_T = STRtree([LineString(np.reshape(q['p'], (-1, 2))) for q in SUB['ways'] if q['n'] and q['top']]+[Point(q[:2]) for q in SUB['lifts']])
def approach():      # nothing stands in front of the steps
    for q in SUB['ways']:
        if q['n'] and q['top']: a, b = np.array(q['p'][:2]), np.array(q['p'][2:4]); d = (b-a)/max(math.dist(a, b), .1); [grid[int(p[0]//6), int(p[1]//6)].append((p[0], p[1], 1.5)) for p in (a-d*k for k in (.3, 1.6, 2.8))]
approach()
def put(k, x, z, yaw): h = HALF.get(k, .1); out.append((KINDS.index(k), x, level(x, z), z, yaw, 0., 1., rng.random())); grid[int(x//6), int(z//6)].append((x, z, h))
wet = meshio.load_mesh(OUT, 'lakes')[0].reshape(-1, 3, 3) if (OUT/'lakes.mesh').exists() else np.zeros((0, 3, 3)); wet_t = STRtree([Polygon(t[:, [0, 2]]) for t in wet if np.ptp(t[:, 1]) < .001])
def place(k, x, z, yaw=None, reach=2.6):
    """at the mapped spot, or the nearest free one within reach (survey points are a metre or two out)"""
    for r in np.arange(0, reach+.1, .4):
        for a in ([0] if r == 0 else np.arange(0, 6.28, 6.28/max(6, int(r*8)))):
            X, Z = x+r*math.cos(a), z+r*math.sin(a)
            if clear(X, Z, HALF[k]) and not len(wet_t.query(Point(X, Z), predicate='dwithin', distance=HALF[k]+.3)):
                if yaw is None: q = road_at(X, Z); y = math.atan2(q[1][0]-X, q[1][1]-Z) if q else rng.random()*6.28
                else: y = yaw
                put(k, X, Z, y); return True
    drop[k] += 1; return False
def sign(k, x, z, facing, reach=3.4):      # beside the carriageway, facing the traffic
    for r in np.arange(0, reach, .3):
        X, Z = x+facing[1][0]*r, z+facing[1][1]*r
        if clear(X, Z, .1, .2): put(k, X, Z, math.atan2(*facing[0])); return True
    drop[k] += 1; return False
def at_kerb(x, z):
    """a hydrant mapped inside the pavement stands by the kerb: the widths of pavements are partly guessed, so it could end up in the middle"""
    q = road_at(x, z, 12)
    if not q or q[0]['k'] == 'ped' or 'sw' not in q[0]: return x, z
    o = float(np.dot(np.array([x, z])-q[1], q[3])); w = q[0]['sw'][o > 0]; e = abs(o)-q[0]['w']/2
    if not w or not .5 < e < w+.2: return x, z
    x, z = q[1]+q[3]*math.copysign(q[0]['w']/2+.5, o); return float(x), float(z)
AM = dict(post_box='postbox', telephone='phone', recycling='recycle', drinking_water='water', clock='clock', parcel_locker='locker', charging_station='charger')
hyd = 0
for e in M:
    t = e['tags']; x, z = proj(e['lat'], e['lon'])
    if not WORLD.contains(Point(x, z)) or t.get('indoor') == 'yes' or t.get('level', '0') not in ('0', ''): continue
    am, hw, adv = t.get('amenity'), t.get('highway'), t.get('advertising')
    if t.get('emergency') == 'fire_hydrant':
        if t.get('fire_hydrant:type') == 'pillar': place('hydrant', *at_kerb(x, z))
        elif not on(build_t, x, z) and not near(tram_t, x, z, 1.2) and not on(deck_t, x, z): out.append((KINDS.index('lid'), x, level(x, z)+.012, z, rng.random()*6.28, 0., 1., rng.random()))
    elif am == 'clock' and t.get('support') not in ('pole', 'ground', None): continue
    elif am in AM: place(AM[am], x, z)
    elif am == 'vending_machine' and ('parking' in t.get('vending', '') or 'public_transport' in t.get('vending', '')): place('ticket', x, z)
    elif am == 'bicycle_rental' and t.get('bicycle_rental') == 'docking_station': place('bikeshare', x, z)
    elif hw == 'bus_stop': place('tramstop' if t.get('tram') == 'yes' and t.get('bus') != 'yes' else 'busstopb' if t.get('bin') == 'yes' else 'busstop', x, z)
    elif t.get('railway') == 'tram_stop':
        q = [l for l in tram_t.query(Point(x, z), predicate='dwithin', distance=3)]
        if q:
            l = tram_t.geometries[q[0]]; s = l.project(Point(x, z)); a, b = l.interpolate(max(s-1, 0)), l.interpolate(min(s+1, l.length)); d = np.array([b.x-a.x, b.y-a.y]); d /= max(np.hypot(*d), 1e-6); n = np.array([-d[1], d[0]])
            for off in (2.3, 2.8, 3.4, 4.2, 5.2):
                X, Z = x+n[0]*off, z+n[1]*off
                if on(walk_t, X, Z) and clear(X, Z, .2): put('tramstop', X, Z, math.atan2(-d[0], -d[1])); break
    elif hw in ('give_way', 'stop') and (r := road_at(x, z, 3)):
        r, p, d, n, s, l = r; back = t.get('direction') == 'backward' or (t.get('direction') is None and s < l.length/2 and not r['one'])
        if back: d, n = -d, -n
        sign('yield' if hw == 'give_way' else 'stop', *(p+n*(r['w']/2+.45)), (-d, n))
    elif t.get('man_made') == 'flagpole' and e.get('id') == 2723155979: pass      # the tall one in front of the Parliament: parliament.py
    elif t.get('man_made') in ('street_cabinet', 'flagpole', 'planter'): place({'street_cabinet': 'cabinet'}.get(t['man_made'], t['man_made']), x, z)
    elif t.get('barrier') in ('planter', 'block'): place(t['barrier'], x, z, reach=.9)
    elif t.get('tourism') == 'information' and t.get('information') in ('map', 'board', 'terminal') and not any(h['x0'] < x < h['x1'] and h['z0'] < z < h['z1'] for h in HILLS): place('info', x, z)
    elif adv in ('column', 'billboard', 'poster_box'): place({'poster_box': 'citylight'}.get(adv, adv), x, z)
    elif t.get('railway') == 'subway_entrance':
        real = len(SUB_T.query(Point(x, z), predicate='dwithin', distance=9)) > 0      # subways.py built its stairs, or there is a lift
        r = road_at(x, z); yaw = math.atan2(r[2][0], r[2][1]) if r else 0.; f = (math.sin(yaw), math.cos(yaw)); foot = LineString([(x-f[0]*1.8, z-f[1]*1.8), (x+f[0]*1.8, z+f[1]*1.8)]).buffer(1.35)
        if not real and on(walk_t, x, z) and not any(len(T.query(foot, predicate='intersects')) for T in (build_t, drive_t, walks, old_t, tree_t, tram_t)) and not len(car_t.query(foot, predicate='dwithin', distance=2)) and clear(x, z, 1.3):
            out.append((KINDS.index('metrostair'), x, level(x, z), z, yaw, 0., 1., rng.random()))
            for k in (-1.6, 0, 1.6): X, Z = x+f[0]*k, z+f[1]*k; grid[int(X//6), int(Z//6)].append((X, Z, 1.3))
        place('metrosign' if t.get('route_ref') == 'M1' else 'metro', x, z, reach=4)
for q in SUB['lifts']:      # after the furniture that the map places exactly
    x, z = q[:2]
    if WORLD.contains(Point(x, z)): place('metrolift' if any(e['type'] == 'node' and e['tags'].get('railway') == 'subway_entrance' and math.dist((x, z), proj(e['lat'], e['lon'])) < 70 for e in F) else 'liftout', x, z, reach=3)      # not every lift down is one of the metro
# ---- crossing signs, on the approach side
zc = 0
for e in F:
    t = e['tags']
    if t.get('highway') != 'crossing' or t.get('crossing') in ('unmarked', 'traffic_signals') or t.get('crossing:markings') == 'no': continue
    q = road_at(*proj(e['lat'], e['lon']), 3)
    if not q or q[0]['k'] == 'ped': continue
    r, p, d, n, s, l = q
    for sg in ((1,) if r['one'] else (1, -1)): zc += sign('zebrab' if r['w'] > 8.5 or e['id'] % 5 < 2 else 'zebra', *(p+n*sg*(r['w']/2+.45)-d*sg*2.3), (-d*sg, n*sg))
# ---- pigeons: small flocks on squares and by benches
_c = SRC/'streets_cache.pkl'; river = __import__('pickle').load(open(_c, 'rb'))['river'] if _c.exists() else Polygon()
flock = 0; bench = old[old[:, 0] == names.index('bench')]
for b in bench[rng.permutation(len(bench))[:900]]:
    if math.hypot(b[1]-300, b[3]+100) > 2700 or b[2] > 40: continue
    a = rng.random()*6.28; cx, cz = b[1]+3*math.cos(a), b[3]+3*math.sin(a); got = 0
    for _ in range(int(rng.integers(3, 12))):
        x, z = cx+rng.normal(0, .9), cz+rng.normal(0, .9)
        if near(build_t, x, z, .3) or near(drive_t, x, z, .4) or near(tram_t, x, z, 1.5) or near(old_t, x, z, .8) or near(deck_t, x, z, 1) or near(walks, x, z, .5) or near(wet_t, x, z, .6) or river.contains(Point(x, z)): continue
        out.append((KINDS.index('pigeon'), x, level(x, z), z, rng.random()*6.28, 0., rng.uniform(.9, 1.1), rng.random())); got += 1
    flock += got > 0
import plates; plates.build(globals())      # street names and house numbers; adds posts
np.asarray(out, np.float32).tofile(OUT/'detail.bin'); json.dump(KINDS, open(OUT/'detail_kinds.json', 'w')); print('details', dict(Counter(KINDS[o[0]] for o in out)), '\nno room', dict(drop), 'flocks', flock)
def fit(t, w, size):
    while font(size).getlength(t) > w: size -= 1
    return font(size)
# ---- picture sheet: 16 posters (256 x 512), then signs (256 x 256)
im = Image.new('RGBA', (2048, 2048), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
P = [('SZÍNHÁZ', 'Új bemutató', '#7a1420', '#f0d9a0'), ('HANGVERSENY', 'a nagyteremben', '#14263f', '#e6e0cf'), ('KIÁLLÍTÁS', 'ingyenes', '#e8e1cf', '#1d1d1d'), ('OPERA', 'évadnyitó', '#0f0f12', '#d6a93c'), ('KÖNYVHÉT', 'a téren', '#d9a514', '#26201a'), ('CIRKUSZ', 'két előadás', '#c23317', '#ffe9b0'), ('JAZZ EST', 'minden pénteken', '#24123a', '#ec7a3c'), ('FILMHÉT', 'magyar filmek', '#0e4a4d', '#f2efe4'),
     ('BALETT', 'nyári este', '#d98a94', '#2d1016'), ('TÁRLAT', 'rajz és metszet', '#6c7f5b', '#f4f0df'), ('BORNAPOK', 'a várban', '#4a0f22', '#e2c58f'), ('FUTÓNAP', 'a rakparton', '#1d6fa8', '#ffffff'), ('ZONGORAEST', 'két részben', '#ebe7dd', '#8c1c1c'), ('GYEREKNAP', 'a ligetben', '#f0b51e', '#1b4f8a'), ('VÁSÁR', 'kézművesek', '#365c36', '#f3dfa2'), ('TÁNCHÁZ', 'élő zene', '#9b3a16', '#fbeed3')]
for i, (a, s, bg, fg) in enumerate(P):
    x, y = i % 8*256, i//8*512; d.rectangle([x, y, x+255, y+511], fill=bg); r = np.random.default_rng(i); m = i % 4
    if m == 0: [d.ellipse([x+128-q, y+300-q, x+128+q, y+300+q], outline=fg, width=7) for q in (30, 58, 86, 112)]
    elif m == 1: [d.rectangle([x+22+k*27, y+410-int(r.integers(40, 230)), x+22+k*27+17, y+410], fill=fg) for k in range(8)]
    elif m == 2: d.ellipse([x+48, y+190, x+208, y+350], fill=fg); d.polygon([(x+30, y+410), (x+128, y+240), (x+226, y+410)], fill=tuple(int(c*.75) for c in Image.new('RGB', (1, 1), bg).getpixel((0, 0))))
    else: [d.line([(x+20, y+180+k*24), (x+236, y+180+int(r.integers(0, 10))*24)], fill=fg, width=5) for k in range(10)]
    d.text((x+128, y+78), a, font=fit(a, 226, 96), fill=fg, anchor='mm'); d.text((x+128, y+140), s, font=fit(s, 200, 36), fill=fg, anchor='mm'); d.text((x+128, y+462), '%d. %s' % (r.integers(2, 28), ['május', 'június', 'szeptember', 'október'][i % 4]), font=font(40), fill=fg, anchor='mm')
def cell(j): return j % 8*256, 1024+j//8*256
W, BLUE, RED, DK = '#eeeeea', '#1450a0', '#c0141c', '#1c1c1e'; c = lambda x, y, r: [x-r, y-r, x+r, y+r]
def rect(j, col): x, y = cell(j); d.rectangle([x+4, y+4, x+251, y+251], fill=col); return x, y
x, y = cell(0); d.polygon([(x+6, y+22), (x+250, y+22), (x+128, y+236)], fill=RED); d.polygon([(x+56, y+50), (x+200, y+50), (x+128, y+178)], fill=W)
x, y = cell(1); o = [(x+128+124*math.cos(math.radians(22.5+45*k)), y+128+124*math.sin(math.radians(22.5+45*k))) for k in range(8)]; d.polygon(o, fill=RED); d.text((x+128, y+130), 'STOP', font=font(104), fill=W, anchor='mm')
x, y = rect(2, BLUE); d.polygon([(x+128, y+26), (x+236, y+226), (x+20, y+226)], fill=W); d.ellipse(c(x+130, y+92, 11), fill=DK); d.line([(x+128, y+106), (x+122, y+150)], fill=DK, width=17); d.line([(x+122, y+150), (x+100, y+196)], fill=DK, width=11); d.line([(x+122, y+150), (x+146, y+196)], fill=DK, width=11); d.line([(x+104, y+136), (x+128, y+112), (x+150, y+138)], fill=DK, width=8); [d.rectangle([x+50+k*34, y+202, x+68+k*34, y+218], fill=DK) for k in range(5)]
x, y = rect(3, BLUE); d.text((x+128, y+130), 'P', font=font(220), fill=W, anchor='mm')
for j, col, t in ((4, BLUE, 'BUSZ'), (5, '#e0a800', 'VILLAMOS')):
    x, y = rect(j, W); d.rectangle([x+4, y+4, x+251, y+170], fill=col); f = W if j == 4 else DK; d.rounded_rectangle([x+64, y+28, x+192, y+136], 16, fill=f); d.rectangle([x+78, y+46, x+178, y+92], fill=col); [d.ellipse(c(x+q, y+140, 13), fill=f) for q in (92, 164)]; d.text((x+128, y+211), t, font=fit(t, 220, 66), fill=DK, anchor='mm')
x, y = cell(6); d.ellipse([x+4, y+4, x+252, y+252], fill=W); d.ellipse([x+14, y+14, x+242, y+242], fill=BLUE); d.text((x+128, y+130), 'M', font=font(200), fill=W, anchor='mm')
x, y = rect(7, '#e9e4d2'); r = np.random.default_rng(3); [d.line([(x+int(r.integers(8, 248)), y+46), (x+int(r.integers(8, 248)), y+248)], fill='#b9ac8c', width=5) for _ in range(12)]; [d.line([(x+8, y+int(r.integers(50, 245))), (x+248, y+int(r.integers(50, 245)))], fill='#cdbf9d', width=4) for _ in range(9)]; d.line([(x+70, y+46), (x+96, y+130), (x+76, y+250)], fill='#7fb0cc', width=26); d.rectangle([x+4, y+4, x+251, y+44], fill=BLUE); d.text((x+128, y+24), 'BUDAPEST', font=font(36), fill=W, anchor='mm')
x, y = rect(8, '#b3121a'); d.text((x+128, y+60), 'POSTA', font=font(84), fill=W, anchor='mm'); d.rectangle([x+40, y+110, x+216, y+128], fill=DK); d.rectangle([x+60, y+158, x+196, y+226], fill=W); [d.line([(x+70, y+172+k*14), (x+186, y+172+k*14)], fill='#777777', width=4) for k in range(4)]
x, y = cell(9); d.ellipse([x+4, y+4, x+252, y+252], fill=DK); d.ellipse([x+16, y+16, x+240, y+240], fill=W); [d.line([(x+128+math.sin(k*.5236)*86, y+128-math.cos(k*.5236)*86), (x+128+math.sin(k*.5236)*106, y+128-math.cos(k*.5236)*106)], fill=DK, width=9) for k in range(12)]; d.line([(x+128, y+128), (x+176, y+100)], fill=DK, width=13); d.line([(x+128, y+128), (x+128, y+40)], fill=DK, width=9)
x, y = cell(10)      # steps going down into the dark
for k in range(12): q = 1-k/12; a, b = y+k*256//12, y+(k+1)*256//12; d.rectangle([x, a, x+255, b], fill=(int(118*q**1.5+5), int(112*q**1.5+5), int(102*q**1.5+6))); d.rectangle([x, a, x+255, a+4], fill=(int(190*q**1.4+6), int(182*q**1.4+6), int(160*q**1.4+6)))
x, y = rect(11, '#c9ccce'); [d.rectangle([x+8+k*49, y+8+q*40, x+53+k*49, y+44+q*40], outline='#6d7276', width=3) for k in range(5) for q in range(6)]; d.rectangle([x+106, y+88, x+151, y+164], fill=DK)
x, y = rect(12, '#26425c'); d.rectangle([x+50, y+24, x+206, y+96], fill='#9fb59a'); [d.ellipse(c(x+80+k*48, y+130, 15), fill='#d8b020' if k else '#3a9a48') for k in range(3)]; d.rectangle([x+60, y+170, x+196, y+184], fill=DK); d.rectangle([x+76, y+205, x+180, y+238], fill=DK)
x, y = rect(13, W); d.rectangle([x+4, y+4, x+251, y+48], fill=BLUE); [d.line([(x+24, y+66+k*15), (x+(232 if k % 4 else 150), y+66+k*15)], fill='#555555', width=5) for k in range(12)]
x, y = rect(14, '#e8ebe8'); d.polygon([(x+140, y+24), (x+70, y+140), (x+120, y+140), (x+104, y+232), (x+186, y+106), (x+134, y+106)], fill='#1c9a4a')
x, y = rect(15, '#e9ae1c'); d.rectangle([x+12, y+12, x+243, y+243], outline=DK, width=5); d.text((x+128, y+118), 'Földalatti', font=fit('Földalatti', 216, 90), fill=DK, anchor='mm'); d.line([(x+40, y+176), (x+216, y+176)], fill=DK, width=6)
im.save(OUT/'details.png')
