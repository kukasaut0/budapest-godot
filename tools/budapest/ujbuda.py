"""District XI (Újbuda): the bus garage on Hamzsabégi út with its concrete shells, the church of St Emeric on Villányi út, the pavilion on Móricz Zsigmond körtér, the shopping centres Allee and Etele Plaza,
the two blocks of Eötvös University at Lágymányos, Budapest ONE at Kelenföld, three houses of BudaPart, Holy Angels in Gazdagrét, the terminal of Budaörs airport, the Schönherz hall of residence, the Lutheran church on Bocskai út. Some lie in blocks, some in the core; build() draws whatever is there.
Mapped: all outlines, the 22 m of the garage, the heights of all parts of St Emeric's, the domes of the university, the 4.5 m of the pavilion. From free photographs, only looked at: the forms and colours.
Guessed: every other height, which wall of Allee and Etele Plaza is clad how, which end of BudaPart Gate is the high one, where in its outline the dome of Holy Angels stands, the back of all of them."""
import math
import numpy as np, shapely
from shapely.geometry import Point, Polygon
from kit import Front, Kit, GLASS, DARK, PALE, STONE, WHITE, GOLD, IRON
from outerpest import area, biggest, disc, frame
GARAGE, IMRE, PAVILION, ALLEE, ETELE, AIRPORT, LUTHERAN, ONE, HOTEL, GATE, LATTICE, ANGELS = 778790181, 53040448, 107772, 10785083, 932642500, 51680875, 141392647, 13600559, 1205397890, 9533604, 754427118, 34181900
SPIRES, TOWERS, NAVE, AISLES, PORTICO, APSE = {794796542, 794796547}, {794796543, 794796549}, 794796550, {794796540, 794796544}, {794796546, 794796548}, {794796541, 794796545}
UNI, BASES, DOMES, DISH = {2559011: 8, 1240466556: 7, 24726485: 8}, {130852113, 130852114}, {106630689, 106630691, 106630693}, 106630690      # Eötvös University: parts with their storeys, plinths, domes, the round deck with a dish
STUDENTS = {776062301, 776062302, 776062303, 776062304, 776062305, 776062306, 776062307, 776062309, 776062310, 776062311, 776062314}      # the tall parts of the hall of residence on Irinyi József utca
CHURCH = {IMRE, NAVE} | SPIRES | TOWERS | AISLES | PORTICO | APSE
PLAIN = {GARAGE, PAVILION, ALLEE, ETELE, AIRPORT, LUTHERAN, ONE, HOTEL, GATE, LATTICE, ANGELS, *UNI, *BASES} | CHURCH | STUDENTS      # monuments.py leaves the fronts of these alone
FRONT = {GARAGE: ((-1936.3, 2631.9), (-2004.8, 2651.2)), IMRE: ((-950.4, 2100.6), (-978.1, 2091.2)), LUTHERAN: ((-761.5, 2618.7), (-765.8, 2631.8))}
SHELL, RED, SALMON, OCHRE, TRIM, PATINA = (.62, .61, .57), (.68, .34, .22), (.78, .46, .40), (.80, .69, .46), (.84, .78, .64), (.24, .39, .34)
SILVER, SEAM, PANE, MINT, LIME, BRONZE, BRICK, ZINC = (.66, .67, .67), (.40, .41, .42), (.20, .29, .34), (.62, .74, .74), (.80, .77, .70), (.47, .38, .22), (.62, .30, .20), (.58, .63, .65)


HEART, DRUM = Point(-4461.5, 3201.), Point(-5262., 5543.5)      # the middle of Holy Angels in Gazdagrét, of the round hall of the airport


def pieces(g, least=8.): return [q for q in (shapely.geometry.polygon.orient(q, 1) for q in shapely.get_parts(g) if q.geom_type == 'Polygon') if q.area > least]


# ---------------------------------------------------------------- on the map
def prepare(final):
    out = []
    for it in final:
        i, t, P = it['id'], it['t'], it['g']; bare = {k: v for k, v in t.items() if k not in ('building:levels', 'height', 'roof:height', 'roof:shape', 'roof:angle')}
        put = lambda g, **q: [out.append({**it, 'g': s, 't': {**bare, **{k.replace('_', ':') if k != 'start_date' else k: str(v) for k, v in q.items()}}}) for s in pieces(g)]
        if i in SPIRES: continue      # drawn by church()
        if i in TOWERS: put(P, height=36.4, roof_shape='flat', building_colour='#ccb984', roof_colour='#3e6457'); continue
        if i in PORTICO: put(P, height=19.4, roof_shape='flat', building_colour='#ccb27a', roof_colour='#8d8f8e'); continue
        if i in DOMES: out.append({**it, 't': {**t, 'building:colour': '#aeb2b2', 'roof:colour': '#b9bdbd'}}); continue
        if i in UNI: put(P, height=26.6 if UNI[i] == 8 else 21., building_levels=UNI[i]-1, roof_shape='flat', building_colour='#9e4d33', roof_colour='#7f8a8d'); continue
        if i in BASES: out.append({**it, 't': {**t, 'building:colour': '#9e4d33', 'roof:colour': '#a39c92'}}); continue
        if i not in PLAIN or i in CHURCH | STUDENTS or it['part']: out.append(it); continue
        if i == GARAGE: f = frame(*FRONT[i]); A = area(f, -.2, f.L+.2, -122.2, .2); put(P.intersection(A), height=5.6, roof_shape='flat', building_colour='#c77766', roof_colour='#8f8d86'); put(P.difference(A.buffer(.05)), height=7.6, roof_shape='flat', building_colour='#c77766', roof_colour='#8f8d86')
        elif i == PAVILION: c = P.centroid; put(c.buffer(15.4, 24).difference(c.buffer(11.4, 24)), height=3.7, roof_shape='flat', building_colour='#6f8288', roof_colour='#d9d8d2')
        elif i == ALLEE: put(P, height=17.2, building='retail', building_levels=3, roof_shape='flat', building_colour='#a9abab', roof_colour='#8b8e8f')
        elif i == ETELE: put(P, height=22.5, building='retail', building_levels=4, roof_shape='flat', building_colour='#b4b5b3', roof_colour='#83878a')
        elif i == AIRPORT: c = DRUM.buffer(16.2, 24); put(c, height=11.4, roof_shape='flat', building_colour='#d9d5c8', roof_colour='#9a968d'); put(P.difference(c.buffer(.05)), height=7.2, roof_shape='flat', building_colour='#d9d5c8', roof_colour='#9a968d')
        elif i == LUTHERAN:
            f = frame(*FRONT[i]); W = {'building_colour': '#dcd6c6', 'roof_colour': '#5b5853'}; tower = area(f, 2.9, 10.9, -9.4, -1.4); put(tower, height=27., roof_shape='flat', **W); rest = P.difference(tower.buffer(.05))
            for u0, u1, h, q in ((-40, -12.4, 8.4, 6.2), (-12.4, .2, 7.4, 4.8), (.2, 13.8, 9.4, 6.4), (13.8, 26.6, 7.4, 4.8), (26.6, 50, 8.4, 6.2)): put(rest.intersection(area(f, u0+.03, u1-.03, -60, 9)), height=h+q, roof_height=q, roof_shape='gabled', **W)
        elif i == ONE: put(P, height=35.6, building_levels=9, roof_shape='flat', building_colour='#8fa7a9', roof_colour='#9a9d9c')
        elif i == HOTEL: put(P, height=32., building_levels=9, roof_shape='flat', building_colour='#8c3b36', roof_colour='#8b8d8c')
        elif i == GATE: T = shapely.box(252., 3240., 290., 3330.); put(P.intersection(T), height=48., building_levels=13, roof_shape='flat', building_colour='#4a6478', roof_colour='#a9aaa8'); put(P.difference(T.buffer(.05)), height=27., building_levels=7, roof_shape='flat', building_colour='#4a6478', roof_colour='#a9aaa8')
        elif i == LATTICE: put(P, height=50., building_levels=15, roof_shape='flat', building_colour='#5e5b57', roof_colour='#9c5a48')
        elif i == ANGELS: c = HEART.buffer(15.5, 24); put(P.intersection(c), height=11.5, roof_shape='flat', building_colour='#b3a795', roof_colour='#4a4a4b'); put(P.difference(c.buffer(.05)), height=7.4, roof_shape='flat', building_colour='#d6c5a1', roof_colour='#77736c')
    final[:] = out


def clear(g): return shapely.union_all([area(frame(*FRONT[GARAGE]), -4, 76, -122, 26), area(frame(*FRONT[IMRE]), 4, 25, 0, 14), Point(-618., 2265.).buffer(21)])
def build(g):
    k = Kit(g); n0 = len(k.sink.v)
    for part in (garage, church, pavilion, allee, etele, university, one, budapart, angels, airport, lutheran, students): part(k)
    if len(k.sink.v) > n0: print('XI: tris', (len(k.sink.v)-n0)//3)


# ---------------------------------------------------------------- the bus garage of 1941: eight concrete shells, each a little arched, over 71 m without a pillar
def garage(k):
    P, r = k.one(GARAGE)
    if P is None: return
    for _, q in k.at[GARAGE]: k.blank(q)
    f = frame(*FRONT[GARAGE], r['y']); L, M, D, S, rise, B, N, K = f.L, f.L/2, 122.1, 5.6, 16.4, 8, 26, 6; R = (M*M+rise*rise)/(2*rise); a0 = math.asin(M/R); cy = S+rise-R; W = D/B
    top = lambda u: cy+math.sqrt(max(R*R-(u-M)**2, 0))
    def at(i, s): a = -a0+2*a0*i/N; b = (s/W) % 1; q = R+1.5*(1-(2*b-1)**2); return f(M+q*math.sin(a), cy+q*math.cos(a), -s)
    for j in range(B*K):
        s0, s1 = j*W/K, (j+1)*W/K-1e-6; col = tuple(v*(.80 if j % K in (0, K-1) else 1.) for v in SHELL)
        for i in range(N): k.quad(at(i, s0), at(i+1, s0), at(i+1, s1), at(i, s1), col)
        for i, u in ((0, 0), (N, L)): k.quad(f(u, S-.3, -s0), f(u, S-.3, -s1), at(i, s1), at(i, s0), WHITE); k.beam(at(i, s0), at(i, s1), .5, .45, WHITE)
    for j in range(B):      # ventilators over the eaves
        for i in (2, N-2): p = at(i, (j+.5)*W); k.turned(p[0], p[2], p[1]-.4, [(.75, 0), (.75, 1.9), (1.1, 2.), (1.1, 2.7), (.7, 3.1), (0, 3.1)], (.45, .50, .49), 10)
    U = np.linspace(0, L, 41); g = Front(f(L, 0, -D)[::2], -f.d, L, f.y, -f.o)
    for w in (f, g):      # the two end walls under the arch
        for a, b in zip(U, U[1:]): k.quad(w(a, 0, .1), w(b, 0, .1), w(b, max(top(b), S)-.05, .1), w(a, max(top(a), S)-.05, .1), RED); k.beam(w(a, top(a), .1), w(b, top(b), .1), 1.1, .7, SHELL, (float(w.o[0]), 0., float(w.o[1]))); 1.5 < a < L-3.3 and k.beam(w(a, top(a)-2.1, .2), w(b, top(b)-2.1, .2), .3, .35, tuple(v*.85 for v in RED), (float(w.o[0]), 0., float(w.o[1])))
        k.box(w, 0, L, 0, .7, 0, .25, STONE); k.box(w, M-22, M+22, 6.9, 7.3, 0, .4, SALMON)
        for q in (-1.5, -.5, .5, 1.5):      # four tall windows with a grid of bars
            c = M+q*8.6; X = np.linspace(c-3.8, c+3.8, 9); [k.quad(w(a, 8., .16), w(b, 8., .16), w(b, top(b)-3., .16), w(a, top(a)-3., .16), PANE) for a, b in zip(X, X[1:])]; [k.box(w, x-.06, x+.06, 8., top(x)-3., .1, .28, PALE) for x in X]
            for v in np.arange(8., top(c)-3., 1.35): q0 = [x for x in X if top(x)-3. > v]; q0 and k.box(w, min(q0), max(q0), v-.05, v+.05, .1, .26, PALE)
            for x in X[::2]: k.beam(w(x, top(x)-3., .2), w(min(x+1.9, c+3.8), top(min(x+1.9, c+3.8))-3., .2), .25, .3, SALMON)
            k.panel(w, c-2.4, c+2.4, .1, 4.9, .14, DARK if q in (-.5, 1.5) else (.72, .73, .72)); k.box(w, c-2.7, c+2.7, 4.9, 5.2, 0, .3, SALMON)
        for c in (9., L-9.): k.panel(w, c-1.6, c+1.6, 1.2, 4.2, .14, PANE); k.box(w, c-1.8, c+1.8, .9, 1.2, 0, .3, STONE)
    for w in (Front(f(L, 0, 0)[::2], -f.o, D, f.y, f.d), Front(f(0, 0, -D)[::2], f.o, D, f.y, -f.d)):      # the long walls: gates between slanting supports
        for j in range(B+1): u = min(max(j*W, .6), D-.6); k.beam(w(u, S-.4, -.2), w(u, -.3, 4.6), .9, 1.2, SALMON); k.box(w, u-.7, u+.7, -.2, .5, 0, 5.4, STONE)
        for j in range(B): [(k.panel(w, u-1.9, u+1.9, .1, 4.2, .08, DARK if (j+q) % 3 else (.70, .71, .70)), k.box(w, u-2.1, u+2.1, 4.2, 4.5, 0, .3, SALMON)) for q, u in enumerate((j*W+4.6, j*W+W-4.6))]


# ---------------------------------------------------------------- St Emeric's, 1938: a baroque church with two towers under green copper
def church(k):
    if NAVE not in k.at: return
    f = frame(*FRONT[IMRE]); N, r = k.one(NAVE); f.y = min(q['y'] for i in CHURCH if i in k.at for _, q in k.at[i]); T = 6.4; C = f.L/2
    for i in CHURCH:
        for _, q in k.at.get(i, []): k.blank(q)
    F = k.moved(f, 1.45); A, B = T-.1, f.L-T+.1; w = (B-A)/3; k.box(F, A, B, 18.4, 19.4, -.2, .5, TRIM); k.box(F, A, B, 0, 1.5, 0, .25, STONE); k.gable(F, C, 19.4, B-A+.8, 4., OCHRE, -9., .35, TRIM); [k.quad(F(C+m*(B-A+.8)/2, 19.4, -9.), F(C+m*(B-A+.8)/2, 19.4, .4), F(C, 23.45, .4), F(C, 23.45, -9.), (.42, .24, .19)) for m in (-1, 1)]
    for u in (A+.5, A+w-.5, A+w+.5, B-w-.5, B-w+.5, B-.5): k.box(F, u-.42, u+.42, 1.5, 17.4, 0, .28, TRIM); k.box(F, u-.58, u+.58, 16.7, 17.7, 0, .42, TRIM); k.box(F, u-.55, u+.55, 1.5, 2.3, 0, .38, STONE)
    for j in range(3):
        c = A+(j+.5)*w; k.arch(F, c, 2. if j != 1 else .3, 2.1, 7.6 if j != 1 else 7., GLASS if j != 1 else (.30, .19, .12), TRIM, .35, bars=1); k.arch(F, c, 11.4, 1.9, 4., tuple(v*.8 for v in OCHRE), TRIM, .3); p = F(c, 11.5, .35); k.figure(p[0], p[2], p[1], 2.7, F.o, TRIM); k.box(F, c-1.4, c+1.4, 10.9, 11.4, 0, .6, TRIM)
    disc(k, F, C, 21., .8, .4, TRIM, 14)
    for m in (-1, 0, 1): p = F(C+m*2.6, 19.7, .45); k.figure(p[0], p[2], p[1], 1.3 if m else 1.9, F.o, TRIM)
    for u in (T/2-.03, f.L-T/2+.03):      # the towers
        for s in k.faces(f, u, 0, -T/2, T/2+.02):
            for v0, v1, q in ((1.6, 9.2, .3), (10., 21.6, .24), (23.4, 33.2, .3)): [k.box(s, x-.55, x+.55, v0, v1, 0, q, TRIM) for x in (-T/2+.62, T/2-.62)]
            k.box(s, -T/2-.2, T/2+.2, 0, 1.5, 0, .35, STONE); [k.box(s, -T/2-.3, T/2+.3, a, b, 0, e, TRIM) for a, b, e in ((9.2, 9.9, .4), (21.6, 22.5, .65), (22.5, 23.2, .35))]
            k.window(s, 0, 4., 1.1, 2.2, trim=TRIM); k.arch(s, 0, 12.6, 1.3, 3.2, GLASS, TRIM, .25); k.window(s, 0, 18., 1., 1.4, trim=TRIM); k.arch(s, 0, 24.6, 1.9, 6.2, (.13, .17, .16), TRIM, .35); disc(k, s, 0, 33., .95, .34, TRIM, 14)
            for a, b in zip(np.linspace(-1.9, 1.9, 9), np.linspace(-1.9, 1.9, 9)[1:]): q = lambda x: 33.4+1.5*math.sqrt(max(1-(x/2.)**2, 0)); k.beam(s(a, q(a), .3), s(b, q(b), .3), .5, .7, TRIM, (float(s.o[0]), 0., float(s.o[1])))
            for m in (-1, 1): k.box(s, min(m*1.8, m*(T/2+.4)), max(m*1.8, m*(T/2+.4)), 33.3, 34.1, 0, .65, TRIM)
        p = f(u, 36.2, -T/2); rot = math.atan2(f.d[1], f.d[0])+math.pi/8; k.squared(f, u, 34.2, -T/2, [(T/2+.25, 0), (T/2+.1, 1.1), (T/2-.6, 2.2), (2.3, 3.)], PATINA)
        k.turned(p[0], p[2], p[1]+.6, [(2.6, 0), (2.5, .5), (3.3, .9), (3.95, 1.7), (3.8, 2.5), (2.9, 3.2), (2.1, 3.7), (1.85, 4.2), (1.8, 6.6), (2.35, 6.8), (2.35, 7.2), (1.7, 7.7), (1.3, 8.2), (1.15, 9.4), (1.65, 9.7), (1.6, 10.1), (1.05, 10.6), (.85, 11.1), (.75, 12.1), (1.1, 12.4), (1.05, 12.8), (.6, 13.3), (.4, 14.2), (.55, 14.5), (.2, 15.)], PATINA, 16, rot)
        for j in range(8): a = rot+j*math.pi/4+math.pi/8; o = np.array((math.cos(a), math.sin(a))); s = Front(np.array((p[0], p[2]))+o*1.82, (-o[1], o[0]), 0, p[1]+4.9, o); k.arch(s, 0, 0, .62, 1.9, (.10, .14, .13), PATINA, .1)
        k.turned(p[0], p[2], p[1]+15.5, [(.1, 0), (.42, .25), (.5, .55), (.42, .85), (.08, 1.1)], GOLD, 10); k.cross(p[0], p[2], p[1]+16.5, 2.2, f.d)
    for P, q, lo in [(N, r, 10.)]+[(*k.one(i), 0.) for i in AISLES if i in k.at]:      # nave and aisles
        for s in k.sides(Polygon(P.exterior), f.y, 8.):
            if abs(float(s.o @ f.d)) < .9: continue
            n = max(round(s.L/5.6), 1); v = s.L/n; H = q['y']+q['h']-f.y
            if lo: k.box(s, 0, s.L, H-1.3, H-.2, 0, .55, TRIM); [k.box(s, j*v-.4, j*v+.4, lo, H-1.3, 0, .3, TRIM) for j in range(n+1)]; [(k.arch(s, (j+.5)*v, lo+3., 1.7, 5.4, GLASS, TRIM, .3, bars=1), k.box(s, (j+.5)*v-1.3, (j+.5)*v+1.3, lo+2.6, lo+3., 0, .3, TRIM)) for j in range(n)]
            else: H = min(H, 9.); k.box(s, 0, s.L, H-1.3, H-.7, 0, .45, TRIM); k.box(s, 0, s.L, 0, 1.2, 0, .2, STONE); [(k.arch(s, (j+.5)*v, 3.7, 3., 2.2, GLASS, TRIM, .3, bars=2), k.box(s, j*v+.1, j*v+.8, 1.2, H-1.3, 0, .22, TRIM)) for j in range(n)]


# ---------------------------------------------------------------- the round pavilion on Móricz Zsigmond körtér, 1943: a thin white ring of concrete over glass walls
def pavilion(k):
    P, r = k.one(PAVILION)
    if P is None: return
    k.blank(r); y = r['y']; c = P.centroid; ring = c.buffer(19.1, 24).difference(c.buffer(9.6, 24)); k.slab(ring, y+3.7, y+4.3, (.86, .86, .83)); k.flat(ring.difference(P), y+3.68, (.80, .80, .77))
    for R, m, w in ((15.46, 1, 1.35), (11.34, -1, 1.35)):
        n = round(2*math.pi*R/w)
        for j in range(n):
            a, b = 2*math.pi*j/n, 2*math.pi*(j+1)/n; p, q = ((c.x+R*math.cos(t), c.y+R*math.sin(t)) for t in (a, b)); k.quad((p[0], y+.45, p[1]), (q[0], y+.45, q[1]), (q[0], y+3.6, q[1]), (p[0], y+3.6, p[1]), PANE if j % 7 else (.72, .72, .69)); k.beam((p[0], y, p[1]), (p[0], y+3.7, p[1]), .09, .09, IRON)
    for j in range(16): a = 2*math.pi*(j+.5)/16; k.turned(c.x+17.3*math.cos(a), c.y+17.3*math.sin(a), y, [(.2, 0), (.2, 3.7)], (.80, .80, .77), 10)


# ---------------------------------------------------------------- shopping centres
def shops(k, s, y0=.3, y1=4.4, w=5.): n = max(round(s.L/w), 1); v = s.L/n; [(k.panel(s, j*v+.15, (j+1)*v-.15, y0, y1, .06, PANE if j % 3 else (.32, .36, .36)), k.box(s, (j+1)*v-.14, (j+1)*v+.14, 0, y1+.3, 0, .2, SEAM)) for j in range(n)]; k.box(s, 0, s.L, y1, y1+.5, 0, .45, SEAM)
def curtain(k, s, y0, y1, w=1.6, h=1.9, col=PANE, frame_=(.62, .66, .67)):      # a glass hall
    k.panel(s, 0, s.L, y0, y1, .08, col); n = max(round(s.L/w), 1); [k.box(s, j*s.L/n-.05, j*s.L/n+.05, y0, y1, 0, .2, frame_) for j in range(n+1)]; [k.box(s, 0, s.L, v-.04, v+.04, 0, .17, frame_) for v in np.arange(y0, y1+.1, h)]
def slanted(k, s, y0, y1, seed):
    """silver panels between leaning strips of pale glass, with dark lines across"""
    k.panel(s, 0, s.L, y0, y1, .1, SILVER); H = y1-y0; n = max(round(s.L/7.5), 1); v = s.L/n
    for q in np.arange(y0+1.1, y1, 1.1): k.panel(s, 0, s.L, q-.025, q+.025, .12, (.56, .57, .57))
    for j in range(n+1):
        lean = (1.4, -.9, .5, -1.6, 1.1)[(j+seed) % 5]; a = min(max(j*v+(0 if 0 < j < n else .6 if j == 0 else -.6), .5), s.L-.5); q = lambda u: min(max(u, 0), s.L); k.quad(s(q(a-.55), y0, .15), s(q(a+.55), y0, .15), s(q(a+lean+.35), y1, .15), s(q(a+lean-.35), y1, .15), MINT)
        if j < n: b = y0+H*(.42, .66, .5, .72)[(j+seed) % 4]; c = y0+H*(.60, .48, .74, .52)[(j+seed) % 4]; k.beam(s(j*v, b, .16), s((j+1)*v, c, .16), .16, .22, SEAM, (float(s.o[0]), 0., float(s.o[1])))
def allee(k):
    P, r = k.one(ALLEE)
    if P is None: return
    k.blank(r); y, H = r['y'], r['h']; COURT = (lambda x, z: x > -449 and z < 2441)
    for i, s in enumerate(k.sides(Polygon(P.exterior), y, 1.6)):
        m = s(s.L/2, 0, 0); east = COURT(m[0], m[2]); shops(k, s)
        if s.L < 3.2: k.panel(s, 0, s.L, 4.9, H, .08, LIME if east else SILVER); continue
        if (-464 < m[0] < -444 and 2420 < m[2] < 2428) or (-489 < m[0] < -481 and 2472 < m[2] < 2511 and s.L > 30): curtain(k, s, 4.9, H-.2); k.box(s, 0, s.L, H-.7, H+.6, -.3, .4, ZINC); continue
        if east:      # limestone frames round long rows of windows
            k.panel(s, 0, s.L, 4.9, H, .08, LIME); n = max(round(s.L/3.2), 1); v = (s.L-2.)/n
            for a, b in ((5.6, 9.2), (10.4, 14.4)): k.panel(s, 1., s.L-1., a, b, .12, PANE); [k.panel(s, 1+j*v, 1+(j+.42)*v, a, b, .16, (.42, .40, .37) if (j+int(a)) % 3 else (.30, .38, .42)) for j in range(n)]; k.box(s, .6, s.L-.6, b, b+.35, 0, .5, LIME); k.box(s, .6, s.L-.6, a-.3, a, 0, .5, LIME)
            k.box(s, 0, s.L, H-.6, H+.7, -.25, .3, LIME)
        else: slanted(k, s, 4.9, H-.1, i); k.box(s, 0, s.L, H-.7, H+.8, -.25, .3, SILVER)
    for hole in P.interiors:
        for q in k.sides(Polygon(hole), y, 3.): curtain(k, Front(q.a, q.d, q.L, y, -q.o), 1., H-1., 2.4, 3.6)
def etele(k):
    P, r = k.one(ETELE)
    if P is None: return
    k.blank(r); y, H = r['y'], r['h']
    for i, s in enumerate(k.sides(Polygon(P.exterior), y, 1.6)):
        k.box(s, 0, s.L, H-.8, H+.7, -.3, .5, ZINC)
        if s.L < 6: k.panel(s, 0, s.L, 0, H, .08, SILVER); continue
        k.panel(s, 0, s.L, 0, 5.6, .06, PANE); n = max(round(s.L/6.), 1); [k.box(s, j*s.L/n-.3, j*s.L/n+.3, 0, 5.6, 0, .4, (.55, .16, .13) if j % 2 else SEAM) for j in range(n+1)]; k.box(s, 0, s.L, 5.6, 6.3, 0, .7, (.55, .16, .13))
        u, j = 0., i
        while u < s.L-.5:      # boxes of grey panels, bronze mesh and glass beside each other, standing out by different amounts
            w = min((26., 14., 21., 12., 30.)[j % 5], s.L-u); w = s.L-u if s.L-u-w < 7 else w; kind = ('grey', 'glass', 'mesh', 'glass', 'grey')[j % 5]; g = Front(s(u, 0)[::2], s.d, w, y, s.o)
            if kind == 'glass': curtain(k, g, 6.3, H-.6, 1.8, 2.4)
            else:
                e, a, b, col = (1.1, 6.6, H+.9, SILVER) if kind == 'grey' else (1.9, 9.2, H+1.6, BRONZE); k.box(g, .2, w-.2, a, b, -.6, e, col, True); kind == 'mesh' and curtain(k, g, 6.3, 9.2, 1.8, 1.4)
                for v in np.arange(a+1.5, b-.3, 1.5 if kind == 'grey' else .75): k.box(g, .2, w-.2, v-.035, v+.035, e, e+.06, tuple(x*.78 for x in col))
                for x in np.arange(3.2, w-1, 3.2): k.box(g, x-.035, x+.035, a, b, e, e+.05, tuple(q*.8 for q in col))
            u += w; j += 1


# ---------------------------------------------------------------- Eötvös University at Lágymányos: red brick below, glass above, sloping glass roofs; two domes and a dish on the north block
def university(k):
    for i in BASES:
        for P, r in k.at.get(i, []): k.blank(r); y, H = r['y'], r['h']; k.walls(P, y, y+H-.05, BRICK, .04); [(k.window(s, (j+.5)*s.L/n, 1.2, 1.8, 1.8, PANE, ZINC), k.window(s, (j+.5)*s.L/n, 4.6, 1.8, 1.8, PANE, ZINC)) for s in k.sides(Polygon(P.exterior), y, 3.) for n in [max(round(s.L/3.6), 1)] for j in range(n)]; k.slab(P.buffer(.2).difference(P.buffer(-.3)), y+H-.1, y+H+.9, (.74, .72, .67))
    for i, storeys in UNI.items():
        for P, r in k.at.get(i, []):
            k.blank(r); y, H = r['y'], r['h']; storeys -= 1; h = H/storeys; south = i == 24726485
            for s in [*k.sides(Polygon(P.exterior), y, 2.4), *(Front(q.a, q.d, q.L, y, -q.o) for c in P.interiors for q in k.sides(Polygon(c), y, 3.))]:
                n = max(round(s.L/3.6), 1); w = s.L/n
                for j in range(n):
                    b = (storeys if s.L < 19 or j in (0, n-1) else 1) if south else (2, 2, 3, 4, 5, 5, 4, 3)[j % 8]      # up to this storey brick, above it glass or grey bands
                    k.panel(s, j*w, (j+1)*w, 0, b*h, .05, BRICK)
                    for q in range(storeys):
                        a = q*h+1.1
                        if q < b: k.window(s, (j+.5)*w, a, w*.56, h-1.6, PANE, ZINC, .12)
                        elif not south: k.panel(s, j*w, (j+1)*w, q*h, (q+1)*h, .07, ((.18, .30, .36), (.24, .37, .42), (.16, .26, .32))[(j*3+q) % 3]); k.box(s, j*w-.05, j*w+.05, q*h, (q+1)*h, 0, .18, ZINC); k.box(s, j*w, (j+1)*w, (q+1)*h-.06, (q+1)*h+.06, 0, .16, ZINC)
                        else: k.panel(s, j*w, (j+1)*w, q*h, (q+1)*h, .07, (.66, .68, .67)); k.panel(s, j*w+.12, (j+1)*w-.12, a, a+h-1.6, .12, PANE)
                k.box(s, 0, s.L, H-.2, H+.3, -.3, .35, ZINC)
            for Q in pieces(P.buffer(-5.5, join_style='mitre'), 40.):      # the top storey stands back under a glass slope
                k.slab(Q, y+H, y+H+3.38, ZINC, (.50, .56, .58))
                for s in k.sides(Polygon(Q.exterior), y+H, 6.): m = 4.2; k.quad(s(-m, .3, m), s(s.L+m, .3, m), s(s.L, 3.38, 0), s(0, 3.38, 0), (.34, .45, .50)); [k.beam(s(u, .34, m), s(u, 3.42, 0), .1, .12, ZINC) for u in np.arange(.5, s.L, 3.6)]
    for P, r in k.at.get(DISH, []): c = P.centroid; x, z, t = c.x, c.y, r['y']+r['h']; k.turned(x, z, t, [(5.4, 0), (5.4, .3), (6.2, .4), (6.2, .7), (3.6, .8), (3.6, 3.), (4.4, 3.1), (4.4, 3.4), (.4, 3.5), (.35, 5.8)], (.42, .47, .46), 16); k.turned(x, z, t+5.6, [(.3, 0), (1.5, .5), (2.6, 1.3), (2.5, 1.35), (1.4, .7), (0, .4)], (.72, .74, .74), 16)


# ---------------------------------------------------------------- Budapest ONE: a winding office house of glass between white bands
def one(k):
    P, r = k.one(ONE)
    if P is None: return
    k.blank(r); y, H = r['y'], r['h']; h = H/9; k.walls(P, y, y+H-.1, (.34, .46, .49), .06)
    for q in range(10): k.slab(P.buffer(.55), y+q*h-.35 if q else y-.2, y+q*h+.45 if q < 9 else y+H+.9, (.88, .90, .89), False); k.flat(P.buffer(.55).difference(P.buffer(-.1)), y+q*h+(.45 if q < 9 else .9), (.88, .90, .89))
    for ring in (P.exterior, *P.interiors):
        n = int(ring.length/1.7)
        for j in range(n):
            a, b = ring.interpolate(j*1.7), ring.interpolate(j*1.7+.1); d = np.array((b.x-a.x, b.y-a.y))*10; o = np.array((d[1], -d[0])); k.beam((a.x+o[0]*.12, y+.4, a.y+o[1]*.12), (a.x+o[0]*.12, y+H, a.y+o[1]*.12), .09, .16, (.55, .62, .63), (float(o[0]), 0., float(o[1])))


# ---------------------------------------------------------------- BudaPart: the red hotel, the office house with its white fins, the tower in a white lattice
def budapart(k):
    P, r = k.one(HOTEL)
    if P is not None:
        k.blank(r); y, H = r['y'], r['h']; CLAY = (.50, .19, .18); k.walls(P, y, y+H-.05, CLAY, .04); k.slab(P.buffer(.05).difference(P.buffer(-.4)), y+H-.1, y+H+.9, CLAY)
        for i, s in enumerate(k.sides(P, y, 8.)):
            n = max(round(s.L/3.3), 1); w = s.L/n; h = (H-5.)/8; k.panel(s, .8, s.L-.8, .2, 4.4, .08, PANE); [k.box(s, u-.35, u+.35, 0, 4.6, 0, .25, CLAY) for u in np.linspace(.8, s.L-.8, max(int(s.L/5), 2))]
            for v in np.arange(5., H, h): k.box(s, 0, s.L, v-.03, v+.03, 0, .07, tuple(q*.7 for q in CLAY))
            for j in range(n):
                if s.L > 40 and j > n-5: continue      # a closed wall at one end
                for q in range(8): k.window(s, (j+.5)*w, 5.6+q*h, 1.7 if q < 7 else w-.35, 2.1, PANE, (.30, .30, .30), .1)
    for P, r in k.at.get(GATE, []):
        k.blank(r); y, H = r['y'], r['h']; k.walls(P, y+4.6, y+H-.05, (.20, .32, .42), .05); k.slab(P.buffer(.3).difference(P.buffer(-.4)), y+H-.1, y+H+1., (.74, .77, .79)); n = round((H-4.6)/3.4)
        for s in [*k.sides(Polygon(P.exterior), y, 3.), *(Front(q.a, q.d, q.L, y, -q.o) for c in P.interiors for q in k.sides(Polygon(c), y, 3.))]:
            k.panel(s, 0, s.L, .1, 4.6, .06, (.14, .24, .27)); m = max(round(s.L/1.6), 1); [k.box(s, 0, s.L, 4.6+j*(H-4.6)/n-.12, 4.6+j*(H-4.6)/n+.12, 0, .2, (.58, .62, .64)) for j in range(n)]
            for j in range(m+1): [k.box(s, j*s.L/m-.07, j*s.L/m+.07, 4.6+q*(H-4.6)/n, 4.6+min(q+2, n)*(H-4.6)/n, 0, .42, (.80, .83, .84)) for q in range(j % 2, n, 2)]
    P, r = k.one(LATTICE)
    if P is not None:
        k.blank(r); y, H = r['y'], r['h']; k.slab(P.buffer(.3).difference(P.buffer(-.5)), y+H-.1, y+H+1.2, WHITE)
        for s in k.sides(P, y, 3.):
            n = max(round(s.L/3.3), 1); w = s.L/n; m = 15; h = H/m; k.panel(s, 0, s.L, 0, H, .05, (.27, .29, .31)); [k.box(s, max(j*w-.3, 0), min(j*w+.3, s.L), 0, H, 0, .55, (.86, .86, .83)) for j in range(n+1)]; [k.box(s, 0, s.L, q*h-.28, q*h+.28, 0, .5, (.86, .86, .83)) for q in range(1, m+1)]
            for q in range(1, m):
                for j in range(n): (j*7+q*3) % 5 < 2 and k.box(s, j*w+.3, (j+1)*w-.3, q*h+.28, q*h+1.2, 0, .3, (.62, .52, .43))


# ---------------------------------------------------------------- Holy Angels in Gazdagrét, 2002: curved walls, a black ribbed bell of a roof, a glass gable
def angels(k):
    if ANGELS not in k.at: return
    top = 0.
    for P, r in k.at[ANGELS]:
        k.blank(r); y, h = r['y'], r['h']; heart = P.contains(HEART); top = y+h if heart else top; k.slab(P.buffer(.25).difference(P.buffer(-.4)), y+h-.1, y+h+.5, (.20, .19, .19))
        for s in k.sides(Polygon(P.exterior), y, 2.6, .5):
            if heart: [k.box(s, 0, s.L, v, v+.05, 0, .06, (.55, .50, .43)) for v in np.arange(1., h, .6)]; continue
            n = max(round(s.L/3.4), 1); w = s.L/n
            for j in range(n):
                k.arch(s, (j+.5)*w, 1.1, 1.1, 2., GLASS, (.52, .30, .14), .14, bars=1)
                if (j+int(s.L)) % 2: k.arch(s, (j+.5)*w, 4.5, 1.1, 1.8, GLASS, (.52, .30, .14), .14, bars=1)
    x, z = HEART.x, HEART.y; prof = [(8.6, 0), (8.2, .5), (7., 1.8), (5.7, 3.8), (4.7, 6.2), (4., 8.6), (3.6, 10.6)]; BLACK = (.12, .12, .13); k.turned(x, z, top, [(9., 0), (9., .4), (8.6, .4)], (.70, .63, .50), 32); k.turned(x, z, top+.4, prof, BLACK, 24)
    for j in range(24):
        a = j*math.pi/12; q = [(x+(R+.12)*math.cos(a), top+.4+v, z+(R+.12)*math.sin(a)) for R, v in prof]; [k.beam(b, c, .26, .42, (.17, .17, .18), (math.cos(a), 0., math.sin(a))) for b, c in zip(q, q[1:])]; k.beam(q[-1], (x+3.9*math.cos(a), top+12.1, z+3.9*math.sin(a)), .26, .5, BLACK)
    k.turned(x, z, top+11., [(2.6, 0), (2.6, 1.), (2.4, 1.9), (1.8, 2.8), (1., 3.3), (0, 3.5)], (.55, .64, .67), 16); [k.beam((x+2.62*math.cos(a), top+12., z+2.62*math.sin(a)), (x+.9*math.cos(a), top+14.35, z+.9*math.sin(a)), .1, .1, IRON) for a in np.arange(12)*math.pi/6]; k.cross(x, z, top+14.4, 3.6, (.8, .6), (.75, .76, .76))
    f = Front((x-6., z-10.), (.6, -.8), 12., top, (-.8, -.6)); k.saddle(f, 0, 9., -2.5, 2.5, 0., 4.4, (.52, .62, .65), 'u', (.45, .55, .58)); [k.beam(f(u, 0, e), f(u, 4.4, 0), .12, .12, WHITE) for u in np.arange(0, 9.1, 1.5) for e in (-2.5, 2.5)]; k.beam(f(0, 4.4, 0), f(9., 4.4, 0), .14, .14, WHITE)


# ---------------------------------------------------------------- Budaörs airport, 1937: a round hall in three steps with railings, the control cabin on top, two low wings
def airport(k):
    if AIRPORT not in k.at: return
    Q = k.at[AIRPORT]; D = max(Q, key=lambda q: q[1]['h']); y, H = D[1]['y'], D[1]['h']; x, z = DRUM.x, DRUM.y; COAT, OCHRE2, RAIL = (.85, .83, .77), (.72, .55, .27), (.80, .80, .77); wings = shapely.union_all([P for P, r in Q if r is not D[1]]) if len(Q) > 1 else Polygon()
    for _, r in Q: k.blank(r)
    ring = lambda R, v, w=.07, col=RAIL, n=48: [k.beam((x+R*math.cos(a), y+v, z+R*math.sin(a)), (x+R*math.cos(b), y+v, z+R*math.sin(b)), w, w, col) for a, b in zip(np.arange(n)*2*math.pi/n, np.arange(1, n+1)*2*math.pi/n)]
    k.turned(x, z, y, [(16.27, -.5), (16.27, 3.8)], OCHRE2, 48); k.turned(x, z, y, [(16.25, 3.8), (16.25, 7.6)], COAT, 48); k.turned(x, z, y, [(16.25, 7.6), (16.25, H), (16.5, H), (16.5, H+.5), (16., H+.5), (16., H)], COAT, 48)
    for v, R in ((3.8, 18.6), (7.6, 18.)):      # terraces round the hall
        k.turned(x, z, y+v, [(16.2, -.12), (R, -.12), (R, .14), (16.2, .14)], (.74, .72, .67), 48); [ring(R-.12, v+q) for q in (.45, .75, 1.05)]
        for a in np.arange(40)*2*math.pi/40: k.beam((x+(R-.12)*math.cos(a), y+v, z+(R-.12)*math.sin(a)), (x+(R-.12)*math.cos(a), y+v+1.08, z+(R-.12)*math.sin(a)), .06, .06, RAIL)
    for j in range(24):
        a = (j+.5)*2*math.pi/24; o = np.array((math.cos(a), math.sin(a))); s = Front(np.array((x, z))+o*16.18, (-o[1], o[0]), 0, y, o); free = not wings.dwithin(Point(x+o[0]*17.5, z+o[1]*17.5), .5)
        for v, h, w in ((1.2, 1.8, 2.7), (4.9, 1.9, 2.9), (8.6, 1.7, 2.9)):
            if v < 7 and not free: continue
            k.panel(s, -w/2-.12, w/2+.12, v-.12, v+h+.12, .12, WHITE); [k.panel(s, -w/2+q*w/3+.06, -w/2+(q+1)*w/3-.06, v, v+h, .15, GLASS) for q in range(3)]
        if free and j % 2: p = s(1.9, 0, 2.2); k.turned(p[0], p[2], y, [(.13, 0), (.13, 3.7)], RAIL, 8)
    k.turned(x+1.5, z+3., y+H, [(8.6, 0), (8.6, 1.5), (8.9, 1.55), (8.9, 1.8), (0, 1.9)], COAT, 32); cx, cz = x+1., z-8.6      # the light well and, towards the airfield, the cabin
    k.turned(cx, cz, y+H, [(3.1, 0), (3.1, 1.5)], COAT, 20); k.turned(cx, cz, y+H+1.5, [(2.95, 0), (2.95, 1.3)], (.16, .22, .24), 20); k.turned(cx, cz, y+H+2.8, [(3.1, 0), (3.3, .05), (3.3, .75), (0, .9)], (.62, .40, .30), 20); [k.beam((cx+3.*math.cos(a), y+H+1.5, cz+3.*math.sin(a)), (cx+3.*math.cos(a), y+H+2.8, cz+3.*math.sin(a)), .1, .1, WHITE) for a in np.arange(20)*math.pi/10]
    for dx, dz, h in ((2.5, -8.4, 9.), (-13., -4., 7.5), (13.5, 3., 6.5)): k.beam((x+dx, y+H, z+dz), (x+dx, y+H+h, z+dz), .09, .09, IRON)
    d = np.array((.34, .94)); f = Front((x+d[0]*15.8+d[1]*8., z+d[1]*15.8-d[0]*8.), (-d[1], d[0]), 16., y, d); k.box(f, 0, 16, 3.75, 4.5, -1., 6.4, (.76, .74, .69), True); k.panel(f, 1.5, 14.5, .1, 3.6, .9, (.13, .15, .16)); [k.box(f, u-.06, u+.06, .1, 3.6, .8, 1.05, WHITE) for u in np.arange(1.5, 14.6, 1.3)]; [k.turned(*(lambda p: (p[0], p[2], y))(f(u, 0, 5.8)), [(.16, 0), (.16, 3.8)], RAIL, 10) for u in (.7, 15.3)]      # the way in under its canopy, from the street
    for P, r in Q:
        if r is D[1]: continue
        h = r['h']; k.slab(P.buffer(.12).difference(P.buffer(-.3)), y+h-.1, r['y']+h+.4, COAT)
        for s in k.sides(Polygon(P.exterior), r['y'], 3.):
            if DRUM.distance(Point(s(s.L/2, 0)[::2])) < 16.6: continue
            n = max(round(s.L/3.2), 1); [k.window(s, (j+.5)*s.L/n, v, 1.5, 1.5, trim=WHITE, t=.1) for j in range(n) for v in (1.2, 4.6)]; k.box(s, 0, s.L, 3.55, 3.7, 0, .1, (.74, .72, .67))
        if P.centroid.x < x-10:      # the stair tower at the end of the western wing
            c = (-5288., 5578.5); t = Front((c[0]+3.8, c[1]-3.2), (-.62, .78), 6., r['y'], (.78, .62)); k.box(t, 0, 6., 0, 12.2, -5., 0, COAT, True); k.quad(t(0, 12.2, 0), t(6, 12.2, 0), t(6, 12.2, -5), t(0, 12.2, -5), (.60, .59, .55)); [k.panel(t, 2.3, 3.7, v, v+1.1, .04, GLASS) for v in np.arange(1.6, 11, 1.45)]


# ---------------------------------------------------------------- the Lutheran church in Kelenföld, 1928: a white tower over the way in, a parish house on each side
def lutheran(k):
    if LUTHERAN not in k.at: return
    f = frame(*FRONT[LUTHERAN]); Q = k.at[LUTHERAN]; f.y = min(r['y'] for _, r in Q); C, COAT, EDGE, SLATE = f.L/2, (.86, .84, .77), (.78, .75, .67), (.27, .27, .26); T = max(Q, key=lambda q: q[1]['h'])
    for P, r in Q:
        k.blank(r)
        if r is T[1]: continue
        for s in k.sides(Polygon(P.exterior), r['y'], 3.4):
            m = s(s.L/2, 0, .4); h = r['h']
            if any(P2 is not P and P2.dwithin(Point(m[0], m[2]), .3) for P2, _ in Q): continue
            n = max(round(s.L/3.4), 1); w = s.L/n; k.box(s, 0, s.L, 0, 1.3, 0, .15, STONE); k.box(s, 0, s.L, h-.5, h-.1, 0, .3, EDGE)
            for j in range(n): k.arch(s, (j+.5)*w, 2.3, 1.5, 3.1, GLASS, EDGE, .3, bars=1); h > 7.8 and k.panel(s, (j+.5)*w-.5, (j+.5)*w+.5, .4, 1., .17, DARK)
    F = k.moved(f, .02); k.gable(F, C, 9.2, f.L, 6.8, COAT, -2., .3, EDGE); k.panel(F, 0, f.L, 0, 9.2, .06, COAT); k.box(F, 0, f.L, 0, 1.2, 0, .3, STONE); disc(k, F, C, 7.9, 1.05, .32, EDGE, 20); disc(k, F, C, 7.9, .8, .36, GLASS, 20)
    for w, h, e, col in ((5., 6., .12, EDGE), (4.2, 5.55, .2, COAT), (3.4, 5.1, .28, EDGE), (2.6, 4.65, .36, (.36, .20, .13))): k.arch(F, C, .9, w, h-.9, col, col, 0, e)
    for i in range(5): k.box(F, C-2.-i*.35, C+2.+i*.35, 0, .9-i*.18, 0, .8+i*.35, STONE)
    t = 4.; [k.arch(F, u, 2.6, 1.1, 2.8, GLASS, EDGE, .25) for u in (1.7, f.L-1.7)]; H = T[1]['y']+T[1]['h']-f.y
    for s in k.faces(f, C, 0, -5.4, t+.02):
        k.gable(s, 0, 12.6, 7.2, 5., COAT, 0, .3, EDGE); [k.panel(s, u-.18, u+.18, 13.6, 15., .33, DARK) for u in (-.45, .45)]; k.box(s, -t-.1, t+.1, 18.6, 19., 0, .3, EDGE)
        for u in (-1.25, 1.25): k.arch(s, u, 20.2, 1.7, 4., (.14, .13, .12), EDGE, .28)
        k.box(s, -.22, .22, 20.2, 23.2, 0, .5, COAT); [k.box(s, u-.4, u+.4, 19., H-1.2, 0, .18, COAT) for u in (-t+.45, t-.45)]; k.box(s, -t-.35, t+.35, H-1.2, H-.6, 0, .4, EDGE); k.box(s, -t-.5, t+.5, H-.6, H, 0, .55, COAT); k.gable(s, 0, H, 3.6, 3.6, COAT, -1.6, .3, EDGE); k.arch(s, 0, H+.5, .9, 1.7, DARK, EDGE, .14, e=.33)
    k.squared(f, C, H, -5.4, [(t+.45, 0), (t-.5, 1.2), (.55, 11.6)], SLATE); k.squared(f, C, H+11.4, -5.4, [(.62, 0), (.06, 2.)], PATINA); p = f(C, H+13.2, -5.4); k.turned(p[0], p[2], p[1], [(.05, 0), (.26, .2), (.05, .5)], GOLD, 8); k.cross(p[0], p[2], p[1]+.4, 1.7, f.d, IRON)


# ---------------------------------------------------------------- the hall of residence of 1981: bare concrete on the sides, a light metal front with windows towards the street and the yard
def students(k):
    METAL, CAST = (.64, .68, .72), (.60, .59, .55)
    for i in STUDENTS:
        for P, r in k.at.get(i, []):
            k.blank(r); y, h = r['y'], r['h']; front = i in (776062301, 776062304, 776062305, 776062306, 776062307, 776062309); k.walls(P, y, y+h-.03, METAL if front else CAST, .05)
            for s in k.sides(P, y, 2.6):
                m = float(s.o @ (-.58, -.81))
                if front and abs(m) > .9:
                    n = max(round(s.L/3.2), 1); w = s.L/n
                    for q in range(int(h/3.05)):
                        v = h-3.05*(q+1); k.box(s, 0, s.L, v-.05, v+.05, 0, .12, tuple(c*.8 for c in METAL)); [k.window(s, (j+.5)*w, v+.8, w*.62, 1.6, (.20, .25, .29), (.82, .84, .85), .1) for j in range(n)]
                    [k.box(s, j*w-.12, j*w+.12, 0, h, 0, .3, tuple(c*.92 for c in METAL)) for j in range(n+1)]
                elif not front: [k.box(s, u-.09, u+.09, 0, h, 0, .16, tuple(c*.9 for c in CAST)) for u in np.arange(.8, s.L, 1.6)]
