"""Matthias Church: the body of tools/blender/matthias.py (matthias_base.npz) in photographed stone, and its west front and two
towers built from photographs: west.jpg (head-on), southwest.jpg. Plan from the map's building parts, proportions from a distant
picture of the whole front (24 pixels to the metre there). h is the height over the square."""
from pathlib import Path
import math
import numpy as np
import atlas
from sheet_kit import Model, STONE, ROOF, PLAIN, GLASS, LIGHT, DARK

HERE = Path(__file__).resolve().parent; MODELS = HERE.parents[1]/'tools/budapest/models'
Q = atlas.config('matthias'); F = atlas.Frame(Q['frame']); FRONT = 6.4      # the west front in the frame
z = np.load(MODELS/'matthias_base.npz'); v = z['v'].astype(float)[z['f']]; c = z['c'].astype(int)
pale = (c[:, 0] > 140) & (c[:, 1] > c[:, 0]*.9) & (c[:, 2] > c[:, 0]*.74) & (c[:, 2] < c[:, 0]*.93)
body_c = c; glass = (c[:, 0] < 40) & (c[:, 2] > 20); mark = (c[:, 0] > 250) & (c[:, 1] < 5) & (c[:, 2] > 250)
kind = np.where(mark, ROOF, np.where(pale, STONE, np.where(glass, GLASS, PLAIN))); c[mark] = 255


def roof_pattern(k=200, w=16, rows=14):
    """the glazed tiles of the great roof, drawn after a close photograph: columns of chevrons, each half a step lower than its neighbour"""
    from PIL import Image, ImageDraw
    WHITE, ORANGE, RED, GREEN, BLUE, BROWN = (226, 214, 196), (188, 112, 34), (176, 82, 44), (44, 84, 48), (104, 176, 190), (72, 38, 28)
    seq = [WHITE, RED, RED, ORANGE, BROWN, ORANGE, ORANGE, BLUE, GREEN, GREEN, ORANGE, BROWN, ORANGE, BROWN]; W, H = int(3.2*k), int(2.8*k); im = Image.new('RGB', (W, H), BROWN); d = ImageDraw.Draw(im); tw, th = W/w, H/rows
    for j in range(-1, rows+1):
        for i in range(-1, w+1):
            q, col = i % w, (i % w)//8; x = q % 8; r = (j % rows+int(abs(x-3.5))+col*7) % rows; f = 1+.12*(np.random.default_rng(100*(j % rows)+q).random()-.5)
            c0 = tuple(int(min(v*f, 255)) for v in (BROWN if x == 7 else seq[r])); X, Y = (i+(j % 2)*.5)*tw, j*th
            d.polygon([(X, Y-th*.25), (X+tw, Y-th*.25), (X+tw, Y+th*.65), (X+tw*.5, Y+th*1.05), (X, Y+th*.65)], fill=c0, outline=tuple(int(v*.55) for v in c0), width=2)
    im.save(atlas.photos('matthias')/'roof_pattern.png')


roof_pattern()


class Placed:
    """the frame seen from a part that was drawn in the photograph's own units"""
    def __init__(self, s, e, k, up): self.s, self.e, self.k, self.up = s, e, k, up
    def place(self, s, e, h): return F.place(self.s+s*self.k, self.e+e*self.k, self.up(h))


# ---- the west front between the towers and the Bela tower: drawn at 44 pixels to the metre, really 50.8
K = 44/50.8; M = Model(Placed(0, FRONT, K, lambda h: float(np.interp(h, (-9, 0, 23, 34, 46.4), (-9, 0, 20.4, 31.0, 41.8)))), Q['sheets'])
M.panel('front', (6.4, 0), (-6.4, 0), 6.4, -6.4, -9, 23.0)
M.tri(((-6.4, .05, 23.0), (6.4, .05, 23.0), (0, .05, 34.0)), LIGHT, M.names.index('front'), ((-6.4, 23.0), (6.4, 23.0), (0, 34.0)))
M.tri(((7.4, -.5, 21.0), (-7.4, -.5, 21.0), (0, -.5, 33.6)), LIGHT, STONE)
for k in (-1, 1):
    M.bar((k*6.6, .15, 23.0), (0, .15, 34.2), .45); M.spire((k*6.3, .1), 22.6, .8, 6.0)
    for i in range(1, 12): f = i/12; M.box((k*6.6*(1-f), .15), (1, 0), 23.0+11.2*f+.2, 23.0+11.2*f+.6, .26, .3)
M.bar((0, .1, 34.0), (0, .1, 36.0), .2); M.box((0, .1), (1, 0), 35.0, 35.3, .9, .2)
M.panel('porch', (4.4, 1.5), (-4.7, 1.5), 4.4, -4.7, -9, 10.0)
for a, b in (((4.4, 0), (4.4, 1.5)), ((-4.7, 1.5), (-4.7, 0))): M.quad((*b, -9), (*a, -9), (*a, 10.0), (*b, 10.0)); M.quad((*a, -9), (*b, -9), (*b, 10.0), (*a, 10.0))
M.quad((2.0, 1.53, -9), (-2.1, 1.53, -9), (-2.1, 1.53, 4.6), (2.0, 1.53, 4.6), (.15, .11, .09), PLAIN)
M.bar((-.05, 1.57, -.3), (-.05, 1.57, 4.6), .1, DARK); M.bar((2.1, 1.58, 4.65), (-2.2, 1.58, 4.65), .3, (.72, .69, .60))
for x in (-2.15, -2.6, -3.05, 2.05, 2.5, 2.95): M.lathe((x, 1.6), [(.17, -9), (.17, 4.5), (.26, 4.9)], 6)      # colonnettes of the door
M.quad((-4.9, 1.7, 9.9), (4.6, 1.7, 9.9), (4.6, 0, 10.7), (-4.9, 0, 10.7), (.33, .50, .43), PLAIN)
U0, U1 = -18.4, -6.4      # the Bela tower: every side shows the west photograph
for a, b, u0, u1 in (((U1, 0), (U0, 0), U1, U0), ((U0, 0), (U0, -11), U1, U0), ((U1, -11), (U1, 0), U0, U1), ((U0, -11), (U1, -11), U1, U0)): M.panel('bela', a, b, u0, u1, -9, 24.3)
M.box((-12.4, -5.5), (1, 0), 24.0, 24.5, 12.3, 11.3, LIGHT)
M.lathe((-12.4, -5.5), [(4.7, 24.4), (3.2, 30.5), (.75, 39.0)], 8, LIGHT, sheet=('spire', -12.4)); M.lathe((-12.4, -5.5), [(.75, 39.0), (.1, 41.8)], 8, (.45, .25, .14), PLAIN)
for x in (-16.4, -8.4):
    for y in (-2.0, -9.0): M.lathe((x, y), [(1.75, 24.4), (.06, 31.8)], 8, LIGHT, sheet=('spire', -16.4)); M.bar((x, y, 31.6), (x, y, 33.6), .1, DARK)
M.bar((-12.4, -5.5, 41.4), (-12.4, -5.5, 46.4), .14, DARK); M.bar((-13.1, -5.5, 44.6), (-11.7, -5.5, 44.6), .12, DARK); M.bar((-12.9, -5.5, 45.4), (-11.9, -5.5, 45.4), .12, DARK)

# ---- the Matthias tower round its axis: x to the south, y to the west, heights as read off west.jpg at 47.7 pixels to the metre
UP = lambda h: float(np.interp(h, (-9, 0, 7.5, 16.9, 26.9, 37.0, 60.0, 80.0), (-9, 0, 7.1, 16.1, 25.9, 35.5, 56.4, 74.8)))
T = Model(Placed(9.2, FRONT-5.92*.9, .9, UP), Q['sheets']); H = 2.45; R = H*(1+math.sqrt(2)); MID = 10.77
turn = lambda i: (math.cos(math.pi/4*i), math.sin(math.pi/4*i))      # side i looks along +y turned by i/8: even = square to the church


def side(i, r, half):
    """the ends of face i, left and right swapped so that it looks out"""
    a = math.pi/2+math.pi/4*i; n = np.array((math.cos(a), math.sin(a))); d = np.array((n[1], -n[0])); return n*r+d*half, n*r-d*half, n, d


# the foot: square, with narrow windows, buttresses and the corner turret
B = 5.7
for n_, (a, b) in enumerate((((4.6, B), (-4.4, B)), ((B+.2, -B), (B+.2, B)), ((-B, B), (-B, -B)), ((-B, -B), (B+.2, -B)))):
    if n_ < 2:
        a, b = np.array(a, float), np.array(b, float); d = (b-a)/np.hypot(*(b-a)); m = (a+b)/2+d*(.3 if n_ == 0 else 0)
        T.panel('foot', m-d*3.2, m+d*3.2, 3.2, -3.2, -9, 17.0); T.quad((*a, -9), (*(m-d*3.2), -9), (*(m-d*3.2), 17.0), (*a, 17.0)); T.quad((*(m+d*3.2), -9), (*b, -9), (*b, 17.0), (*(m+d*3.2), 17.0))
    else: T.quad((*a, -9), (*b, -9), (*b, 17.0), (*a, 17.0))
T.lathe((.1, 0), [(B*1.414+.25, 16.7), (B*1.414+.25, 17.0), (R*1.36, 18.2)], 4, a0=math.pi/4)
for y, o in ((7.5, .25), (.9, .3)): T.lathe((.1, 0), [(B*1.414, y-.3), (B*1.414+o, y-.1), (B*1.414+o, y), (B*1.414, y+.25)], 4, a0=math.pi/4)


def post(name, c, n, half, deep, y1):
    """a buttress: its front and its sides show the drawing"""
    n = np.array(n, float); d = np.array((n[1], -n[0])); c = np.array(c, float); l, r = c+d*half, c-d*half; q = Q['sheets'][name]['u'][1]-.03
    for y0, h1, k in ((-9, 7.5, 1.0), (7.5, y1, .8)):
        f = n*deep*k; T.panel(name, l+f, r+f, q, -q, y0, h1); T.panel(name, r+f, r, q*.6, -q*.6, y0, h1); T.panel(name, l, l+f, q*.6, -q*.6, y0, h1)
        T.quad((*(l+f+n*.1), h1), (*(r+f+n*.1), h1), (*(r+n*deep*.2), h1+.9), (*(l+n*deep*.2), h1+.9))
    T.box(c+n*deep/2, d, -9, .9, half*2+.3, deep+.3)


post('butt', (-3.6, B), (0, 1), .95, 1.15, 17.0); T.spire((-3.6, B+.45), 16.5, .75, 6.6)
post('cw', (5.35, B), (0, 1), 1.0, 1.5, 17.0); post('cw', (B+.2, 5.2), (1, 0), 1.0, 1.9, 17.0); post('butt', (B+.2, -4.6), (1, 0), .95, 1.2, 17.0); T.spire((B+.7, -4.6), 16.5, .75, 6.6)
for i in range(8):      # the corner turret with its stone cap
    a, b = [np.array((6.9, 4.4))+1.75*np.array((math.cos(t), math.sin(t))) for t in (math.pi/8+math.pi/4*(i+1), math.pi/8+math.pi/4*i)]; T.panel('ct', a, b, .72, -.72, -9, 23.6)
T.lathe((6.9, 4.4), [(1.75, 23.5), (2.0, 23.8), (2.0, 24.1), (1.7, 24.3), (.75, 27.4), (.62, 27.6), (.8, 28.0), (.5, 28.3), (.07, 30.6)], 8)
for i in range(8): t = math.pi/8+math.pi/4*i; T.spire((6.9+1.75*math.cos(t), 4.4+1.75*math.sin(t)), 23.3, .3, 2.6)
for c, y0, y1 in (((4.75, 5.35), 17.0, 36.0), ((5.75, 4.9), 17.0, 28.5), ((3.9, 6.1), 17.0, 28.0), ((6.4, 6.3), 17.0, 26.0), ((5.2, 6.8), 17.0, 25.0), ((6.0, -4.75), 17.0, 33.0), ((6.8, -3.9), 17.0, 27.0)):      # clustered pinnacles
    w = .95 if y1 > 32 else .6; m = y0+(y1-y0)*.5; T.box(c, (1, 0), y0-.5, m, w, w); T.spire(c, m-.3, w*.92, y1-m+.3)
    for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1)): T.spire((c[0]+i*w*.5, c[1]+j*w*.5), y0+(y1-y0)*.2, w*.34, (y1-y0)*.42)

# the eight-sided shaft: three rows of windows, on the slanting sides the third row from the other photograph
bow = lambda n, y, o: T.lathe((0, 0), [(R/math.cos(math.pi/8), y-.35), ((R+o)/math.cos(math.pi/8), y-.1), ((R+o)/math.cos(math.pi/8), y+.06), (R/math.cos(math.pi/8), y+.4)], 8, a0=math.pi/8)
for i in range(8):
    a, b, n, d = side(i, R, H); even = i % 2 == 0
    T.panel('face', a, b, MID+H, MID-H, 17.2, 53.0 if even else 37.2)
    if not even: T.panel('diag', a, b, H, -H, 37.2, 53.0)
    for y0, y1 in ((17.5, 26.5), (27.2, 36.5), (37.3, 49.5)): T.bar((*(a+n*.02), y0), (*(a+n*.02), y1), .42)      # shafts at the corners
    for y0, y1, tip in ((33.0, 34.6, 37.0), (43.0, 45.0, 47.6)):      # ogee hoods with crockets
        P_ = [(-1.95, y0), (-1.65, y0+1.2), (-1.0, y1+.1), (-.35, y1+.9), (0, tip)]
        for k in (-1, 1):
            for (x0, h0), (x1, h1) in zip(P_, P_[1:]):
                p, q = n*(R+.12)+d*x0*k, n*(R+.12)+d*x1*k; T.bar((*p, h0), (*q, h1), .2); T.box((p+q)/2+n*.1, d, (h0+h1)/2+.05, (h0+h1)/2+.35, .24, .24)
        T.box(n*(R+.15), d, tip-.1, tip+.5, .34, .3)
    for x in np.linspace(-H+.35, H-.35, 7): T.box(n*(R+.1)+d*x, d, 26.0, 26.5, .3, .3); T.box(n*(R+.12)+d*x, d, 52.2, 52.9, .22, .34)
    # pierced parapet of the crown
    for y, w in ((53.1, .3), (54.1, .22)): T.bar((*(a+n*.12), y), (*(b+n*.12), y), w)
    for x in np.linspace(-H, H, 9): T.box(n*(R+.12)+d*x, d, 53.0, 54.1, .13, .16)
    for x0, x1 in zip(np.linspace(-H, H, 9), np.linspace(-H, H, 9)[1:]): T.bar((*(n*(R+.12)+d*x0), 53.1), (*(n*(R+.12)+d*x1), 54.1), .09)
    T.spire(a+n*.1, 52.4, .42, 4.0); u = a/np.hypot(*a); T.bar((*(a+u*.1), 49.9), (*(a+u*.8), 50.1), .3); T.bar((*(a+u*.7), 50.05), (*(a+u*1.4), 50.35), .2); T.box(a+u*1.4, u, 50.2, 50.55, .3, .26)      # pinnacle and gargoyle at the corner
    if even:      # a bay window hangs on each square side
        q = n*(R-.1); a0 = math.pi/8
        T.lathe(q, [(.15, 46.6), (1.25, 48.3), (1.25, 54.4)], 8, sheet=('oriel', 10.9)); T.lathe(q, [(1.25, 54.3), (1.4, 54.5), (1.4, 54.8), (.62, 55.6), (.05, 58.6)], 8)
        for j in range(8):
            t = a0+math.pi/4*j; p = q+1.28*np.array((math.cos(t), math.sin(t)))
            if p@n > R: T.spire(p, 54.0, .2, 2.0); T.bar((*p, 48.3), (*p, 54.3), .16)
        for y in (48.3, 51.2): T.lathe(q, [(1.25, y-.1), (1.4, y), (1.4, y+.15), (1.25, y+.25)], 8)
for y, o in ((26.9, .3), (37.0, .3), (52.95, .35)): bow(0, y, o)
T.flat([tuple(side(i, R, H)[0]) for i in range(8)], [], 53.0, LIGHT)

# the open lantern round its core
RL = 3.85; HL = RL*math.tan(math.pi/8)
T.lathe((0, 0), [(2.3, 53.0), (2.1, 60.0)], 8)
for i in range(8):
    a, b, n, d = side(i, RL, HL); T.box(a*.985, d, 53.0, 60.0, .42, .42)
    for x in (-.36, .36): T.box(n*(RL-.12)+d*x, d, 53.0, 58.2, .15, .18)
    K_ = T.names.index('diag'); f = lambda x, h: (-.61+x*1.05, h)      # the tracery over the lights
    for x0, x1 in ((-HL+.2, -.36), (-.36, .36), (.36, HL-.2)):
        m, w = (x0+x1)/2, (x1-x0)/2; arc = [(m-w, 57.6), (m-w*.75, 58.3), (m, 58.9), (m+w*.75, 58.3), (m+w, 57.6)]
        for p, q in zip(arc, arc[1:]): g = [(p[0], p[1]), (q[0], q[1]), (q[0], 60.0), (p[0], 60.0)]; T.quad(*[(*(n*(RL-.05)+d*x), h) for x, h in g][::-1], LIGHT, K_, [f(-x, h) for x, h in g][::-1])
        for p, q in zip(arc, arc[1:]): T.bar((*(n*RL+d*p[0]), p[1]), (*(n*RL+d*q[0]), q[1]), .14)
    o = n*(RL+.3)      # the crown: concave gables with pinnacles between
    for k in (-1, 1):
        g = [(HL+.1, 61.4), (HL*.62, 60.7), (HL*.3, 60.75), (0, 61.9)]
        for p, q in zip(g, g[1:]): T.quad((*(o+d*k*p[0]), 60.0), (*(o+d*k*q[0]), 60.0), (*(o+d*k*q[0]), q[1]), (*(o+d*k*p[0]), p[1])); T.bar((*(o+d*k*p[0]), p[1]), (*(o+d*k*q[0]), q[1]), .2)
        for x, y in ((HL*.8, 61.1), (HL*.45, 60.8), (HL*.18, 61.3)): T.box(o+d*k*x, d, y, y+.32, .22, .22)
    T.box(o, d, 61.8, 62.6, .16, .16); T.box(o, d, 62.2, 62.4, .5, .16)
    for x in np.linspace(-HL*.8, HL*.8, 6): T.box(o+n*.04+d*x, d, 60.05, 60.5, .1, .1, (.52, .49, .43))
    T.spire(a*1.08, 59.6, .36, 3.0); u = a/np.hypot(*a); T.bar((*(a*1.05), 59.7), (*(a+u*1.1), 59.95), .18); T.box(a+u*1.1, u, 59.85, 60.1, .24, .2)
T.lathe((0, 0), [(4.2, 59.7), (4.6, 59.9), (4.6, 60.15), (4.2, 60.3), (2.3, 60.6)], 8)

# the spire, its crockets and the finial
T.lathe((0, 0), [(2.25, 60.3), (2.05, 62.0), (1.45, 68.8)], 8, sheet=('crown', 10.7)); T.lathe((0, 0), [(1.45, 68.8), (.86, 75.4)], 8)
for i in range(8):
    t = math.pi/8+math.pi/4*i; u = np.array((math.cos(t), math.sin(t))); w = (-u[1], u[0]); T.bar((*(u*2.05), 62.0), (*(u*.86), 75.4), .16)
    for y in np.arange(61.8, 75.0, .82): r = np.interp(y, (60.3, 62.0, 75.4), (2.25, 2.05, .86)); T.bar((*(u*r), y), (*(u*(r+.36)), y+.26), .24); T.box(u*(r+.38), w, y+.2, y+.46, .22, .2)
T.lathe((0, 0), [(.86, 75.4), (1.05, 75.7), (1.05, 76.0), (.72, 76.2), (.55, 77.0)], 8)
for y, r, s in ((77.2, 1.15, .55), (78.4, .8, .42)):
    for i in range(8): t = math.pi/4*i; u = np.array((math.cos(t), math.sin(t))); T.bar((*(u*.3), y-.3), (*(u*r), y+.2), .28); T.box(u*r, (-u[1], u[0]), y, y+s, s, s*.8)
T.lathe((0, 0), [(.55, 77.0), (.5, 78.0), (.42, 79.2)], 8); T.lathe((0, 0), [(.42, 79.2), (.5, 79.6), (.3, 80.0), (.02, 80.1)], 8, (.40, .58, .50), PLAIN)

# the stair turret at the north-west corner
SC = (-4.25, 4.35); T.lathe(SC, [(1.42, 17.0), (1.42, 53.2)], 8, sheet=('stair', 6.5)); T.lathe(SC, [(1.42, 53.1), (1.6, 53.3), (1.6, 53.6), (1.05, 53.9), (1.05, 55.6), (1.2, 55.8), (.72, 56.6), (.08, 61.3)], 8)
for y in (26.9, 37.0): T.lathe(SC, [(1.42, y-.3), (1.66, y-.1), (1.66, y+.05), (1.42, y+.3)], 8)
for i in range(8):
    t = math.pi/8+math.pi/4*i; u = np.array((math.cos(t), math.sin(t))); T.spire(np.add(SC, u*1.45), 52.8, .26, 2.6)
    for y0, y1 in ((23.6, 26.6), (33.4, 36.7), (43.0, 45.4), (50.4, 53.0)): T.spire(np.add(SC, u*1.42), y0, .24, y1-y0)
    for y in np.arange(57.0, 60.8, .6): r = np.interp(y, (56.6, 61.3), (.72, .08)); T.box(np.add(SC, u*(r+.1)), (-u[1], u[0]), y, y+.25, .18, .2)

parts = [M, T]; V = np.concatenate([v.reshape(-1, 3)]+[np.array(m.v, float).reshape(-1, 3) for m in parts]).astype(np.float32); n = len(body_c)
C = np.concatenate([body_c]+[(np.clip(m.c, 0, 1)*255+.5).astype(int) for m in parts]).astype(np.uint8)
np.savez_compressed(MODELS/'matthias.npz', v=V, f=np.arange(len(V), dtype=np.int32).reshape(-1, 3), c=C, kind=np.concatenate([kind]+[m.k for m in parts]).astype(np.int16),
                    uv=np.concatenate([np.zeros((n, 3, 2))]+[np.array(m.uv, float) for m in parts]).astype(np.float32), names=np.array(M.names))
print('matthias', len(C), 'triangles; body', n, 'front', len(M.c), 'tower', len(T.c), 'top', V[:, 1].max().round(1))
