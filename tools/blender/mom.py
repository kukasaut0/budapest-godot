"""The MOM culture house (1951), after two photographs: a round drum of rough brown stone, tall piers joined by arches under
a deep parapet, ranks of small-paned windows, ring balconies with iron rails; behind it a plain cream limestone wing with
narrow upright windows."""
import sys, math
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import numpy as np
from stone import save, quad, box, lathe, jit, P
import classical
classical.STONE, classical.SHADE = (.80, .76, .68), (.66, .62, .55)
from classical import wall

ROUGH, DARK, CREAM = (.50, .41, .34), (.34, .27, .23), (.80, .76, .68)
GLASS, FRAME, BAND, IRON = (.11, .14, .17), (.24, .14, .10), (.72, .47, .28), (.12, .11, .10)
C, R, N = (-2737.5, 802.5), 9.3, 16


def at(t, r, h): return P(C[0]+r*math.cos(t), h, C[1]+r*math.sin(t))
def out(t): return (math.cos(t), 0, math.sin(t))


def arc(t0, t1, r, h0, h1, col, n=6):
    for k in range(n):
        a, b = t0+(t1-t0)*k/n, t0+(t1-t0)*(k+1)/n
        quad(at(a, r, h0), at(b, r, h0), at(b, r, h1), at(a, r, h1), col, out((a+b)/2))


step = 2*math.pi/N
for i in range(N):
    t0, t1 = i*step, (i+1)*step; tm = (t0+t1)/2
    d = (-math.sin(t0), math.cos(t0))
    for k, h in enumerate(np.arange(0, 11.8, .59)):       # the pier, block by block
        box((C[0]+(R-.45)*math.cos(t0), C[1]+(R-.45)*math.sin(t0)), d, h, min(h+.58, 11.8), .95, 1.25, jit(ROUGH, .07))
    arc(t0, t1, R-1.0, -1.5, 11.8, GLASS)
    for f in (.25, .5, .75): arc(t0+step*f-.004, t0+step*f+.004, R-.94, 0, 11.6, FRAME, 1)
    for h in (1.1, 2.9, 6.0, 7.2, 8.4, 10.4): arc(t0, t1, R-.93, h, h+.09, FRAME)
    for h0 in (3.9, 8.9):                                  # the ring balconies
        arc(t0, t1, R-.25, h0, h0+.65, BAND); arc(t0, t1, R-.9, h0+.65, h0+.66, BAND)
    arc(t0, t1, R-.3, 5.55, 5.63, IRON)
    for k in range(12):
        a = t0+step*(k+.5)/12; arc(a-.0025, a+.0025, R-.3, 4.55, 5.6, IRON, 1)
    for k in range(10):                                    # the arch joining the piers
        a, b = t0+step*k/10, t0+step*(k+1)/10
        f = lambda s: 10.3+1.35*math.sqrt(max(0., 1-(2*s-1)**2))
        quad(at(a, R+.05, f(k/10)), at(b, R+.05, f((k+1)/10)), at(b, R+.05, 11.85), at(a, R+.05, 11.85), jit(ROUGH, .05), out((a+b)/2))
    for k, h in enumerate(np.arange(11.85, 14.2, .59)):    # the parapet
        for j in range(3):
            a = t0+step*(j+(k % 2)*.5)/3
            arc(a, a+step/3-.006, R+.1, h+.02, min(h+.59, 14.2), jit(ROUGH, .08), 2)
    arc(t0, t1, R+.02, 11.8, 14.2, DARK)
lathe(C, [(R+.3, 14.2), (R+.3, 14.45), (R-.5, 14.45), (R-.5, 13.8), (0, 13.8)], 64, DARK)
for k in range(3): lathe(C, [(R+2.6-k*.45, k*.16-.05), (R+2.6-k*.45, (k+1)*.16), (R-1.0, (k+1)*.16)], 64, (.66, .64, .60))

PTS = [(-2737, 811), (-2737, 817), (-2734, 817), (-2741, 853), (-2749, 855), (-2756, 854), (-2762, 849), (-2761, 842),
       (-2753, 805), (-2785, 799), (-2783, 786), (-2751, 793), (-2752, 796), (-2745, 797)]
AREA = sum(a[0]*b[1]-b[0]*a[1] for a, b in zip(PTS, PTS[1:]+PTS[:1]))
TOP = 11.6
for a, b in list(zip(PTS, PTS[1:]+PTS[:1]))[:-1]:
    a, b = np.array(a, float), np.array(b, float); d = (b-a)/np.linalg.norm(b-a)
    o = np.array((d[1], -d[0])) if AREA > 0 else np.array((-d[1], d[0]))
    w = wall(a-d*.3, b+d*.3, tuple(o), .4); L = w.L
    w.rect(0, L, -2.5, TOP, CREAM, 0); w.slab(0, L, 0, .7, ROUGH, .14); w.slab(-.1, L+.1, TOP-.25, TOP+.1, CREAM, .3)
    n = int(L//5.5)
    for i in range(n):
        u = (i+.5)*L/n
        for k in (-1, 0, 1):
            for h0, h1 in ((1.4, 4.2), (6.0, 9.4)):
                w.rect(u+k*.95-.26, u+k*.95+.26, h0, h1, GLASS, .03); w.slab(u+k*.95-.34, u+k*.95+.34, h0-.14, h0, CREAM, .16)
                w.slab(u+k*.95-.26, u+k*.95+.26, (h0+h1)/2, (h0+h1)/2+.06, FRAME, .07)

save('mom', [((-2705, 770, 14), (-2740, 805, 8)), ((-2680, 750, 50), (-2750, 825, 4)), ((-2800, 870, 35), (-2750, 820, 6))], centre=(-2748, 820))
