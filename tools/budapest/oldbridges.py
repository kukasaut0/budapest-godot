"""Chain, Liberty, Margaret and Petőfi bridges. Called by build_data.py for each deck of the inner city; Elisabeth Bridge is in elisabeth.py.
Mapped: decks, the towers of the Chain and Liberty bridges, the height of the Chain Bridge's towers (36.35 m). Published: Petőfi's spans
112 + 154 + 112 m. From memory, not checked: Margaret's six spans of about 88, 83 and 74 m from the middle. The Liberty Bridge is measured on a photograph.
Margaret's ribs, lattice, piers and monument follow Wikimedia Commons photographs by eye (assets/budapest/margaret_credits.txt); its sizes and the
count of six ribs are guessed. Guessed: all other shapes."""
import math
from pathlib import Path
import numpy as np, shapely
from shapely.geometry import LineString, Polygon, box
TOWERS = dict(chain=[(-950.5, -136.5), (-756.5, -192.5)], liberty=[(-76.5, 1364.), (62.5, 1257.5)])
STONE, LIGHT, CHAIN, GREEN, GOLD, GREY = (.66, .61, .51), (.74, .70, .61), (.47, .52, .55), (.215, .40, .285), (.76, .60, .22), (.42, .48, .47)
KINDS = ('chain', 'liberty', 'margaret', 'petofi')


class Span:
    def __init__(s, d, g):
        s.d, s.g, s.sink, s.a = d, g, g['props'], d['a']; s.ax = (d['b']-d['a'])/d['L']; s.n = np.array([-s.ax[1], s.ax[0]]); s.up = (s.n[0], 0, s.n[1]); s.poly = d['poly']; s.line = lambda v: 0.
    def at(s, v, o, y): q = s.a+s.ax*v+s.n*(o+s.line(v)); return np.array([q[0], y, q[1]])
    def y(s, v): return s.g['deck_y'](s.d, *(s.a+s.ax*v+s.n*s.line(v)))
    def bar(s, A, B, w, h, col, up=None): s.g['beam'](s.at(*A), s.at(*B), w, h, col, up or (0, 1, 0))
    def block(s, v0, v1, o0, o1, y0, y1, col): s.g['beam'](s.at((v0+v1)/2, (o0+o1)/2, y0), s.at((v0+v1)/2, (o0+o1)/2, y1), v1-v0, o1-o0, col, s.up)
    def quad(s, *q, col): q = [tuple(s.at(*p)) for p in q]; s.sink.quad(*q, col); s.sink.quad(q[0], q[3], q[2], q[1], col)
    def round(s, v, o, y0, y1, r, col, r1=None, n=14):
        r1 = r if r1 is None else r1
        for k in range(n): a, b = 2*math.pi*k/n, 2*math.pi*(k+1)/n; s.quad((v+r*math.cos(a), o+r*math.sin(a), y0), (v+r*math.cos(b), o+r*math.sin(b), y0), (v+r1*math.cos(b), o+r1*math.sin(b), y1), (v+r1*math.cos(a), o+r1*math.sin(a), y1), col=col)
    def cut(s, v):
        """the deck across at v: [(from, to)] sideways"""
        q = s.a+s.ax*v; o = LineString([q-s.n*400, q+s.n*400]).intersection(s.poly); o = [np.array(p.coords)@s.n-q@s.n for p in getattr(o, 'geoms', [o]) if p.geom_type == 'LineString' and p.length > 1]; return sorted((float(c.min()), float(c.max())) for c in o)
    def pier(s, v, half, thick, top, col=STONE):
        """rounded at both ends, with a base and a cap"""
        for y0, y1, e, c in ((-5, 2.2, .7, STONE), (2.2, top-.8, 0, col), (top-.8, top, .5, LIGHT)):
            r = thick/2+e; s.block(v-r, v+r, -half, half, y0, y1, c); s.quad((v-r, -half, y1), (v+r, -half, y1), (v+r, half, y1), (v-r, half, y1), col=c)
            for sd in (-1, 1): s.round(v, sd*half, y0, y1, r, c); s.round(v, sd*half, y1, y1+(.9 if y1 == top else .25), r, c, .05)


def edge(d, beam, xa, za, xb, zb, ya, yb):
    """the Chain Bridge's outer edge, after photographs: a lattice railing on a stepped steel beam. False over the stone ends, which keep their parapet"""
    if d['kind'] == 'liberty': return rail(d, beam, xa, za, xb, zb, ya, yb)
    if d['kind'] == 'margaret': return parapet(beam, xa, za, xb, zb, ya, yb)
    ax = (d['b']-d['a'])/d['L']; T = sorted(float((np.array(p)-d['a'])@ax) for p in TOWERS['chain']); v = float((np.array(((xa+xb)/2, (za+zb)/2))-d['a'])@ax)
    if not max(T[0]-88.7, 4) < v < min(T[1]+88.7, d['L']-4): return False
    p, q = np.array((xa, ya, za)), np.array((xb, yb, zb)); L = float(np.linalg.norm(q-p))
    if L < .05: return True
    up = lambda h: (0, h, 0); DARK = tuple(c*.62 for c in CHAIN)
    beam(p+up(-.12), q+up(-.12), .5, .16, CHAIN); beam(p+up(-.36), q+up(-.36), .36, .34, CHAIN); beam(p+up(-.68), q+up(-.68), .22, .34, DARK)
    beam(p+up(1.08), q+up(1.08), .16, .1, CHAIN); beam(p+up(.12), q+up(.12), .1, .1, CHAIN); beam(p+up(.88), q+up(.88), .06, .06, CHAIN)
    n = max(round(L/1.15), 1)
    for i in range(n):
        a, b = p+(q-p)*i/n, p+(q-p)*(i+1)/n; beam(a, a+up(1.08), .12, .12, CHAIN)
        if L/n > .5: beam(a+up(.14), b+up(.88), .05, .07, CHAIN); beam(a+up(.88), b+up(.14), .05, .07, CHAIN)
    return True


def chain(s):
    T = [float((np.array(p)-s.a)@s.ax) for p in TOWERS['chain']]; c = s.cut(sum(T)/2)[0]; half = (c[1]-c[0])/2; mid = (c[0]+c[1])/2; s.line = lambda v: mid; s.d['tw'], s.d['hw'], s.d['own'] = T, half, True; W, D, O = 9.6, 4.9, 5.0
    S = float(np.mean([18.4*(max(36.35, s.y(t)+22)-s.y(t))/29.0 for t in T]))      # where the chains meet the towers, scaled like them
    for t in T:
        y = s.y(t); top = max(36.35, y+22); H = top-y; s.pier(t, half+2.5, 9., y-1.9); k = H/29.0      # the tower body is modelled in Blender (tools/blender/chainbridge.py), 29 m above the deck
        with np.load(Path(__file__).parent/'models/chainbridge.npz') as m:
            v, f, col = m['v'].astype(float), m['f'], m['c']/255.
        V = [tuple(s.at(t+x, z, y+(h*k if h > 0 else h))) for x, h, z in v]
        for (a, b, c), cl in zip(f, col): s.sink.tri(V[a], V[b], V[c], tuple(cl))
    # two chains above each other on each side, made of links with pins, and rods between them and the deck
    L = s.d['L']; e0, e1 = max(T[0]-88.7, 4), min(T[1]+88.7, L-4); link = 3.6
    def height(v):
        if v < T[0]: f = (v-e0)/(T[0]-e0); return s.y(e0)+.6+(s.y(T[0])+S-s.y(e0)-.6)*f**1.45
        if v > T[1]: f = (e1-v)/(e1-T[1]); return s.y(e1)+.6+(s.y(T[1])+S-s.y(e1)-.6)*f**1.45
        f = (v-T[0])/(T[1]-T[0]); return s.y(T[0])*(1-f)+s.y(T[1])*f+S-(S-2.2+(s.y((T[0]+T[1])/2)-(s.y(T[0])+s.y(T[1]))/2)*-1)*4*f*(1-f)
    P = np.linspace(e0, e1, int((e1-e0)/link)+1)
    s.g['LIGHTS'] += [(*s.at(v, sd*(O+.3), height(v)+1.75), .55, 1.15, .10) for sd in (-1, 1) for v in np.linspace(e0, e1, 590)]      # the string of lights along the chains: 1,180 lamps, white since 2023 (bkk.hu 2023-07)
    def pin(v, o, y, r, half, n=10):      # a round bolt across the chain, with its nuts
        for k in range(n):
            a, b = 2*math.pi*k/n, 2*math.pi*(k+1)/n; A, B = (v+r*math.cos(a), y+r*math.sin(a)), (v+r*math.cos(b), y+r*math.sin(b))
            s.quad((A[0], o-half, A[1]), (B[0], o-half, B[1]), (B[0], o+half, B[1]), (A[0], o+half, A[1]), col=CHAIN)
            for e in (-half, half): s.quad((v, o+e, y), (v, o+e, y), (A[0], o+e, A[1]), (B[0], o+e, B[1]), col=CHAIN)
    for sd in (-1, 1):
        for up, shift in ((0, .5), (1.45, 0)):      # wide flat links; the joints of the two chains are staggered
            J = [e0]+[a+link*shift for a in P if e0 < a+link*shift < e1]+[e1]
            for a, b in zip(J, J[1:]): s.bar((a, sd*O, height(a)+up), (b, sd*O, height(b)+up), .8, .46, CHAIN)
            for a in J[1:-1]:
                if any(abs(a-t) < D+.3 for t in T): continue
                pin(a, sd*O, height(a)+up, .4, .46); pin(a, sd*O, height(a)+up, .2, .62, 6)
                if height(a)-s.y(a) > 1.4:
                    for w in (-.34, .34): s.bar((a, sd*O+w, s.y(a)), (a, sd*O+w, height(a)+up), .07, .1, CHAIN)
        q = np.arange(e0, e1, 2.4)      # the lattice girder between road and footway
        for a, b in zip(q, q[1:]):
            if any(a < t+D and b > t-D for t in T): continue
            ya, yb = s.y(a), s.y(b); o = sd*4.4
            for h in (.15, 1.5): s.bar((a, o, ya+h), (b, o, yb+h), .16, .14, CHAIN)
            s.bar((a, o, ya+.15), (b, o, yb+1.5), .05, .07, CHAIN); s.bar((a, o, ya+1.5), (b, o, yb+.15), .05, .07, CHAIN)
        V = np.linspace(e0, e1, 80); DARK = tuple(c*.55 for c in CHAIN)
        for a, b in zip(V, V[1:]):
            if any(a < t+D and b > t-D for t in T): continue
            for o in (O-.6, half-2.2): s.bar((a, sd*o, s.y(a)-1.75), (b, sd*o, s.y(b)-1.75), .3, 1.9, DARK); s.bar((a, sd*o, s.y(a)-2.7), (b, sd*o, s.y(b)-2.7), .6, .12, CHAIN)      # plate girders set back under the deck
            s.quad((a, 0, s.y(a)-.8), (b, 0, s.y(b)-.8), (b, sd*(half-.1), s.y(b)-.8), (a, sd*(half-.1), s.y(a)-.8), col=DARK)
        for v in np.arange(e0+1, e1, 2.4):
            if any(abs(v-t) < D+1 for t in T): continue
            s.bar((v, sd*(half-2.2), s.y(v)-2.2), (v, sd*(half-.1), s.y(v)-.75), .12, .3, CHAIN); s.bar((v, 0, s.y(v)-1.5), (v, sd*(half-2.2), s.y(v)-1.5), .15, .9, DARK)      # brackets and cross beams


# the Liberty Bridge, measured on a photograph with a solved camera (scale: the published 175 m between the piers): metres from a tower -> height of the upper chord over the deck, on the bank's side and in the middle
BANK, MIDDLE = [(0, 16.4), (4, 15.5), (10.4, 13.4), (17.4, 10.9), (25.8, 8.5), (32.8, 6.9), (39.8, 5.5), (46.8, 4.5), (53, 3.6), (62, 2.3), (78.1, .7)], [(0, 16.4), (4, 15.6), (14, 12.3), (26, 8.7), (42, 6.0), (63, 3.7), (87.5, 2.9)]
KNOTS = dict(bank=[0, 8.5, 17, 25.2, 32.3, 39.4, 46.5, 54.4, 62.3, 70.2, 78.1], middle=[0, 8.5, 17, 25.2, 32.3, 39.4, 46.5, 53.3, 60.2, 67., 73.8, 80.7, 87.5])
UNDER = [(0, -4.6), (6, -3.6), (15, -2.6), (31, -2.2), (60, -1.9), (90, -1.8)]; DEEP, BRONZE = (.12, .27, .195), (.17, .15, .12)


def rail(d, beam, xa, za, xb, zb, ya, yb):
    """the Liberty Bridge's outer edge, after photographs: riveted girder, railing of thin bars with rings, a scroll at every post"""
    p, q = np.array((xa, ya, za)), np.array((xb, yb, zb)); L = float(np.linalg.norm(q-p)); up = lambda h: (0, h, 0)
    if L < .05: return True
    if abs(float((np.array(((xa+xb)/2, (za+zb)/2))-d['a'])@((d['b']-d['a'])/d['L']))-d['L']/2) > d['L']/2-3: return False
    beam(p+up(-.05), q+up(-.05), .5, .12, GREEN); beam(p+up(-.6), q+up(-.6), .16, 1.0, GREEN); beam(p+up(-1.12), q+up(-1.12), .42, .1, GREEN); beam(p+up(1.1), q+up(1.1), .13, .08, GREEN); beam(p+up(.12), q+up(.12), .07, .07, GREEN); beam(p+up(.86), q+up(.86), .05, .05, GREEN)
    n = max(round(L/2.35), 1); out = np.cross((q-p)/L, (0, 1, 0)); c = np.array((*(d['a']+d['b'])/2,)); out = out if (np.array((xa, za))-c)@out[[0, 2]] > 0 else -out
    for i in range(n):
        a, b = p+(q-p)*i/n, p+(q-p)*(i+1)/n; m = max(round(L/n/.23), 1); beam(a+up(-1.1), a+up(1.1), .13, .13, GREEN)
        for (u0, h0), (u1, h1) in zip([(.05, .9), (.3, .55), (.38, .1), (.28, -.3), (.42, -.55), (.6, -.4)], [(.3, .55), (.38, .1), (.28, -.3), (.42, -.55), (.6, -.4), (.5, -.25)]): beam(a+out*u0+up(h0), a+out*u1+up(h1), .07, .07, GREEN)
        for k in range(1, m):
            v = a+(b-a)*k/m
            if k % 5 in (2, 3): continue
            beam(v+up(.12), v+up(.86), .03, .03, GREEN)
        for k in range(2, m, 5):
            v = a+(b-a)*(k+.5)/m; w = (q-p)/L; P = [v+w*.2*math.cos(t)+up(.49+.3*math.sin(t)) for t in np.linspace(0, 2*math.pi, 9)]
            for x, y in zip(P, P[1:]): beam(x, y, .04, .04, GREEN)
    return True


def liberty(s):
    T = [float((np.array(p)-s.a)@s.ax) for p in TOWERS['liberty']]; T.sort(); c = s.cut(sum(T)/2)[0]; half = (c[1]-c[0])/2; mid = (c[0]+c[1])/2; s.line = lambda v: mid; O = half*.642; L = s.d['L']; s.d['own'] = True
    def strip(A, B, w, side):      # a flat bar seen from both sides; side: 'o' lies across the bridge, 'v' along it
        A, B = np.array(A, float), np.array(B, float); n = np.array((0, 1., 0)) if side == 'o' else np.array((1., 0, 0)); s.quad(tuple(A-n*w/2), tuple(B-n*w/2), tuple(B+n*w/2), tuple(A+n*w/2), col=GREEN)
    def laced(A, B, wide, deep, col=GREEN, pitch=1.05):      # a member of four angles with crossed bars between them, as all posts and diagonals here
        A, B = np.array(A, float), np.array(B, float); H = float(np.linalg.norm(B-A)); n = max(round(H/pitch), 1); e = (B-A)/H; t = np.array((e[2], 0, -e[0])) if abs(e[2]) > .05 else np.array((1., 0, 0))
        q = lambda f, a, b: tuple(A+(B-A)*f+t*a+np.array((0, b, 0)))
        for a in (-wide/2, wide/2):
            for b in (-deep/2, deep/2): s.bar(q(0, a, b), q(1, a, b), .13, .13, col, s.up)
            s.quad(q(0, a, -deep/2), q(1, a, -deep/2), q(1, a, -deep/2+.2), q(0, a, -deep/2+.2), col=col); s.quad(q(0, a, deep/2), q(1, a, deep/2), q(1, a, deep/2-.2), q(0, a, deep/2-.2), col=col)
        for i in range(n):
            f0, f1 = i/n, (i+1)/n; g = .045/H
            for b in (-deep/2, deep/2):
                for a in (-wide/2, wide/2): s.quad(q(f0-g, a, b), q(f1-g, -a, b), q(f1+g, -a, b), q(f0+g, a, b), col=col)
            for a in (-wide/2, wide/2): s.quad(q(f0-g, a, -deep/2), q(f1-g, a, deep/2), q(f1+g, a, deep/2), q(f0+g, a, -deep/2), col=col)
    def top(t, sg, bank, u): return float(np.interp(u, *zip(*(BANK if bank else MIDDLE))))
    under = lambda u: float(np.interp(u, *zip(*UNDER)))
    for i, t in enumerate(T):
        y = s.y(t); Q = y-5.7      # the pier: courses of stone, rounded ends, a scroll of stone on each
        for y0, y1, e, col in ((-6, .5, .55, STONE), (.5, Q-.9, .25, LIGHT), (Q-.9, Q-.45, .75, STONE), (Q-.45, Q, .4, LIGHT)):
            r = 3.1+e; s.block(t-r, t+r, -half-.3, half+.3, y0, y1, col); s.quad((t-r, -half-.3, y1), (t+r, -half-.3, y1), (t+r, half+.3, y1), (t-r, half+.3, y1), col=col)
            for sd in (-1, 1): s.round(t, sd*(half+.3), y0, y1, r, col, r-.12, 18); s.round(t, sd*(half+.3), y1, y1+.12, r-.12, col, .05, 18)
        for k in range(int((Q-1.5)/.55)): h = .7+k*.55; s.block(t-3.38, t+3.38, -half-.3, half+.3, h, h+.05, STONE); [s.round(t, sd*(half+.3), h, h+.05, 3.38, STONE, 3.38, 18) for sd in (-1, 1)]
        for sd in (-1, 1):
            s.block(t-1.5, t+1.5, sd*O-1.1, sd*O+1.1, Q, Q+.55, STONE); s.block(t-.7, t+.7, sd*O-.8, sd*O+.8, Q+.5, y-4.4, DEEP)
            o = sd*(half+1.0); s.block(t-1.9, t+1.9, o-1.3, o+1.3, Q, Q+.8, LIGHT); s.block(t-1.5, t+1.5, o-1.0, o+1.0, Q+.8, Q+1.5, LIGHT)
            W = [(o-sd*(.2-(.15+.13*f)*3*math.cos(2.2*f+1)), Q+2.1+(.15+.13*f)*3*math.sin(2.2*f+1)) for f in np.linspace(0, 3.2, 15)]
            for a, b in zip(W, W[1:]): s.bar((t, *a), (t, *b), 1.9, .5, LIGHT, s.up)
        for sd in (-1, 1):
            o = sd*O
            # the leg: a lattice tower with solid foot, bands, a gallery under the spire, gilt ball and the Turul
            s.block(t-1.15, t+1.15, o-.95, o+.95, y-4.4, y+1.5, GREEN); s.block(t-1.25, t+1.25, o-1.05, o+1.05, y+1.5, y+1.75, GREEN)
            for h0, h1, w0, w1, n in ((1.7, 16.4, 1.0, .92, 11), (16.4, 21.0, .78, .74, 5)):
                for v in (-1, 1):
                    for r in (-1, 1): s.bar((t+v*w0, o+r*w0*.88, y+h0), (t+v*w1, o+r*w1*.88, y+h1), .2, .2, GREEN, s.up)
                for k in range(n):
                    f0, f1 = k/n, (k+1)/n; a, b = w0+(w1-w0)*f0, w0+(w1-w0)*f1; ya, yb = y+h0+(h1-h0)*f0, y+h0+(h1-h0)*f1
                    for r in (-1, 1):
                        for v in (-1, 1): s.bar((t+v*a, o+r*a*.88, ya), (t-v*b, o+r*b*.88, yb), .06, .13, GREEN); s.bar((t+r*a, o+v*a*.88, ya), (t+r*b, o-v*b*.88, yb), .06, .13, GREEN, s.up)
                    s.block(t-a-.08, t+a+.08, o-a*.88-.08, o+a*.88+.08, ya-.09, ya+.09, GREEN)
            s.block(t-.42, t+.42, o-.36, o+.36, y+1.5, y+21, DEEP)
            for h, w, th in ((16.35, 1.2, .3), (18.2, .95, .18), (20.9, 1.0, .22), (21.3, 1.12, .2), (22.3, 1.22, .25), (23.2, .92, .2), (23.9, .7, .25)): s.block(t-w, t+w, o-w*.9, o+w*.9, y+h-th/2, y+h+th/2, GREEN)
            s.block(t-.85, t+.85, o-.77, o+.77, y+21, y+23.2, GREEN); s.block(t-.62, t+.62, o-.56, o+.56, y+23.2, y+24, GREEN)
            for v, r in ((1, 0), (-1, 0), (0, 1), (0, -1)):      # brackets round the gallery
                C = [(t+v*(.85+.62*math.sin(f)), o+r*(.8+.62*math.sin(f)), y+22-.75*math.cos(f)) for f in np.linspace(0, math.pi, 8)]
                for a, b in zip(C, C[1:]): s.bar(a, b, .16, .13, GREEN, s.up if v else None)
                s.quad((t+v*.87-(.4 if r else 0), o+r*.79-(.4 if v else 0), y+21.6), (t+v*.87+(.4 if r else 0), o+r*.79+(.4 if v else 0), y+21.6), (t+v*.87+(.4 if r else 0), o+r*.79+(.4 if v else 0), y+22.1), (t+v*.87-(.4 if r else 0), o+r*.79-(.4 if v else 0), y+22.1), col=DEEP)
            for v in (-1, 1):
                for r in (-1, 1): s.bar((t+v*.5, o+r*.45, y+24), (t+v*.1, o+r*.1, y+28.4), .13, .13, GREEN, s.up)
            for k in range(6):
                f0, f1 = k/6, (k+1)/6; a, b = .5-.4*f0, .5-.4*f1; ya, yb = y+24+4.4*f0, y+24+4.4*f1; s.block(t-a-.06, t+a+.06, o-a*.9-.06, o+a*.9+.06, ya-.05, ya+.05, GREEN)
                for r in (-1, 1):
                    for v in (-1, 1): s.bar((t+v*a, o+r*a*.9, ya), (t-v*b, o+r*b*.9, yb), .05, .08, GREEN); s.bar((t+r*a, o+v*a*.9, ya), (t+r*b, o-v*b*.9, yb), .05, .08, GREEN, s.up)
            s.round(t, o, y+28.3, y+28.55, .3, GREEN, .16, 10)
            for f0, f1 in zip(np.linspace(-1.5, 1.4, 7), np.linspace(-1.5, 1.4, 7)[1:]): s.round(t, o, y+28.85+.36*math.sin(f0), y+28.85+.36*math.sin(f1), .36*math.cos(f0), GOLD, .36*math.cos(f1), 12)
            s.round(t, o, y+29.2, y+29.55, .13, BRONZE, .26, 8); s.round(t, o, y+29.55, y+29.95, .26, BRONZE, .1, 8); s.bar((t-.1, o, y+29.5), (t-.55, o, y+29.35), .3, .1, BRONZE); s.bar((t+.05, o, y+29.9), (t+.32, o, y+30.05), .17, .16, BRONZE); s.bar((t+.3, o, y+30.05), (t+.48, o, y+29.97), .06, .06, BRONZE)      # the Turul
            for w in (-1, 1):
                E = [(.1, 29.75, .5), (.6, 30.15, .62), (1.05, 30.2, .55), (1.45, 29.95, .3), (1.7, 29.65, .08)]
                for (a, h, g), (b, i_, j) in zip(E, E[1:]): s.quad((t+g/2, o+w*a, y+h), (t+j/2, o+w*b, y+i_), (t-j/2, o+w*b, y+i_-.06), (t-g/2, o+w*a, y+h-.06), col=BRONZE)
        # the portal: a flat arch, its lattice, the crest that hangs between the legs, arms with the crown
        R = O-.95; A = [(R*math.sin(f), 12.4+2.3*math.cos(f)**.8 if abs(math.cos(f)) > 1e-6 else 12.4) for f in np.linspace(-math.pi/2, math.pi/2, 19)]
        for v in (-.62, .62):
            for a, b in zip(A, A[1:]): s.bar((t+v, a[0], y+a[1]), (t+v, b[0], y+b[1]), .3, .3, GREEN)
            s.bar((t+v, -O, y+16.75), (t+v, O, y+16.75), .34, .3, GREEN); s.bar((t+v, -O, y+15.4), (t+v, O, y+15.4), .16, .16, GREEN); n = 14
            for k in range(n):
                a, b = -R+2*R*k/n, -R+2*R*(k+1)/n; s.bar((t+v, a, y+15.4), (t+v, b, y+16.7), .07, .15, GREEN); s.bar((t+v, a, y+16.7), (t+v, b, y+15.4), .07, .15, GREEN)
                h = float(np.interp(a, *zip(*A)));
                if 15.4-h > .3: s.bar((t+v, a, y+h), (t+v, a, y+15.4), .1, .12, GREEN); s.bar((t+v, a, y+h), (t+v, b, y+15.4), .06, .12, GREEN)
        for a, b in zip(A, A[1:]): s.quad((t-.62, a[0], y+a[1]), (t-.62, b[0], y+b[1]), (t+.62, b[0], y+b[1]), (t+.62, a[0], y+a[1]), col=DEEP)
        s.block(t-.75, t+.75, -O, O, y+16.8, y+16.95, GREEN); hang = lambda o: 17.95+1.15*(o/(O-.8))**2; N = np.linspace(-O+.8, O-.8, 25)
        for a, b in zip(N, N[1:]):
            s.bar((t, a, y+hang(a)), (t, b, y+hang(b)), .12, .1, GREEN); s.bar((t, a, y+hang(a)-.25), (t, b, y+hang(b)-.25), .06, .06, GREEN); s.bar((t, a, y+16.95), (t, a, y+hang(a)+.42), .07, .07, GREEN)
            s.bar((t, a-.12, y+hang(a)+.28), (t, a+.12, y+hang(a)+.28), .05, .05, GREEN); m = (a+b)/2; C = [(m+.15*math.cos(f), hang(m)-.55+.2*math.sin(f)) for f in np.linspace(0, 2*math.pi, 8)]
            for p, q in zip(C, C[1:]): s.bar((t, p[0], y+p[1]), (t, q[0], y+q[1]), .04, .04, GREEN)
        s.block(t-.3, t+.3, -.75, .75, y+16.9, y+17.2, GREEN); red, white, gold = (.50, .09, .10), (.74, .73, .70), GOLD      # the arms on both sides
        for w in (-1, 1):
            v = t+w*.24; sh = [(-.55, 18.45), (.55, 18.45), (.55, 17.75), (.35, 17.3), (0, 17.1), (-.35, 17.3), (-.55, 17.75)]
            for k in range(1, 6): s.quad((v, *(sh[0][0], y+sh[0][1])), (v, sh[k][0], y+sh[k][1]), (v, sh[k+1][0], y+sh[k+1][1]), (v, sh[0][0], y+sh[0][1]), col=red)
            for h in (17.45, 17.85, 18.2): s.quad((v+w*.02, 0, y+h), (v+w*.02, .5, y+h), (v+w*.02, .5, y+h+.15), (v+w*.02, 0, y+h+.15), col=white)
            s.quad((v+w*.02, -.34, y+17.5), (v+w*.02, -.22, y+17.5), (v+w*.02, -.22, y+18.3), (v+w*.02, -.34, y+18.3), col=white); s.quad((v+w*.02, -.48, y+17.95), (v+w*.02, -.08, y+17.95), (v+w*.02, -.08, y+18.07), (v+w*.02, -.48, y+18.07), col=white)
            for r in (-1, 1): s.bar((t+w*.2, r*.72, y+17.0), (t+w*.2, r*.68, y+18.5), .2, .22, GREEN)
        s.block(t-.2, t+.2, -.56, .56, y+17.1, y+18.45, GREEN); s.round(t, 0, y+18.45, y+18.85, .46, gold, .5, 12); s.round(t, 0, y+18.85, y+19.25, .5, gold, .12, 12); s.bar((t, 0, y+19.2), (t, .05, y+19.6), .07, .07, gold); s.bar((t, -.13, y+19.42), (t, .17, y+19.45), .06, .06, gold)
        # both arms of the trusses
        for sg, bank in ((-1, i == 0), (1, i == 1)):
            K = KNOTS['bank' if bank else 'middle']; far = min(K[-1], t-2.5 if sg < 0 else L-t-2.5) if bank else (T[1]-T[0])/2; K = [k*far/K[-1] if k > 46.5 else k for k in K]; at = lambda u: t+sg*u
            for sd in (-1, 1):
                o = sd*O; fine = np.unique(np.concatenate([np.arange(0, far, 2.1), K]))
                for a, b in zip(fine, fine[1:]):
                    if b-a < .02: continue
                    ta, tb = s.y(at(a))+top(t, sg, bank, a), s.y(at(b))+top(t, sg, bank, b); ua, ub = s.y(at(a))+under(a), s.y(at(b))+under(b); e = .06
                    for r in (-.42, .42): s.quad((at(a), o+r, ta-1.0), (at(b+e), o+r, tb-1.0), (at(b+e), o+r, tb), (at(a), o+r, ta), col=GREEN)      # the upper chord: a box with a broad plate, the lower one
                    s.quad((at(a), o-.62, ta+.03), (at(b), o-.62, tb+.03), (at(b), o+.62, tb+.03), (at(a), o+.62, ta+.03), col=GREEN); s.quad((at(a), o-.5, ta-1.0), (at(b), o-.5, tb-1.0), (at(b), o+.5, tb-1.0), (at(a), o+.5, ta-1.0), col=DEEP)
                    for r in (-.66, .66): s.bar((at(a), o+r*.93, ta-.02), (at(b), o+r*.93, tb-.02), .1, .13, GREEN)
                    for r in (-.45, .45): s.quad((at(a), o+r, ua), (at(b+e), o+r, ub), (at(b+e), o+r, ub+.75), (at(a), o+r, ua+.75), col=GREEN)
                    s.quad((at(a), o-.6, ua), (at(b), o-.6, ub), (at(b), o+.6, ub), (at(a), o+.6, ua), col=DEEP); s.bar((at(a), o-.58, ua+.04), (at(b), o-.58, ub+.04), .12, .12, GREEN); s.bar((at(a), o+.58, ua+.04), (at(b), o+.58, ub+.04), .12, .12, GREEN)
                for j, (a, b) in enumerate(zip(K, K[1:])):
                    ha, hb = top(t, sg, bank, a), top(t, sg, bank, b); ya, yb = s.y(at(a)), s.y(at(b)); w = .72 if ha > 6 else .6
                    if hb > 1.4 and (bank or j < len(K)-2 or sg > 0): laced((at(b), o, yb+under(b)+.6), (at(b), o, yb+hb-.9), w, .62)
                    if ha > 1.8: laced((at(a+.5), o, ya+ha-.95), (at(b-.3), o, yb-.1), w, .62)
                    s.quad((at(b-.75), o+.46, yb+hb-1.7), (at(b+.75), o+.46, yb+hb-1.7), (at(b+.9), o+.46, yb+hb-.9), (at(b-.9), o+.46, yb+hb-.9), col=GREEN) if hb > 3 else None; s.quad((at(b-.75), o-.46, yb+hb-1.7), (at(b+.75), o-.46, yb+hb-1.7), (at(b+.9), o-.46, yb+hb-.9), (at(b-.9), o-.46, yb+hb-.9), col=GREEN) if hb > 3 else None
                k = 6 if bank else 5; u = K[k]; lamp(s, at(u), o, s.y(at(u))+top(t, sg, bank, u)+.05, -sd)
                if bank: candelabra(s, at(far), o)
            for a, b in zip(K, K[1:]):      # floor beams, stringers and wind bracing under the deck
                for u in (a, (a+b)/2):
                    if u > 1: s.bar((at(u), -O, s.y(at(u))-1.25), (at(u), O, s.y(at(u))-1.25), .3, .8, DEEP); [s.quad((at(u), sd*O, s.y(at(u))-1.75), (at(u), sd*(half-.2), s.y(at(u))-1.1), (at(u), sd*(half-.2), s.y(at(u))-.5), (at(u), sd*O, s.y(at(u))-.5), col=GREEN) for sd in (-1, 1)]
                for r in (-1, 1): s.bar((at(a), r*O, s.y(at(a))+under(a)+.3), (at(b), -r*O, s.y(at(b))+under(b)+.3), .2, .16, DEEP)
                for r in np.linspace(-half+1, half-1, 7): s.bar((at(a), r, s.y(at(a))-1.0), (at(b), r, s.y(at(b))-1.0), .16, .5, DEEP)


def lamp(s, v, o, y, turn):
    """a lamp on the truss: ringed post, a crook with scrolls that lets the lantern hang over the road"""
    for r0, r1, a, b in ((.42, .3, 0, .4), (.2, .17, .4, 1.5), (.3, .3, 1.5, 1.62), (.17, .14, 1.62, 2.4), (.27, .24, 2.4, 2.62), (.09, .07, 2.62, 4.6)): s.round(v, o, y+a, y+b, r0, GREEN, r1, 8)
    q = lambda f, r=.75: (v, o+turn*(.75-r*math.cos(f)), y+4.6+r*math.sin(f)); C = [q(f) for f in np.linspace(0, math.pi*1.12, 13)]
    for a, b in zip(C, C[1:]): s.bar(a, b, .08, .08, GREEN, s.up)
    for f in (.7, 1.3, 1.9): s.bar(q(f), (v, o+turn*1.1, y+4.3), .04, .04, GREEN, s.up)
    x = o+turn*1.42; s.bar((v, x, y+4.35), (v, x, y+3.9), .05, .05, GREEN, s.up)
    for r0, r1, a, b in ((.1, .2, 3.95, 3.85), (.2, .18, 3.35, 3.85), (.5, .2, 3.1, 3.35)): s.round(v, x, y+min(a, b), y+max(a, b), r0, GREEN, r1, 10)
    s.round(v, x, y+2.92, y+3.12, .12, (.95, .90, .76), .28, 10); p = s.at(v, x, y+2.9); s.g['LIGHTS'].append((float(p[0]), float(p[1]), float(p[2]), .8, 1., .3))


def candelabra(s, v, o):
    """the great lamp at each end of a truss: a cast-iron base, a post with four lanterns and the crook on top"""
    y = s.y(v)
    for r0, r1, a, b in ((.95, .9, -.2, .5), (.7, .55, .5, 1.5), (.75, .7, 1.5, 1.75), (.42, .36, 1.75, 3.2), (.5, .5, 3.2, 3.4), (.26, .2, 3.4, 6.2), (.34, .3, 6.2, 6.45)): s.round(v, o, y+a, y+b, r0, GREEN, r1, 10)
    for k in range(4):
        f = k*math.pi/2+.4; c, d = math.cos(f), math.sin(f); C = [(v+c*r, o+d*r, y+h) for r, h in ((.2, 4.2), (.7, 3.95), (1.15, 4.1), (1.35, 4.5))]
        for a, b in zip(C, C[1:]): s.bar(a, b, .09, .09, GREEN, s.up)
        x, z = v+c*1.35, o+d*1.35; s.round(x, z, y+4.45, y+4.6, .12, GREEN, .2, 6); s.round(x, z, y+4.6, y+5.15, .19, (.95, .90, .76), .28, 6); s.round(x, z, y+5.15, y+5.45, .34, GREEN, .05, 6)
    lamp(s, v, o, y+6.3, 1 if o < 0 else -1)


YELLOW, OCHRE, SHADOW, JOINT = (.76, .63, .24), (.62, .50, .19), (.34, .29, .14), (.50, .46, .38)      # the Margaret Bridge's paint, after photographs


def parapet(beam, xa, za, xb, zb, ya, yb):
    """the Margaret Bridge's outer edge, after photographs: a yellow girder and a railing of upright bars"""
    p, q = np.array((xa, ya, za)), np.array((xb, yb, zb)); L = float(np.linalg.norm(q-p)); up = lambda h: (0, h, 0)
    if L < .05: return True
    for h, w, th, col in ((-.05, .5, .14, YELLOW), (-.5, .16, .8, OCHRE), (-.95, .4, .14, YELLOW), (-1.4, .1, .8, SHADOW), (1.15, .16, .11, YELLOW), (.9, .06, .05, YELLOW), (.2, .09, .08, YELLOW)): beam(p+up(h), q+up(h), w, th, col)
    n = max(round(L/2.2), 1); m = max(round(L/n/.45), 1)
    for i in range(n):
        a, b = p+(q-p)*i/n, p+(q-p)*(i+1)/n; beam(a+up(-.9), a+up(1.25), .17, .17, YELLOW)
        for k in range(1, m): v = a+(b-a)*k/m; beam(v+up(.2), v+up(.9), .05, .05, YELLOW)
    return True


def margaret(s):
    """two straight halves that meet at the middle pier, where the branch to the island begins"""
    L = s.d['L']; one = lambda f: (lambda c: min(c, key=lambda q: abs(q[1]-q[0]-25)))(s.cut(L*f)); m = lambda f: sum(one(f))/2; f = (.12, .36, .64, .88); o = [m(q) for q in f]; k0, k1 = (o[1]-o[0])/(f[1]-f[0]), (o[3]-o[2])/(f[3]-f[2])
    c = ((o[2]-k1*f[2])-(o[0]-k0*f[0]))/(k0-k1) if abs(k0-k1) > 1e-6 else .5; c = c if .35 < c < .65 else .5; s.line = lambda v: o[0]+k0*(v/L-f[0]) if v/L < c else o[2]+k1*(v/L-f[2]); wide = (one(.2)[1]-one(.2)[0])/2; mid = c*L; s.d['own'] = True; print('  Margaret: middle at %.0f of %.0f m, half width %.1f' % (mid, L, wide))
    X = [mid]+[mid+sd*q for sd in (-1, 1) for q in (93.9, 182.6, 262.1)]; X = sorted(X)
    def edges(v):
        """the deck's two edges at v, sideways from its middle line"""
        ln = s.line(v); c = s.cut(v)
        if not c: return -wide, wide
        lo, hi = min(c, key=lambda q: max(q[0]-ln, ln-q[1], 0)); return max(lo-ln, -wide-3), min(hi-ln, wide+3)
    for v in X:
        if not 2 < v < L-2 or not s.g['river'].buffer(6).contains(shapely.Point(*s.at(v, 0, 0)[[0, 2]])): continue
        middle = abs(v-mid) < 1; lo, hi = edges(v); lo = -wide if middle else lo      # the island's branch leaves the middle pier upstream
        margaret_pier(s, v, lo, hi, middle)
    for a, b in zip(X, X[1:]):
        a, b = max(a, 2)+3.1, min(b, L-2)-3.1
        if b-a >= 20: margaret_arch(s, a, b, edges)
    d = s.d
    for i in range(int(L//12)+1):      # the floor seen from below
        s0, s1 = d['a']+s.ax*(i*12-(2 if i == 0 else 0)), d['a']+s.ax*((i+1)*12)
        cell = Polygon([s0-s.n*200, s1-s.n*200, s1+s.n*200, s0+s.n*200]).intersection(s.poly)
        for t in s.g['cdt'](cell):
            a, b, c = [(x, s.g['deck_y'](d, x, z)-1.75, z) for x, z in t]; s.sink.tri(a, c, b, SHADOW)


def margaret_pier(s, v, lo, hi, middle):
    """rounded cutwaters up to where the arches spring, a wall up to the deck, and stone ends that carry the winged figures; the middle pier has a monument downstream instead"""
    y = s.y(v); TOP = 4.4; R = 3.4
    def drum(y0, y1, r, col):
        s.block(v-r, v+r, lo, hi, y0, y1, col); s.quad((v-r, lo, y1), (v+r, lo, y1), (v+r, hi, y1), (v-r, hi, y1), col=col)
        for o in (lo, hi): s.round(v, o, y0, y1, r, col, r, 18); s.round(v, o, y1, y1+.01, r, col, .05, 18)
    drum(-5, 1.0, R+.45, STONE); drum(1.0, TOP-.55, R, LIGHT); drum(TOP-.55, TOP, R+.35, LIGHT); drum(TOP, TOP+.35, R-.25, STONE)
    for h in np.arange(1.6, TOP-.7, .65):      # the joints of the courses
        s.block(v-R-.02, v+R+.02, lo, hi, h, h+.05, JOINT)
        for o in (lo, hi): s.round(v, o, h, h+.05, R+.02, JOINT, R+.02, 18)
    s.block(v-2.0, v+2.0, lo+.4, hi-.4, TOP, y-1.8, STONE)
    for sd, o in ((-1, lo), (1, hi)):
        def stone(w, out, y0, y1, col, back=.35):      # a block on this side of the deck: w along the bridge, reaching `out` beyond the edge
            s.block(v-w, v+w, *sorted((o-sd*back, o+sd*out)), y0, y1, col); s.quad((v-w, o-sd*back, y1), (v+w, o-sd*back, y1), (v+w, o+sd*out, y1), (v-w, o+sd*out, y1), col=col)
        if middle and sd < 0: continue
        big = middle and sd > 0; w, out, top = (3.3, 1.9, y+2.0) if big else (2.3, .9, y+1.15)
        stone(w, out, TOP, y-1.8, LIGHT, 2.0); stone(w, out, y-1.8, top, LIGHT)
        for h in np.arange(TOP+.7, y-2., .7): s.block(v-w-.02, v+w+.02, *sorted((o, o+sd*(out+.02))), h, h+.04, JOINT)
        stone(w+.3, out+.3, y-.35, y-.05, LIGHT, .45); stone(w+.2, out+.2, top, top+.25, LIGHT, .45)
        if not big:      # the winged figure on its ship's bow, modelled in Blender (tools/blender/margaretfigure.py), between the cutwater and the deck
            with np.load(Path(__file__).parent/'models/margaretfigure.npz') as md:
                pts, tris, col = md['v'].astype(float), md['f'], md['c']/255.
            k = (y-.6-TOP-.35)/8.35; face = out+.9*k
            V = [tuple(s.at(v+sd*x*k, o+sd*(face+z*k), TOP+.35+(h+4.4)*k)) for x, h, z in pts]
            for (i, j, n), cl in zip(tris, col): s.sink.tri(V[i], V[j], V[n], tuple(cl))
            continue
        face = o+sd*(out+.05)
        def plate(v0, v1, y0, y1, col, d=0.): s.quad((v0, face+sd*d, y0), (v1, face+sd*d, y0), (v1, face+sd*d, y1), (v0, face+sd*d, y1), col=col)
        plate(v-1.6, v+1.6, y-3.6, y+.9, (.80, .77, .69)); plate(v-.95, v+.95, y-2.9, y+.2, GREY, .04)      # the plaque in its frame
        for e in (-2.45, 2.45):      # carved trophies beside it
            for h, r in ((y-2.9, .3), (y-2.2, .55), (y-1.4, .42), (y-.7, .6), (y+.1, .28)): s.block(v+e-r, v+e+r, *sorted((face-sd*.1, face+sd*.22)), h, h+.55, (.78, .74, .65))
        T = top+.25; C = [(v+1.9*math.cos(a), T+1.15*math.sin(a)) for a in np.linspace(0, math.pi, 9)]      # the arched gable with the arms and crown
        for (va, ya), (vb, yb) in zip(C, C[1:]): s.quad((va, face-sd*.3, T), (vb, face-sd*.3, T), (vb, face-sd*.3, yb), (va, face-sd*.3, ya), col=LIGHT); s.bar((va, face-sd*.1, ya), (vb, face-sd*.1, yb), .5, .2, (.80, .77, .69), s.up)
        s.block(v-.5, v+.5, *sorted((face-sd*.15, face+sd*.2)), T-.3, T+.8, (.78, .74, .65)); s.round(v, face-sd*.2, T+1.15, T+1.7, .42, (.78, .74, .65), .5, 10); s.round(v, face-sd*.2, T+1.7, T+2.1, .5, (.78, .74, .65), .08, 10)
        oo = o+sd*(out-.75); IRONC = (.07, .08, .08)
        for e in (-2.6, 2.6):      # two white obelisks with lanterns
            s.block(v+e-.7, v+e+.7, oo-.7, oo+.7, T, T+.9, LIGHT)
            for y0, y1, r0, r1 in ((T+.9, T+5.3, .52, .3), (T+5.3, T+5.9, .3, .02)):
                for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
                    i2, j2 = -j, i; s.quad((v+e+i*r0, oo+j*r0, y0), (v+e+i2*r0, oo+j2*r0, y0), (v+e+i2*r1, oo+j2*r1, y1), (v+e+i*r1, oo+j*r1, y1), col=(.84, .81, .74))
            s.block(v+e-.6, v+e+.6, oo-.6, oo+.6, T+1.5, T+1.9, IRONC)
            for r in (-1, 1):
                x = v+e+r*1.05; s.bar((v+e, oo, T+1.75), (x, oo, T+1.9), .12, .12, IRONC); s.round(x, oo, T+1.95, T+2.5, .17, (.95, .90, .76), .27, 8); s.round(x, oo, T+2.5, T+2.8, .34, IRONC, .05, 8); p = s.at(x, oo, T+2.3); s.g['LIGHTS'].append((float(p[0]), float(p[1]), float(p[2]), .8, 1., .3))


def margaret_arch(s, a, b, edges):
    """six arched plate girders with oval panels on the outer two, crossed bars up to the deck"""
    n = max(round((b-a)/3.3), 8); U = np.linspace(a, b, n+1); Q = np.linspace(0, 1, n+1)
    y = [s.y(u) for u in U]; C = [3.4+(yy-2.35-3.4)*4*q*(1-q) for q, yy in zip(Q, y)]; D = [1.1+.7*(2*q-1)**2 for q in Q]; top = [c+d/2 for c, d in zip(C, D)]; soffit = [yy-1.75 for yy in y]
    u0, u1 = a+(b-a)*.2, a+(b-a)*.8; E0, E1 = edges(u0), edges(u1)
    edge = lambda u, i: E0[i]+(E1[i]-E0[i])*(u-u0)/(u1-u0)
    for r in range(6):
        O = [edge(u, 0)+1.3+(edge(u, 1)-edge(u, 0)-2.6)*r/5 for u in U]; outer = r in (0, 5); sd = -1 if r == 0 else 1
        for i in range(n):
            p, q = U[i], U[i+1]; o, w = O[i], O[i+1]; T = .22
            for e in (-T, T): s.quad((p, o+e, C[i]-D[i]/2), (q, w+e, C[i+1]-D[i+1]/2), (q, w+e, top[i+1]), (p, o+e, top[i]), col=YELLOW if outer else OCHRE)
            for h in (-.5, .5): s.quad((p, o-T-.1, C[i]+h*D[i]), (q, w-T-.1, C[i+1]+h*D[i+1]), (q, w+T+.1, C[i+1]+h*D[i+1]), (p, o+T+.1, C[i]+h*D[i]), col=YELLOW)
            if outer:      # the oval panel
                cv, cy, co = (p+q)/2, (C[i]+C[i+1])/2, (o+w)/2+sd*(T+.02); lv, hy = (q-p)*.33, (D[i]+D[i+1])/2*.24; sl = (C[i+1]-C[i])/(q-p)
                P = [(cv+x*lv, co, cy+z*hy+sl*x*lv) for x, z in ((-1, -.4), (-.7, -1), (.7, -1), (1, -.4), (1, .4), (.7, 1), (-.7, 1), (-1, .4))]
                for k in range(8): s.quad((cv, co, cy), P[k], P[(k+1) % 8], (cv, co, cy), col=OCHRE)
                for k in range(8): s.bar(P[k], P[(k+1) % 8], .07, .08, SHADOW)
            s.bar((p, o, soffit[i]-.12), (q, w, soffit[i+1]-.12), .3, .26, YELLOW if outer else OCHRE)
        for i in range(n+1):
            if soffit[i]-top[i] > .45: s.bar((U[i], O[i], top[i]-.1), (U[i], O[i], soffit[i]), .24, .24, YELLOW if outer else OCHRE)
        for i in range(n):
            if max(soffit[i]-top[i], soffit[i+1]-top[i+1]) < .8: continue
            for h0, h1 in ((top[i], soffit[i+1]), (soffit[i], top[i+1])):
                if outer: s.bar((U[i], O[i], h0), (U[i+1], O[i+1], h1), .14, .2, YELLOW)
                else: s.quad((U[i], O[i], h0-.1), (U[i+1], O[i+1], h1-.1), (U[i+1], O[i+1], h1+.1), (U[i], O[i], h0+.1), col=OCHRE)
    for i in range(1, n):
        lo, hi = edge(U[i], 0), edge(U[i], 1)
        s.bar((U[i], lo+1.3, C[i]), (U[i], hi-1.3, C[i]), .2, .3, SHADOW); s.bar((U[i], lo+.1, soffit[i]-.3), (U[i], hi-.1, soffit[i]-.3), .25, .55, OCHRE)      # cross beams, out to the walks
        for o, sd in ((lo, 1), (hi, -1)): s.quad((U[i], o+sd*1.3, soffit[i]-1.1), (U[i], o+sd*.15, soffit[i]-.3), (U[i], o+sd*.15, soffit[i]), (U[i], o+sd*1.3, soffit[i]), col=YELLOW)      # the brackets under the walks


def petofi(s):
    L = s.d['L']; wet = LineString([s.at(0, 0, 0)[[0, 2]], s.at(L, 0, 0)[[0, 2]]]).intersection(s.g['river']); wet = max(getattr(wet, 'geoms', [wet]), key=lambda q: q.length); mid = float((np.array(wet.centroid.coords[0])-s.a)@s.ax); c = s.cut(mid)[0]; half = (c[1]-c[0])/2; o = (c[0]+c[1])/2; s.line = lambda v: o; s.d['own'] = True
    X = [mid-189, mid-77, mid+77, mid+189]
    for v in X[1:3]: s.pier(v, half-2, 6.5, s.y(v)-8.2)
    depth = lambda v: 4.2+2.2*max(0, 1-min(abs(v-X[1]), abs(v-X[2]))/38)
    V = np.linspace(max(X[0], 2), min(X[3], L-2), 55)
    for r in np.linspace(-half+3.5, half-3.5, 4):
        for k, (a, b) in enumerate(zip(V, V[1:])):
            ya, yb = s.y(a)-1.7, s.y(b)-1.7; la, lb = ya-depth(a), yb-depth(b); s.bar((a, r, la), (b, r, lb), .5, .5, GREY); s.bar((a, r, ya), (b, r, yb), .5, .4, GREY); s.bar((a, r, la), (a, r, ya), .28, .28, GREY); s.bar((a, r, la if k % 2 else ya), (b, r, yb if k % 2 else lb), .3, .3, GREY)
    for a in V: s.bar((a, -half+3.5, s.y(a)-1.7-depth(a)), (a, half-3.5, s.y(a)-1.7-depth(a)), .25, .3, GREY)


def draw(d, g):
    if d['kind'] not in KINDS: return False
    n = len(g['props'].v); globals()[d['kind']](Span(d, g)); print('bridge', d['kind'], 'triangles', (len(g['props'].v)-n)//3); return True
