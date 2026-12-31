"""Hand-modelled landmark detail (stylised from public proportions, not surveyed). Called by build_data.py."""
import sys
import math
from pathlib import Path
import numpy as np, shapely
from shapely.geometry import Point, LineString, Polygon
WARM, PALE, DARK, SLATE, GOLD, COPPER = (.74, .68, .56), (.83, .79, .69), (.05, .115, .125), (.30, .285, .27), (.72, .56, .20), (.33, .50, .43)      # DARK: window panes, the shader lets them mirror the sky
DROP = {17948384, 6932527, 152833111, 1595853862, 1595853863, 1595853864, 1595853865, 1595853867, 1595853868, 1595853869, 1595853870, 1595853871, *range(1596495788, 1596495804), 6486918, 1486517026, 313947864, 443384185, 444306851, 444306852, 721868099, 721868100, 1504216913, 1504216914, *range(1504216917, 1504216926), 24000390, 1345994570}   # Fisherman's Bastion, Millennium Monument, the Royal Palace, the Basilica, the Opera: replaced below
DROP |= {1070741274, 1344462346, 1070741271, 1070741272, 1344462345, 1344462344, 131749460, 18446911, 1344462348, 1344462350, 496365726, 19016, 25221552}      # Vajdahunyad Castle
DROP |= {46769968, *range(345055301, 345055310), 9096453, 704265987}  # the Gellért and Rudas baths
DROP |= {24727135, 18868356, *range(198237199, 198237204), 198237185}      # the university's main building
DROP |= {24323859}      # the Great Market Hall
DROP |= {223530620, 223530621, 223530622, 385832061}      # the Great Synagogue and the museum wing
DROP |= {12963}      # the National Museum
DROP |= {7700814, 1245205432}      # the Ministry of Agriculture and its front's middle part
DROP |= {19023}      # the Széchenyi baths
DROP |= {25216718, 25216715}      # the Museum of Fine Arts and the Műcsarnok on Heroes' Square
DROP |= {240902171, 2203495, 315142849}      # the Museum of Applied Arts, the House of Terror, the Museum of Military History
DROP |= {3444325}                               # the Geological Institute
DROP |= {25291053}      # the Mai Manó House
DROP |= {25291179}      # the Hopp Ferenc villa
DROP |= {25291231}      # the Ráth György villa
DROP |= {1054240860}    # the Walter Rózsi villa
DROP |= {24000485}      # Westend
DROP |= {25268421}      # Arena Mall
DROP |= {197546072}     # MOM Park
DROP |= {83180446}      # Corvin Plaza
DROP |= {69307107}      # Sugar
DROP |= {10785083}      # Allee
DROP |= {76136941}      # Arkad
DROP |= {26836537}      # Duna Plaza
DROP |= {24254652}      # Florian
DROP |= {54586283}      # Budagyongye
DROP |= {25265176}      # Recsei
DROP |= {105668758}      # Campona
DROP |= {8340311}      # KOKI
DROP |= {308551954}      # Europeum
DROP |= {87775961}      # Polus
DROP |= {24318035, 28753429, 29247680, 32474964, 39170100, 43337633, 43447063, 72844215, 78342617, 89979533, 104883421, 106395190, 111312985, 121760023, 127554459, 127554465, 144328087, 174148831, 184006477, 186014502, 190437352, 198828340, 218081888, 220325685, 226513153, 243722552, 249598711, 249619819, 249619821, 293077694, 568741849, 688696199, 716895339, 737076573, 1086876708, 1113536209, 1527305538, 2577573, 3748563, 4453882}      # the smaller shopping centres
DROP |= {81244494, 261352617, 249386092, 249341399, 201175241, 241560643, 1550304128, 201173099, 249443568, 37126197, 312374460, 741740066, 250845471, 42825349, 126100930, 1463533034, 183619166, 198780352, 201173105, 201175242, 201173098, 279369633, 310166322, 249341402}      # hospitals
DROP |= {24322702, 3482601, 250066956, 247913789, 165909, 143209202, 143209199, 257779259, 256796563, 25228706, 422419398, 251713886, 438902164, 2586811, 589303565, 549794933, 390602940, 312902403, 387805424, 291675669, 785426409, 331486047, 203150162, 671990591, 292416462, 292417623, 206186169, 285827269, 285827265, 151750042, 916852717, 481666836, 684490436}      # museums
DROP |= {33300733, 33761999, 44112148, 49220391, 51406678, 53864636, 53864776, 53864843, 87763240, 87763272, 96821991, 96821993, 96822038, 96822041, 108295864, 108724879, 108733376, 108784371, 108784373, 108795043, 109509033, 109789140, 127224187, 128576832, 131181883, 156238679, 184313287, 192082702, 194419087, 227388600, 246853607, 248281317, 253284431, 263592261, 263592266, 264863517, 272759457, 275460510, 286671843, 303526910, 322026799, 322325792, 332058182, 347623537, 369409129, 395104060, 396603343, 411905276, 415561808, 437032866, 467727870, 480246552, 481745852, 493656706, 503534196, 503534197, 547131570, 547134622, 557816403, 585509038, 592853833, 602557198, 621351604, 626327605, 680607229, 693924580, 892269508, 892689604, 906786229, 1195576706, 1352448581, 1436369279, 1436369280, 1436369281}      # station houses
DROP |= {11897, 24050409, 191243451, 24051070}      # Gerbeaud and three hotels
DROP |= {11847}      # the Gresham Palace
DROP |= {259011268}      # the New York Palace
DROP |= {258726164}      # the Corinthia
DROP |= {24324025}      # the Párisi Udvar
DROP |= {241524013}      # the Astoria
DROP |= {24324019, 14580}      # the two Klotild palaces
DROP |= {24321885, 164247042, 164247044, 164247045, 164247046}      # the Inner City Parish Church with its parts
DROP |= {18974}      # the Drechsler palace
DROP |= {20082, 874906438, 219846838, 1009342093, 145114533}      # the Continental and Béke hotels
DROP |= {106079286, 106079266, 106079271, 256053165, 1420062271, 946620651, 946620652, 254603228, 944560085}      # the Holocaust Memorial Center, the Málenkij Robot bunker, the Planetárium
DROP |= {13957874}      # the Museum of Ethnography
DROP |= {3190675}      # the Kiscell monastery
DROP |= {5647453, 22333311, 379070846, 1585797347}      # the Hilton with the St Nicholas tower
DROP |= {6281785, 16253387, 40657291, 47380153, 55247582, 59097950, 87442659, 102022713, 120258822, 141310719, 185156235, 191492775, 256050328, 484871746}      # the IKEA, OBI and Praktiker halls
DROP |= {11327147, 26041341, 26380107, 26601508, 26836958, 35869111, 40615382, 47380196, 55247177, 87772685, 90038732, 90061480, 94510194, 94553744, 96329122, 100057574, 105671463, 108685404, 112384199, 114314788, 121460907, 126204881, 127526158, 127554471, 141001087, 141724157, 171784335, 172225467, 174818629, 182389785, 183129029, 183129715, 189899282, 190039010, 190864591, 191492777, 191913080, 194945598, 202144225, 202426686, 202713510, 207507468, 209232135, 216674115, 220325686, 224353692, 231121699, 236491692, 236899600, 241843908, 243493068, 243721851, 246444332, 250848013, 252609646, 254601961, 256119016, 256936349, 261637549, 264450903, 273118251, 284403489, 285784699, 288475391, 290263975, 295725773, 296165308, 303944304, 308056023, 313663616, 317289887, 319302355, 319457181, 324125881, 331333841, 339986132, 340026625, 340141939, 353281883, 377458187, 384432926, 385571711, 412959176, 420276815, 488450240, 489650277, 551412283, 675544912, 727322864, 768167464, 941695352, 1104835047, 1104835048, 1153884181, 1177768435, 1274609235, 1305219372, 1346629303, 1462764274, 1462946425, 1480565225}      # supermarkets and fast food houses
matthias = lambda c: -1592 < c.x < -1530 and -536 < c.y < -480
def drop(it, top):    # OSM parts replaced by the models here
    c = it['g'].centroid; return it['id'] in DROP or (it['part'] and (matthias(c) or -800 < c.x < -600 and -1215 < c.y < -920))      # Matthias Church and the Parliament
HYBRID = Path(__file__).resolve().parents[1]/'hybrid'
def skinned(name, at, f, out):
    """writes data/skins/<name> if the sight has a config there and its photographs (or the atlas made of them) are here"""
    cfg = HYBRID/f'{name}.json'
    if not cfg.exists():      # nothing left over from a trial may be baked as a second copy
        for e in ('bin', 'json'): (Path(out)/'skins'/f'{name}.{e}').unlink(missing_ok=True)
        return False
    sys.path.append(str(HYBRID)); import atlas, skin
    png = atlas.SKINS/f'{name}.png'
    if not png.exists() or png.stat().st_mtime < cfg.stat().st_mtime:
        if not all((atlas.photos(name)/v['file']).exists() for v in atlas.config(name)['views'].values()): print(name, 'skin: photographs missing (hybrid.py get), plain model used'); return False
        atlas.build(name)
    skin.build(name, at, f, 500.0); return True
def build(g):
    beam, drum, dome, props, ground, final, rec, kept = (g[k] for k in ('beam', 'drum', 'dome', 'props', 'ground', 'final', 'rec', 'kept'))
    V = lambda x, y, z: np.array([x, y, z], float)
    def model(name, x, y, z, f=(1., 0.)):      # a scan thinned to loose triangles, with the colours of its photographs; east, up and south as in the city; f: where the model's own east turns to
        if skinned(name, (x, y, z), f, g['OUT']): return      # it has whole photographs laid on it instead (tools/hybrid)
        q = np.load(Path(__file__).with_name('models')/f'{name}.npz'); v = q['v'].astype(float); v = v[:, :1]*(f[0], 0, f[1])+v[:, 1:2]*(0, 1, 0)+v[:, 2:]*(-f[1], 0, f[0])+(x, y, z)
        for (a, b, c), col in zip(q['f'], q['c']/255.): props.tri(v[a], v[b], v[c], tuple(col))
    def cone(x, z, y, r, h, col, n=8): drum(x, z, y, r, .02, h, col, n)
    def pinnacle(x, z, y, s, h, col): beam(V(x, y, z), V(x, y+h*.45, z), s, s, col); cone(x, z, y+h*.45, s*.78, h*.55, col, 4)
    def lancet(p, d, o, w, h, y, trim):      # pointed window: dark glass, stone mullion and hood
        q = p+o*.06; beam(V(q[0], y, q[1]), V(q[0], y+h*.8, q[1]), w, .16, DARK, (o[0], 0, o[1])); beam(V(q[0], y+h*.8, q[1]), V(q[0], y+h, q[1]), w*.55, .16, DARK, (o[0], 0, o[1]))
        q = p+o*.14; beam(V(q[0], y, q[1]), V(q[0], y+h*.85, q[1]), .14, .2, trim, (o[0], 0, o[1]))
        for s in (-1, 1): a = q+d*s*w*.58; b = q+d*s*w*.5; beam(V(a[0], y+h*.72, a[1]), V(q[0], y+h*1.14, q[1]), .2, .22, trim, (o[0], 0, o[1])); beam(V(a[0], y, a[1]), V(a[0], y+h*.74, a[1]), .2, .2, trim, (o[0], 0, o[1]))
    def edges(P, step):
        cc = list(shapely.geometry.polygon.orient(P.simplify(.4), 1).exterior.coords)
        for a, b in zip(cc, cc[1:]):
            a, b = np.array(a), np.array(b); L = np.hypot(*(b-a))
            if L < 2.2: continue
            d = (b-a)/L; o = np.array([d[1], -d[0]]); n = max(int(round(L/step)), 1); yield a, d, o, L, n
    # ---- Parliament: made by tools/hybrid/parliament_model.py; the mapped parts are left out above (drop)
    model('parliament', 0, 5.84, 0)
    # ---- the Royal Palace: made by tools/hybrid/palace_model.py, heights as in the city
    model('palace', 0, 0, 0)
    # ---- Gül Baba's tomb and its colonnade: made by tools/blender/gulbaba.py
    model('gulbaba', -1509.75, float(ground(-1509.75, -2057.05)), -2057.05)
    # ---- Matthias Church: made by tools/blender/matthias.py (run it first if models/matthias.npz is not there)
    model('matthias', 0, ground(-1560, -500), 0)
    for k, r in zip(kept, rec):      # the annex beside the south tower: plain stone with battlements, no dwelling windows
        if r['id'] != 1547492619: continue
        r['e'] = [[2]*len(e) for e in r['e']]; r['c'] = list(PALE); top = r['y']+r['h']
        for a, dd, o, L, m in edges(k['g'], 1.6):
            for i in range(m): q = a+dd*L*(i+.5)/m-o*.2; beam(V(q[0], top, q[1]), V(q[0], top+.9, q[1]), .85, .4, PALE, (o[0], 0, o[1]))
            if L > 5: q = a+dd*L/2; lancet(q, dd, o, 1.5, 4.6, r['y']+3.2, PALE); beam(V(*(lambda e: (e[0], top-.3, e[1]))(a+o*.12)), V(*(lambda e: (e[0], top-.3, e[1]))(a+dd*L+o*.12)), .3, .4, PALE)
    ROOF, WHITE = (.33, .35, .34), (.80, .77, .70)
    def wall(p, q, y0, y1, col): props.quad((p[0], y0, p[1]), (q[0], y0, q[1]), (q[0], y1, q[1]), (p[0], y1, p[1]), col)
    def slope(p, q, r, s, y0, y1, col): props.quad((p[0], y0, p[1]), (q[0], y0, q[1]), (r[0], y1, r[1]), (s[0], y1, s[1]), col)
    def statue(x, z, y, h, col, plinth=.0):
        if plinth: drum(x, z, y, h*.2, h*.18, plinth, WHITE, 6)
        y += plinth; drum(x, z, y, h*.17, h*.10, h*.52, col, 7); drum(x, z, y+h*.5, h*.13, h*.15, h*.25, col, 7); drum(x, z, y+h*.75, h*.15, h*.05, h*.08, col, 7); drum(x, z, y+h*.83, h*.07, h*.075, h*.10, col, 6); drum(x, z, y+h*.93, h*.075, h*.02, h*.07, col, 6)
    def balustrade(p, q, y, h=1.1):
        L = np.hypot(*(q-p)); m = max(int(L/.9), 1); beam(V(p[0], y+h, p[1]), V(q[0], y+h, q[1]), .3, .18, WHITE); beam(V(p[0], y+.08, p[1]), V(q[0], y+.08, q[1]), .3, .16, WHITE)
        for k in range(m+1): e = p+(q-p)*k/m; r = .16 if k % 6 == 0 else .075; beam(V(e[0], y, e[1]), V(e[0], y+h, e[1]), r*2, r*2, WHITE)
    def archw(c, d, o, y, w, h, col=DARK, trim=WHITE, deep=.12, n=7):     # round-headed opening centred at c on a wall facing o
        r = w/2; q = c+o*deep; f = lambda u, v: (q[0]+d[0]*u, y+v, q[1]+d[1]*u); props.quad(f(-r, 0), f(r, 0), f(r, h-r), f(-r, h-r), col)
        for k in range(n):
            a0, a1 = math.pi*k/n, math.pi*(k+1)/n; props.tri(f(0, h-r), f(r*math.cos(a0), h-r+r*math.sin(a0)), f(r*math.cos(a1), h-r+r*math.sin(a1)), col); R1 = r+.16
            u0, u1 = f(R1*math.cos(a0), h-r+R1*math.sin(a0)), f(R1*math.cos(a1), h-r+R1*math.sin(a1)); beam(V(*u0), V(*u1), .32, .3, trim, (o[0], 0, o[1]))
        for u in (-r-.16, r+.16): beam(V(*f(u, 0)), V(*f(u, h-r)), .32, .3, trim, (o[0], 0, o[1]))
    # ---- Fisherman's Bastion: made by tools/blender/bastion.py (run it first if models/bastion.npz is not there)
    model('bastion', 0, max(ground(-1522, -520)+1.5, 68.5), 0)
    # ---- classical porticoes, colonnades and dome drums
    def column(x, z, y, r, h): drum(x, z, y, r*1.35, r*1.35, .5, PALE, 10); drum(x, z, y+.5, r, r*.85, h-1.3, PALE, 12); drum(x, z, y+h-.8, r*.9, r*1.4, .8, PALE, 10)
    # ---- St Stephen's Basilica: made by tools/blender/basilica.py, standing on the square before its front
    model('basilica', 0, ground(-121.9, -361.4), 0)
    kr = {k['id']: r for k, r in zip(kept, rec)}
    # ---- the Opera House: made by tools/blender/opera.py, standing on the pavement before its porch
    model('opera', 0, ground(281.7, -545.9), 0)
    # ---- Heroes' Square: the Millennium Monument
    cx, cz = 1741.0, -1962.5; y = ground(cx, cz)      # tools/blender/heroes.py; the Archangel is a scan on its column
    model('heroes', cx, y, cz); model('archangel', cx+2.37, y+31.07, cz-2.37)      # the scan has the capital too; 41 m to the tips of the wings, as measured and mapped
    # ---- Vajdahunyad Castle: tools/blender/vajdahunyad.py, on the mapped parts, which are left out above
    model('vajdahunyad', 0, ground(2060, -1990), 0); print('  castle ground %.2f' % ground(2060, -1990))
    model('baths', 0, 0, 0)      # tools/blender/baths.py: its heights are the city's own (Rudas)
    model('gellertbath', 0, 0, 0)      # tools/blender/gellertbath.py: the same
    model('bme', 0, ground(94, 1814), 0)    # tools/blender/bme.py
    model('market', 0, ground(245, 1145), 0)    # tools/blender/market.py
    model('synagogue', 0, ground(414, 188), 0)    # tools/blender/synagogue.py
    model('hall_batthyany', 0, ground(-1277, -956), 0)    # tools/blender/halls.py
    model('hall_rakoczi', 0, ground(1339, 516), 0)
    model('natmuseum', 0, ground(550, 710), 0)    # tools/blender/natmuseum.py
    model('agrar', 0, ground(-523, -1000), 0)    # tools/blender/agrar.py
    model('anker', 0, ground(20, -35), 0)      # tools/blender/anker.py: the Anker Palace
    model('szechenyi', 0, ground(2083, -2274), 0)      # tools/blender/szechenyi.py: the Széchenyi baths, its floor at the foot of the front
    model('fine', 0, ground(1630, -2050), 0)      # tools/blender/fine.py: the Museum of Fine Arts
    model('mucsarnok', 0, ground(1795, -1830), 0)      # tools/blender/mucsarnok.py
    model('applied', 0, ground(1014, 1262), 0)      # tools/blender/applied.py
    model('terror', 0, ground(760, -1045), 0)      # tools/blender/terror.py
    model('military', 0, ground(-2045, -755), 0)      # tools/blender/military.py
    model('geology', 0, ground(3177, -888), 0)
    model('maimano', 0, ground(372, -679), 0)      # tools/blender/maimano.py
    model('hopp', 0, ground(1374, -1535), 0)      # tools/blender/hopp.py
    model('rath', 0, ground(1432, -1279), 0)      # tools/blender/rath.py
    model('walter', 0, ground(1565, -1127), 0)      # tools/blender/walter.py
    model('westend', 0, ground(310, -1750), 0)      # tools/blender/westend.py
    model('arena', 0, ground(2770, -100), 0)      # tools/blender/arena.py
    model('momp', 0, ground(-2405, 750), 0)      # tools/blender/momp.py
    model('corvin', 0, ground(1372, 1282), 0)      # tools/blender/corvin.py
    model('sugar', 0, ground(6265, -758), 0)      # tools/blender/sugar.py
    model('allee', 0, ground(-432, 2495), 0)      # tools/blender/allee.py
    model('arkad', 0, ground(6340, -590), 0)      # tools/blender/arkad.py
    model('dunaplaza', 0, ground(1315, -5840), 0)      # tools/blender/dunaplaza.py
    model('florian', 0, ground(-1074, -5000), 0)      # tools/blender/florian.py
    model('budagyongye', 0, ground(-4136, -2104), 0)      # tools/blender/budagyongye.py
    model('recsei', 0, ground(2838, -828), 0)      # tools/blender/recsei.py
    model('campona', 0, ground(-2805, 10048), 0)      # tools/blender/campona.py
    model('koki', 0, ground(6880, 3860), 0)      # tools/blender/koki.py
    model('europeum', 0, ground(1140, 169), 0)      # tools/blender/europeum.py
    model('polus', 0, ground(6500, -6170), 0)      # tools/blender/polus.py
    for n, x, z in ((24318035, 7717, 8738), (29247680, 6877, 4378), (32474964, -6669, -4485), (39170100, 6796, -5487), (43337633, 3240, -7013), (43447063, -6838, 5267), (72844215, 20898, 4197), (78342617, 1878, -6436), (89979533, 14580, -4779), (104883421, -264, 4211), (106395190, -3689, 3439), (111312985, 976, 8193), (121760023, 7577, 2984), (127554459, 8153, 9467), (127554465, 4757, -12534), (144328087, -377, -9317), (184006477, -3020, -2787), (186014502, -3727, -3508), (190437352, -3307, -10341), (198828340, 398, -12818), (218081888, -3254, 711), (220325685, 11046, 7145), (226513153, 7646, 3458), (243722552, 9269, 7234), (568741849, 5517, 1505), (716895339, -1667, 3696), (1113536209, -2039, -5470), (1527305538, 14668, 9091), (2577573, 949, 7909), (4453882, 7006, -5806)):      # tools/blender/smallmalls.py
        model(f'mall_{n}', 0, ground(x, z), 0)
    model('felix', 0, ground(-863, 395), 0)    # tools/blender/felix.py: the Castle Garden Kiosk
    model('varkert', 0, 10.4, 0)    # tools/blender/varkert.py: the Castle Garden Bazaar, from the pavement's height (budavar.STREET)
    for n, x, z in ((81244494, 3252, -2316), (261352617, 1190, 1503), (249386092, 1026, 1110), (249341399, 909, 957), (201175241, 967, 1161), (241560643, 989, 1522), (1550304128, -3812, -1532), (201173099, 2117, 1549), (249443568, 2268, 2346), (37126197, -1350, -2415), (312374460, -9326, -2726), (741740066, -1422, -2992), (250845471, -5957, -3275), (42825349, -2181, 4032), (126100930, 4725, -6248), (1463533034, 3423, -7582), (198780352, 1905, 1568), (201173105, 1894, 1648), (201175242, 988, 945), (201173098, 2133, 1631), (279369633, 888, 1066), (249341402, 986, 1085)):
        model(f'hosp_{n}', 0, ground(x, z), 0)      # tools/blender/hospitals.py
    for n, x, z in ((24322702, -42, 63), (3482601, 464, -505), (250066956, -1450, -169), (247913789, 755, 964), (165909, -1303, -124), (143209202, 1345, -1636), (143209199, 1364, -1657), (257779259, 1969, -661), (256796563, 2491, -513), (25228706, 2486, -1635), (422419398, 3761, -378), (251713886, -886, -4264), (438902164, -4340, -2943), (2586811, -681, -4999), (589303565, 5549, 1270), (549794933, -6463, 3969), (390602940, 3671, 6569), (312902403, 5651, -4903), (387805424, 3411, 6908), (291675669, -4112, 7877), (785426409, -9707, -112), (331486047, 5912, -9599), (203150162, 11019, -1780), (671990591, 11106, 2418), (292416462, -7599, 9651), (206186169, 13197, -2600), (285827269, -9411, -10464)):
        model(f'mus_{n}', 0, ground(x, z), 0)      # tools/blender/museums.py
    for n, x, z in ((33300733, -1235, -16), (33761999, -2705, 3585), (44112148, 4285, -7599), (49220391, -6767, 5528), (51406678, 8874, 9295), (53864636, -1749, -7978), (53864776, -1403, 9398), (53864843, -6131, 11067), (87763240, 842, 8422), (87763272, 856, 2050), (96821991, -7231, -936), (96821993, -7031, -4220), (96822038, -7019, -54), (96822041, -7855, -1871), (108295864, 2605, -5803), (108724879, 9609, 4766), (108733376, 6875, -2650), (108784371, 5118, 10602), (108784373, 2057, 4343), (108795043, 14270, 3226), (109509033, 8898, 992), (109789140, 9966, 10504), (127224187, 1684, -6932), (128576832, 590, -3866), (131181883, 2506, 3200), (184313287, -2509, 3611), (192082702, -649, -13848), (194419087, 1, -11262), (227388600, -605, -4708), (246853607, 3235, -5060), (248281317, -7501, -3425), (253284431, -251, -10800), (263592261, 2598, -3112), (263592266, 2584, -3097), (264863517, 2590, -5824), (286671843, -9941, 12952), (303526910, 5433, 1599), (332058182, -502, -8664), (347623537, -1144, -43), (395104060, -777, -9834), (396603343, -6086, 12174), (411905276, -23, -13205), (415561808, -3185, -1317), (480246552, -6866, -4846), (503534196, 2515, -3017), (503534197, 2547, -3041), (557816403, 4885, -411), (585509038, 12777, -5281), (592853833, 2921, 6604), (602557198, 12247, -2484), (621351604, 2671, 749), (626327605, 12432, 13528), (680607229, 3454, -1572), (693924580, 5081, 2192), (892689604, 4445, 13718), (1195576706, 5923, 613), (1436369279, -6217, 11047), (1436369280, -8797, 11950), (1436369281, -8807, 11940)):
        model(f'stn_{n}', 0, ground(x, z), 0)      # tools/blender/stationhouses.py
    for n, x, z in ((11897, -353, 34), (24050409, -552, 10), (191243451, -420, 296), (24051070, -195, 33)):
        model(f'hotel_{n}', 0, ground(x, z), 0)      # tools/blender/hotels.py
    model('keleti', 0, ground(2088.1, -326.55), 0)      # tools/blender/keleti.py
    model('termini_nyugati', 0, ground(129.1, -1421.95), 0)      # tools/blender/termini.py
    model('gresham', 0, ground(-525, -255), 0)      # tools/blender/gresham.py
    model('newyork', 0, ground(1180, -115), 0)      # tools/blender/newyork.py
    model('corinthia', 0, ground(905, -585), 0)      # tools/blender/corinthia.py
    model('parisi', 0, ground(5, 455), 0)      # tools/blender/parisi.py
    model('astoria', 0, ground(345, 390), 0)      # tools/blender/astoria.py
    model('klotild', 0, ground(-85, 540), 0)      # tools/blender/klotild.py
    model('belvarosi', 0, ground(-205, 585), 0)      # tools/blender/belvarosi.py
    model('drechsler', 0, ground(308, -512), 0)      # tools/blender/drechsler.py
    model('continental', 0, ground(915, 62), 0)      # tools/blender/continental.py
    model('beke', 0, ground(340, -1193), 0)      # tools/blender/beke.py
    model('hilton', 0, ground(-1600, -580), 0)
    model('holocaust', 0, ground(1395, 1560), 0)      # tools/blender/holocaust.py
    model('malenkij', 0, ground(2533, 3125), 0)      # tools/blender/malenkij.py
    model('planetarium', 0, ground(3518, 2292), 0)
    model('kiscell', 0, 0, 0)      # built at the map's own heights
    model('neprajz', 0, 0, 0)      # likewise
    model('stores', 0, 0, 0)      # likewise
    model('shops', 0, 0, 0)      # likewise
    model('kossuth', 0, 0, 0)      # tools/blender/kossuth.py: the paddle steamer museum on the water
    # ---- Chain Bridge lions and tower mouldings
    for dk in g['decks']:
        if dk['kind'] != 'chain': continue
        ax = (dk['b']-dk['a'])/dk['L']; nr = np.array([-ax[1], ax[0]]); LION = (.58, .55, .48)
        for s, f in ((14, -1), (dk['L']-14, 1)):      # the lions on their pedestals, facing the land: tools/blender/lion.py
            for w in (-1, 1): p = dk['a']+ax*s+nr*w*8.2; model('chainlion', p[0], g['deck_y'](dk, *p), p[1], ax*f); print('  lion at %.1f, %.1f facing %.2f, %.2f' % (*p, *(ax*f)))
        w = dk['tw'] if 'own' not in dk else []
        for s in w:
            q = dk['a']+ax*s; y = g['deck_y'](dk, *q)
            for h, e in ((7.5, .8), (13.6, .8), (19.6, 1.4)): beam(V(q[0]-nr[0]*(dk['hw']+2.6), y+h, q[1]-nr[1]*(dk['hw']+2.6)), V(q[0]+nr[0]*(dk['hw']+2.6), y+h, q[1]+nr[1]*(dk['hw']+2.6)), 7.4+e, .55, STONE_(g))
    print('landmark tris', len(props.v)//3)
def STONE_(g): return g['STONE']
