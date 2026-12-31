"""The winged figure on a ship's bow at the piers of Margaret Bridge: x along the bridge, h above the deck, z away
from the bridge. oldbridges.py places one at each end of the river piers."""
import math, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import numpy as np
from stone import TAU, jit, quad, P, box, lathe, save

PALE, SHADE, STONE = (.74, .70, .61), (.63, .59, .51), (.66, .61, .51)


def poly(pts, col, out):
    for i in range(1, len(pts)-1): quad(P(*pts[0]), P(*pts[i]), P(*pts[i+1]), P(*pts[i+1]), col, out)


# the bow: a keel that swells upwards into a deck, its stem rising at the front
levels = [(-4.4, .25, .2), (-3.4, .8, 1.0), (-2.4, 1.25, 1.75), (-1.5, 1.55, 2.3), (-.9, 1.7, 2.55)]
def plan(h, w, L): return [(-w, h, -1.0), (-w*.96, h, L*.35), (-w*.66, h, L*.72), (0, h, L), (w*.66, h, L*.72), (w*.96, h, L*.35), (w, h, -1.0)]
for a, b in zip(levels, levels[1:]):
    A, B = plan(*a), plan(*b)
    for i in range(6):
        m = np.add(A[i], A[i+1])/2
        quad(P(*A[i]), P(*A[i+1]), P(*B[i+1]), P(*B[i]), jit(PALE, .03), (m[0], -.4, m[2]))
poly(plan(*levels[-1]), STONE, (0, 1, 0))
for i, (p, q) in enumerate(zip(plan(-.9, 1.85, 2.75), plan(-.9, 1.85, 2.75)[1:])):      # the rail of the bow
    m = np.add(p, q)/2
    quad(P(p[0], -1.1, p[2]), P(q[0], -1.1, q[2]), P(q[0], -.75, q[2]), P(p[0], -.75, p[2]), SHADE, (m[0], 0, m[2]))
    quad(P(p[0], -.75, p[2]), P(q[0], -.75, q[2]), P(q[0]*.85, -.75, q[2]*.9), P(p[0]*.85, -.75, p[2]*.9), PALE, (0, 1, 0))
lathe((0, 2.7), [(.3, -1.5), (.16, -.8), (.3, -.55), (.18, -.35), (0, -.25)], 8, PALE)      # the stem head
# the figure: a long robe, shoulders, head, one arm raised with a wreath
c = (0, 1.15)
lathe(c, [(.85, -.9), (.62, -.3), (.46, .7), (.40, 1.45), (.34, 1.75), (.46, 2.25), (.50, 2.55), (.20, 2.78), (.15, 2.95)], 12, PALE, jitter=.05)
lathe(c, [(.15, 2.95), (.27, 3.1), (.30, 3.32), (.22, 3.55), (0, 3.66)], 10, PALE)
def limb(a, b, r):
    a, b = np.array(a, float), np.array(b, float); d = b-a; d /= np.linalg.norm(d); u = np.cross(d, (0, 0, 1) if abs(d[2]) < .9 else (1, 0, 0)); u /= np.linalg.norm(u); v = np.cross(d, u)
    for i in range(6):
        t0, t1 = TAU*i/6, TAU*(i+1)/6; e0 = u*math.cos(t0)+v*math.sin(t0); e1 = u*math.cos(t1)+v*math.sin(t1)
        quad(P(*(a+e0*r)), P(*(a+e1*r)), P(*(b+e1*r*.7)), P(*(b+e0*r*.7)), PALE, tuple((e0+e1)/2))
for k in range(11):      # folds of the robe
    f = TAU*k/11; u = np.array((math.cos(f), 0, math.sin(f))); o = np.array((c[0], 0, c[1])); limb(o+u*.8+(0, -.9, 0), o+u*.45+(0, .6+.2*(k % 3), 0), .09)
limb((.45, 2.5, 1.15), (.85, 2.9, 1.5), .15); limb((.85, 2.9, 1.5), (.75, 3.75, 1.85), .12)
limb((-.45, 2.5, 1.15), (-.7, 1.75, 1.35), .15); limb((-.7, 1.75, 1.35), (-.3, 1.55, 1.75), .11)
for i in range(12):
    t0, t1 = TAU*i/12, TAU*(i+1)/12; f = lambda r, t: P(.75+r*math.cos(t), 3.95+r*math.sin(t), 1.9)
    for out in (1, -1): quad(f(.22, t0), f(.38, t0), f(.38, t1), f(.22, t1), SHADE, (0, 0, out))
# the wings: rows of feathers fanning from the shoulders
for s in (-1, 1):
    root = np.array((s*.25, 2.45, .72))
    for i in range(9):
        a = math.radians(78-i*13); L = 2.55-abs(i-1.5)*.17
        tip = root+np.array((s*math.cos(a)*L, math.sin(a)*L, -.35))
        d = (tip-root)/np.linalg.norm(tip-root); n = np.cross(d, (0, 0, 1)); n /= np.linalg.norm(n)
        m = root+(tip-root)*.72; col = PALE if i % 2 else SHADE; e = np.array((0, 0, i*.012))
        pts = [tuple(root+e+n*.07), tuple(m+e+n*.24), tuple(tip+e), tuple(m+e-n*.24), tuple(root+e-n*.07)]
        for out in (1, -1): poly(pts, col, (0, 0, out))

save('margaretfigure', views=[((5, 11, 2), (0, 1, 0)), ((0, 13, 1), (0, 1, 0)), ((13, 3, 4), (0, 1, .5))], centre=(0, 0))
