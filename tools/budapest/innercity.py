"""The inner city between the Great Market Hall and Vörösmarty tér: Market Hall, Klotild Palaces, Párizsi udvar, Vigadó, Marriott, Corvinus University, Vörösmarty's monument.
Called by build_data.py, in the inner city only: prepare() completes the map's tags, build() adds what outlines cannot give, clear() keeps trees away.
Mapped: all outlines, the Marriott's parts with their heights.
Published: Klotild Palaces' towers 48 m (welovebudapest.com); the market's main nave 150 m long with six aisles across it on each side (piaconline.hu).
From photographs (looked at only): the market's banded brick, its tiled roofs with two corner towers and the great arched window; the palaces' openwork towers with a crown; two spired turrets and a clock gable on Párizsi udvar;
the Vigadó's tall arched windows between columns and gabled ends framed by round turrets; the hotel's dark balconies between pale end walls.
Guessed: all other sizes, the tile pattern, figures (without likeness), Vörösmarty's monument (it is not in the map; its place is the ring of paths on the square)."""
import math
from pathlib import Path
import numpy as np, shapely
from shapely.geometry import Point
from kit import Front, Kit, GLASS, DARK, PALE, STONE, WHITE, COPPER, GOLD, IRON
# the Inner City Parish Church is a whole model (tools/blender/belvarosi.py, placed by landmarks.py, its outlines in landmarks.DROP)
MARKET, KLOTILD, PARIZSI, VIGADO, CHURCH, CORVINUS = 24323859, (24324019, 14580), 24324025, 24038230, 24321885, 25043411
NAVE, TOWERS, PORCH = 164247042, (164247044, 164247046), 164247045
HOTEL, HOTEL_LOW, HOTEL_TOP = (191243457, 191243456, 191243455), (191243453, 191243454, 191243458, 191243462), (25040624,)
PLAIN = {MARKET, VIGADO, PARIZSI, *KLOTILD}      # monuments.py leaves the fronts of these alone
POET = (-316., 118.)
BRICK, RED, CREAM, DEEP, ZINC = (.70, .56, .42), (.55, .29, .21), (.80, .74, .62), (.34, .17, .16), (.50, .55, .49)
OCHRE, LEAF, BROWN, STRAW = (.56, .46, .25), (.31, .35, .22), (.38, .25, .16), (.63, .55, .36)


def prepare(final):
    T = {MARKET: {'height': '10.5', 'roof:shape': 'flat', 'building:colour': '#b28f6b', 'roof:colour': '#57302c'},
         PARIZSI: {'height': '32', 'roof:height': '5', 'building': 'apartments', 'start_date': '1912', 'building:colour': '#b0957f', 'roof:colour': '#6b4a3e'},
         VIGADO: {'height': '30', 'roof:height': '5', 'building:colour': '#e4dccb', 'roof:colour': '#8a8f8c'},
         CORVINUS: {'building:colour': '#dcc79a', 'roof:colour': '#8c4a38'},
         **{i: {'height': '31', 'roof:height': '6', 'roof:shape': 'hipped', 'building:colour': '#b9ae9a', 'roof:colour': '#5d5853', 'start_date': '1902', 'building': 'apartments'} for i in KLOTILD},
         **{i: {'building:colour': '#c9bfae', 'roof:colour': '#8b8780'} for i in (*HOTEL, *HOTEL_LOW, *HOTEL_TOP)}}
    for it in final:
        if it['id'] in T: it['t'] = {**it['t'], **T[it['id']]}


def clear(g): return Point(POET).buffer(8)


def build(g):
    k = Kit(g); k.out = g['OUT']; n0 = len(k.sink.v)
    for part in (vigado, hotel, university, poet): part(k)
    print('inner city: tris', (len(k.sink.v)-n0)//3)


def vigado(k):
    P, r = k.one(VIGADO)
    if P is None: return
    import landmarks
    if landmarks.skinned('vigado', (0, r['y'], 0), (1., 0.), k.out): return      # the Danube front with its photograph laid on (tools/hybrid)
    q = np.load(Path(__file__).with_name('models')/'vigado.npz'); v = q['v']+(0, r['y'], 0)      # the Danube front: tools/blender/vigado.py
    for (a, b, c), col in zip(q['f'], q['c']/255.): k.tri(tuple(v[a]), tuple(v[b]), tuple(v[c]), tuple(col))


def hotel(k):      # Marriott
    BRONZE, DIM, CONC = (.47, .47, .31), (.29, .39, .37), (.79, .75, .68); river = np.array((-.91, .41)); dark = 0
    for i in HOTEL:
        P, r = k.one(i)
        if P is None: continue
        k.blank(r); y, h = r['y'], r['h']; k.walls(P, y, y+h, CONC); n = round(h/3.05); st = h/n
        for f in k.sides(P, y, 6.):
            if abs(f.o @ river) < .8: continue
            dark += 1; first = 2 if i == HOTEL[0] else 0; k.panel(f, .3, f.L-.3, first*st+.2, h-.5, .1, DIM); m = max(round(f.L/3.9), 1)
            for j in range(first, n): k.box(f, .2, f.L-.2, j*st, j*st+.85, 0, 1.25, BRONZE, True); k.box(f, .2, f.L-.2, j*st+.98, j*st+1.05, 1.1, 1.3, (.55, .54, .46))
            for j in range(m+1): u = .2+(f.L-.4)*j/m; k.box(f, u-.09, u+.09, first*st, h-.3, .1, .9, (.66, .62, .55))
            k.box(f, 0, f.L, h-.7, h+.5, -.4, 1.35, CONC, True)
    for i in (*HOTEL_LOW, *HOTEL_TOP):
        P, r = k.one(i)
        if P is None: continue
        k.blank(r); y, h = r['y'], r['h']; k.walls(P, y-.5, y+h, CONC)
        for f in k.sides(P, y, 5.) if i in HOTEL_LOW else ():
            k.panel(f, .4, f.L-.4, .3, 3.2, .1, DIM); k.panel(f, .4, f.L-.4, 4.2, 6.2, .1, DIM); [k.box(f, u-.12, u+.12, .2, 6.3, 0, .35, CONC) for u in np.linspace(.4, f.L-.4, max(round(f.L/3.9), 1)+1)]


def university(k):      # Corvinus, the former customs house: a higher middle and higher ends towards the river
    P, r = k.one(CORVINUS)
    if P is None: return
    W, S = (.85, .77, .60), (.88, .83, .72); y, Y = r['y'], r['h']; f = k.side(P, (-.78, .625), y); L = f.L
    for a, b, up, e in ((L/2-14, L/2+14, 5.6, 1.1), (0, 15.5, 3.2, .6), (L-15.5, L, 3.2, .6)):
        q = k.moved(f, e); m = (a+b)/2; w = b-a; n = 7 if w > 20 else 3; k.box(f, a, b, -1, Y+up, -13, e, W, True); k.box(q, a-.2, b+.2, Y-.5, Y+.2, 0, .5, S); k.box(q, a-.3, b+.3, Y+up-.8, Y+up, -13.8, .8, S, True); k.frustum(f, (a-.4, b+.4, -13.4, e+.6), (a+6, b-6, -6.5, -6) if w > 20 else (m-1, m+1, -6.5, -6), Y+up, Y+up+3.6, (.45, .23, .17))
        k.box(q, a, b, 5.0, 5.5, 0, .4, S)
        for i in range(n):
            u = a+w*(i+.5)/n; k.arch(q, u, .3, w/n*.5, 4.2, DARK, S, .35); k.arch(q, u, 6.3, w/n*.46, Y-7.6, GLASS, S, .35, bars=1); k.arch(q, u, Y+.7, w/n*.36, up-2., GLASS, S, .25)
        for i in range(n+1): u = min(max(a+w*i/n, a+.4), b-.4); k.box(q, u-.35, u+.35, 5.5, Y-.5, 0, .35, S)
        if w > 20:
            k.balustrade(q, a+.5, b-.5, Y+up, .5, 1.1, S)
            for i in range(n+1): p = q(a+w*i/n if 0 < i < n else (a+.5 if i == 0 else b-.5), Y+up+1.1, .4); k.figure(p[0], p[2], p[1], 2.3, f.o, S)


def poet(k):      # Vörösmarty's monument: he sits high up, people of all ages stand round the stone
    M = (.87, .86, .82); x, z = POET; y = k.ground(x, z)+.1; o = np.array((.63, .776)); d = np.array((-o[1], o[0])); f = Front((x, z), d, 0, y, o)
    for r, a, b in ((6.4, 0, .35), (5.6, .35, .7), (4.8, .7, 1.05)): k.turned(x, z, y-.3, [(r, 0), (r, b+.3), (0, b+.3)], (.62, .60, .56), 24)
    k.box(f, -2., 2., 1., 4.6, -1.8, .9, M, True); k.box(f, -2.3, 2.3, 4.6, 5.0, -2.1, 1.2, M, True); k.box(f, -1.0, 1.0, 5.0, 6.2, -1.6, -.2, M, True); k.box(f, -1.0, 1.0, 6.2, 7.6, -1.6, -1.2, M)
    k.box(f, -.55, .55, 6.0, 6.5, -1., .35, M); k.box(f, -.5, .5, 5.0, 6.2, 0, .4, M); p = f(0, 6.1, -.75); k.turned(p[0], p[2], p[1], [(.55, 0), (.5, .7), (.62, 1.4), (.2, 1.75), (.19, 1.85), (.3, 2.1), (.28, 2.4), (.05, 2.6)], M, 10)
    for i, (u, e, h) in enumerate([(-3.6, -.6, 1.9), (-3.2, .7, 2.2), (-2.4, 1.6, 2.3), (-1.4, 2.0, 1.6), (-.5, 2.3, 2.3), (.5, 2.2, 2.35), (1.3, 2.1, 1.5), (2.2, 1.7, 2.3), (3.1, .9, 2.2), (3.6, -.5, 2.0), (-3.2, -1.8, 2.1), (3.2, -1.8, 2.1)]): p = f(u, 1.05, e); v = o+d*(u*.12); k.figure(p[0], p[2], p[1], h, v/np.hypot(*v), M)
