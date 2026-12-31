"""The main building (K) of the Technical University: blender -b --factory-startup -P tools/blender/bme.py [-- preview_folder]
Ground is 0, the outline and the six courtyards are the mapped ones (bme_parts.json), heights are read off photographs from across the Danube."""
import json, math, sys
from pathlib import Path
import numpy as np
sys.path.insert(0, str(Path(__file__).parent)); sys.dont_write_bytecode = True
import stone
stone.STONE, stone.TRIM, stone.SHADE = (.66, .63, .56), (.76, .73, .65), (.50, .47, .41)
from house import *

PARTS.update(json.loads((Path(__file__).parent/'bme_parts.json').read_text()))
WALL['k'], RISE['k'] = 23.0, 5.5
BRICK, ASH, TRIMC, DIM = (.41, .27, .22), (.68, .65, .58), (.77, .74, .66), (.52, .49, .43)
ROOFC, ROOFC2, PAT, IRON = (.27, .16, .17), (.23, .135, .15), (.70, .68, .62), (.09, .10, .11)
X = lambda o: (float(o[0]), 0., float(o[1]))


def band(f, u0, u1, y, h, e, col, th=.3): beam(f(u0, y, e), f(u1, y, e), h, th, col)
def rect(f, o, u, y, w, h, trim=TRIMC):
    sq4(f(u-w/2, y, .06), f(u+w/2, y, .06), f(u+w/2, y+h, .06), f(u-w/2, y+h, .06), stone.GLASS)
    for s in (-1, 1): beam(f(u+s*(w/2+.1), y, .12), f(u+s*(w/2+.1), y+h, .12), .22, .2, trim, X(o))
    beam(f(u, y, .1), f(u, y+h, .1), .09, .06, trim, X(o)); band(f, u-w/2, u+w/2, y+h*.7, .09, .1, trim, .06)
    band(f, u-w/2-.3, u+w/2+.3, y-.12, .22, .18, trim, .4); band(f, u-w/2-.3, u+w/2+.3, y+h+.18, .3, .16, trim, .35)


def bays(a, d, o, L, H, pil=True, step=3.9):      # the brick fronts: rusticated stone ground storey, two tiers of arched windows tied by stone piers, a small top storey
    f = frame(a, d, o); k = max(int(round(L/step)), 1); s = L/k
    band(f, 0, L, 2.9, 5.8, .06, ASH, .1)
    for y in (1.2, 2.2, 3.2, 4.2, 5.2): band(f, 0, L, y, .09, .13, DIM, .05)
    band(f, -.1, L+.1, .45, .9, .2, DIM, .4); band(f, -.15, L+.15, 6.1, .45, .24, TRIMC, .5); band(f, -.1, L+.1, H-4.1, .35, .2, TRIMC, .4)
    for j in range(k):
        u = s*(j+.5); w = min(s*.46, 1.7)
        arched(f, o, u, 1.5, w, 3.3, False, tracery=False); rect(f, o, u, 7.6, w, 3.0); arched(f, o, u, 12.2, w, 4.4, False, tracery=False); beam(f(u, 12.2, .14), f(u, 16.5, .14), .09, .1, TRIMC, X(o))
        for v in (-.38*w, .38*w): rect(f, o, u+v*1.05, H-3.2, w*.36, 1.7)
        band(f, u-w/2-.2, u+w/2+.2, 11.3, .7, .08, ASH, .1)
    if pil:
        for j in range(k+1):
            u = min(max(s*j, .35), L-.35)
            beam(f(u, 6.3, .16), f(u, H-4.3, .16), .55, .3, ASH, X(o)); beam(f(u, H-5., .24), f(u, H-4.3, .24), .85, .44, TRIMC, X(o)); beam(f(u, H-4., .2), f(u, H-.4, .2), .4, .3, ASH, X(o))


def cornice_(f, L, y, size=1.):
    band(f, -.3, L+.3, y-.15*size, .36*size, .3*size, TRIMC, .7*size); band(f, -.15, L+.15, y-.5*size, .34*size, .14*size, DIM, .35*size)
    for i in range(int(L/.9)): u = L*(i+.5)/int(L/.9); beam(f(u, y-.95*size, .14), f(u, y-.65*size, .14), .3, .3, TRIMC, (1, 0, 0))


H = WALL['k']; R_ = rings('k')
O0 = A((94.2, 1814.)); D = A((.613, .790)); N = A((.790, -.613)); FR = frame(O0, D, N)      # the river front: u south-east, e towards the Danube
def ue(p): return float(np.dot(p-O0, D)), float(np.dot(p-O0, N))
for i, ring in enumerate(R_):
    for a, d, o, L in sides([ring], .05):
        b = a+d*L; f = frame(a, d, o)
        seg_wall(a, b, -3., H, o, BRICK, 2.2 if i == 0 else 4.5, .6 if i == 0 else 1.2)
        if L < 2.: continue
        um, em = ue(a+d*L/2)
        if i == 0 and -86 < um < -24 and em > 6: continue      # the stone pavilion stands in front of this
        if i == 0: bays(a, d, o, L, H); cornice_(f, L, H)
        else:      # courtyards: plain
            band(f, -.1, L+.1, H-.2, .35, .15, TRIMC, .4)
            for j in range(int(L/4.)):
                u = L*(j+.5)/int(L/4.)
                for y in (12.8, 17.4): rect(f, o, u, y, 1.5, 2.8)
roof('k', ROOFC, ROOFC2); chimneys('k', 11.)


def block(u0, u1, e0, e1, y0, y1, col, course=.6, size=1.8):      # four walls of a box on the river front's axes; gives its sides as (frame, way out, length)
    out = []
    for p, q, o in (((u0, e1), (u1, e1), N), ((u1, e1), (u1, e0), D), ((u1, e0), (u0, e0), -N), ((u0, e0), (u0, e1), -D)):
        a, b = (A(FR(c[0], 0, c[1])[0::2]) for c in (p, q)); L = float(np.linalg.norm(b-a)); d = (b-a)/L
        seg_wall(a, b, y0, y1, o, col, size, course); out.append((frame(a, d, o), o, L))
    return out


def hip(u0, u1, e0, e1, y, rise, tu, te, pattern=True, over=.5):      # a hipped roof with a flat or ridged top (tu, te: half sizes of the top), courses of tiles and a diamond pattern
    cu, ce = (u0+u1)/2, (e0+e1)/2; hu, he = (u1-u0)/2+over, (e1-e0)/2+over
    def P_(t, i): su, se = ((-1, 1), (1, 1), (1, -1), (-1, -1))[i % 4]; return FR(cu+su*(hu+(tu-hu)*t), y+rise*t, ce+se*(he+(te-he)*t))
    n = max(int(rise/.55), 2)
    for i in range(4):
        for k in range(n): sq4(P_(k/n, i), P_(k/n, i+1), P_((k+1)/n, i+1), P_((k+1)/n, i), jit(ROOFC if k % 2 else ROOFC2, .015))
        beam(P_(0, i), P_(1, i), .35, .25, PAT)
        if pattern:      # light tiles laid as two rows of diamonds
            a, b, c, dd = (np.array(P_(t, j)) for t, j in ((0, i), (0, i+1), (1, i+1), (1, i)))
            at = lambda s, t: (a+(b-a)*s)*(1-t)+(dd+(c-dd)*s)*t
            nr = np.cross(b-a, dd-a); nr /= np.linalg.norm(nr)
            if np.dot(nr, at(.5, .5)-np.array(FR(cu, y, ce))) < 0: nr = -nr
            m = max(int(np.linalg.norm(b-a)/2.6), 2)
            for t, shift in ((.24, 0.), (.52, .5)):
                for j in range(m):
                    s = (j+.3+shift*.6)/m; w, h = .26/m, .09
                    Q = [at(s-w, t)+nr*.07, at(s, t-h)+nr*.07, at(s+w, t)+nr*.07, at(s, t+h)+nr*.07]
                    for p, q in zip(Q, Q[1:]+Q[:1]): beam(p, q, .18, .08, PAT, nr)
    T_ = [P_(1, i) for i in range(4)]; sq4(*T_, ROOFC2)
    for p, q in zip(T_, T_[1:]+T_[:1]): beam(p, q, .4, .3, PAT)


def finial(u, y, e, h=2.6):
    x, _, z = FR(u, 0, e); drum(x, z, y, .45, .35, .8, TRIMC, 8); drum(x, z, y+.8, .55, .55, .2, DIM, 8); dome(x, z, y+1., .4, .5, ROOFC2, 10); spike(x, z, y+1.4, h*.6)


# the four end pavilions, a storey higher, with patterned pyramid roofs
def pavilion(u0, u1, e0, e1):
    for f, o, L in block(u0, u1, e0, e1, -3., 26.5, BRICK):
        bays(A(f(0, 0, 0)[0::2]), (A(f(L, 0, 0)[0::2])-A(f(0, 0, 0)[0::2]))/L, o, L, 26.5, True, 3.6); cornice_(f, L, 26.5, 1.2); cornice_(f, L, H-.3, .8)
    hip(u0, u1, e0, e1, 26.5, 9., 1.6, 1.6)
    cu, ce = (u0+u1)/2, (e0+e1)/2
    for s in (-1, 1): finial(cu+s*1.6, 35.5, ce, 2.4)
    for u, e in ((u0, e0), (u0, e1), (u1, e0), (u1, e1)): finial(u, 26.6, e, 1.6)


pts = [ue(p) for p in R_[0]]
for (u0, u1) in ((-156., -138.), (27., 45.)):
    pavilion(u0, u1, .5, 18.2)
    back = [e for u, e in pts if u0-4 < u < u1+4 and e < -60]
    if back: pavilion(u0, u1, min(back)-.6, min(back)+17.)

# ---------------------------------------------------------------- the stone pavilion of the great hall
def towers(u0, u1):
    for f, o, L in block(u0, u1, 1.5, 14.6, -3., 29.5, ASH, .55, 1.4):
        band(f, -.2, L+.2, .5, 1., .2, DIM, .45)
        for y in (2.3, 3.4, 4.5): band(f, 0, L, y, .1, .05, DIM, .06)
        band(f, -.2, L+.2, 7.0, .5, .3, TRIMC, .6); cornice_(f, L, 25.0, 1.); cornice_(f, L, 29.5, 1.4)
        k = 3
        for j in range(k):
            u = L/2+(j-1)*2.5
            rect(f, o, u, 2.0, 1.3, 3.6); rect(f, o, u, 9.4, 1.3, 3.3); roman(f, o, u, 15.0, 1.4, 4.2); rect(f, o, u, 21.2, 1.2, 2.4)
        for u in (.55, L-.55): beam(f(u, 7.3, .22), f(u, 24., .22), .9, .4, TRIMC, X(o))
        band(f, 1.2, L-1.2, 27.2, 1.6, .1, TRIMC, .14)      # the carved frieze
        for i in range(int((L-3)/.8)): beam(f(1.8+i*.8, 26.6, .2), f(1.8+i*.8, 27.8, .2), .28, .12, DIM, X(o))
    for f, o, L in block(u0+1., u1-1., 2.5, 13.6, 29.5, 33.5, ASH, .5, 1.2):      # the little gallery under the roof
        cornice_(f, L, 33.5, .9)
        for i in range(5): roman(f, o, L*(i+.5)/5, 30.4, .9, 2.3)
    hip(u0+1., u1-1., 2.5, 13.6, 33.5, 12.5, .12, .12)
    cu = (u0+u1)/2; finial(cu, 45.6, 8.05, 4.2)
    for u in (u0, u1):
        for e in (1.5, 14.6): finial(u, 29.6, e, 2.0)


for f, o, L in block(-73., -37., -3., 13.2, -3., 28., ASH, .55, 1.5):
    if np.dot(o, N) < .9: cornice_(f, L, 28., 1.2)
towers(-84.6, -73.); towers(-37., -25.4)
f = frame(A(FR(-73., 0, 13.2)[0::2]), D, N); L = 36.; s = L/5
band(f, 0, L, .5, 1., .25, DIM, .5)
for y in (1.6, 2.6, 3.6, 4.6, 5.6): band(f, 0, L, y, .12, .06, DIM, .08)
for j in (1, 2, 3): roman(f, N, s*(j+.5), .9, 4.4, 5.4)      # the three doors
for j in (0, 4):
    for u in (-1.2, 1.2): rect(f, N, s*(j+.5)+u, 2.2, 1.2, 3.0)
for y in (7.4, 7.9): band(f, -.2, L+.2, y, .45, .8, TRIMC, 1.6)
for j in range(46): u = L*(j+.5)/46; beam(f(u, 8.1, 1.45), f(u, 9.1, 1.45), .24, .24, TRIMC, (1, 0, 0))
band(f, -.2, L+.2, 9.25, .28, 1.45, TRIMC, .45)
for j in range(5):
    u = s*(j+.5); roman(f, N, u, 9.6, 4.0, 12.6)
    for y in (13.4, 17.2): band(f, u-2., u+2., y, .18, .12, TRIMC, .08)
    for v in (-1.0, 1.0): beam(f(u+v, 9.6, .12), f(u+v, 20.2, .12), .14, .08, TRIMC, X(N))
for j in range(6):      # six giant columns, in pairs with the piers behind
    u = min(max(s*j, .75), L-.75); x, _, z = f(u, 0, 1.0)
    drum(x, z, 9.4, 1.0, 1.0, .5, TRIMC, 14); drum(x, z, 9.9, .78, .68, 11.6, TRIMC, 16); drum(x, z, 21.5, .72, 1.05, 1.1, DIM, 14); box((x, z), D, 22.6, 23.0, 2.2, 2.2, TRIMC)
    beam(f(u, 9.4, .1), f(u, 23., .1), 1.3, .3, ASH, X(N))
band(f, -.4, L+.4, 23.7, 1.4, .9, ASH, 1.9); band(f, -.5, L+.5, 24.6, .4, 1.2, TRIMC, 2.6)
cornice_(f, L, 28., 1.4)
for i in range(30): beam(f(2.+i*1.1, 25.7, .2), f(2.+i*1.1, 26.7, .2), .45, .1, DIM, X(N))
band(f, -.2, L+.2, 29.7, .3, .1, TRIMC, .5)
for j in range(40): u = L*(j+.5)/40; beam(f(u, 28., .1), f(u, 29.6, .1), .3, .3, TRIMC, (1, 0, 0))
for j in range(6):
    u = -73.+min(max(s*j, .5), L-.5); finial(u, 29.8, 13.3, 1.2)
hip(-73.5, -36.5, -5., 12.5, 28.6, 12.4, 13., .25, True, .2)
for s_ in (-1, 1): finial(-55.+s_*13., 40.8, 3.75, 3.0)
for j in (-1, 0, 1):      # the dormers on the river slope
    box(A(FR(-55.+j*6.5, 0, 9.4)[0::2]), D, 32.2, 33.9, 3.0, 2.2, (.62, .66, .68), IRON)

# the courtyards' glass roofs
for ring in R_[1:]:
    c = sum(ring)/len(ring); y = 10.5
    for a, b in zip(ring, ring[1:]+ring[:1]):
        sq((a[0], y, a[1]), (b[0], y, b[1]), (c[0], y+2.2, c[1]), (.36, .46, .52)); sq((b[0], y, b[1]), (a[0], y, a[1]), (c[0], y+2.2, c[1]), (.36, .46, .52))
        beam((a[0], y, a[1]), (c[0], y+2.25, c[1]), .25, .2, TRIMC)

mid = A(FR(-55., 0, 0)[0::2]); at = lambda u, e, h: (*FR(u, 0, e)[0::2], h)
save('bme', [(at(-55, 190, 30), at(-55, 0, 20)), (at(-20, 70, 22), at(-60, 8, 22)), (at(40, 150, 140), at(-60, -30, 8))], tuple(mid))
