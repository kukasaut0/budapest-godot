"""Synagogue on Dózsa György road: see measures/zsinagoga.json. Extras: the stepped gable, rose window in its arch, brick piers"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
from facade import *
h = House('zsinagoga', 129243127); h.build(); f = h.front['2']; o = f.out(1.); L = f.L
W = (.66, .77, .70); B = (.72, .64, .45); T = (.84, .76, .56); G = (.10, .12, .16)
P = lambda u, y, e: f(u, y, o+e)
def poly(pts, e, col): 
    for i in range(1, len(pts)-1): quad(*[P(*p, e) for p in (pts[0], pts[i], pts[i+1], pts[i+1])], col, f.O if hasattr(f, 'O') else h.front['2'].O)
def slope(a, b, th, e, col):      # a coping from a to b, its top edge on the line
    poly([(a[0], a[1]-th), (b[0], b[1]-th), b, a], e, col)
    quad(P(*a, -.25), P(*b, -.25), P(*b, e), P(*a, e), col, (0, 1, 0))
top = [(0, 10.6), (7.2, 15.6), (7.2, 16.4), (13.55, 21.8), (19.9, 16.4), (19.9, 15.6), (L, 10.6)]
for (u0, y0), (u1, y1) in zip(top, top[1:]):
    if u1 > u0: poly([(u0, 10.), (u1, 10.), (u1, y1), (u0, y0)], 0, W); slope((u0, y0), (u1, y1), .55, .3, T)
def ring(c, y, r0, r1, a0, a1, e, col, n=24):
    for i in range(n):
        a, b = (a0+(a1-a0)*i/n, a0+(a1-a0)*(i+1)/n)
        poly([(c+r0*math.cos(a), y+r0*math.sin(a)), (c+r1*math.cos(a), y+r1*math.sin(a)), (c+r1*math.cos(b), y+r1*math.sin(b)), (c+r0*math.cos(b), y+r0*math.sin(b))], e, col)
ring(13.55, 10.2, 4.0, 4.9, 0, math.pi, .25, B); ring(13.55, 10.2, 3.2, 3.6, 0, math.pi, .14, T)
ring(13.55, 10.3, 0, 1.75, 0, 2*math.pi, .05, G); ring(13.55, 10.3, 1.75, 2.15, 0, 2*math.pi, .2, T); ring(13.55, 10.3, .3, .45, 0, 2*math.pi, .12, T, 12)
for k in range(8):
    a = k*math.pi/4; ring(13.55+1.05*math.cos(a), 10.3+1.05*math.sin(a), .42, .56, 0, 2*math.pi, .12, T, 10)
for u in (10.8, 11.9, 13.0, 14.1, 15.3, 16.4): f.bar(u-.52, u+.52, 16.75, 18.15, T, o+.08, o); f.bar(u-.38, u+.38, 16.9, 18.0, G, o+.1, o+.08)
for u in (12.6, 14.4): f.bar(u-.5, u+.5, 18.4, 19.7, T, o+.08, o); ring(u, 19.7, 0, .5, 0, math.pi, .08, T, 10); f.bar(u-.35, u+.35, 18.5, 19.7, B, o+.1, o+.08); ring(u, 19.7, 0, .35, 0, math.pi, .1, B, 10)
for u0, u1, y in ((0, 1.4, 10.9), (5.8, 7.3, 16.6), (19.8, 21.3, 16.6), (L-1.4, L, 10.9)):
    f.bar(u0, u1, 6.0 if y > 11 else 2.2, y, B, o+.22, o); f.bar(u0-.1, u1+.1, y-.35, y, T, o+.34, o)
h.save()
