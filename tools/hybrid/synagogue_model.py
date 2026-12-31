"""The Great Synagogue: halls, pavilions and museum wing of tools/blender/synagogue.py (synagogue_base.npz) in photographed brick; the front between
the towers and the towers built from photographs straightened by synagogue_flat.py. s runs along the front to the right as seen from the street, e out of it."""
from pathlib import Path
import math, runpy
import numpy as np
import atlas
from sheet_kit import Model, STONE, PLAIN, GLASS, LIGHT, DARK

HERE = Path(__file__).resolve().parent; MODELS = HERE.parents[1]/'tools/budapest/models'; runpy.run_path(str(HERE/'synagogue_flat.py'))
Q = atlas.config('synagogue'); F = atlas.Frame(Q['frame']); CREAM, WHITE, RED, BLACK, GILT = (.66, .60, .49), (.70, .65, .55), (.56, .35, .28), (.16, .17, .17), (.70, .53, .20)
z = np.load(MODELS/'synagogue_base.npz'); v = z['v'].astype(float)[z['f']]; c = z['c'].astype(int)
brick = (c[:, 0] > 200) & (c[:, 1] < 60) & (c[:, 2] > 200); glass = (c[:, 0] < 50) & (c[:, 2] > 45) & (c[:, 2] > c[:, 0]*1.3)
kind = np.where(brick, STONE, np.where(glass, GLASS, PLAIN)); pale = (c.min(1) > 150) & ~brick; c[pale] = c[pale]*(.82, .80, .76); c[brick] = np.array(LIGHT)*255


class Placed:
    def __init__(self, s, e, up=lambda h: h): self.s, self.e, self.up = s, e, up
    def place(self, s, e, h): return F.place(self.s+s, self.e+e, self.up(h))


def corbels(M, a, b, y, n, out=.45):
    """little arches on corbels, a cornice over them, and the carved stones along the edge"""
    a, b = np.array(a, float), np.array(b, float); L = np.hypot(*(b-a)); d = (b-a)/L; w = M.outward(a, b); m = (a+b)/2; st = L/n
    M.quad((*a, y), (*b, y), (*b, y+1.0), (*a, y+1.0), (.42, .22, .16), PLAIN); M.box(m+w*.05, d, y-.15, y, L, .2, WHITE, PLAIN)
    for i in range(n+1): M.box(a+d*st*i+w*out*.45, d, y+.1, y+.95, st*.26, out*.9, WHITE, PLAIN)
    for i in range(n):
        p = a+d*st*(i+.5); r = st*.37
        for k in range(6):
            t0, t1 = math.pi*k/6, math.pi*(k+1)/6; q = lambda t, h=None: (*(p+d*r*math.cos(t)+w*out*.85), y+.62+r*math.sin(t) if h is None else h)
            M.quad(q(t1), q(t0), q(t0, y+1.0), q(t1, y+1.0), WHITE, PLAIN)
    M.box(m+w*out*.5, d, y+1.0, y+1.18, L+.2, out+.15, WHITE, PLAIN); M.box(m+w*out*.55, d, y+1.18, y+1.4, L+.5, out+.45, CREAM, PLAIN)


def merlons(M, a, b, y, n, h=1.0):
    a, b = np.array(a, float), np.array(b, float); L = np.hypot(*(b-a)); d = (b-a)/L; w = M.outward(a, b); st = L/n
    for i in range(n):
        p = a+d*st*(i+.5)+w*.25; g = st*.36; M.box(p, d, y, y+h*.72, 2*g, .24, WHITE, PLAIN)
        for e in (.121, -.121):
            for k in range(6):
                t0, t1 = math.pi*k/6, math.pi*(k+1)/6; q = lambda t: (*(p+d*g*math.cos(t)+w*e), y+h*.72+g*.8*math.sin(t)); M.tri(((*(p+w*e), y+h*.72), q(t0), q(t1)) if e > 0 else ((*(p+w*e), y+h*.72), q(t1), q(t0)), WHITE, PLAIN)
        M.box(p+w*.13, d, y+h*.12, y+h*.62, g*.7, .03, (.52, .48, .41), PLAIN)


# ---- the front: the drawing on its wall, real depth in the portal and the windows
CS, E, HW = .55, 1.15, 6.25; M = Model(Placed(CS, E), Q['sheets'])
M.panel('front', (HW, 0), (-HW, 0), HW, -HW, 1.28, 22.05); M.quad((HW, .12, -1.5), (-HW, .12, -1.5), (-HW, .12, 1.3), (HW, .12, 1.3), CREAM, PLAIN); M.box((0, .1), (1, 0), 1.2, 1.36, 2*HW, .35, WHITE, PLAIN)
M.quad((1.85, -2.15, 1.05), (-1.9, -2.15, 1.05), (-1.9, -2.15, 1.35), (1.85, -2.15, 1.35), CREAM, PLAIN); M.box((0, -.9), (1, 0), -1.5, 1.05, 3.72, 2.6, CREAM, PLAIN); M.box((0, .14), (1, 0), 1.0, 1.5, 3.7, .06, CREAM, PLAIN)
M.box((-.03, -2.1), (1, 0), 1.05, 3.3, 1.75, .12, (.13, .10, .09), PLAIN)      # the door, where a stall stood in the photograph
for k in (-1, 1): M.box((-.03+k*1.38, -2.1), (1, 0), 1.05, 3.35, 1.0, .14, (.36, .31, .24), PLAIN); M.box((-.03+k*.45, -2.03), (1, 0), 1.2, 3.1, .7, .05, (.22, .15, .11), PLAIN)
for i in range(6): M.box((0, .35+.3*i), (1, 0), -1.5, 1.05-.17*(i+1), 5.6, .32, CREAM if i % 2 else WHITE, PLAIN)
for r, y, u in ((2.42, 14.37, -.07),):      # the ring of the great window
    for k in range(48):
        t0, t1 = 2*math.pi*k/48, 2*math.pi*(k+1)/48; q = lambda R, t, e: (u+R*math.cos(t), e, y+R*math.sin(t)); uv = lambda R, t: (u+R*math.cos(t), y+R*math.sin(t)); K = M.names.index('front')
        M.quad(q(2.14, t1, .16), q(2.14, t0, .16), q(2.62, t0, .16), q(2.62, t1, .16), LIGHT, K, (uv(2.14, t1), uv(2.14, t0), uv(2.62, t0), uv(2.62, t1)))
        M.quad(q(2.62, t1, .16), q(2.62, t0, .16), q(2.62, t0, 0), q(2.62, t1, 0), CREAM, PLAIN); M.quad(q(2.14, t0, .16), q(2.14, t1, .16), q(2.14, t1, 0), q(2.14, t0, 0), CREAM, PLAIN)
corbels(M, (HW, 0), (-HW, 0), 22.05, 21); merlons(M, (HW, 0), (-HW, 0), 23.45, 17); TOP = 23.45
M.quad((HW, .3, TOP), (-HW, .3, TOP), (-HW, -7, TOP), (HW, -7, TOP), (.42, .44, .45), PLAIN); M.quad((-HW, -7, 15), (HW, -7, 15), (HW, -7, TOP), (-HW, -7, TOP), LIGHT, STONE)
for k in (-1, 1):      # the tablets of the law
    M.box((k*.62, .1), (1, 0), TOP, TOP+1.7, 1.2, .35, WHITE, PLAIN); M.box((k*.62, .29), (1, 0), TOP+.35, TOP+1.6, .86, .03, (.66, .52, .28), PLAIN)
    for e in (.276, -.076):
        for j in range(8): t0, t1 = math.pi*j/8, math.pi*(j+1)/8; q = lambda t: (k*.62+.6*math.cos(t), e, TOP+1.7+.55*math.sin(t)); M.tri(((k*.62, e, TOP+1.7), q(t0), q(t1)), WHITE, PLAIN); M.tri(((k*.62, e, TOP+1.7), q(t1), q(t0)), WHITE, PLAIN)

# ---- the towers
B = 2.8; SQ = 23.6; parts = [M]
for s0 in (-8.5, 9.6):
    T = Model(Placed(s0, -.6), Q['sheets']); parts.append(T); K = T.names.index('tower')
    for a, b in (((B, B), (-B, B)), ((-B, B), (-B, -B)), ((-B, -B), (B, -B)), ((B, -B), (B, B))):
        n = T.outward(a, b); d = np.subtract(b, a)/(2*B); m = np.add(a, b)/2; T.panel('tower', a, b, 2.74, -2.74, 9.8, SQ-.08); T.quad((*a, -1.5), (*b, -1.5), (*b, 9.8), (*a, 9.8), LIGHT, STONE)
        w = .78; p = lambda x, y: (*(m+d*x+n*.06), y); T.quad(p(-1.8*w, 2.2), p(1.8*w, 2.2), p(1.8*w, 2.2+6.6*w), p(-1.8*w, 2.2+6.6*w), LIGHT, K, ((1.8, 10.05), (-1.8, 10.05), (-1.8, 16.65), (1.8, 16.65)))      # the lower window repeats the upper one
        T.box(m+n*.1, d, -1.5, 1.25, 2*B+.3, .3, CREAM, PLAIN); T.box(m+n*.1, d, 1.25, 1.4, 2*B+.4, .4, WHITE, PLAIN)
        for y in (17.98, 18.62, 19.62, 21.94, 22.5): T.box(m+n*.05, d, y-.05, y+.05, 2*B+.16, .16, CREAM, PLAIN)
        T.box(m+n*.12, d, 9.85, 10.05, 3.1, .35, CREAM, PLAIN)
    T.box((0, 0), (1, 0), SQ-.1, SQ+.12, 2*B+.7, 2*B+.7, WHITE, PLAIN); UP = lambda h: SQ+(h-24.6)*.93; R = 2.95; T.lathe((0, 0), [(3.9, SQ+.1), (3.2, UP(25.2))], 4, CREAM, PLAIN, a0=math.pi/4)
    KO = T.names.index('oct'); f = R*math.cos(math.pi/8); g = R*math.sin(math.pi/8)
    for i in range(8):
        t = math.pi/2+math.pi/4*i; n = np.array((math.cos(t), math.sin(t))); d = np.array((n[1], -n[0])); a, b = n*f-d*g, n*f+d*g      # a to b looks out along n
        a, b = (a, b) if T.outward(a, b)@n > 0 else (b, a); q = lambda x, y, e=0.: (*(a+(b-a)*x+n*e), y)
        T.quad(q(0, UP(24.7)), q(1, UP(24.7)), q(1, UP(33.0)), q(0, UP(33.0)), LIGHT, KO, ((-1.12, 24.75), (1.1, 24.75), (1.1, 32.95), (-1.12, 32.95)))
        if i % 2 == 0: T.quad(q(0, UP(33.0)), q(1, UP(33.0)), q(1, UP(35.2)), q(0, UP(35.2)), LIGHT, KO, ((-1.12, 33.1), (1.1, 33.1), (1.1, 35.15), (-1.12, 35.15)))
        else: T.quad(q(0, UP(33.0)), q(1, UP(33.0)), q(1, UP(35.2)), q(0, UP(35.2)), LIGHT, K, ((-1.03, 19.98), (1.03, 19.98), (1.03, 21.92), (-1.03, 21.92)))
        T.box((a+b)/2+n*.08, b-a, UP(32.95), UP(33.08), 2*g+.15, .2, WHITE, PLAIN); T.box((a+b)/2+n*.15, b-a, UP(27.0)-.12, UP(27.0)+.05, .85, .3, CREAM, PLAIN)
        a2, b2 = a+n*.03, b+n*.03; corbels(T, a2, b2, UP(35.2), 5, .36); merlons(T, a2+n*.15, b2+n*.15, UP(35.2)+1.4, 5, .72)
    y = UP(35.2)+1.4; T.lathe((0, 0), [(3.4, y), (2.2, y+.05), (2.2, y+.5)], 8, (.35, .36, .36), PLAIN)
    r = 2.85; prof = [(2.2, y+.4), (2.55, y+.9), (2.8, y+1.6), (2.85, y+2.2), (2.75, y+2.9), (2.45, y+3.6), (1.95, y+4.25), (1.3, y+4.75), (.7, y+5.05), (.5, y+5.15)]
    for (r0, h0), (r1, h1) in zip(prof, prof[1:]):      # ribbed: every other strip stands out
        for i in range(32):
            t0, t1 = 2*math.pi*i/32, 2*math.pi*(i+1)/32; tm = (t0+t1)/2; P = lambda rr, t, h: (rr*math.cos(t), rr*math.sin(t), h)
            T.quad(P(r0, t0, h0), P(r0*1.03, tm, h0), P(r1*1.03, tm, h1), P(r1, t0, h1), BLACK, PLAIN); T.quad(P(r0*1.03, tm, h0), P(r0, t1, h0), P(r1, t1, h1), P(r1*1.03, tm, h1), (.21, .22, .22), PLAIN)
    for i in range(32):      # the gilded band with points above and below
        t0, t1 = 2*math.pi*i/32, 2*math.pi*(i+1)/32; tm = (t0+t1)/2; P = lambda rr, t, h: (rr*math.cos(t), rr*math.sin(t), h); T.quad(P(2.93, t0, y+2.5), P(2.93, t1, y+2.5), P(2.8, t1, y+3.1), P(2.8, t0, y+3.1), GILT, PLAIN)
        T.tri((P(2.8, t0, y+3.1), P(2.8, t1, y+3.1), P(2.5, tm, y+3.85)), GILT, PLAIN); T.tri((P(2.93, t1, y+2.5), P(2.93, t0, y+2.5), P(2.98, tm, y+1.75 if i % 2 else y+2.05)), GILT, PLAIN)
    T.lathe((0, 0), [(.5, y+5.1), (.75, y+5.35), (.75, y+5.55), (.55, y+5.7), (.8, y+6.05), (.6, y+6.4), (.15, y+6.6), (.08, y+7.0), (.05, 43.6)], 12, BLACK, PLAIN); T.lathe((0, 0), [(.05, y+6.8), (.2, y+7.0), (.05, y+7.2)], 8, GILT, PLAIN)
    print('dome foot', round(y, 1), 'spike', round(y+7.0, 1))

V = np.concatenate([v.reshape(-1, 3)]+[np.array(m.v, float).reshape(-1, 3) for m in parts]).astype(np.float32); n = len(c)
np.savez_compressed(MODELS/'synagogue.npz', v=V, f=np.arange(len(V), dtype=np.int32).reshape(-1, 3), c=np.concatenate([c]+[(np.clip(m.c, 0, 1)*255+.5).astype(int) for m in parts]).astype(np.uint8),
                    kind=np.concatenate([kind]+[m.k for m in parts]).astype(np.int16), uv=np.concatenate([np.zeros((n, 3, 2))]+[np.array(m.uv, float) for m in parts]).astype(np.float32), names=np.array(M.names))
print('synagogue', len(V)//3, 'triangles, top', V[:, 1].max().round(1))
