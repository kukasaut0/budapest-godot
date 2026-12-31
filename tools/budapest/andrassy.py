"""Two buildings on Andrássy út: the House of Terror and the Paris department store (the Drechsler palace is tools/blender/drechsler.py). Called by build_data.py after landmarks.py,
in the inner city only. Mapped: outlines and, for two of them, storeys. Described in print: the horizontal
blade wall of the House of Terror that throws a shadow; the store's large glass wall, clock and roof terrace. Guessed: all sizes, colours and ornament,
the letters cut out of the blade wall and its upright end."""
import math
import numpy as np
STONE, PALE, DARK, GLASS, BLACK, SLATE = (.80, .76, .67), (.84, .81, .73), (.05, .055, .06), (.17, .22, .25), (.045, .045, .05), (.27, .29, .32)
LETTERS = {'T': '11111 00100 00100 00100 00100', 'E': '11111 10000 11110 10000 11111', 'R': '11110 10001 11110 10010 10001', 'O': '01110 10001 10001 10001 01110'}


def prepare(final):      # before the buildings are made: a flat roof under the terrace of the store
    for it in final:
        if it['id'] == 20573252: it['t'] = {**it['t'], 'roof:shape': 'flat'}


def build(g):
    beam, drum, sink = g['beam'], g['drum'], g['props']; n0 = len(sink.v); at = {k['id']: (k['g'], r) for k, r in zip(g['kept'], g['rec'])}
    def front(i, p, q):      # the wall between two mapped corners: left end seen from the street, way to the right, way out, length
        P, r = at[i]; a, b = np.array(p), np.array(q); L = np.hypot(*(b-a)); d = (b-a)/L; o = np.array([-d[1], d[0]])
        assert P.exterior.distance(g['Point'](*((a+b)/2))) < .5 and not P.contains(g['Point'](*((a+b)/2+o))), i
        return a, d, o, L, r
    def panel(f, u0, u1, y0, y1, e, col): sink.quad(f(u0, y0, e), f(u1, y0, e), f(u1, y1, e), f(u0, y1, e), col)
    def arch(f, o, u, y, w, h, e, col, trim, n=10):
        R = w/2; s = h-R; panel(f, u-R, u+R, y, y+s, e, col); P = [(u+R*math.cos(t), y+s+R*math.sin(t)) for t in np.linspace(0, math.pi, n+1)]; up = (o[0], 0, o[1])
        for (a0, b0), (a1, b1) in zip(P, P[1:]): sink.tri(f(u, y+s, e), f(a0, b0, e), f(a1, b1, e), col); beam(f(a0, b0, e), f(a1, b1, e), .4, .4, trim, up)
        for x in (u-R, u+R): beam(f(x, y, e), f(x, y+s, e), .4, .4, trim, up)
    def frame(a, d, o): return lambda u, y, e: tuple(float(t) for t in (a[0]+d[0]*u+o[0]*e, y, a[1]+d[1]*u+o[1]*e))

    if 20573252 in at:
        a, d, o, L, r = front(20573252, (493.0, -703.9), (476.3, -687.6)); f = frame(a, d, o); y = r['y']; top = y+r['h']; up = (o[0], 0, o[1]); m = L/2
        r['c'] = list(PALE); r['e'] = [[2]*len(r['e'][0])]+r['e'][1:]
        for k in range(5): panel(f, 1.3+k*(L-2.6)/5+.35, 1.3+(k+1)*(L-2.6)/5-.35, y+.4, y+4.1, .12, GLASS)
        beam(f(0, y+4.6, .35), f(L, y+4.6, .35), .9, .6, STONE)
        w, hi = 12.4, r['h']-7.4; arch(f, o, m, y+5.2, w, hi, .15, GLASS, STONE, 18)      # the glass wall
        for u in np.linspace(-w/2, w/2, 8)[1:-1]: s = hi-w/2+math.sqrt(max((w/2)**2-u*u, 0)); beam(f(m+u, y+5.2, .2), f(m+u, y+5.2+s, .2), .14, .14, DARK, up)
        for h in (3.1, 6.2): 
            t = math.sqrt(max((w/2)**2-max(h-(hi-w/2), 0)**2, 0)); beam(f(m-t, y+5.2+h, .22), f(m+t, y+5.2+h, .22), .2, .5, STONE)
        for u in (2.9, L-2.9):
            for h in (5.6, 9.4, 13.2): panel(f, u-1.1, u+1.1, y+h, y+h+2.7, .1, GLASS); beam(f(u, y+h, .14), f(u, y+h+2.7, .14), .12, .12, PALE, up); beam(f(u-1.3, y+h-.15, .25), f(u+1.3, y+h-.15, .25), .5, .25, STONE)
        for u in (.6, m-w/2-.9, m+w/2+.9, L-.6): beam(f(u, y, .2), f(u, top+1.6, .2), 1., .6, STONE, up)
        beam(f(0, top, .4), f(L, top, .4), 1.1, .7, STONE); beam(f(m-3.4, top+1.2, .1), f(m+3.4, top+1.2, .1), .5, 2., STONE)
        P = [(m+1.15*math.cos(t), top+1.2+1.15*math.sin(t)) for t in np.linspace(0, 2*math.pi, 21)]      # the clock
        for (a0, b0), (a1, b1) in zip(P, P[1:]): sink.tri(f(m, top+1.2, .4), f(a0, b0, .4), f(a1, b1, .4), (.93, .92, .86)); beam(f(a0, b0, .42), f(a1, b1, .42), .16, .16, DARK, up)
        for t, l in ((math.pi*.5+.9, .6), (math.pi*.5-1.05, .95)): beam(f(m, top+1.2, .46), f(m+l*math.cos(t), top+1.2+l*math.sin(t), .46), .1, .05, DARK, up)
        for u0, u1 in ((0, m-3.4), (m+3.4, L)): beam(f(u0, top+1.1, .1), f(u1, top+1.1, .1), .12, .12, DARK); [beam(f(u, top, .1), f(u, top+1.1, .1), .06, .06, DARK, up) for u in np.arange(u0+.4, u1, .5)]
    print('Andrássy út: triangles', (len(sink.v)-n0)//3)
