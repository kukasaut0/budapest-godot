"""Vajdahunyad Castle in City Park: set out on its mapped parts (vajdahunyad_parts.json) and dressed after photographs.
  Blender -b --factory-startup -P tools/blender/vajdahunyad.py [-- preview_folder]
writes tools/budapest/models/vajdahunyad_base.npz, which tools/hybrid/vajdahunyad_model.py dresses with photographed stone and tiles. h is the height above
the park's ground. Heights and places of the towers and roofs seen from the lake and from the south were measured on two photographs whose cameras were solved
from the mapped towers (they meet within 0.3 m of the map); the tower of the Apostles comes out at 50 m, as published. Guessed: the cloister and chapel,
the courtyard sides, and windows no photograph shows."""
import json, math, sys
from pathlib import Path
import numpy as np
sys.path.insert(0, str(Path(__file__).parent)); sys.dont_write_bytecode = True
import stone
stone.STONE, stone.TRIM, stone.SHADE = (.74, .69, .59), (.84, .80, .71), (.60, .55, .46)
from house import *
import house

ROCK, TILES = (1., 0., 1.), (0., 1., 1.)      # laid with photographed stone and tiles later
LIME, CREAM, ZINC, PATINA = (.64, .58, .48), (.58, .49, .35), (.40, .41, .43), (.40, .56, .47)
house.STONE = STONE = ROCK; house.TILE = house.TILE2 = TILE = TILE2 = TILES; PALE = house.PALE = (.60, .56, .47)
for fn in (roof, cone, turret): fn.__defaults__ = tuple(TILES if q in ((.54, .25, .17), (.45, .19, .13)) else ROCK if q == (.74, .69, .59) else q for q in fn.__defaults__)
arched.__defaults__ = tuple(PALE if q == (.84, .80, .71) else q for q in arched.__defaults__); PLASTER = (.40, .41, .38); BRICK = (.45, .22, .15); BUFF = (.62, .57, .47); OCHRE = (.52, .42, .28)

PARTS.update(json.loads((Path(__file__).parent/'vajdahunyad_parts.json').read_text()))
G = [A(q) for q in PARTS.pop('gothic')['p'][0]]; T1, T4 = A((2015.3, -1985.7)), A((2028.1, -1967.4)); DD = (T4-T1)/np.linalg.norm(T4-T1); NN = A((DD[1], -DD[0]))
pl = lambda s, e: T1+DD*s+NN*e      # along the four turrets of the lake front, and in from them


def part(n, ring, wall, eave=.5):
    ring = [A(q) for q in ring]; c = sum(ring)/len(ring)
    if sum(a[0]*b[1]-b[0]*a[1] for a, b in zip(ring, ring[1:]+ring[:1])) < 0: ring = ring[::-1]
    out = []
    for a, b, c_ in zip(ring[-1:]+ring[:-1], ring, ring[1:]+ring[:1]):
        d0, d1 = (b-a)/np.linalg.norm(b-a), (c_-b)/np.linalg.norm(c_-b); n0, n1 = A((d0[1], -d0[0])), A((d1[1], -d1[0])); m = n0+n1; m = m/max(float(m@n0), .3)
        out.append(b+m*eave if float((b+m*.1-c)@(b-c)) > float((b-c)@(b-c)) else b-m*eave)
    PARTS[n] = dict(p=[ring], eave=[out]); WALL[n] = wall


part('throne', [G[0], G[1], G[2], G[5], (2022.4, -1999.3), (2012., -1999.5)], 18.6); part('hall', [pl(-1.5, 3.4), pl(24.5, 3.4), pl(24.5, 15.2), pl(-1.5, 15.2)], 18.8)
part('gallery', [pl(-3.5, 0), pl(24.5, 0), pl(24.5, 3.5), pl(-3.5, 3.5)], 15.7, .3); part('apse', [G[11], G[12], G[13], G[14], (2032.6, -1968.6), (2037.5, -1972.8), G[10]], 18.9); part('link', [pl(24.4, 15.2), G[7], G[8], G[9], G[10], pl(24.4, 8)], 15.)
WALL.update(gate=24., blunt=14.4, nebojsza=31., apostles=28., french=9.2, renaissance=15.5, baroque=19.4, german=16., katalin=29.5, knights=10.5, cloister=4.7, chapel=8.5)
RISE.update(gate=13., link=6., apse=6.8, renaissance=7.5, baroque=5.1, knights=6., cloister=1.8, chapel=6.)


def ring4(n): return [A(q) for q in PARTS[n]['p'][0][:4]]


def needle(ring, levels, col=TILES):
    """a tall four-sided roof: levels are (height, share of the half sizes along the first side and across it)"""
    c = sum(ring)/4; u, v = (ring[1]-ring[0])/2, (ring[2]-ring[1])/2; K = [[c+u*a*x+v*b*y for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for _, a, b in levels]
    for (h0, *_), (h1, *_), R0, R1 in zip(levels, levels[1:], K, K[1:]):
        for i in range(4): j = (i+1) % 4; sq4((R0[i][0], h0, R0[i][1]), (R0[j][0], h0, R0[j][1]), (R1[j][0], h1, R1[j][1]), (R1[i][0], h1, R1[i][1]), col); beam((R0[i][0], h0, R0[i][1]), (R1[i][0], h1, R1[i][1]), .2, .14, col)
    R, h = K[0], levels[0][0]; sq4(*[(q[0], h, q[1]) for q in R], SHADE); sq4(*[(q[0], h, q[1]) for q in R[::-1]], SHADE)
    for i in range(4): j = (i+1) % 4; beam((R[i][0], h-.05, R[i][1]), (R[j][0], h-.05, R[j][1]), .22, .2, PALE)


def hip(n, top, run):
    """a clean steep roof on a four-cornered part, the ridge along its longer side; run: how far each end leans in"""
    R = [A(q) for q in PARTS[n]['eave'][0]]; h = WALL[n]
    if np.linalg.norm(R[1]-R[0]) < np.linalg.norm(R[2]-R[1]): R = R[1:]+R[:1]
    a, b = (R[0]+R[3])/2, (R[1]+R[2])/2; d = (b-a)/np.linalg.norm(b-a); p, q = a+d*run, b-d*run; V = lambda q_, y: (q_[0], y, q_[1])
    sq4(V(R[0], h), V(R[1], h), V(q, top), V(p, top), TILES); sq4(V(R[2], h), V(R[3], h), V(p, top), V(q, top), TILES); sq(V(R[1], h), V(R[2], h), V(q, top), TILES); sq(V(R[3], h), V(R[0], h), V(p, top), TILES)
    for x, y in ((R[0], p), (R[3], p), (R[1], q), (R[2], q)): beam(V(x, h), V(y, top), .24, .16, TILES)
    beam(V(p, top), V(q, top), .26, .2, TILES)
    for x, y in zip(R, R[1:]+R[:1]): beam(V(x, h-.05), V(y, h-.05), .24, .22, PALE)
    for x in (p, q): spike(x[0], x[1], top, 2.6)
    return p, q


def rdormer(f, o, u, y, e, s=1.):      # a small gabled window on a steep roof
    beam(f(u, y-.4*s, e), f(u, y+1.5*s, e), 1.1*s, .5*s, PALE, up(o)); sq4(f(u-.3*s, y, e+.27*s), f(u+.3*s, y, e+.27*s), f(u+.3*s, y+1.1*s, e+.27*s), f(u-.3*s, y+1.1*s, e+.27*s), DARK)
    for k in (-1, 1): sq4(f(u+k*.8*s, y+1.4*s, e+.5*s), f(u, y+3.4*s, e+.5*s), f(u, y+3.4*s, e-2.6*s), f(u+k*.8*s, y+1.4*s, e-2.6*s), TILES); sq4(f(u+k*.55*s, y-.4*s, e), f(u+k*.55*s, y+1.5*s, e), f(u+k*.55*s, y+1.5*s, e-1.6*s), f(u+k*.55*s, y-.4*s, e-1.6*s), TILES)
    sq(f(u-.7*s, y+1.45*s, e+.45*s), f(u+.7*s, y+1.45*s, e+.45*s), f(u, y+3.2*s, e+.45*s), PALE); g = f(u, 0, e+.3*s); spike(g[0], g[2], y+3.3*s, 1.3*s)


# ---------------------------------------------------------------- the castle
house.STONE = PLASTER; tower('gate', (6, 12, 17.5), (1.0, 3.6, 4.6)); house.STONE = ROCK; gallery('gate', WALL['gate']-3.4); needle(ring4('gate'), [(24., 1.16, 1.16), (27., .62, .62), (36., .05, .05)]); c = sum(ring4('gate'))/4; spike(*c, 36., 1.6)
walls('blunt'); gallery('blunt', 10.9, 3.5, .55); tower_c = A((2026.7, -2021.9)); cone(*tower_c, 14.4, 5.0, 5.2, TILES, 10)
# the gate between the two towers: an open passage under a wall with a walk on top
a, b = A((2037.2, -2035.8)), A((2028.9, -2024.7)); L = float(np.hypot(*(b-a))); d = (b-a)/L; o = A((d[1], -d[0])); o = o if o[0] < 0 else -o; f = frame(a, d, o); m, w, hi = L/2, 9.4, 9.1      # the arch is as wide as the road; its face towards the bridge is a photograph
C = [(m-w/2, -1.)]+[(m-w/2*math.cos(x), 2.2+5.4*(.86*math.sin(x)+.14*(1-abs(math.cos(x))))) for x in np.linspace(0, math.pi, 17)]+[(m+w/2, -1.)]
for (u0, h0), (u1, h1) in zip(C, C[1:]):
    if u1-u0 > .01: sq4(f(u0, h0, -.9), f(u1, h1, -.9), f(u1, hi, -.9), f(u0, hi, -.9), STONE)
    sq4(f(u0, h0, -.9), f(u1, h1, -.9), f(u1, h1, .9), f(u0, h0, .9), SHADE)
for u0, u1 in ((0, m-w/2), (m+w/2, L)): seg_wall(a+d*u0-o*.9, a+d*u1-o*.9, -1, hi, -o, STONE, 1.1, .55)
sq4(f(0, hi, -.9), f(L, hi, -.9), f(L, hi, .9), f(0, hi, .9), PALE); BRICK = (.45, .24, .18)
for e in (-.8, .8):
    beam(f(0, hi+.1, e*1.15), f(L, hi+.1, e*1.15), .4, .25, PALE); beam(f(0, hi+.75, e), f(L, hi+.75, e), .4, 1.1, BRICK)
    for k in range(9): u = L*(k+.5)/9; beam(f(u, hi+1.3, e), f(u, hi+2.2, e), .95, .4, BRICK, up(o)); beam(f(u-.5, hi+2.25, e), f(u+.5, hi+2.25, e), .5, .12, (.36, .20, .15))
for u in np.linspace(m-w/2+.5, m+w/2-.5, 19):      # the raised portcullis
    y = float(np.interp(u, [q[0] for q in C[1:-1]], [q[1] for q in C[1:-1]]))
    if y > 4.9: beam(f(u, 4.7, 0), f(u, y, 0), .11, .11, DARK, up(o))
for y in (5.0, 5.7, 6.4): beam(f(m-w/2+.5+(y-5)*.9, y, 0), f(m+w/2-.5-(y-5)*.9, y, 0), .1, .12, DARK)

# ---- Nebojsza: a plain shaft, a storey on brackets and the tall roof that ends in a short ridge
walls('nebojsza', quoins=False); R = ring4('nebojsza'); needle(R, [(31., 1.12, 1.16), (32.6, .92, .92), (35.6, .60, .58), (45.7, .2, .03)])
for a, d, o, L in sides(rings('nebojsza')):
    f = frame(a, d, o)
    for y in (12., 20.): cross_window(f, o, L*.45, y, .8, 1.5)
    seg_wall(a-d*.6+o*.6, a+d*(L+.6)+o*.6, 27.4, 31., o, STONE, 1.25, .55); sq4(f(0, 27.4, 0), f(L, 27.4, 0), f(L+.6, 27.4, .6), f(-.6, 27.4, .6), SHADE); k = max(int(round(L/1.45)), 3); r = L/k/2-.22
    for i in range(k+1): u = L*i/k; beam(f(u, 24.6, -.1), f(u, 27.4, .38), .44, .5, STONE, up(o))      # long brackets with little arches between
    for i in range(k):
        u = L*(i+.5)/k; Q = [(u+r*math.cos(x), 26.7+r*math.sin(x)) for x in np.linspace(0, math.pi, 9)]
        for (u0, h0), (u1, h1) in zip(Q, Q[1:]): sq4(f(u0, h0, .6), f(u1, h1, .6), f(u1, 27.5, .6), f(u0, 27.5, .6), STONE); sq4(f(u0, h0, .6), f(u1, h1, .6), f(u1, h1, 0), f(u0, h0, 0), SHADE)
    for t_ in (.25, .72): g = frame(a+o*.6, d, o); sq4(g(L*t_-.14, 28.6, .03), g(L*t_+.14, 28.6, .03), g(L*t_+.14, 30.6, .03), g(L*t_-.14, 30.6, .03), DARK)
for x, z in ((2015.1, -1994.9), (2017.5, -1994.9)): spike(x, z, 45.7, 3.)
c = A((2018.5, -1991.8)); box(c, (1, 0), 33.5, 40.2, .95, .95, (.80, .77, .70)); box(c, (1, 0), 39.6, 40.9, 1.2, 1.2, (.80, .77, .70)); cone(*c, 40.9, .75, 1.1, TILES, 4); box(c, (1, 0), 33.2, 35., 1.5, 1.5, (.80, .77, .70))
rdormer(frame(R[3], (R[0]-R[3])/np.linalg.norm(R[0]-R[3]), A((-1., 0))), A((-1., 0)), 4.6, 33.2, -1.3, .8)

# ---- the tower of the Apostles, 50 m: steep roof with four small turrets, an open lantern, a green onion
house.STONE = BUFF; walls('apostles'); house.STONE = ROCK
for a, d, o, L in sides(rings('apostles'), 4.):      # a pale shaft, long corbels, a storey of red brick with a square clock, timber under the eaves
    f = frame(a, d, o); w_ = .55; k = int(L/.85)
    for u in (L*.3, L*.7): cross_window(f, o, u, 12.6, 1., 1.9) if free('apostles', a, d, o, L, 14.) else None
    for i in range(k+1): u = L*i/k; beam(f(u, 18.6, .1), f(u, 20.6, .3), .3, .5, LIME, up(o))
    for y0, y1, col in ((20.6, 21.1, LIME), (21.1, 26.0, BRICK), (24.4, 24.7, LIME), (26.0, 26.3, LIME)): e = w_+(.08 if col == LIME else 0); sq4(f(-e, y0, e), f(L+e, y0, e), f(L+e, y1, e), f(-e, y1, e), col); sq4(f(-e, y1, e), f(L+e, y1, e), f(L, y1, 0), f(0, y1, 0), col); sq4(f(-e, y0, e), f(L+e, y0, e), f(L, y0, 0), f(0, y0, 0), SHADE)
    beam(f(-.5, 27.2, .1), f(L+.5, 27.2, .1), .3, 1.8, (.16, .12, .09))
    for i in range(k+1): u = L*i/k; beam(f(u, 26.3, .5), f(u, 27.9, 1.1), .16, .2, (.2, .15, .11), up(o))
    if L > 6: beam(f(L/2, 21.5, .6), f(L/2, 24.1, .6), 2.6, .15, LIME, up(o)); beam(f(L/2, 21.7, .7), f(L/2, 23.9, .7), 2.2, .1, FACE, up(o)); clock(frame(a+o*.76, d, o), o, L/2, 22.8, .9, .02)
R = ring4('apostles'); needle(R, [(28., 1.2, 1.26), (30., .80, .84), (37.2, .30, .40)]); c = sum(R)/4
for q in R: k = c+(q-c)*.64; drum(*k, 30., .75, .75, 3.6, (.42, .24, .18), 8); [beam((k[0]+.6*math.cos(x), 33.6, k[1]+.6*math.sin(x)), (k[0]+.6*math.cos(x), 34.6, k[1]+.6*math.sin(x)), .13, .13, DARK) for x in np.arange(8)*math.pi/4]; [drum(*k, 34.6+h0, r0, r1, h1-h0, PATINA, 12) for (r0, h0), (r1, h1) in zip([(.95, 0), (.9, .5), (.45, .95), (.15, 1.4)], [(.9, .5), (.45, .95), (.15, 1.4), (.03, 3.)])]
drum(*c, 37.1, 1.9, 1.9, .35, DARK, 12)
for x in np.arange(12)*math.pi/6: beam((c[0]+1.6*math.cos(x), 37.3, c[1]+1.6*math.sin(x)), (c[0]+1.6*math.cos(x), 38.9, c[1]+1.6*math.sin(x)), .24, .24, (.22, .17, .14), up(A((math.cos(x), math.sin(x)))))
prof = [(1.95, 38.9), (2.0, 39.2), (1.9, 39.9), (1.45, 40.6), (.95, 41.2), (.78, 41.9), (.72, 42.), (.72, 43.3), (.95, 43.4), (.9, 43.9), (.45, 44.5), (.3, 45.), (.42, 45.4), (.2, 46.), (.08, 47.), (.03, 50.1)]
for i, ((r0, h0), (r1, h1)) in enumerate(zip(prof, prof[1:])): drum(*c, h0, r0, r1, h1-h0, DARK if h0 == 42. else PATINA if i % 2 else (.44, .60, .50), 20)

# ---- the Catherine gate tower: slim red roof 47 m high, a turret on each corner
tower('katalin', (6, 12, 17, 23)); R = ring4('katalin'); needle(R, [(29.5, 1.08, 1.08), (32.5, .62, .62), (46.7, .03, .03)]); c = sum(R)/4; spike(*c, 46.7, 3.)
for q in R: k = c+(q-c)*.94; drum(*k, 27.6, .6, 1.15, 1., CREAM, 12); drum(*k, 28.6, 1.15, 1.15, 2.6, CREAM, 12); cone(*k, 31.2, 1.35, 4.2, TILES, 12)

# the palace side of Hunyad towards the lake: round turrets with loggias between them
for n in ('throne', 'hall', 'gallery', 'apse', 'link'): house.STONE = LIME if n in ('apse', 'hall') else PLASTER if n == 'link' else ROCK; walls(n, quoins=False)
house.STONE = ROCK
for n in ('throne', 'hall', 'apse', 'link'): cornice_all(n)
stone.floor_poly([tuple(map(float, q)) for q in G], 14., SHADE)      # a flat valley where the roofs do not quite meet
p0, q0 = hip('hall', 31.2, 5.6); roof('link'); roof('apse')
# the throne hall north of Nebojsza, with a row of white gables along its eaves
R = [A(q) for q in (G[0], G[1], G[2], G[5])]; e_ = [R[0]+(R[0]-R[1])*.03, R[1], R[2], R[3]]; PARTS['throne2'] = dict(p=[R], eave=[[q+(q-sum(R)/4)*.05 for q in R]]); WALL['throne2'] = 18.6; hip('throne2', 31.3, 6.); del PARTS['throne2']
wing('throne', (2.2,), 3.9, 1.5, 2.8, roman); wing('throne', (8.6,), 3.9, 2.3, 6.0, pointed); wing('link', (2., 7., 11.), 3.2, 1.2, 2.4, pointed)
a, b = G[0], G[1]; L = float(np.linalg.norm(b-a)); d = (b-a)/L; o = A((d[1], -d[0])); o = o if o[0] < 0 else -o; f = frame(a, d, o)
for i in range(7):
    u = L*(i+.6)/7.4; beam(f(u, 17.6, .1), f(u, 20.4, .1), 1.5, .35, LIME, up(o)); sq(f(u-.95, 20.3, .28), f(u+.95, 20.3, .28), f(u, 22.6, .28), LIME); arched(f, o, u, 18.4, .7, 2.0, True, LIME, .3, False); [beam(f(u+k*.95, 17.2, .2), f(u+k*.95, 21.2, .2), .22, .22, LIME, up(o)) for k in (-1, 1)]; spike(*A(f(u, 0, .2))[[0, 2]], 22.5, .9)
for i in range(4): rdormer(f, o, L*(i+1.6)/6., 24., -3.4, .8)
# the lake front of the palace: stone below, a pale storey of round oriels and arched windows above
C = [A(q) for q in ((2015.3, -1985.7), (2019.6, -1979.7), (2024.1, -1973.2), (2028.1, -1967.4))]; o = -NN
for c in C:
    q = [c-DD*1.7-NN*1.5, c+DD*1.7-NN*1.5, c+DD*1.7+NN*1.4, c-DD*1.7+NN*1.4]
    for x, y in ((q[0], q[1]), (q[1], q[2]), (q[3], q[0])): v = (y-x)/np.linalg.norm(y-x); w_ = A((v[1], -v[0])); w_ = w_ if float(w_@((x+y)/2-c)) > 0 else -w_; seg_wall(x, y, -3, 7.4, w_, STONE, 1.25, .55)
    for r0, r1, y0, y1 in ((1.75, 1.75, 6.9, 7.3), (1.75, 2.05, 7.3, 7.9), (2.05, 2.2, 7.9, 8.3)): drum(*c, y0, r0, r1, y1-y0, LIME, 24)
    for i in range(14): drum(*c, 8.3+i*.53, 1.9, 1.9, .53, jit(LIME, .05), 24)
    drum(*c, 8.3, 2.05, 2.05, .2, PALE, 24); drum(*c, 12.3, 2.0, 2.0, .18, PALE, 24); drum(*c, 15.3, 1.95, 2.2, .3, PALE, 24); cone(*c, 15.7, 2.25, 5.0, TILES, 20); spike(*c, 20.6, 2.6)
    for x in np.arange(8)*math.pi/4+math.atan2(o[1], o[0]):
        w_ = A((math.cos(x), math.sin(x))); v = A((-w_[1], w_[0])); g = frame(c+w_*1.86-v*.6, v, w_)
        if float(w_@o) > -.2: cross_window(g, w_, .6, 9.2, .72, 2.3); arched(g, w_, .6, 12.7, .8, 2.2, True, LIME, .06, False, (.52, .47, .39)); beam(g(-.15, 8.5, .1), g(-.15, 15.2, .1), .14, .16, PALE, up(w_))
f = frame(T1, DD, o); S4 = [float((c-T1)@DD) for c in C]
for u0, u1 in ((-3.5, -1.9), (S4[0]+1.9, S4[1]-1.9), (S4[1]+1.9, S4[2]-1.9), (S4[2]+1.9, S4[3]-1.9)):      # the pale upper wall and its windows, a walk on corbels under it
    m = (u0+u1)/2; seg_wall(T1+DD*u0+o*.3, T1+DD*u1+o*.3, 8.0, 15.7, o, LIME, 1.3, .55); beam(f(u0, 7.9, .4), f(u1, 7.9, .4), .7, .35, LIME)
    for i in range(int((u1-u0)/.55)): beam(f(u0+.3+i*.55, 7.2, .3), f(u0+.3+i*.55, 7.75, .4), .26, .5, LIME, up(o))
    for x in ((-.62, .62) if u1-u0 > 2 else (0,)): arched(frame(T1+o*.3, DD, o), o, m+x, 9.2, .92, 3.5, True, PALE)
    if u1-u0 > 2: cross_window(f, o, m, 3.2, 1.3, 2.4)
g0 = [pl(-3.8, -.6), pl(24.8, -.6), pl(24.8, 3.5), pl(-3.8, 3.5)]; sq4(*[(q[0], y, q[1]) for q, y in zip(g0, (15.6, 15.6, 17.9, 17.9))], TILES)
fh = frame(pl(-1.5, 3.4), DD, o)
for u in (7.2, 13.6, 20.): rdormer(fh, o, u, 21.2, -1.6)
# the hall's side to the courtyard: small windows, an open gallery on corbels, a band of red brick under the roof
g = frame(pl(24.5, 15.2), -DD, NN); LH = 26.
sq4(g(0, 5.4, 1.3), g(LH, 5.4, 1.3), g(LH, 5.4, 0), g(0, 5.4, 0), SHADE); sq4(g(0, 6.9, 1.3), g(LH, 6.9, 1.3), g(LH, 6.9, 0), g(0, 6.9, 0), LIME); sq4(g(0, 5.4, 1.3), g(LH, 5.4, 1.3), g(LH, 7.6, 1.3), g(0, 7.6, 1.3), LIME); sq4(g(0, .5, .04), g(LH, .5, .04), g(LH, 5.4, .04), g(0, 5.4, .04), PLASTER); sq4(g(0, 6.9, .04), g(LH, 6.9, .04), g(LH, 11., .04), g(0, 11., .04), BUFF)
sq4(g(0, 12.4, .06), g(LH, 12.4, .06), g(LH, 17.8, .06), g(0, 17.8, .06), BRICK); sq4(g(0, 11.3, 1.5), g(LH, 11.3, 1.5), g(LH, 12.7, 0), g(0, 12.7, 0), (.30, .31, .30)); beam(g(0, 11.1, 1.15), g(LH, 11.1, 1.15), .5, .5, LIME)
for i in range(14):
    u = LH*(i+.5)/14; x = LH*i/14; beam(g(x+.2, 4.3, .3), g(x+.2, 5.4, .9), .35, .5, LIME, up(NN)); beam(g(x+.2, 7.6, 1.15), g(x+.2, 10.9, 1.15), .28, .28, LIME, up(NN)); _, Q = arch_pts(u, 9.4, 1.5, 1.5, True); [beam(g(a0, b0, 1.15), g(a1, b1, 1.15), .2, .25, LIME, up(NN)) for (a0, b0), (a1, b1) in zip(Q, Q[1:])]
    if i % 2: cross_window(g, NN, u, 1.8, 1., 1.7); roman(g, NN, u, 13.4, .9, 1.8); sq4(g(u-.55, 7.6, .08), g(u+.55, 7.6, .08), g(u+.55, 10., .08), g(u-.55, 10., .08), DARK)
# the chapel end: tall windows between buttresses
for a, d, o1, L in sides(rings('apse'), 2.6):
    if not free('apse', a, d, o1, L, 12): continue
    fa = frame(a, d, o1); arched(fa, o1, L/2, 8.6, min(L*.5, 1.9), 7.6, True, PALE)
    for u in (0, L):
        for y0, y1, e in ((-2, 9, .75), (9, 14.5, .5), (14.5, 17, .3)): beam(fa(u, y0, e/2), fa(u, y1, e/2), .6, e, STONE if y0 < 8 else LIME, up(o1))
        k = A(fa(u, 0, .3))[[0, 2]]; drum(*k, 17., .3, .3, 1., LIME, 4); drum(*k, 18., .36, .02, 2., LIME, 4)

# the low rampart in front of the baroque wing, its round tower with a wide cap
n = 'french'; walls(n); merlons(n, WALL[n], 1.7, 1.0); stone.floor_poly([tuple(map(float, q)) for q in rings(n)[0]], WALL[n]-.02, SHADE)
c = A((2043.9, -1945.)); turret(*c, -3, 3.4, 14.8, .01, STONE, TILES, 24); cone(*c, 12., 4.1, 6.8, TILES, 24)
for x in np.arange(8)*math.pi/4: q = A((math.cos(x), math.sin(x))); v = A((-q[1], q[0])); cross_window(frame(c+q*3.4-v, v, q), q, 1, 6., .5, 1.3)
c = A((2060., -1923.4)); drum(*c, -3, 2.9, 2.9, 12.6, STONE, 24); [beam((c[0]+2.8*math.cos(x), 9.6, c[1]+2.8*math.sin(x)), (c[0]+2.8*math.cos(x), 10.9, c[1]+2.8*math.sin(x)), .9, .45, STONE, up(A((math.cos(x), math.sin(x))))) for x in np.arange(12)*math.pi/6]

n = 'renaissance'; walls(n); cornice_all(n); roof(n); wing(n, (1.6, 5.8, 10.0), 3.2, 1.3, 2.4, ped, (.5,)); chimneys(n)
n = 'german'; walls(n); stone.floor_poly([tuple(map(float, q)) for q in rings(n)[0]], WALL[n]-.02, SHADE); cornice_all(n); wing(n, (2., 6.4, 10.6), 3.4, 1.3, 2.3, square); merlons(n, WALL[n], 2.4, .8)

n = 'knights'; walls(n); cornice_all(n); roof(n); wing(n, (1.8, 6.), 3.2, 1.1, 2.4, pointed); dormers(n, 6.)
turret(2065.2, -2050.3, -1, 3.75, 14.5, 7., n=20)
for t in np.arange(12)*math.pi/6: q = A((math.cos(t), math.sin(t))); beam((2065.2+q[0]*3.9, 11.4, -2050.3+q[1]*3.9), (2065.2+q[0]*3.9, 12.5, -2050.3+q[1]*3.9), 1.0, .45, STONE, up(q))

# the domed main entrance and the two round corners
def sash(f, o, u, y, w, h):      # a tall round-headed window with white bars
    arched(f, o, u, y, w, h, False, PALE, .05, False); s, C = arch_pts(u, y, w, h, False); W_ = (.74, .74, .72); k = max(int(round(w/.5)), 2)
    for i in range(k+1):
        x = u-w/2+w*i/k; top_ = y+s+math.sqrt(max((w/2)**2-(x-u)**2, 0)); beam(f(x, y, .1), f(x, top_, .1), .1 if i % 2 else .07, .08, W_, up(o))
    for v in np.arange(y+.08, y+h-.15, .72): r_ = w/2 if v < y+s else math.sqrt(max((w/2)**2-(v-y-s)**2, 0)); beam(f(u-r_, v, .1), f(u+r_, v, .1), .08, .07, W_)
    beam(f(u, y+h-.1, .4), f(u, y+h+.5, .4), .55, .4, PALE, up(o))


house.STONE = CREAM; n = 'baroque'; walls(n, quoins=False); roof(n); house.STONE = STONE; top = WALL[n]
for a, d, o, L in sides(rings(n), 2.6):
    if not free(n, a, d, o, L, 6.): continue
    f = frame(a, d, o); north = o[1] < -.55; gap, w1, h1, w2, y2, h2 = (4.6, 2.1, 3.5, 2.7, 9.3, 6.6) if north else (4.2, 1.7, 3.6, 2.0, 11.7, 4.2); k = max(int(round(L/gap)), 1); w1, w2 = min(w1, L/k*.6), min(w2, L/k*.66)
    for j in range(k):
        u = L*(j+.5)/k
        if clear(n, a+d*u+o*1.3, 5.): sash(f, o, u, 2.4, w1, h1)
        if clear(n, a+d*u+o*1.3, 15.): sash(f, o, u, y2, w2, h2)
    for y, h_, e in ((7.9, .5, .4), (17.4, .35, .3), (18.9, .7, .6)): beam(f(-.1, y, e/2-.05), f(L+.1, y, e/2-.05), e, h_, PALE)
    if north:      # joints in the lower storey, pilasters above, a balustrade with figures on the roof edge
        for y in np.arange(1.8, 7.5, .62): beam(f(0, y, .01), f(L, y, .01), .05, .07, (.36, .30, .22))
        for j in range(k+1): u = min(max(L*j/k, .3), L-.3); beam(f(u, 8.3, .12), f(u, 17., .12), .7, .24, CREAM, up(o)); beam(f(u, 16.5, .2), f(u, 17.2, .2), .95, .4, PALE, up(o)); k_ = A(f(u, 0, 0))[[0, 2]]; drum(*k_, 19.3, .45, .45, 1.3, PALE, 4); [drum(*k_, 20.6+h0, r0, r1, h, PALE, 7) for h0, r0, r1, h in ((0, .34, .2, .9), (.9, .2, .3, .5), (1.4, .3, .08, .15), (1.6, .15, .13, .35))] if j % 2 else None
        beam(f(0, 20.35, .1), f(L, 20.35, .1), .35, .2, PALE); [beam(f(u, 19.3, .1), f(u, 20.3, .1), .15, .15, PALE, up(o)) for u in np.arange(.4, L, .4)]


def bell(c, prof, col=ZINC, m=32):
    for i, ((r0, h0), (r1, h1)) in enumerate(zip(prof, prof[1:])): drum(*c, h0, r0, r1, h1-h0, col if i % 2 else tuple(q*.93 for q in col), m)


def open_lantern(c, r, h0, h1, col, k=8):
    for x in np.arange(k)*TAU/k: q = A((math.cos(x), math.sin(x))); beam((c[0]+q[0]*r, h0, c[1]+q[1]*r), (c[0]+q[0]*r, h1, c[1]+q[1]*r), .28, .28, col, up(q))


# the middle of the north front: a round hall under a white bell roof with a lantern
o = A((-.216, -.976)); d = A((.976, -.216)); f = frame(A((2113.6, -1962.1)), d, o); c = A((2112., -1953.)); WHITE_ = (.66, .66, .66)


def rect_ring(c, u_, v_, levels, col):      # levels: (height, half width, half depth); corners cut off
    K = [[c+u_*x*a+v_*y*b for x, y in ((-1, -.55), (-.7, -1), (.7, -1), (1, -.55), (1, .55), (.7, 1), (-.7, 1), (-1, .55))] for _, a, b in levels]
    for (h0, *_), (h1, *_), R0, R1 in zip(levels, levels[1:], K, K[1:]):
        for i in range(8): j = (i+1) % 8; sq4((R0[i][0], h0, R0[i][1]), (R0[j][0], h0, R0[j][1]), (R1[j][0], h1, R1[j][1]), (R1[i][0], h1, R1[i][1]), col)
    sq4(*[(K[-1][i][0], levels[-1][0], K[-1][i][1]) for i in (0, 1, 2, 3)], col); sq4(*[(K[-1][i][0], levels[-1][0], K[-1][i][1]) for i in (3, 4, 5, 6)], col); sq4(*[(K[-1][i][0], levels[-1][0], K[-1][i][1]) for i in (6, 7, 0, 3)], col)
    return K


c = A((2113.6, -1962.1))-o*6.3; rect_ring(c, d, o, [(17., 10.2, 7.4), (24.6, 10.2, 7.4)], CREAM); rect_ring(c, d, o, [(24.6, 10.9, 8.1), (25.2, 11., 8.2)], PALE); rect_ring(c, d, o, [(19.0, 10.6, 7.8), (19.6, 10.7, 7.9)], PALE)
rect_ring(c, d, o, [(25.2, 10.3, 7.5), (26.4, 9.1, 6.5), (28.4, 8.0, 5.6), (31., 7.2, 5.0), (34.6, 6.7, 4.5)], WHITE_); rect_ring(c, d, o, [(34.6, 7.1, 4.9), (35.1, 7.1, 4.9)], PALE); K = rect_ring(c, d, o, [(35.1, 6.3, 4.3), (36., 4.2, 3.2), (37.6, 2.8, 2.4), (40., 1.9, 1.7)], WHITE_)
open_lantern(c, 1.5, 40., 42.6, WHITE_); drum(*c, 40., .9, .9, 2.6, DARK, 10); bell(c, [(2.1, 42.6), (2.0, 43.), (1.3, 43.8), (1.0, 44.8), (.6, 45.2), (.5, 46.2), (.05, 46.8)], WHITE_, 12)
for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1)): k = c+d*x*5.6+o*y*3.9; drum(*k, 35.1, .4, .3, .8, PALE, 8); drum(*k, 35.9, .45, .1, 1.3, PALE, 8); k = c+d*x*9.6+o*y*6.6; drum(*k, 25.2, .4, .25, 1.8, PALE, 8); drum(*k, 27., .2, .1, .5, PALE, 8)
g = frame(A((2113.6, -1962.1))+o*1.12, d, o); GB = [(-4.4, 20.), (-3.9, 23.), (-2.6, 25.3), (-1.4, 26.6), (0, 27.1), (1.4, 26.6), (2.6, 25.3), (3.9, 23.), (4.4, 20.)]      # the great shaped gable over the entrance
for (u0, h0), (u1, h1) in zip(GB, GB[1:]): sq4(g(u0, 19.5, 0), g(u1, 19.5, 0), g(u1, h1, 0), g(u0, h0, 0), CREAM); sq4(g(u0, h0, 0), g(u1, h1, 0), g(u1, h1, -1.6), g(u0, h0, -1.6), WHITE_); beam(g(u0, h0, .1), g(u1, h1, .1), .5, .45, PALE)
clock(g, o, 0, 23.4, 1.2, .05); [arched(g, o, u, 20.6, 1., 1.6, False, PALE, .0, False) for u in (-7., 7.)]; sash(frame(A((2113.6, -1962.1))+o*.3, d, o), o, 0, 9.3, 4.0, 8.4)
f = frame(A((2113.6, -1962.1))+o*.25, d, o); arched(f, o, 0, .5, 3.4, 5.6, False, PALE, .1, False, (.12, .08, .06)); [arched(f, o, u, .5, 1.7, 4.4, False, PALE, .1, False, (.12, .08, .06)) for u in (-6.6, 6.6)]
for i in range(4): beam(f(-3.4-i*.35, .42-i*.16, .5+i*.36), f(3.4+i*.35, .42-i*.16, .5+i*.36), .4, .5, LIME)
for u in (-4.6, -3.5, 3.5, 4.6): k = f(u, 0, .75); drum(k[0], k[2], 8.2, .55, .55, .5, PALE, 12); drum(k[0], k[2], 8.7, .42, .36, 7.6, CREAM, 16); drum(k[0], k[2], 16.3, .38, .6, .8, PALE, 16)
for s in (-1, 1): beam(f(s*4.05, 17.4, .75), f(s*4.05, 18.4, .75), 2.4, 1.1, PALE, up(o)); beam(f(s*4.05, .2, .5), f(s*4.05, 8.2, .5), 2.2, .9, CREAM, up(o))
beam(f(-2.6, 8.4, .9), f(2.6, 8.4, .9), 1.5, .4, PALE); beam(f(-2.5, 9.6, 1.4), f(2.5, 9.6, 1.4), .3, .2, PALE); [beam(f(u, 8.6, 1.4), f(u, 9.5, 1.4), .15, .15, PALE, up(o)) for u in np.linspace(-2.4, 2.4, 13)]
# the round pavilions at both ends: giant pilasters, a balustrade with figures, a smooth dome
for c in (A((2081.7, -1968.4)), A((2145.4, -1956.2))):
    drum(*c, -1, 6.6, 6.6, 9.2, CREAM, 32); drum(*c, 8.2, 6.9, 6.9, .5, PALE, 32); drum(*c, 8.7, 6.4, 6.4, 9.2, CREAM, 32); drum(*c, 17.9, 6.6, 7.1, .8, PALE, 32); drum(*c, 18.7, 7.1, 7.1, .5, PALE, 32); drum(*c, 19.2, 6.6, 6.6, .3, PALE, 32); drum(*c, 20.3, 6.75, 6.75, .22, PALE, 32)
    drum(*c, 19.4, 5.4, 5.4, 1.6, PALE, 32); dome(*c, 21., 5.3, 5.2, (.56, .57, .57)); drum(*c, 26.1, .6, .5, .8, PALE, 12); drum(*c, 26.9, .7, .1, 1.3, PALE, 12); sq4(*[(c[0]+x*6.6, 19.3, c[1]+y*6.6) for x, y in ((-.7, -.7), (.7, -.7), (.7, .7), (-.7, .7))], SHADE)
    for x in np.arange(10)*math.pi/5+.15:
        q = A((math.cos(x), math.sin(x))); v = A((-q[1], q[0])); g = frame(c+q*6.4-v*1.5, v, q); sash(g, q, 1.5, 9.4, 2.5, 6.8); sash(frame(c+q*6.6-v*1.5, v, q), q, 1.5, 2.2, 1.8, 3.6)
        x2 = x+math.pi/10; q = A((math.cos(x2), math.sin(x2)))
        for s in (-.09, .09): r_ = A((math.cos(x2+s), math.sin(x2+s))); k = c+r_*6.5; beam((k[0], 8.9, k[1]), (k[0], 17.6, k[1]), .55, .4, PALE, up(r_)); beam((k[0], 17.2, k[1]), (k[0], 17.9, k[1]), .8, .6, PALE, up(r_))
        k = c+q*6.6; drum(*k, 19.3, .5, .5, 1.3, PALE, 4); drum(*k, 20.6, .32, .22, 1.2, PALE, 8); drum(*k, 21.8, .28, .3, .6, PALE, 8); drum(*k, 22.4, .16, .14, .4, PALE, 8)
    for x in np.arange(60)*TAU/60: k = c+A((math.cos(x), math.sin(x)))*6.7; drum(*k, 19.5, .1, .1, .85, PALE, 5)
# the front to the lake: a balustrade with a shaped gable, then the corner pavilion with its great chimney
a, b = [A(q) for q in PARTS['baroque']['p'][0][2:4]]; L = float(np.linalg.norm(b-a)); d = (b-a)/L; o = A((d[1], -d[0])); o = o if o[0] < 0 else -o; f = frame(a, d, o)
beam(f(16., 20., .1), f(37., 20., .1), .5, .3, PALE); beam(f(16., 21.3, .1), f(37., 21.3, .1), .4, .2, PALE); [beam(f(u, 20.1, .1), f(u, 21.2, .1), .14, .14, PALE, up(o)) for u in np.arange(16.3, 37., .42) if not 23.2 < u < 30.8]
beam(f(23., 20.8, .1), f(31., 20.8, .1), .5, 1.9, CREAM); GB = [(23., 21.7), (24., 21.9), (24.6, 22.9), (25.3, 23.), (25.6, 23.7), (27., 24.1), (28.4, 23.7), (28.7, 23.), (29.4, 22.9), (30., 21.9), (31., 21.7)]
for (u0, h0), (u1, h1) in zip(GB, GB[1:]): [sq4(f(u0, 21.5, e), f(u1, 21.5, e), f(u1, h1, e), f(u0, h0, e), CREAM) for e in (.34, -.14)]; beam(f(u0, h0, .1), f(u1, h1, .1), .6, .2, PALE)
for u in (16.5, 36.6): k = A(f(u, 0, .1))[[0, 2]]; drum(*k, 20., .5, .5, 1.6, PALE, 4); drum(*k, 21.6, .2, .45, .8, PALE, 12); drum(*k, 22.4, .45, .1, .7, PALE, 12)
dn = -o; PV = [a+d*-.4+o*.9, a+d*10.5+o*.9, a+d*10.5+dn*13, a+d*-.4+dn*13]
for x, y in zip(PV, PV[1:]+PV[:1]): v = (y-x)/np.linalg.norm(y-x); w_ = A((v[1], -v[0])); w_ = w_ if float(w_@((x+y)/2-sum(PV)/4)) > 0 else -w_; seg_wall(x, y, -2, 23., w_, CREAM, 3., 1.2); g = frame(x, v, w_); LL = float(np.linalg.norm(y-x)); [beam(g(-.2, h, .15), g(LL+.2, h, .15), .5, .4, PALE) for h in (9.2, 21.3, 23.)]; [beam(g(u, 0, .1), g(u, 21.2, .1), .7, .25, PALE, up(w_)) for u in (.5, LL-.5)]; [cross_window(g, w_, LL*t_, h, 1.2, 2.7) for t_ in (.27, .73) for h in (3., 11.2, 15.4)]
stone.floor_poly([tuple(map(float, q)) for q in PV], 23., SHADE); c = sum(PV)/4; u_, v_ = d*5., dn*5.
def sqr(h0, s0, h1, s1, col): K0, K1 = [[c+u_*x*s+v_*y*s for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for s in (s0, s1)]; [sq4((K0[i][0], h0, K0[i][1]), (K0[(i+1) % 4][0], h0, K0[(i+1) % 4][1]), (K1[(i+1) % 4][0], h1, K1[(i+1) % 4][1]), (K1[i][0], h1, K1[i][1]), col) for i in range(4)]
for h0, s0, h1, s1, col in ((23., .96, 24.8, .96, CREAM), (24.8, 1.04, 25.1, 1.04, PALE), (25.1, 1.02, 25.9, .84, ZINC), (25.9, .84, 27.6, .76, ZINC), (27.6, .76, 28.0, .80, ZINC), (28.0, .80, 28.2, .76, ZINC), (28.2, .76, 29.6, .66, ZINC), (29.6, .66, 30.8, .46, ZINC), (30.8, .46, 31.4, .22, ZINC)): sqr(h0, s0, h1, s1, col)
open_lantern(c, .95, 31.2, 34.4, ZINC, 8); drum(*c, 31.2, .6, .6, 3.2, DARK, 8); bell(c, [(1.25, 34.4), (1.1, 34.8), (.95, 35.8), (.9, 36.6), (1.35, 37.1), (1.4, 37.7), (1.0, 38.4), (.6, 39.), (.5, 40.4), (.62, 40.8), (.3, 41.4), (.1, 42.2), (.03, 45.)], ZINC, 16)
k = f(4.9, 0, .4); box((k[0], k[2]), d, 9., 31.4, 2.1, 1.3, CREAM); box((k[0], k[2]), d, 31.4, 32., 2.5, 1.7, PALE); [box((k[0]+o[0]*.65+d[0]*s, k[2]+o[1]*.65+d[1]*s), d, 23.4, 30.8, .4, .18, PALE) for s in (-.75, 0, .75)]
q = a+d*4.9; K = [q+d*-4.4+o*.3, q+d*4.4+o*.3]; m = q+dn*4.; [sq((K[0][0], 23.1, K[0][1]), (K[1][0], 23.1, K[1][1]), (m[0], 29., m[1]), (.50, .38, .34))]; [sq((x[0], 23.1, x[1]), (x[0]+dn[0]*8, 23.1, x[1]+dn[1]*8), (m[0], 29., m[1]), (.50, .38, .34)) for x in K]
c = a+d*-.4+dn*1.; drum(*c, -2, 1.9, 1.9, 22.8, CREAM, 20); drum(*c, 20.6, 1.9, 2.1, .3, PALE, 20); cone(*c, 20.9, 2.2, 5.2, TILES, 16)

n = 'cloister'; walls(n); cornice_all(n, False); roof(n)      # round arches on paired colonettes
for k, ring in enumerate(rings(n)):
    for a, d, o, L in sides([ring], 3.):
        if not k and not free(n, a, d, o, L, 3): continue
        f = frame(a, d, o); j_ = max(int(round(L/1.9)), 1)
        for j in range(j_):
            u = L*(j+.5)/j_; arched(f, o, u, .8, 1.25, 2.7, False, tracery=False)
            for s in (-.2, .2): c = f(L*(j+1)/j_+s, 0, .22) if j < j_-1 else f(u, 0, -9); drum(c[0], c[2], 1., .13, .11, 1.5, PALE, 8) if j < j_-1 else None

# the chapel after Ják: the gabled porch with its great portal (a photograph), two side turrets, a round body with one tower
n = 'chapel'; a, b = A((2075.5, -2017.2)), A((2086.8, -2009.8)); L = float(np.hypot(*(b-a))); d = (b-a)/L; o = A((-d[1], d[0])); f = frame(a, d, o); top = 9.4; house.STONE = OCHRE; WALL[n] = top; RISE[n] = 2.6; walls(n, quoins=False); cornice_all(n, True); roof(n); house.STONE = STONE
for q0, d1, o1, L1 in sides(rings(n), 5.):
    if float(o1@o) < .5: f1 = frame(q0, d1, o1); k = max(int(L1/3.4), 1); [roman(f1, o1, L1*(j+.5)/k, 3.4, 1., 2.8) for j in range(k)]; [beam(f1(L1*j/k, 0, .2), f1(L1*j/k, top-.4, .2), .7, .5, OCHRE, up(o1)) for j in range(k+1)]
P0, P1 = 2.3, L-2.3; mid = L/2
sq4(f(P0, 0, 0), f(P0, 0, 1.3), f(P0, 8.8, 1.3), f(P0, 8.8, 0), OCHRE); sq4(f(P1, 0, 0), f(P1, 0, 1.3), f(P1, 8.8, 1.3), f(P1, 8.8, 0), OCHRE)
for s, u in ((-1, P0-.25), (1, P1+.25)): sq4(f(u, 8.65, 1.6), f(mid, 13.1, 1.6), f(mid, 13.1, -6.), f(u, 8.65, -6.), TILES); beam(f(u, 8.7, 1.45), f(mid, 13., 1.45), .3, .35, OCHRE)
for i in range(5): beam(f(P0-.2-i*.12, .5-i*.17, 1.5+i*.36), f(P1+.2+i*.12, .5-i*.17, 1.5+i*.36), .4, .5, LIME)
for u in (1.35, L-1.35):
    c = A(f(u, 0, -1.2))[[0, 2]]; box(c, d, -1, 10.2, 2.7, 2.7, OCHRE); box(c, d, 7.3, 7.6, 2.95, 2.95, LIME); box(c, d, 10.2, 10.6, 3.1, 3.1, LIME)
    for x in range(4):
        w_ = A((math.cos(math.atan2(o[1], o[0])+x*math.pi/2), math.sin(math.atan2(o[1], o[0])+x*math.pi/2))); v = A((-w_[1], w_[0])); g = frame(c-v*1.15+w_*1.15, v, w_)
        sq4(g(0, 10.6, 0), g(2.3, 10.6, 0), g(2.3, 12.9, 0), g(0, 12.9, 0), PLASTER); arched(g, w_, 1.15, 10.8, .85, 2., False, LIME, .03, False); sq(g(0, 12.9, .05), g(2.3, 12.9, .05), g(1.15, 14.3, .05), PLASTER); beam(g(0, 12.9, .1), g(1.15, 14.35, .1), .2, .25, LIME); beam(g(2.3, 12.9, .1), g(1.15, 14.35, .1), .2, .25, LIME)
        g2 = frame(c-v*1.35+w_*1.35, v, w_); sq4(g2(1.2, 8., .03), g2(1.5, 8., .03), g2(1.5, 9.6, .03), g2(1.2, 9.6, .03), DARK); k = c+w_*1.05+v*1.05; drum(*k, 12.9, .22, .16, 1.2, LIME, 6)
    cone(*c, 12.9, 1.45, 4., LIME, 8); drum(*c, 16.9, .3, .3, .5, LIME, 6); drum(*c, 17.4, .22, .1, .9, LIME, 6)
c = A(f(mid, 0, -7.2))[[0, 2]]; drum(*c, 6, 5.0, 5.0, 8.6, OCHRE, 32); drum(*c, 14.6, 5.3, 5.3, .4, LIME, 32); drum(*c, 15., 5.4, 2.6, 1.2, (.26, .21, .19), 32)
for x in np.arange(8)*math.pi/4+.3: q = A((math.cos(x), math.sin(x))); v = A((-q[1], q[0])); g = frame(c+q*5.-v*.5, v, q); sq4(g(.35, 11., .05), g(.65, 11., .05), g(.65, 13.4, .05), g(.35, 13.4, .05), DARK)
box(c, d, 14.5, 19.6, 5.4, 5.4, PLASTER); box(c, d, 19.4, 19.7, 5.7, 5.7, LIME); R = [c+d*x*2.55+o*y*2.55 for x, y in ((-1, 1), (1, 1), (1, -1), (-1, -1))]
for x, y in zip(R, R[1:]+R[:1]):
    v = (y-x)/5.1; w_ = (x+y)/2-c; w_ = w_/np.linalg.norm(w_); g = frame(x, v, w_); sq4(g(0, 19.7, 0), g(5.1, 19.7, 0), g(5.1, 24.2, 0), g(0, 24.2, 0), PLASTER); arched(g, w_, 2.55, 20., 2.1, 2.9, False, OCHRE, .02, False); beam(g(2.55, 20., .1), g(2.55, 21.9, .1), .2, .2, LIME, up(w_)); beam(g(0, 24.2, .1), g(5.1, 24.2, .1), .3, .3, LIME)
    for u in (.3, 4.8): [beam(g(u, 14.8+j_*.62, .03), g(u, 15.4+j_*.62, .03), .7 if j_ % 2 else .45, .1, OCHRE, up(w_)) for j_ in range(15)]
g = lambda x, y, h: (float(c[0]+d[0]*x+o[0]*y), h, float(c[1]+d[1]*x+o[1]*y))
for y in (2.6, -2.6): sq(g(-2.55, y, 24.2), g(2.55, y, 24.2), g(0, y, 27.2), PLASTER)
for s in (-1, 1): sq4(g(s*2.9, 2.9, 23.9), g(0, 2.9, 27.4), g(0, -2.9, 27.4), g(s*2.9, -2.9, 23.9), TILES)
k = A(g(0, 2.6, 0))[[0, 2]]; drum(*k, 27.3, .3, .3, .5, LIME, 6); drum(*k, 27.8, .25, .1, 1., LIME, 6)

save('vajdahunyad_base', [((1930, -1900, 16), (2060, -1975, 12)), ((2075, -1985, 4), (2045, -2040, 12)), ((2110, -2010, 8), (2112, -1958, 9)), ((2090, -1830, 45), (2070, -1965, 12))], (2070, -1980))
