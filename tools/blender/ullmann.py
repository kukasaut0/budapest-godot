"""Ullmann palace, Andrassy ut 11: see measures/ullmann.json. Extras: the fan of cut stones over the ground arches, the leaves of the capitals, the stone base"""
import math, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
from facade import *
h = House('ullmann', 259160567); h.build()
for k, f in h.front.items():
    for r in f.m['rows']:
        if r.get('head') != 'round': continue
        a = r['w']/2; sp = r['top']-a; near = r['u']
        for u in r['u']:
            e = f.out(u); z = e+.115; R0, n = a+.31, 9
            for j in range(n):
                t0, t1 = math.pi*(.04+.92*j/n)+.014, math.pi*(.04+.92*(j+1)/n)-.014; R1 = a+(.82 if j % 2 == 0 else .68)
                p = lambda t, R, q: f(u-R*math.cos(t), min(sp+R*math.sin(t), 5.45), q); c = jit((.58, .53, .45), .04)
                quad(p(t0, R0, z), p(t1, R0, z), p(t1, R1, z), p(t0, R1, z), c, f.O)
                quad(p(t0, R1, e), p(t1, R1, e), p(t1, R1, z), p(t0, R1, z), c, (0, 1, 0))
                for t, g in ((t0, -1), (t1, 1)): quad(p(t, R0, e), p(t, R1, e), p(t, R1, z), p(t, R0, z), c, (g*f.d[0], 0, g*f.d[1]))
    for c in f.m.get('columns', []):      # two rows of leaves and the corner scrolls of a Corinthian capital
        u, h1, w, e, T = c['u'], c['to'], c['r'], f.out(c['u']), f.style['trim']
        f.bar(u-w-.02, u+w+.02, h1-.9, h1-.4, T, e+.17, e)
        for y, n, s in ((h1-.88, 4, .2), (h1-.64, 3, .22)):
            for i in range(n): x = u-w+(i+.5)*2*w/n; f.bar(x-w/n*.75, x+w/n*.75, y, y+s, jit(T, .05), e+.23, e+.17)
        for x in (u-w-.02, u+w+.02): f.bar(x-.09, x+.09, h1-.5, h1-.32, T, e+.26, e+.2)
for k, f in h.front.items():      # the stone base, only between the openings
    cut = sorted((u-r['w']/2-.12, u+r['w']/2+.12) for r in f.m['rows'] if r['sill'] < .5 for u in r['u']); l, rr = f.ends(.14); x = l
    for a, b in cut+[(rr, rr)]:
        f.bar(x, a, 0, .76, (.58, .54, .47), .14); f.bar(x, a, .76, .86, (.62, .58, .51), .17); x = b
h.save()
