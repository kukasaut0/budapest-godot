"""The Grand Boulevard and the round square on Andrássy út: New York Palace, the four palaces of Oktogon, Vígszínház, Corvin store on Blaha Lujza tér, two palaces of Kodály körönd.
Called by build_data.py, in the inner city only: prepare() completes the map's tags, build() adds what outlines cannot give.
Mapped: all outlines, the Oktogon palaces' height (19 m) and storeys, Vígszínház's height (18 m). From photographs and old postcards (looked at only): the New York Palace's stepped tower between two needles, its clock, giant columns and arches;
Oktogon's pink walls with grey corners and a higher middle; the theatre's gabled portal, ribbed dome and lantern; the körönd's brick palace with pointed and domed corner turrets and the pale one with two capped pavilions.
Guessed: all other sizes and colours, figures, and most of the Corvin store's front (stone piers and reliefs as after its restoration)."""
import math
import numpy as np, shapely
from shapely.geometry import Point, Polygon
from kit import Front, Kit, GLASS, DARK, PALE, STONE, WHITE, COPPER, GOLD, IRON
NEWYORK, OKTOGON, THEATRE, CORVIN, NORTH, EAST = 259011268, (1784135, 1784947, 1791811, 11131572), 24054231, 261801166, 2834399, 3461792
PLAIN = {NEWYORK, *OKTOGON, THEATRE, CORVIN, NORTH, EAST}      # monuments.py leaves the fronts of these alone
CENTRE, ROUND = np.array((640., -862.)), np.array((1128., -1356.))
SLATE, BUFF = (.34, .36, .37), (.80, .73, .60)


def prepare(final):
    T = {**{i: {'roof:height': '1.6', 'roof:shape': 'hipped', 'building:colour': '#d9a48c', 'roof:colour': '#7d5a4c'} for i in OKTOGON},
         THEATRE: {'roof:height': '3.2', 'roof:shape': 'hipped', 'building:colour': '#d8c08a', 'roof:colour': '#5e6463'},
         CORVIN: {'height': '21', 'roof:shape': 'flat', 'building:colour': '#d9d0bd', 'roof:colour': '#8b867c'},
         NORTH: {'building': 'apartments', 'start_date': '1884', 'building:colour': '#d8ccb2', 'roof:colour': '#5d5f60'}, EAST: {'building': 'apartments', 'start_date': '1884', 'building:colour': '#a9614c', 'building:levels': '4', 'roof:colour': '#6a4438'}}
    for it in final:
        if it['id'] in T: it['t'] = {**it['t'], **T[it['id']]}


def build(g):
    k = Kit(g); n0 = len(k.sink.v)
    for part in (oktogon, theatre, corvin, korond): part(k)
    print('boulevard: tris', (len(k.sink.v)-n0)//3)


def disc(k, f, u, y, r, e, col, n=20):
    R = [f(u+r*math.cos(a), y+r*math.sin(a), e) for a in np.linspace(0, 2*math.pi, n+1)]; [k.tri(f(u, y, e), a, b, col) for a, b in zip(R, R[1:])]
def clock(k, f, u, y, r, e): disc(k, f, u, y, r*1.18, e, GOLD); disc(k, f, u, y, r, e+.04, WHITE); k.beam(f(u, y, e+.07), f(u+.08, y+r*.8, e+.07), r*.09, .05, DARK); k.beam(f(u, y, e+.07), f(u-r*.55, y+r*.2, e+.07), r*.11, .05, DARK)
def urn(k, p, h, col): k.turned(p[0], p[2], p[1], [(h*.16, 0), (h*.12, h*.15), (h*.3, h*.45), (h*.26, h*.7), (h*.12, h*.8), (.02, h)], col, 8)
def needle(k, p, s, h, col): k.turned(p[0], p[2], p[1], [(s, 0), (s, h*.12), (s*.72, h*.16), (s*.66, h*.34), (s*.85, h*.36), (s*.5, h*.42), (.06, h)], col, 4, math.pi/4); k.turned(p[0], p[2], p[1]+h-.1, [(.05, 0), (.32, .3), (.05, .7)], GOLD, 6)


def oktogon(k):
    GREY = (.74, .73, .70)
    for i in OKTOGON:
        P, r = k.one(i)
        if P is None: continue
        y, Y = r['y'], r['h']; c = np.array(P.centroid.coords[0]); w = CENTRE-c; F = k.side(P, w, y); m = F.L/2; B = min(F.L*.2, 6.4)
        k.box(F, m-B, m+B, -1, Y+3.4, -5, .7, GREY, True); f = k.moved(F, .7); step = (Y-5.4)/4; n = 5
        for j in range(n): u = m-B+2*B*(j+.5)/n; k.arch(f, u, 0, 1.75, 4.2, GLASS, PALE, .22, sill=False)
        k.box(f, m-B, m+B, 4.7, 5.2, 0, .9, PALE, True); k.balustrade(f, m-B+.1, m+B-.1, 5.2, .78, .85, PALE)
        for a in range(4):
            for j in range(n):
                u = m-B+2*B*(j+.5)/n
                if a == 2: k.arch(f, u, 5.7+step*a, 1.15, step-1.1, GLASS, PALE, .2)
                else: k.window(f, u, 5.7+step*a, 1.15, step-1.5, GLASS, PALE, .2, hood=a < 2)
            k.box(f, m-B, m+B, 5.2+step*(a+1), 5.4+step*(a+1), 0, .3, PALE)
        for j in range(n+1): u = m-B+2*B*j/n; k.box(f, u-.2, u+.2, 5.2, Y-.2, 0, .28, PALE)
        [k.window(f, m-B+2*B*(j+.5)/n, Y+.8, 1.1, 1.5, GLASS, PALE, .16) for j in range(n)]; k.box(f, m-B-.3, m+B+.3, Y+2.8, Y+3.5, -5.9, .8, PALE, True); k.balustrade(f, m-B, m+B, Y+3.5, .4, 1., PALE)
        for s in k.sides(P, y, 9):
            b = np.array(s(s.L/2, 0, 6)[::2]); road = not any(q[0].contains(Point(b)) for v in k.at.values() for q in v)
            if not road: continue
            k.box(s, 0, s.L, Y-.5, Y+.35, 0, .85, PALE, True); k.balustrade(s, 0, s.L, Y+.35, .5, 1., PALE, .6)
            for u in (.55, s.L-.55): [k.box(s, u-(.55 if q % 2 else .35), u+(.55 if q % 2 else .35), q*.62, q*.62+.5, 0, .14, GREY) for q in range(int((Y-.6)/.62))]


def theatre(k):
    P, r = k.one(THEATRE)
    if P is None: return
    W, S = (.84, .76, .56), (.87, .83, .73); y, Y = r['y'], r['h']; k.blank(r); k.walls(P, y-1, y+Y, W); o = np.array((-.44, .9)); o /= np.hypot(*o); f = Front((-281.6, -1655.4), (o[1], -o[0]), 0, y, o)      # its middle, a little behind the bowed front
    k.box(f, -5.6, 5.6, -1, Y+.6, -4, 5.6, W, True); q = k.moved(f, 5.6); k.arch(q, 0, 5.4, 6.2, Y-6., GLASS, S, .7, bars=3, n=16); k.box(q, -4.6, 4.6, 4.3, 4.9, 0, 2.6, S, True); k.balustrade(q, -4.5, 4.5, 4.9, 2.4, .9, S)
    for u in (-2.9, 0, 2.9): k.arch(q, u, 0, 1.9, 3.6, DARK, S, .25, sill=False)
    k.box(q, -5.4, 5.4, 3.7, 3.95, 0, 4.4, (.25, .27, .26), True); [k.pillar(q, u, 0, 3.7, .12, 4.2, IRON, 6) for u in (-5, -1.8, 1.8, 5)]
    for u in (-4.9, -3.95, 3.95, 4.9): k.pillar(q, u, 5.2, Y-5.4, .36, .55, S, 10)
    k.box(q, -5.9, 5.9, Y-.2, Y+.8, -9.4, 1.2, S, True); k.gable(q, 0, Y+.8, 12.2, 3.6, W, -9.4, .9, S); k.saddle(q, -6.2, 6.2, -14, 1.2, Y+.85, 3.7, SLATE, 'e'); p = q(0, Y+4.2, .6)
    k.box(q, -1.3, 1.3, Y+3.4, Y+4.4, -.3, 1.3, S, True); [k.figure(*[q(u, Y+4.4, .5)[a] for a in (0, 2, 1)], h, f.o, S) for u, h in ((-1., 2.), (0, 2.9), (1., 2.))]
    for s in (-1, 1):      # bowed parts beside the portal
        for a0, a1 in ((.22, .72), (.72, 1.2)):
            R = 9.; e0 = -3.6; A = np.array((s*R*math.sin(a0), e0+R*math.cos(a0))); B = np.array((s*R*math.sin(a1), e0+R*math.cos(a1))); a, b = (np.array(f(v[0], 0, v[1])[::2]) for v in ((A, B) if s > 0 else (B, A))); L = float(np.hypot(*(b-a))); d = (b-a)/L; w = Front(a, d, L, y)
            if w.o @ f.o < 0: w = Front(a, d, L, y, -w.o)
            k.box(w, 0, L, -1, Y, -2, 0, W); k.box(w, 0, L, Y-.2, Y+.8, -.5, .7, S, True); k.balustrade(w, 0, L, Y+.8, .4, 1., S); k.box(w, 0, L, 4.4, 4.9, 0, .3, S); k.arch(w, L/2, .5, 1.5, 3., GLASS, S, .3); k.arch(w, L/2, 6, 1.7, 4.8, GLASS, S, .4, bars=1); [k.box(w, u-.3, u+.3, 4.9, Y-.2, 0, .3, S) for u in (.35, L-.35)]
            urn(k, w(L/2, Y+1.8, .4), 1.9, S)
    x, _, z = f(0, 0, -5.4); a = math.atan2(f.d[1], f.d[0]); k.turned(x, z, y+Y-1, [(9., 0), (9., 4.2), (9.6, 4.3), (9.6, 5.0), (8.7, 5.2)], S, 16, a); R, H = 8.6, 8.2; t = [math.pi/2*j/9 for j in range(8)]; k.turned(x, z, y+Y+4.1, [(R*math.cos(v), H*math.sin(v)) for v in t], SLATE, 24, a)
    for j in range(12): v = a+j*math.pi/6; o_ = np.array((math.cos(v), math.sin(v))); k.arch(Front((x+o_[0]*8.85, z+o_[1]*8.85), (o_[1], -o_[0]), 0, y+Y, o_), 0, .2, 1.5, 2.2, GLASS, S, .25, .05, 8); [k.beam((x+o_[0]*R*math.cos(p0), y+Y+4.15+H*math.sin(p0), z+o_[1]*R*math.cos(p0)), (x+o_[0]*R*math.cos(p1), y+Y+4.15+H*math.sin(p1), z+o_[1]*R*math.cos(p1)), .3, .18, (.46, .48, .47)) for p0, p1 in zip(t, t[1:])]
    top = y+Y+4.1+H*math.sin(t[-1]); k.turned(x, z, top-.4, [(3.3, 0), (3.3, 1.7), (4.3, 1.9), (4.3, 2.3), (2.2, 3.4), (1.5, 4.4), (.7, 4.8), (.45, 5.4), (.95, 6.3), (.7, 7.2), (.06, 9.4)], SLATE, 16, a)
    for j in range(8): v = a+j*math.pi/4; o_ = np.array((math.cos(v), math.sin(v))); k.arch(Front((x+o_[0]*3.3, z+o_[1]*3.3), (o_[1], -o_[0]), 0, top, o_), 0, 0, 1.1, 1.2, GLASS, S, .1, .05, 6, sill=False)
    for s in k.sides(P, y, 3.2):
        s = k.moved(s, .08)
        if s.o @ f.o > .3 and np.hypot(*(np.array(s(s.L/2, 0)[::2])-np.array((-281.6, -1655.4)))) < 4.6: continue
        n = max(int(s.L/5), 1); b = np.array(s(s.L/2, 0, 4)[::2])
        if any(v[0].contains(Point(b)) for v in k.at.get(THEATRE, ())): continue
        k.box(s, 0, s.L, Y-.3, Y+.6, -.5, .8, S, True); k.box(s, 0, s.L, 4.4, 4.9, 0, .3, S)
        for j in range(n): u = s.L*(j+.5)/n; k.arch(s, u, .6, 1.7, 3., GLASS, S, .3); k.arch(s, u, 5.9, 1.9, 5.2, GLASS, S, .4, bars=1); k.gable(s, u, 11.7, 3.2, .9, S, 0, .35)
        for j in range(n+1): u = min(max(s.L*j/n, .4), s.L-.4); k.box(s, u-.35, u+.35, 4.9, Y-.3, 0, .3, S)


def corvin(k):
    P, r = k.one(CORVIN)
    if P is None: return
    W, S = (.84, .80, .71), (.76, .71, .61); y, Y = r['y'], r['h']; k.blank(r); k.walls(P, y-1, y+Y, W); k.cornice(P, y+Y-2.2, .7, 1.1, S); k.cornice(P, y+Y-.4, .5, .3, S)
    for f in k.sides(P, y, 20):
        f = k.moved(f, .08); n = round(f.L/6.1); w = f.L/n; k.box(f, 0, f.L, 5.0, 5.9, 0, .7, S, True)
        for i in range(n):
            u = w*(i+.5); k.panel(f, u-w/2+.6, u+w/2-.6, .3, 4.7, .1, GLASS); [k.box(f, u+v-.05, u+v+.05, .3, 4.7, .1, .2, IRON) for v in (-1.2, 1.2)]
            for j in range(3): k.window(f, u, 6.7+3.6*j, 2.7, 2.5, GLASS, S, .18)
            k.panel(f, u-w*.4, u+w*.4, Y-4.6-.1, Y-2.7, .12, S); [k.figure(*[f(u+v, Y-4.6, .15)[a] for a in (0, 2, 1)], 1.7, f.o, W) for v in (-1.6, 0, 1.6)] if i % 2 == 0 else None
        for i in range(n+1): u = min(max(w*i, .5), f.L-.5); k.box(f, u-.5, u+.5, 0, 5, 0, .45, S); k.pillar(f, u, 5.9, Y-10.7, .5, .35, W, 10)


def korond(k):
    CREAM, BR, TILE = (.84, .79, .68), (.62, .33, .25), (.40, .22, .18)
    P, r = k.one(NORTH)
    if P is not None:      # two pavilions with tall capped roofs
        y, Y = r['y'], r['h']; o = (ROUND-np.array((1105., -1416.))); o /= np.hypot(*o); d = np.array((o[1], -o[0]))
        for c in ((1096.5, -1414.5), (1111.5, -1421.5)):
            f = Front(np.array(c)-o*3.6, d, 0, y, o); t = 4.4
            for n, q in enumerate(k.faces(f, 0, 0, 0, t)):
                if n == 0:
                    k.box(q, -t, t, -1, Y+1.8, -2*t, 0, CREAM, True); step = (Y-5.6)/4
                    k.arch(q, 0, 0, 3., 4.6, DARK, STONE, .4, sill=False); k.box(q, -t-.1, t+.1, 5., 5.5, 0, .5, STONE, True)
                    for j in range(4): [k.window(q, u, 6.1+step*j, 1.3, step-1.6, GLASS, PALE, hood=j < 2) for u in (-1.7, 1.7)]
                    k.box(q, -3.2, 3.2, 5.5, 5.8, 0, 1.3, STONE, True); k.balustrade(q, -3.1, 3.1, 5.8, 1.15, .9, STONE); [k.pillar(q, u, 5.8, step*2-.6, .28, .5, STONE, 8) for u in (-3.4, 0, 3.4)]
                k.box(q, -t-.4, t+.4, Y+1.2, Y+2., 0, .8, STONE, True); k.dormer(q, 0, Y+2.3, -.2, 1.7, 2.3, SLATE, PALE, 1.6)
            k.squared(f, 0, Y+2., 0, [(t+.5, 0), (t-.4, 1.6), (t-1.3, 4.4), (t-1.6, 5.8), (t-1.1, 5.9), (t-1.1, 6.4)], SLATE); k.squared(f, 0, Y+8.4, 0, [(1.7, 0), (1.7, 1.8), (2.1, 1.9), (2.1, 2.3), (.9, 3.4), (.12, 5.)], SLATE); [k.arch(q, 0, .1, 1.3, 1.5, GLASS, PALE, .12, .04, 6, sill=False) for q in k.faces(f, 0, Y+8.4, 0, 1.7)]; p = f(0, Y+13.2, 0); k.spike(p[0], p[2], p[1], 2.4, IRON)
    P, r = k.one(EAST)
    if P is None: return
    y, Y = r['y'], r['h']
    def windows(q, w, us): [k.window(q, u, 5.8+(Y-6)/3*j, w, (Y-6)/3-1.7, GLASS, PALE, .2, hood=j == 0) for j in range(3) for u in us]
    for c, s in (((1192.5, -1376.), 3.7), ((1196.5, -1360.), 3.2)):      # square turrets with pointed roofs by Andrássy út
        o = ROUND-np.array(c); o /= np.hypot(*o); f = Front(c, (o[1], -o[0]), 0, y, o); k.squared(f, 0, -1, 0, [(s, 0), (s, Y+4.)], BR)
        for n, q in enumerate(k.faces(f, 0, 0, 0, s)):
            if n != 2: windows(q, 1.3, (-s*.45, s*.45)); [k.box(q, u-.35, u+.35, 0, Y+3, 0, .16, PALE) for u in (-s+.35, s-.35)]; k.box(q, -s, s, 4.6, 5.1, 0, .3, PALE)
            k.arch(q, 0, Y+.7, 1.3, 1.9, GLASS, PALE, .2); k.box(q, -s-.4, s+.4, Y+2.8, Y+3.4, 0, .6, PALE, True); k.gable(q, 0, Y+3.4, s*1.3, s*.9, BR, -.6, .1, PALE)
        k.squared(f, 0, Y+3.4, 0, [(s+.4, 0), (s*.62, 3.2), (.08, 9.)], TILE); p = f(0, Y+12.2, 0); k.spike(p[0], p[2], p[1], 2.6, IRON)
    x, z = 1183.2, -1313.; R = 4.2; k.turned(x, z, y-1, [(R, 0), (R, Y+6.6), (R+.5, Y+6.7), (R+.5, Y+7.4)], BR, 8, math.pi/8); a_ = np.arange(8)*math.pi/4; c = math.cos(math.pi/8)      # eight-sided corner turret with a dome
    for v in a_:
        o = np.array((math.cos(v), math.sin(v))); q = Front((x+o[0]*R*c, z+o[1]*R*c), (o[1], -o[0]), 0, y, o)
        if o @ (ROUND-np.array((x, z))) > -20: windows(q, 1.1, (0,)); k.box(q, -1.6, 1.6, 4.6, 5.1, 0, .3, PALE)
        k.arch(q, 0, Y+1.2, 1.5, 3.6, GLASS, PALE, .3, bars=1); k.box(q, -1.75, 1.75, Y-.3, Y+.3, 0, .4, PALE)
    k.turned(x, z, y+Y+6.4, [(R+.1, 0), (R*.98, 1.4), (R*.8, 3.0), (R*.5, 4.3), (1.1, 4.9), (1.1, 6.4), (1.5, 6.5), (.8, 7.4), (.08, 8.6)], SLATE, 8, math.pi/8); k.spike(x, z, y+Y+14.8, 2.)
    for f in k.sides(P, y, 8):
        if f.o @ (ROUND-np.array(f(f.L/2, 0)[::2])) < 5: continue
        k.box(f, 0, f.L, Y-.4, Y+.4, 0, .8, PALE, True); k.box(f, 0, f.L, 4.7, 5.1, 0, .25, PALE); [k.box(f, u-.4, u+.4, 0, Y-.4, 0, .15, PALE) for u in (.4, f.L-.4)]
