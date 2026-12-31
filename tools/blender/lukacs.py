"""The garden front of the Lukács Baths, after photographs: ochre yellow, two storeys, the band of marble thanksgiving
plaques, the Mary column on its twisted shaft, a raised pavilion, a small columned porch and a balustrade on top.
It stands before the mapped house, whose wall here is left blank; the open pools behind are the city's."""
import math, random, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import numpy as np
from stone import jit, quad, P, box, lathe, save
from classical import wall, O, GLASS, column, statue

random.seed(57)
OCHRE, DEEP, TRIM, BASE, STONE = (.86, .71, .40), (.76, .61, .33), (.90, .84, .66), (.62, .62, .64), (.66, .63, .57)
FRAME, WOOD = (.82, .81, .76), (.30, .20, .12)
PLAQUES = [(.80, .80, .78), (.55, .59, .66), (.63, .66, .70), (.12, .11, .14), (.72, .72, .72)]
A, B = np.array((-1348.6, -2279.5)), np.array((-1350.0, -2237.1))
n = np.array((1.0, .033)); n /= np.linalg.norm(n)
if (B-A) @ np.array((n[1], -n[0])) < 0: A, B = B, A
w = wall(A, B, n, .25); L = w.L; o = O(w)
H = 10.6

w.rect(0, L, -1.5, H, OCHRE, 0)
w.slab(0, L, -1.5, .85, BASE, .12)
w.slab(0, L, 4.7, 4.92, TRIM, .14)
w.slab(0, L, H-.8, H-.6, TRIM, .1); w.slab(0, L, H-.35, H-.15, TRIM, .3); w.slab(-.1, L+.1, H-.15, H+.08, TRIM, .5)
for u in np.arange(.3, L, .5): w.slab(u-.09, u+.09, H-.6, H-.35, TRIM, .2)


def window(u, sill, h, wd, e=0.0):
    w.slab(u-wd/2-.14, u+wd/2+.14, sill-.12, sill+h+.14, TRIM, e+.09)
    w.rect(u-wd/2, u+wd/2, sill, sill+h, GLASS, e+.11)
    for x in (-wd/6, wd/6): w.rect(u+x-.03, u+x+.03, sill, sill+h, FRAME, e+.13)
    w.rect(u-wd/2, u+wd/2, sill+h*.68, sill+h*.68+.07, FRAME, e+.13)
    w.slab(u-wd/2-.25, u+wd/2+.25, sill-.24, sill-.1, TRIM, e+.2)


def balustrade(u0, u1, h):
    w.slab(u0, u1, h, h+.18, TRIM, .3)
    for u in np.arange(u0+.2, u1-.1, .34): w.slab(u-.07, u+.07, h+.18, h+.82, TRIM, .2)
    w.slab(u0, u1, h+.82, h+.98, TRIM, .32)
    for u in np.arange(u0, u1+.1, max((u1-u0)/max(round((u1-u0)/3.5), 1), .5)): w.slab(u-.2, u+.2, h, h+1.1, TRIM, .34)


def plaques(u0, u1, h0, h1, skip=()):
    h = h0
    while h < h1-.4:
        u = u0+random.uniform(0, .2); ph = random.uniform(.5, .66)
        while u < u1-.7:
            pw = random.uniform(.75, 1.5)
            if u+pw < u1 and not any(u < b and u+pw > a for a, b in skip):
                c = random.choice(PLAQUES); w.slab(u, u+pw, h, h+ph, c, .06)
                ink = (.30, .31, .36) if c[0] > .4 else (.75, .72, .6)
                for k in (.28, .5, .72): w.rect(u+.12, u+pw-random.uniform(.12, .3), h+ph*k, h+ph*k+.035, ink, .075)
            u += pw+random.uniform(.06, .16)
        h += .72


pav0, pav1 = L*.54, L*.74        # the raised pavilion
porch = L-7.5
w.slab(pav0, pav1, .85, H+.9, OCHRE, .45)
w.slab(pav0-.2, pav1+.2, H+.9, H+1.15, TRIM, .9); balustrade(pav0, pav1, H+1.15)
balustrade(0, pav0-.3, H+.08); balustrade(pav1+.3, L, H+.08)
for u in np.arange(1.9, pav0-1.5, 3.6):
    window(u, 1.95, 1.7, 1.0); window(u, 6.2, 1.75, 1.45)
for u in (pav0+2.0, pav1-2.0): window(u, 6.4, 2.0, 1.5, .45)
window((pav0+pav1)/2, 1.9, 1.9, 1.2, .45)
c = (pav0+pav1)/2
for s in (-1, 1):       # the scrolls over its door window
    for t in range(9):
        a = s*(.2+t*.13); h = 4.15+.28*math.sin(t*math.pi/8)
        w.slab(c+min(a, a+s*.15), c+max(a, a+s*.15), h, h+.1, TRIM, .52)
for u in (pav1+2.0, pav1+4.6):      # the arched pairs beside the porch
    if u < porch-.7:
        for s in (-.55, .55):
            window(u+s, 6.0, 1.5, .75)
            for i in range(8):
                a, b = math.pi*i/8, math.pi*(i+1)/8
                q = lambda r, t: w(u+s+r*math.cos(t), 7.5+r*math.sin(t), .12)
                quad(q(0, a), q(.38, a), q(.38, b), q(0, b), GLASS, o)
                quad(q(.38, a), q(.55, a), q(.55, b), q(.38, b), TRIM, o)
colu = pav0-1.3      # where the Mary column stands
plaques(1.0, pav0-.3, 2.0, 4.5, skip=[(u-.8, u+.8) for u in np.arange(1.9, pav0-1.5, 3.6)]+[(colu-.6, colu+.6)])
plaques(pav1+.3, porch-.3, 2.0, 4.4)
e0 = .45
for u0, u1 in ((pav0+.3, c-.9), (c+.9, pav1-.3)):
    h = 2.0
    while h < 3.8:
        u = u0
        while u < u1-.7:
            pw = min(random.uniform(.8, 1.4), u1-u); col = random.choice(PLAQUES); w.slab(u, u+pw, h, h+.6, col, e0+.06)
            u += pw+.1
        h += .72

# the porch with its columns
w.rect(porch, L-.4, .85, 4.3, DEEP, .02)
window(porch+2.0, 1.2, 2.3, 1.3); window(porch+5.0, 1.2, 2.3, 1.3)
for u in (porch+.2, porch+2.4, porch+4.6, porch+6.8): column(w, u, .2, 4.15, .24, 1.35, STONE)
w.slab(porch-.2, L-.2, 4.15, 4.75, TRIM, 1.75)
w.slab(porch-.2, L-.2, -1.0, .2, BASE, 1.8)
for u in (porch+1.6, porch+4.6):
    window(u, 6.2, 1.75, 1.3)

# the Mary column: a base, the twisted shaft, a capital and the figure
e = 1.4
p = w(colu, 0, e); p = (p[0], p[2])
box(p, w.d, -.5, .9, 1.1, 1.1, STONE); box(p, w.d, .9, 1.15, .85, .85, TRIM)
for k in range(44):
    h = 1.15+k*.1; a = k*.55
    lathe((p[0]+.05*math.cos(a), p[1]+.05*math.sin(a)), [(.17, h), (.17, h+.1)], 9, STONE, cap=False)
lathe(p, [(.2, 5.55), (.38, 5.9), (.42, 6.05), (0, 6.1)], 10, TRIM)
statue(p, 6.05, .72, (.70, .68, .62))
for a in range(8):
    t = math.tau*a/8; box((p[0]+.3*math.cos(t), p[1]+.3*math.sin(t)), w.d, 7.6, 7.66, .06, .06, (.62, .50, .16))

m = (A+B)/2+n*.25
save('lukacs', [((m[0]+n[0]*30, m[1]+n[1]*30, 8), (m[0], m[1], 5)), ((m[0]+n[0]*11, m[1]+n[1]*11-7, 3), (m[0]+n[0], m[1]+n[1]+3, 4))], (m[0], m[1]))
