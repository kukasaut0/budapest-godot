"""Modern buildings whose front makes them known, drawn over the mapped outline: coloured fins, white ribs, copper frames. build() draws whatever is there, in the core and in blocks.
Mapped: outlines and some heights. From free photographs, only looked at: pattern, rhythm and colours. Guessed: storeys where the map has none, the sides no photograph shows
(they get the same pattern), which fin has which colour."""
import math
import numpy as np, shapely
from shapely.geometry import LineString, Polygon
from shapely.geometry.polygon import orient
from kit import Kit
PANE, NIGHT, TEAL, GREENISH = (.30, .36, .41), (.13, .15, .17), (.36, .52, .55), (.34, .46, .43)
CONCRETE, WHITE, BRONZE, ORANGE, BROWN, STEEL = (.56, .55, .52), (.86, .86, .84), (.37, .29, .24), (.70, .34, .13), (.17, .115, .10), (.60, .63, .64)
LIBERTY, TELEKOM, SOFITEL, ZENIT, GARDENS, VACI_B, KALVIN, ALKOTAS, MARGIT = 18282168, (21203983, 21203984), 937001, 19724355, 593934610, 589649368, 129917691, 128602069, 249667993
PLAIN = {LIBERTY, *TELEKOM, SOFITEL, ZENIT, GARDENS, VACI_B, KALVIN, ALKOTAS, MARGIT}
FACT = {LIBERTY: dict(height=31.6, building_levels=8, start_date=2018, building_colour='#8f8d88'), TELEKOM[0]: dict(height=27.4, building_levels=6, start_date=2018, building_colour='#7fa3ab'), TELEKOM[1]: dict(height=27.4, building_levels=6, start_date=2018, building_colour='#7fa3ab'),
        SOFITEL: dict(height=34, building_levels=10, start_date=1982, building_colour='#b5a99c'), ZENIT: dict(start_date=2025, building_colour='#b05c30'), GARDENS: dict(start_date=2018, building_colour='#4a3a36'), VACI_B: dict(start_date=2017, building_colour='#c4c6c6'),
        KALVIN: dict(start_date=2003, building_colour='#8aa39d'), ALKOTAS: dict(start_date=2002, building_colour='#c3b2ae'), MARGIT: dict(start_date=2005, building_colour='#e2e1dc')}


def dice(*q): return (hash(tuple(int(v) for v in q))*2654435761 % 2**32 >> 7) % 1000/1000.


def prepare(final):
    for it in final:
        if it['id'] in FACT and not it['part']: it['t'] = {**it['t'], 'building': 'hotel' if it['id'] == SOFITEL else 'office', 'building:material': 'glass', 'roof:shape': 'flat', **{k.replace('_', ':') if k != 'start_date' else k: str(v) for k, v in FACT[it['id']].items()}}


def build(g):
    k = Kit(g); n0 = len(k.sink.v)
    for ids, part in (((LIBERTY,), fins), (TELEKOM, sails), ((SOFITEL,), bays), ((ZENIT,), copper), ((GARDENS,), piers), ((VACI_B,), chequers), ((KALVIN,), louvres), ((ALKOTAS,), bands), ((MARGIT,), white)):
        for i in ids:
            P, r = k.one(i)
            if P is not None: k.blank(r); part(k, orient(P, 1), r['y'], r['h'])
    if len(k.sink.v) > n0: print('modern fronts: tris', (len(k.sink.v)-n0)//3)


def upright(k, s, u, y0, y1, e0, e1, w, col):      # a thin fin: both sides and the edge
    a, b = u-w/2, u+w/2; k.quad(s(b, y0, e0), s(b, y0, e1), s(b, y1, e1), s(b, y1, e0), col); k.quad(s(a, y0, e1), s(a, y0, e0), s(a, y1, e0), s(a, y1, e1), col); k.quad(s(a, y0, e1), s(b, y0, e1), s(b, y1, e1), s(a, y1, e1), col)


# ---------------------------------------------------------------- by the Groupama Arena
COLOURS = [((.70, .07, .33), .38), ((.42, .06, .24), .54), ((.82, .34, .08), .68), ((.86, .70, .08), .84), ((.86, .84, .80), .92)]
def fins(k, P, y, H):      # eight storeys between slabs of concrete, before dark glass fins in magenta, orange, yellow and white, closer here, missing there
    n = 8; h = H/n; k.walls(P, y, y+H, NIGHT, .06)
    for q in range(1, n+1): B = P.buffer(.5, join_style='mitre'); k.slab(B, y+q*h-.32, y+q*h, CONCRETE, False); k.flat(B.difference(P.buffer(-.1)), y+q*h, CONCRETE); k.flat(B.difference(P), y+q*h-.32, (.40, .39, .37))
    for i, s in enumerate(k.sides(P, y, 2.)):
        for q in range(1 if s.L > 30 else 0, n):
            u = .5
            while u < s.L-.3:
                j = int(u/9.); d = dice(i, q, j)
                if d < .22: u = (j+1)*9.+.4; continue      # a stretch without
                c = next((c for c, p in COLOURS if dice(i, q, u*10, 3) < p), None)
                if c: upright(k, s, u, q*h+.02, (q+1)*h-.32, .08, .44, .07, c)
                u += .62 if d > .62 else .95
def sails(k, P, y, H):      # glass skin of tall panes before white uprights that end above the roof; an open ground floor with columns
    k.walls(P, y+5.2, y+H, TEAL, .06); k.walls(P, y, y+5.2, NIGHT, .02)
    for s in k.sides(P, y, 2.):
        n = max(round(s.L/1.5), 1); [upright(k, s, j*s.L/n, 5.0, H+.9, .08, .38, .09, (.78, .82, .83)) for j in range(n+1)]
        for v in np.arange(5.2, H+.1, (H-5.2)/round((H-5.2)/3.9)): k.box(s, 0, s.L, v-.07, v+.07, .06, .16, (.42, .52, .54))
        [k.pillar(s, u, 0, 5.0, .45, .35, STEEL, 10) for u in np.arange(4.5, s.L-2, 9.)]


# ---------------------------------------------------------------- the hotel on Széchenyi tér: ribs of white stone, between them bays of glass and bronze, pointed below
def bays(k, P, y, H):
    foot = 7.6; top = H-1.6; n = 9; h = (top-foot)/n; k.walls(P, y+foot, y+H, WHITE, .05); k.walls(P, y, y+foot, PANE, .04); k.cornice(P, y+foot-.6, .6, .5, WHITE); k.cornice(P, y+H-.1, .9, .25, WHITE)
    for s in k.sides(P, y, 5.):
        m = max(round(s.L/3.7), 1); w = s.L/m; [k.box(s, j*w-.35, j*w+.35, 0, foot-.6, 0, .4, WHITE) for j in range(0, m+1, 2)]
        for j in range(m):
            a, b = j*w+.42, (j+1)*w-.42; c = (a+b)/2; e = .55
            for q in range(n):
                v = foot+q*h; k.panel(s, a+.3, b-.3, v, v+h*.42, e, BRONZE); k.panel(s, a+.3, b-.3, v+h*.42, v+h, e, (.46, .52, .57))
                for u0, e0, u1, e1 in ((a, .05, a+.3, e), (b-.3, e, b, .05)): k.quad(s(u0, v, e0), s(u1, v, e1), s(u1, v+h, e1), s(u0, v+h, e0), BRONZE)
            k.tri(s(a, foot, .05), s(c, foot-.5, .1), s(c, foot, e), BRONZE); k.tri(s(c, foot-.5, .1), s(b, foot, .05), s(c, foot, e), BRONZE); k.quad(s(a, foot+n*h, .05), s(a+.3, foot+n*h, e), s(b-.3, foot+n*h, e), s(b, foot+n*h, .05), BRONZE)


# ---------------------------------------------------------------- Zenit Corso: a foot of copper-coloured sheets, glass boxes in copper frames on top
def copper(k, P, y, H):
    f = min(9.5, H*.4); k.walls(P, y+4.4, y+f, ORANGE, .5); k.walls(P, y, y+4.4, NIGHT, .04); B = P.buffer(.5, join_style='mitre'); k.flat(B.difference(P), y+f, ORANGE); k.flat(B.difference(P), y+4.4, (.36, .17, .07)); k.walls(P, y+f, y+H, (.20, .33, .44), .06)
    for i, s in enumerate(k.sides(P, y, 2.)):
        for u in np.arange(3.2, s.L-.5, 4.3): u2 = u+(dice(i, u)-.5)*2.2; k.quad(s(u-.03, 4.45, .52), s(u+.03, 4.45, .52), s(u2+.03, f-.05, .52), s(u2-.03, f-.05, .52), (.42, .19, .07))
        m = max(round(s.L/22), 1); w = s.L/m
        for j in range(m):
            for a, b, c, d in ((j*w, j*w+.7, f, H+.8), ((j+1)*w-.7, (j+1)*w, f, H+.8), (j*w, (j+1)*w, H-.1, H+.8), (j*w, (j+1)*w, f, f+.7)): k.box(s, a, b, c, d, 0, .75, ORANGE)
            for v in np.arange(f+.7+3.6, H-1, 3.6): k.box(s, j*w+.7, (j+1)*w-.7, v-.25, v+.25, .05, .3, ORANGE if (j+int(v)) % 2 else (.30, .36, .40))
        n = max(round(s.L/1.5), 1); [upright(k, s, j*s.L/n, f+.7, H-.1, .05, .18, .06, (.16, .20, .23)) for j in range(n)]


def piers(k, P, y, H):      # Promenade Gardens: tall dark piers before glass, tied together above
    k.walls(P, y, y+H, (.20, .27, .29), .06); n = max(round(H/3.7), 1); k.cornice(P, y+H-.5, 1.3, 1.1, BROWN)
    for s in k.sides(P, y, 3.):
        m = max(round(s.L/7.5), 1); [k.box(s, u-.45, u+.45, 0, H-.5, .1, 1.1, BROWN) for u in np.linspace(.45, max(s.L-.45, .5), m+1)]; [k.box(s, 0, s.L, q*H/n-.2, q*H/n+.2, .04, .16, (.30, .32, .32)) for q in range(1, n)]
        c = max(round(s.L/1.5), 1); [upright(k, s, j*s.L/c, .2, H-.5, .05, .16, .05, (.13, .14, .15)) for j in range(1, c)]
def chequers(k, P, y, H):      # Váci Greens B: white, grey and dark fields in turn
    n = max(round(H/3.3), 1); h = H/n; k.walls(P, y, y+H, (.80, .81, .80), .05); k.cornice(P, y+H-.1, 1., .1, (.55, .57, .57))
    for i, s in enumerate(k.sides(P, y, 2.)):
        m = max(round(s.L/1.45), 1); w = s.L/m
        for q in range(n):
            for j in range(m):
                d = dice(i, q, j); v = q*h; k.panel(s, j*w+.04, (j+1)*w-.04, v+(.85 if q else .2), v+h-.42, .09, PANE if q == 0 or d < .56 else (.52, .54, .54) if d < .76 else (.88, .88, .86))
                if q and d > .30 and d < .62: k.panel(s, j*w+.04, (j+1)*w-.04, v+.04, v+.85, .09, (.52, .54, .54))
def louvres(k, P, y, H):      # Kálvin tér: greenish glass behind thin louvres
    k.walls(P, y, y+H, GREENISH, .06); B = P.buffer(.55, join_style='mitre')
    for v in np.arange(5.4, H, 1.15): k.slab(B, y+v, y+v+.06, (.58, .64, .62), False); k.flat(B.difference(P), y+v+.06, (.62, .68, .66)); k.flat(B.difference(P), y+v, (.40, .45, .44))
    for s in k.sides(P, y, 2.): n = max(round(s.L/2.7), 1); [k.box(s, u-.06, u+.06, 0, H+1.2, .06, .5, (.52, .56, .56)) for u in np.linspace(.06, max(s.L-.06, .1), n+1)]
    k.cornice(P, y+H+1.1, .15, .9, (.62, .68, .66))
def bands(k, P, y, H):      # Alkotás Point: ribbons of glass and rosy panels
    n = max(round(H/3.5), 1); h = H/n; k.walls(P, y, y+H, (.23, .31, .32), .06)
    for q in range(1, n+1): k.walls(P, y+q*h-1.05, y+q*h+(.15 if q < n else .9), (.68, .58, .57), .2); B = P.buffer(.2, join_style='mitre'); k.flat(B.difference(P), y+q*h+(.15 if q < n else .9), (.6, .52, .5)); k.flat(B.difference(P), y+q*h-1.05, (.42, .36, .35))
    for s in k.sides(P, y, 2.): m = max(round(s.L/1.7), 1); [upright(k, s, j*s.L/m, 0, H, .05, .24, .06, (.55, .56, .56)) for j in range(m+1)]
def white(k, P, y, H):      # Margit Ház: blocks of white plaster, recessed strips of blue glass between them
    k.walls(P, y, y+H, (.84, .84, .82), .05); n = max(round(H/3.4), 1); h = H/n
    for i, s in enumerate(k.sides(P, y, 2.)):
        k.panel(s, .3, s.L-.3, .2, 3.4, .08, NIGHT); m = max(round(s.L/11), 1); w = s.L/m
        for j in range(m):
            k.panel(s, j*w+w*.72, (j+1)*w-.2, 3.8, H-.6, .09, (.33, .42, .54)); [k.box(s, j*w+w*.72, (j+1)*w-.2, q*h-.15, q*h+.15, .05, .2, (.84, .84, .82)) for q in range(2, n)]
            for q in range(1, n): [k.panel(s, a, a+1.5, q*h+.95, (q+1)*h-.5, .09, PANE) for a in np.arange(j*w+.9, j*w+w*.72-1.7, 2.5)]
