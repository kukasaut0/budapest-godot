"""The Erzsébet körút front of the Madách Színház, after photographs: cream stone, five bays under a high slab with the
name, thin dark columns with spreading heads before a loggia with little balconies, green bronze figures three to a
niche, long cloth banners and dark scalloped canopies over the doors. It stands before the mapped house, whose wall
here is left blank."""
import math, random, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import numpy as np
from stone import jit, quad, P, lathe, save
from classical import wall, O, GLASS

random.seed(57)
CREAM, CREAM2, DARK, VERDI, WARM, IRON = (.74, .70, .61), (.64, .60, .52), (.10, .09, .09), (.20, .42, .35), (.55, .44, .28), (.15, .15, .15)
A, B = np.array((1010.3, -400.5)), np.array((997.6, -417.4))
n = np.array((-.8, .6))
if (B-A) @ np.array((n[1], -n[0])) < 0: A, B = B, A
w = wall(A, B, n, .25); L = w.L; o = O(w)
H = 19.05; m0 = 1.5; p = (L-2*m0)/5


def flat(pts, e, col):
    for i in range(1, len(pts)-1): quad(w(*pts[0], e), w(*pts[i], e), w(*pts[i+1], e), w(*pts[i+1], e), col, o)
def line(a, b, t, e, col):
    a, b = np.array(a, float), np.array(b, float); d = (b-a)/np.linalg.norm(b-a); s = np.array((-d[1], d[0]))*t/2
    flat([tuple(a+s), tuple(b+s), tuple(b-s), tuple(a-s)], e, col)


FONT = {'M': [(0, 0, 0, 1), (0, 1, .5, .45), (.5, .45, 1, 1), (1, 1, 1, 0)], 'A': [(0, 0, .5, 1), (.5, 1, 1, 0), (.22, .4, .78, .4)],
        'D': [(0, 0, 0, 1), (0, 1, .7, .95), (.7, .95, 1, .65), (1, .65, 1, .35), (1, .35, .7, .05), (.7, .05, 0, 0)],
        'C': [(1, .8, .75, 1), (.75, 1, 0, .8), (0, .8, 0, .2), (0, .2, .75, 0), (.75, 0, 1, .2)],
        'S': [(1, .85, .75, 1), (.75, 1, .15, .95), (.15, .95, 0, .72), (0, .72, 1, .3), (1, .3, .85, .05), (.85, .05, .2, 0), (.2, 0, 0, .15)],
        'Z': [(0, 1, 1, 1), (1, 1, 0, 0), (0, 0, 1, 0)], 'I': [(.5, 0, .5, 1)], 'N': [(0, 0, 0, 1), (0, 1, 1, 0), (1, 0, 1, 1)],
        'H': [(0, 0, 0, 1), (1, 0, 1, 1), (0, .5, 1, .5)]}


def sign(text, mid, h0, ht, e):
    step = ht*.92; u = mid-len(text)*step/2
    for ch in text:
        acute = ch in 'ÍÁ'; ch = {'Í': 'I', 'Á': 'A'}.get(ch, ch)
        for x0, y0, x1, y1 in FONT.get(ch, [])+([(.45, 1.12, .75, 1.32)] if acute else []):
            line((u+x0*step*.68, h0+y0*ht), (u+x1*step*.68, h0+y1*ht), .09, e, DARK)
        u += step


w.rect(0, L, -1.5, H, CREAM, 0)
for h in np.arange(5.0, 17.0, .9): w.rect(0, L, h, h+.03, CREAM2, .012)
# the top slab with the name, a step out over the loggia
w.slab(m0-.4, L-m0+.4, 17.2, H, CREAM, 1.0); w.slab(0, L, H-.18, H+.1, CREAM2, .3)
sign('MADÁCH SZÍNHÁZ', L/2, 17.75, .68, 1.02)
for i in range(6):      # thin columns with spreading heads
    u = m0+i*p; u = min(max(u, m0+.25), L-m0-.25)
    c = w(u, 0, .8); lathe((c[0], c[2]), [(.14, 13.5), (.1, 16.4), (.13, 16.75), (.34, 17.1), (.42, 17.22)], 10, IRON)
    w.slab(u-.35, u+.35, 11.4, 13.5, CREAM, .3)
for i in range(5):
    u = m0+(i+.5)*p
    w.rect(u-.95, u+.95, 15.6, 16.8, CREAM2, .03); w.rect(u-.8, u+.8, 15.72, 16.68, CREAM, .05)
    w.rect(u-.7, u+.7, 13.45, 15.2, DARK, .04); w.rect(u-.62, u+.62, 13.45, 15.1, GLASS, .06); w.rect(u-.04, u+.04, 13.45, 15.1, CREAM, .08)
    w.slab(u-1.3, u+1.3, 13.1, 13.42, CREAM, .85)
    for x in np.arange(u-1.2, u+1.25, .2): w.rect(x-.015, x+.015, 13.42, 14.3, IRON, .82)
    w.slab(u-1.3, u+1.3, 14.28, 14.36, IRON, .84)
    # three bronze figures in their niche
    w.rect(u-1.3, u+1.3, 11.35, 13.05, (.35, .30, .24), .03)
    for k, x in enumerate((u-.75, u, u+.75)):
        x += random.uniform(-.08, .08)
        c = w(x, 0, .32); lathe((c[0], c[2]), [(.24, 11.35), (.17, 11.8), (.12, 12.2), (.18, 12.5), (.07, 12.65), (.12, 12.78), (.09, 12.92), (0, 12.96)], 8, VERDI)
        for s in (-1, 1): line((x+s*.13, 12.48), (x+s*random.uniform(.25, .45), random.uniform(11.9, 12.9)), .09, .45, VERDI)
    w.slab(u-1.35, u+1.35, 11.15, 11.35, CREAM2, .45)
    # banners on the first, third and fifth bays, windows with little balconies between
    if i % 2 == 0:
        col = ((.60, .72, .74), (.45, .10, .12), (.60, .72, .74))[i//2]
        w.slab(u-1.25, u+1.25, 5.4, 11.0, col, .2)
        w.rect(u-.95, u+.95, 9.3, 10.5, (.86, .84, .78), .22); w.rect(u-.7, u+.7, 6.0, 8.6, jit((.20, .25, .40), .1), .22)
    else:
        for h0, h1 in ((5.6, 7.8), (8.5, 10.7)):
            w.rect(u-.95, u+.95, h0, h1, WARM, .03); w.rect(u-.82, u+.82, h0+.1, h1-.1, GLASS, .05); w.rect(u-.04, u+.04, h0, h1, WARM, .07)
        w.slab(u-1.15, u+1.15, 5.25, 5.5, CREAM, .5)
        for x in np.arange(u-1.05, u+1.1, .2): w.rect(x-.015, x+.015, 5.5, 6.3, IRON, .48)
        w.slab(u-1.15, u+1.15, 6.28, 6.36, IRON, .5)
    # doors and the scalloped canopy
    w.rect(u-1.2, u+1.2, 0, 3.5, DARK, .05); w.rect(u-1.0, u+1.0, 0, 3.1, GLASS, .08)
    for x in (u-1.0, u, u+1.0): w.slab(x-.05, x+.05, 0, 3.1, WARM, .13)
    ts = np.linspace(-1, 1, 9)
    edge = [(u+t*p/2, 4.75-.55*t*t) for t in ts]
    for (a, ha), (b, hb) in zip(edge, edge[1:]):
        quad(w(a, ha, 1.5), w(b, hb, 1.5), w(b, hb+.35, 0), w(a, ha+.35, 0), DARK, (0, 1, 0))
        quad(w(a, ha-.28, 1.5), w(b, hb-.28, 1.5), w(b, hb, 1.5), w(a, ha, 1.5), WARM, o)
        quad(w(a, ha-.28, 1.5), w(b, hb-.28, 1.5), w(b, hb+.07, 0), w(a, ha+.07, 0), (.3, .24, .16), (0, -1, 0))
for u in (m0*.5, L-m0*.5): w.slab(u-.55, u+.55, 5.4, 11.0, (.08, .14, .30), .18)
for u in (0.0, L): w.slab(max(u-.25, 0), min(u+.25, L), -1.5, H, CREAM, .12)

m = (A+B)/2+n*.25
save('madach', [((m[0]+n[0]*26, m[1]+n[1]*26, 9), (m[0], m[1], 9.5)), ((m[0]+n[0]*9+7, m[1]+n[1]*9+5, 6), (m[0], m[1], 10))], (m[0], m[1]))
