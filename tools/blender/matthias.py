"""Matthias Church without its west front and towers (those: tools/hybrid/matthias_model.py), on the plan of the map's building parts.
  Blender -b --factory-startup -P tools/blender/matthias.py [-- preview_folder]
writes tools/budapest/models/matthias.npz, which landmarks.py puts into the city. h is the height over the square."""
import math, sys
from pathlib import Path
import numpy as np
sys.path.insert(0, str(Path(__file__).parent)); sys.dont_write_bytecode = True
from stone import *
import stone

stone.STONE, stone.TRIM, stone.SHADE = (.81, .775, .685), (.855, .825, .74), (.68, .645, .555)
STONE, TRIM, SHADE = stone.STONE, stone.TRIM, stone.SHADE
ORANGE, GOLDT, GREEN, BROWN, CREAM = (.66, .39, .18), (.73, .58, .26), (.21, .36, .26), (.38, .19, .13), (.77, .72, .57)
COPPER, SLATE, GILT = (.37, .56, .48), (.21, .23, .235), (.75, .58, .20)

# the church's own frame: s along the nave from the apse (east) to the west front, t across, to the north
D = np.array((-22.0, 9.0)); D /= np.linalg.norm(D); N = np.array((-D[1], D[0])); A = np.array((-1545.5, -505.6))
HW = 6.6; OW = 13.2; AISLE, EAVE, RIDGE = 16.6, 19.0, 28.6; WF = 42.6; CH = 11.4      # plan from the map's parts, heights from photographs; CH: length of the choir


def at(s, t): return A+D*s+N*t


def p3(s, t, h): q = at(s, t); return P(q[0], h, q[1])


def v3(s, t, h): o = D*s+N*t; return (o[0], h, o[1])


def wall(a, b, h0, h1, o, col=None, block=1.7, course=.62):
    seg_wall(a, b, h0, h1, o, col or STONE, block, course)


def arc_pts(w, spring, n=7, k=1.0):
    """a pointed arch of width w from the left spring to the right one, as (offset, height)"""
    R = w*k; cx = R-w/2; top = math.acos(cx/R)
    left = [(cx-R*math.cos(top*i/n), spring+R*math.sin(top*i/n)) for i in range(n+1)]
    return left+[(-x, h) for x, h in left[-2::-1]]


def panel(c, d, o, pts, col, proud):
    mid = (sum(x for x, _ in pts)/len(pts), sum(h for _, h in pts)/len(pts))
    def v(x, h): q = c+d*x+o*proud; return P(q[0], h, q[1])
    for (a, ha), (b, hb) in zip(pts, pts[1:]+pts[:1]): quad(v(*mid), v(a, ha), v(b, hb), v(b, hb), col, (o[0], 0, o[1]))


def bar(c, d, o, a, b, th, proud, col=None, side=True):
    """a stone rib on a wall from point a to b, given as (offset, height)"""
    col = col or TRIM; a, b = np.array(a, float), np.array(b, float); u = b-a; l = np.linalg.norm(u)
    if l < 1e-4: return
    n = np.array((-u[1], u[0]))/l*th/2
    def v(q, e): r = c+d*q[0]+o*e; return P(r[0], q[1], r[1])
    quad(v(a+n, proud), v(b+n, proud), v(b-n, proud), v(a-n, proud), col, (o[0], 0, o[1]))
    if side:
        for s in (1, -1): quad(v(a+n*s, proud), v(b+n*s, proud), v(b+n*s, proud-th*.8), v(a+n*s, proud-th*.8), stone.SHADE, (d[0]*n[0]*s, n[1]*s, d[1]*n[0]*s))


def ring(c, d, o, x, h, r, th, proud, n=12, col=None):
    for i in range(n):
        t0, t1 = TAU*i/n, TAU*(i+1)/n; bar(c, d, o, (x+r*math.cos(t0), h+r*math.sin(t0)), (x+r*math.cos(t1), h+r*math.sin(t1)), th, proud, col, False)


def gothic(c, d, o, w, sill, h, lights=3, depth=.0, hood=False):
    """a pointed window with mullions and tracery; h is the height to its point"""
    c, d, o = np.array(c, float), np.array(d, float), np.array(o, float)
    spring = sill+h-w*.866
    pts = [(-w/2, sill)]+arc_pts(w, spring)+[(w/2, sill)]
    panel(c, d, o, pts, stone.GLASS, .05+depth)
    for grow, th, pr in ((0.12, .22, .22), (.34, .2, .34)):
        q = [(-w/2-grow, sill)]+arc_pts(w+grow*2, spring)+[(w/2+grow, sill)]
        for a, b in zip(q, q[1:]): bar(c, d, o, a, b, th, pr+depth)
    bar(c, d, o, (-w/2-.55, sill), (w/2+.55, sill), .3, .42+depth)
    lw = w/lights
    for i in range(1, lights): x = -w/2+lw*i; bar(c, d, o, (x, sill), (x, spring), .14, .18+depth)
    for i in range(lights):
        x = -w/2+lw*(i+.5); q = arc_pts(lw, spring-lw*.5, 4)
        for a, b in zip(q, q[1:]): bar(c, d, o, (x+a[0], a[1]), (x+b[0], b[1]), .1, .16+depth, side=False)
    if w > 1.3:
        r = w*.22; ring(c, d, o, 0, spring+w*.36, r, .11, .17+depth)
        for i in range(4): t = TAU*i/4+TAU/8; ring(c, d, o, r*.45*math.cos(t), spring+w*.36+r*.45*math.sin(t), r*.4, .06, .15+depth, 8)
    if lights > 1 and h > 6: bar(c, d, o, (-w/2, sill+(spring-sill)*.5), (w/2, sill+(spring-sill)*.5), .14, .17+depth)
    if hood: gablet(c, d, o, w*1.35, spring+w*.55, w*1.05, .3+depth)


def gablet(c, d, o, w, h, height, proud):
    """the steep little gable over a window or door, with crockets and a finial"""
    for s in (-1, 1):
        bar(c, d, o, (s*w/2, h), (0, h+height), .22, proud+.1)
        for f in (.25, .5, .75): q = c+d*s*(w/2*(1-f)+.14)+o*(proud+.05); box(q, d, h+height*f, h+height*f+.28, .2, .16, stone.TRIM)
    q = c+o*proud; finial((q[0], q[1]), h+height, .5)


def spirelet(p, h, s, height, col=None):
    """a pinnacle: square shaft with four gablets and a crocketed point"""
    col = col or stone.TRIM; body = height*.38
    box(p, D, h, h+body, s, s, col)
    for u in (D, -D, N, -N):
        c = p+u*s*.52; e = np.array((-u[1], u[0]))
        def v(x, y): q = c+e*x; return P(q[0], y, q[1])
        quad(v(-s*.55, h+body*.85), v(s*.55, h+body*.85), v(0, h+body+s*.9), v(0, h+body+s*.9), stone.TRIM, (u[0], 0, u[1]))
        bar(c, e, u, (0, h+body*.2), (0, h+body*.7), s*.22, .02, stone.SHADE, False)
    a0 = math.atan2(D[1], D[0])+TAU/8
    lathe((p[0], p[1]), [(s*.62, h+body), (.04, h+height)], 4, col, a0, a0+TAU)
    for i in range(1, 5):
        f = i/5.5; r = s*.62*(1-f)+.04
        for k in range(4): t = a0+TAU*k/4; box((p[0]+math.cos(t)*r, p[1]+math.sin(t)*r), D, h+body+(height-body)*f, h+body+(height-body)*f+s*.22, s*.2, s*.2, stone.TRIM)
    finial((p[0], p[1]), h+height, s*.55)


def buttress(p, o, h0, h1, w, depth, pin=4.5):
    """a stepped buttress against a wall at p, reaching out along o"""
    p, o = np.array(p, float), np.array(o, float); e = np.array((-o[1], o[0]))
    steps = [(h0, h0+(h1-h0)*.42, depth), (h0+(h1-h0)*.42, h0+(h1-h0)*.75, depth*.72), (h0+(h1-h0)*.75, h1, depth*.48)]
    for i, (y0, y1, dp) in enumerate(steps):
        for s in (-1, 1): wall(p+e*s*w/2, p+e*s*w/2+o*dp, y0, y1, e*s, block=.9)
        wall(p+o*dp-e*w/2, p+o*dp+e*w/2, y0, y1, o, block=.9)
        nxt = steps[i+1][2] if i < 2 else 0.0
        def v(x, out, y): q = p+e*x+o*out; return P(q[0], y, q[1])
        quad(v(-w/2-.1, dp+.14, y1-.1), v(w/2+.1, dp+.14, y1-.1), v(w/2+.1, nxt, y1+(dp-nxt)*1.1), v(-w/2-.1, nxt, y1+(dp-nxt)*1.1), stone.TRIM, (o[0], .7, o[1]))
        for s in (-1, 1): quad(v(s*w/2, dp, y1), v(s*w/2, nxt, y1), v(s*w/2, nxt, y1+(dp-nxt)*1.1), v(s*w/2, nxt, y1+(dp-nxt)*1.1), stone.STONE, (e[0]*s, 0, e[1]*s))
    bar(p+o*depth, e, o, (0, h0+(h1-h0)*.46), (0, h0+(h1-h0)*.62), w*.4, .02, stone.SHADE, False)
    if pin: spirelet(p+o*depth*.28, h1-.3, w*.72, pin)


def eaves(a, b, o, h):
    """the frieze of small pointed arches, the coping and the green gutter under a roof"""
    a, b, o = np.array(a, float), np.array(b, float), np.array(o, float); l = np.linalg.norm(b-a); d = (b-a)/l
    n = max(int(l/.75), 1); w = l/n
    for i in range(n):
        c = a+d*w*(i+.5)
        q = arc_pts(w*.82, h-.75, 3)
        for u, v in zip(q, q[1:]): bar(c, d, o, u, v, .1, .14, side=False)
        box(c+d*w*.5+o*.09, d, h-1.05, h-.72, .13, .2, stone.TRIM, False)
    box((a+b)/2+o*.12, d, h-.2, h+.12, l+.2, .5, stone.TRIM)
    box((a+b)/2+o*.24, d, h+.12, h+.3, l+.2, .34, COPPER)


def pattern(u, v, plain=False):
    fu, fv = (u/3.1) % 1-.5, (v/3.4) % 1-.5; k = abs(fu)+abs(fv)
    if plain: return GREEN if (v % 2.4) < .42 else ORANGE
    if k < .13: return GREEN
    if k < .23: return CREAM
    if k < .40: return ORANGE
    if k < .50: return BROWN
    if k < .60: return GOLDT
    if k < .70: return GREEN
    return ORANGE


MARK = (1.0, 0.0, 1.0)      # wears the drawn tile pattern (tools/hybrid/matthias_model.py)
RED = (.62, .20, .13)
FLOWER = ('.WW.', 'WBBW', '.WW.')


def tiled(e0, e1, r0, r1, out):
    """a plane of glazed tiles between the eave e0-e1 and the ridge r0-r1 (points x, h, z): flower bands at the foot and the top, an orange edge at the ridge"""
    e0, e1, r0, r1 = (np.array(q, float) for q in (e0, e1, r0, r1)); sl = max(np.linalg.norm(r0-e0), np.linalg.norm(r1-e1)); up = np.linalg.norm(r1-r0) > 1.0
    at_ = lambda f, g: tuple((e0+(r0-e0)*f)*(1-g)+(e1+(r1-e1)*f)*g)
    def strip(y0, y1, col): quad(at_(y0/sl, 0), at_(y0/sl, 1), at_(y1/sl, 1), at_(y1/sl, 0), col, out)
    def flowers(y):
        for j in range(3):
            f = (y+(j+.5)*.24)/sl; w = np.linalg.norm(np.array(at_(f, 1))-np.array(at_(f, 0))); n = max(int(w/.25), 1)
            for i in range(n):
                k = FLOWER[j][i % 4]; col = CREAM if k == 'W' else BROWN if k == 'B' else (RED, GREEN)[i//4 % 2]; f0, f1 = (y+j*.24)/sl, (y+(j+1)*.24)/sl
                quad(at_(f0, i/n), at_(f0, (i+1)/n), at_(f1, (i+1)/n), at_(f1, i/n), jit(col, .05), out)
    if sl < 3: strip(0, sl, MARK); return
    strip(0, .3, ORANGE); flowers(.3); strip(1.02, 1.2, BROWN)
    if up: strip(1.2, sl-1.7, MARK); strip(sl-1.7, sl-1.5, BROWN); flowers(sl-1.5); strip(sl-.78, sl, ORANGE)
    else: strip(1.2, sl, MARK)


def crest(a, b, h):
    """the cresting along a ridge"""
    a, b = np.array(a, float), np.array(b, float); l = np.linalg.norm(b-a); d = (b-a)/l
    box((a+b)/2, d, h-.1, h+.14, l, .3, ORANGE)
    for i in range(int(l/.9)): q = a+d*(i+.5)*l/int(l/.9); box(q, d, h+.14, h+.34, .12, .1, ORANGE)


def cross_gable(s, t0, t1, half, h_eave, h_top, turret=False):
    """a gable standing out of the aisle wall at t0 (outer face) with its roof running back to t1"""
    side = 1 if t0 > 0 else -1; o = N*side; c = at(s, t0)
    wall(at(s-half, t0), at(s+half, t0), AISLE-.2, h_eave, o)
    def v(x, h, e=0.0): q = at(s+x, t0)+o*e; return P(q[0], h, q[1])
    quad(v(-half, h_eave), v(half, h_eave), v(0, h_top), v(0, h_top), jit(stone.STONE), (o[0], 0, o[1]))
    back = at(s, t1)
    for k in (-1, 1):
        r = D*k
        tiled(v(half*k, h_eave, .25), P(*(at(s+half*k, t1)[:1]), h_eave, at(s+half*k, t1)[1]), v(0, h_top, .25), P(back[0], h_top, back[1]), (r[0], 1, r[1]))
        bar(c, D, o, (k*(half+.15), h_eave), (0, h_top+.15), .34, .36)
        for f in (.2, .4, .6, .8): q = c+D*k*(half*(1-f)+.25)+o*.25; box(q, D, h_eave+(h_top-h_eave)*f, h_eave+(h_top-h_eave)*f+.45, .28, .28, stone.TRIM)
    finial((c[0]+o[0]*.2, c[1]+o[1]*.2), h_top, .9)
    if h_top-h_eave > 5:
        ring(c, D, o, 0, h_eave+(h_top-h_eave)*.62, .7, .18, .16)
        panel(c, D, o, [(.62*math.cos(TAU*i/12), h_eave+(h_top-h_eave)*.62+.62*math.sin(TAU*i/12)) for i in range(12)], stone.GLASS, .06)
        for x in (-1.15, 0, 1.15): gothic(c+D*x, D, o, .75, h_eave-.4, 2.6, 1)
    else:
        gothic(c, D, o, .9, h_eave-.3, (h_top-h_eave)*.62, 1)


def stair_turret(p, h1, r=1.25):
    courses((p[0], p[1]), r, -8, h1, 8, stone.STONE, .7)
    for h in (6.0, 12.0, h1-4.5):
        if h < h1-2: moulding((p[0], p[1]), r, h, .12, .25, 8)
    for k in range(8):
        q, d, o = on_round((p[0], p[1]), r*.93, TAU*(k+.5)/8); gothic(q, d, o, .5, h1-3.2, 2.3, 1, -.02)
    moulding((p[0], p[1]), r, h1, .3, .45, 8)
    for k in range(8): q = on_round((p[0], p[1]), r+.15, TAU*k/8)[0]; spirelet(q, h1+.4, .24, 1.7)
    lathe((p[0], p[1]), [(r*.95, h1+.45), (.06, h1+7.5)], 8, stone.TRIM)
    finial((p[0], p[1]), h1+7.5, .7)


# ---------------------------------------------------------------- the nave and aisles, four bays
BUT = [1.2, 10.0, 18.2, 26.0, 33.8]
for side in (-1, 1):
    o = N*side; t = OW*side; E1 = 33.8 if side > 0 else WF-8
    wall(at(0, t), at(E1, t), -9, AISLE, o)
    box(at(E1/2, t+side*.16), D, -9, 1.3, E1, .5, stone.SHADE); box(at(E1/2, t+side*.2), D, 4.2, 4.5, E1, .46, stone.TRIM)
    eaves(at(0, t), at(E1, t), o, AISLE); box(at(E1/2, t+side*.45), D, AISLE-.05, AISLE+.3, E1, .4, COPPER)
    for s in BUT:
        if side < 0 and s == 26.0: buttress(at(s, t), o, -9, AISLE-.8, 1.1, 1.2, 6.0); continue
        if s < 33: buttress(at(s, t), o, -9, AISLE-.8, 1.3, 2.3, 6.0); box(at(s, t+side*1.5), D, -9, 6.2, 1.7, 3.2, stone.STONE); spirelet(at(s, t+side*.3), AISLE-.6, 1.0, 7.4)
    for s0, s1 in zip(BUT, BUT[1:]):
        s = (s0+s1)/2; w = (s1-s0)/2
        if not (side < 0 and s0 == 1.2):
            if side < 0 and s0 < 26: gothic(at(s, t), D, o, 3.1, 4.8, 10.6, 4)
            elif side > 0: gothic(at(s, t), D, o, 1.5, 12.2, 3.2, 2); ring(at(s, t), D, o, 0, 14.0, 1.0, .2, .18)
        # its own hipped roof, running into the great one
        t0 = side*(OW+.5); tp = side*7.8; H1 = RIDGE-1.6
        if side < 0 and s0 == 1.2: continue
        tiled(p3(s-w, t0, AISLE+.2), p3(s+w, t0, AISLE+.2), p3(s, tp, H1), p3(s, tp, H1), (o[0], .8, o[1]))
        for k in (-1, 1): tiled(p3(s+k*w, t0, AISLE+.2), p3(s+k*w, 0, RIDGE-4.5), p3(s, tp, H1), p3(s, 0, H1), (D[0]*k, 1, D[1]*k))
        q = at(s, tp); box(q, D, H1, H1+1.5, .12, .12, SLATE); finial((q[0], q[1]), H1+1.3, .7)
        for k in (-1, 1):      # small copper dormers
            c = at(s+k*w*.52, t0-side*2.0); h = AISLE+1.75
            quad(P(*(c-D*.5)[:1], h, (c-D*.5)[1]), P(*(c+D*.5)[:1], h, (c+D*.5)[1]), P(c[0], h+1.2, c[1]), P(c[0], h+1.2, c[1]), COPPER, (o[0], 0, o[1]))
            for j in (-1, 1): b = c+D*.55*j; r = c-o*1.6; quad(P(b[0], h, b[1]), P(c[0], h+1.25, c[1]), P(r[0], h+1.25, r[1]), P(r[0], h+1.25, r[1]), COPPER, (D[0]*j, 1, D[1]*j))
for side in (-1, 1):      # the great roof over nave and choir
    o = N*side
    tiled(p3(-CH, side*(HW+.55), EAVE), p3(WF, side*(HW+.55), EAVE), p3(-CH, 0, RIDGE), p3(WF, 0, RIDGE), (o[0], 1, o[1]))
    wall(at(-CH, side*HW), at(0, side*HW), -9, EAVE, o); eaves(at(-CH, side*HW), at(0, side*HW), o, EAVE); box(at(-CH/2, side*(HW+.5)), D, EAVE-.25, EAVE+.1, CH, .35, COPPER)
    for s in (-2.8, -8.4): gothic(at(s, side*HW), D, o, 1.0, 12.6, 3.0, 2); ring(at(s, side*HW), D, o, 0, 15.6, 1.1, .22, .2, 14)
    buttress(at(-5.6, side*HW), o, -9, EAVE-1, 1.0, 1.4, 5.0)
crest(at(-CH, 0), at(WF-.6, 0), RIDGE)

# ---------------------------------------------------------------- the apse and the two little apses beside it
def apse(c_s, c_t, r, h, roof_h, faces, win_w, sill, win_h, pin):
    ang = [-math.pi/2+math.pi*i/faces for i in range(faces+1)]
    pts = [at(c_s-r*math.cos(a), c_t+r*math.sin(a)) for a in ang]
    tip = p3(c_s, c_t, roof_h)
    for u, v in zip(pts, pts[1:]):
        m = (u+v)/2; o = m-at(c_s, c_t); o /= np.linalg.norm(o); e = (v-u)/np.linalg.norm(v-u)
        wall(u, v, -9, h, o); eaves(u, v, o, h)
        box(m+o*.15, e, -9, 1.3, np.linalg.norm(v-u), .5, stone.SHADE); box(m+o*.18, e, 4.2, 4.5, np.linalg.norm(v-u), .46, stone.TRIM)
        gothic(m, e, o, win_w, sill, win_h, 2 if win_w > 1.4 else 1)
        o3 = (o[0], 1, o[1])
        tiled(P(*((u+o*.4)[:1]), h+.1, (u+o*.4)[1]), P((v+o*.4)[0], h+.1, (v+o*.4)[1]), tip, tip, o3)
    for q in pts[1:-1]:
        o = q-at(c_s, c_t); o /= np.linalg.norm(o); buttress(q-o*.15, o, -9, h-1.2, 1.0 if r > 5 else .7, 1.9 if r > 5 else 1.1, pin)
    finial((at(c_s, c_t)[0], at(c_s, c_t)[1]), roof_h, 1.1)


apse(-CH, 0, HW, EAVE, RIDGE, 5, 2.2, 5.4, 11.4, 5.5)
for t in (-1, 1):      # the wall closing the aisles to the east
    wall(at(0, t*OW), at(0, t*HW), -9, AISLE, -D)
    def v(tt, h): return p3(0, tt, h)
    quad(v(t*OW, AISLE), v(t*HW, AISLE), v(t*HW, EAVE), v(t*HW, EAVE), stone.STONE, v3(-1, 0, 0))

# ---------------------------------------------------------------- the bay with the great gable on the south side
gs, gt = 5.6, -OW-.5; o = -N
wall(at(gs-4.4, gt), at(gs+4.4, gt), -9, AISLE+2.4, o)
for k in (-1, 1): wall(at(gs+4.4*k, gt), at(gs+4.4*k, -OW+.2), -9, AISLE+2.4, D*k)
eaves(at(gs-4.4, gt), at(gs+4.4, gt), o, AISLE+2.4)
cross_gable(gs, gt, -HW+1.0, 4.4, AISLE+2.4, AISLE+10.6)
gothic(at(gs, gt), D, o, 3.6, 8.6, 9.0, 4)
c = at(gs, gt)
for w, pr in ((3.6, .55), (3.0, .38), (2.4, .22)):
    q = [(-w/2, -.3)]+arc_pts(w, 3.2)+[(w/2, -.3)]
    for a, b in zip(q, q[1:]): bar(c, D, o, a, b, .3, pr)
panel(c, D, o, [(-1.1, -.3)]+arc_pts(2.2, 3.2)+[(1.1, -.3)], (.30, .20, .12), .08); panel(c, D, o, arc_pts(2.2, 3.2), stone.TRIM, .12)
box(c+o*.35, D, 6.9, 7.3, 5.4, .8, stone.TRIM)
for i in range(9): box(c+o*.65+D*(-2.4+i*.6), D, 7.3, 8.1, .14, .14, stone.TRIM)
box(c+o*.65, D, 8.1, 8.3, 5.2, .24, stone.TRIM)
for k in (-1, 1): buttress(at(gs+4.4*k, gt), o, -9, AISLE+1.0, 1.0, 1.0, 5.0)
stair_turret(at(gs-5.3, gt+.4), AISLE+4.6, 1.9)

# the low chapel by the south apse, with a balustrade on top
for s0, s1, t0, t1, h in ((-5.3, 0.2, -OW+.6, -HW, 10.0),):
    K = [at(s0, t0), at(s1, t0), at(s1, t1), at(s0, t1)]; mid = sum(K)/4
    for u, v in zip(K, K[1:]+K[:1]):
        m = (u+v)/2; oo = m-mid; e = (v-u)/np.linalg.norm(v-u); oo = oo-e*np.dot(oo, e); oo /= np.linalg.norm(oo)
        wall(u, v, -9, h, oo); eaves(u, v, oo, h)
        n = max(int(np.linalg.norm(v-u)/2.6), 1)
        for i in range(n): q = u+(v-u)*(i+.5)/n; gothic(q, e, oo, 1.1, 2.2, 3.4, 2); gothic(q, e, oo, .8, 6.4, 2.0, 1)
        l = np.linalg.norm(v-u); k = max(int(l/.55), 1)
        for i in range(k+1): q = u+e*l*i/k+oo*.2; box(q, e, h+.3, h+1.15, .16, .16, stone.TRIM, False)
        box(m+oo*.2, e, h+1.15, h+1.38, l+.4, .34, stone.TRIM)
    for q in K[:2]: spirelet(q, h+.3, .7, 4.6)
    floor_poly([tuple(k) for k in K], h+.3, COPPER)

# ---------------------------------------------------------------- Mary's Gate: the porch east of the tower
P0, P1, PT, PH = 27.2, 34.4, -19.3, 9.6; c = at((P0+P1)/2, PT); o = -N
wall(at(P0, PT), at(P1, PT), -9, PH, o)
for s, k in ((P0, -1), (P1, 1)): wall(at(s, PT), at(s, -OW+.2), -9, PH, D*k); eaves(at(s, PT), at(s, -OW), D*k, PH-.1); box(at(s, (PT-OW)/2), N, 3.9, 4.2, 6.2, .4, stone.TRIM)
eaves(at(P0, PT), at(P1, PT), o, PH-.1)
for w, pr in ((5.2, 1.0), (4.6, .8), (4.0, .6), (3.5, .42), (3.0, .26)):
    q = [(-w/2, -.3)]+arc_pts(w, 4.4)+[(w/2, -.3)]
    for a, b in zip(q, q[1:]): bar(c, D, o, a, b, .3, pr)
panel(c, D, o, arc_pts(3.0, 4.4), stone.GLASS, .08); ring(c, D, o, 0, 5.6, .95, .16, .2, 14)
for a in range(6): ring(c, D, o, .55*math.cos(TAU*a/6), 5.6+.55*math.sin(TAU*a/6), .3, .08, .2, 8)
panel(c, D, o, [(-1.4, -.3), (1.4, -.3), (1.4, 3.6), (-1.4, 3.6)], (.16, .11, .08), .1); bar(c, D, o, (-1.5, 3.9), (1.5, 3.9), .5, .3); bar(c, D, o, (0, -.3), (0, 3.9), .34, .3)
gablet(c, D, o, 6.0, 6.4, 5.0, 1.0)
for k in (-1, 1):
    for x, d, h in ((3.3, .9, 13.0), (2.75, 1.25, 9.6), (3.9, .5, 11.4)): q = c+D*k*x+o*d; box(q, D, -9, 6.0, .75, .8, stone.STONE); spirelet(q, 4.6, .7, h-1)
    q = c+D*k*3.3+o*1.35; lathe((q[0], q[1]), [(.28, 5.2), (.34, 6.0), (.26, 6.7), (.12, 6.9), (.17, 7.1), (.05, 7.35)], 8, stone.TRIM)      # a saint
for a, b, oo in ((at(P0, PT), at(P1, PT), o), (at(P1, PT), at(P1, -OW), D), (at(P0, PT), at(P0, -OW), -D)):      # pierced parapet
    e = (b-a)/np.linalg.norm(b-a); l = np.linalg.norm(b-a); n = int(l/.8)
    bar(a, e, oo, (0, PH+1.3), (l, PH+1.3), .2, .16); bar(a, e, oo, (0, PH+.25), (l, PH+.25), .2, .16)
    for i in range(n): ring(a, e, oo, l*(i+.5)/n, PH+.78, .36, .11, .1, 8); bar(a, e, oo, (l*i/n, PH+.2), (l*i/n, PH+1.3), .1, .1)
m = [at(P0+.7, PT+.8), at(P1-.7, PT+.8), at(P1-.7, -OW), at(P0+.7, -OW)]; r = at((P0+P1)/2, PT+3.4), at((P0+P1)/2, -OW)
hp = lambda q, h: P(q[0], h, q[1])
tiled(hp(m[0], PH+.3), hp(m[1], PH+.3), hp(r[0], 15.2), hp(r[0], 15.2), (o[0], 1, o[1]))
tiled(hp(m[1], PH+.3), hp(m[2], PH+.3), hp(r[0], 15.2), hp(r[1], 15.2), (D[0], 1, D[1])); tiled(hp(m[0], PH+.3), hp(m[3], PH+.3), hp(r[0], 15.2), hp(r[1], 15.2), (-D[0], 1, -D[1]))
finial((r[0][0], r[0][1]), 15.2, 1.0)

# ---------------------------------------------------------------- the north side: low chapels with a balustrade, the chapel with its own roof, the sacristy
def low(s0, s1, t0, t1, h, bays=2.9):
    K = [at(s0, t0), at(s1, t0), at(s1, t1), at(s0, t1)]; mid = sum(K)/4
    for u, v in zip(K, K[1:]+K[:1]):
        l = np.linalg.norm(v-u); e = (v-u)/l; m = (u+v)/2; oo = m-mid; oo = oo-e*np.dot(oo, e); oo /= np.linalg.norm(oo)
        if np.dot(oo, N) < -.5: continue      # against the church
        wall(u, v, -9, h, oo); eaves(u, v, oo, h); n = max(int(l/bays), 1)
        for i in range(n): q = u+(v-u)*(i+.5)/n; gothic(q, e, oo, 1.3, 2.4, 4.6, 2, hood=True)
        for i in range(n+1):
            q = u+(v-u)*i/n
            if i % 2 == 0: buttress(q, oo, -9, h-.6, .9, 1.3, 3.6)
        k = max(int(l/.5), 1)
        for i in range(k+1): q = u+e*l*i/k+oo*.2; lathe((q[0], q[1]), [(.08, h+.3), (.15, h+.55), (.06, h+.85), (.12, h+1.15)], 6, stone.TRIM)
        box(m+oo*.2, e, h+1.15, h+1.4, l+.4, .36, stone.TRIM); box(m+oo*.2, e, h+.1, h+.32, l+.4, .36, stone.TRIM)
    floor_poly([tuple(k) for k in K], h+.2, COPPER)


low(10.6, 33.8, OW-.2, 21.0, 9.6); low(-11.4, 1.2, HW, 20.6, 9.6)
K = [at(1.2, OW-.3), at(10.4, OW-.3), at(10.4, 20.7), at(1.2, 20.7)]
for u, v, oo in ((K[2], K[3], N), (K[1], K[2], D), (K[3], K[0], -D)):
    l = np.linalg.norm(v-u); e = (v-u)/l; wall(u, v, -9, 14.5, oo); eaves(u, v, oo, 14.5)
    for i in range(2): q = u+(v-u)*(i+.5)/2; gothic(q, e, oo, 1.5, 4.0, 8.4, 2, hood=True)
for q, oo in ((K[2], N+D), (K[3], N-D)): buttress(q, oo/np.linalg.norm(oo), -9, 13.5, 1.0, 1.5, 4.6)
r0, r1 = at(5.8, 17.2), at(5.8, OW-3)
tiled(hp(K[3], 14.6), hp(K[2], 14.6), hp(r0, 20.6), hp(r0, 20.6), (N[0], 1, N[1]))
tiled(hp(K[2], 14.6), hp(K[1], 14.6), hp(r0, 20.6), hp(r1, 20.6), (D[0], 1, D[1])); tiled(hp(K[3], 14.6), hp(K[0], 14.6), hp(r0, 20.6), hp(r1, 20.6), (-D[0], 1, -D[1]))
finial((r0[0], r0[1]), 20.6, .9)
apse(-11.4, 17.5, 3.2, 12.0, 17.0, 5, 1.1, 3.6, 6.6, 3.2)

# ---------------------------------------------------------------- the dark turret over the crossing
q = at(5.7, 0); qc = (q[0], q[1])
lathe(qc, [(1.7, RIDGE-2.0), (1.7, RIDGE+2.6), (1.95, RIDGE+2.8), (1.95, RIDGE+3.2)], 8, SLATE)
for k in range(8):
    p, e, u = on_round(qc, 1.6, TAU*(k+.5)/8); gothic(p+u*.02, e, u, .6, RIDGE+.6, 1.9, 1)
    p = on_round(qc, 1.9, TAU*k/8)[0]; lathe((p[0], p[1]), [(.2, RIDGE+3.2), (.02, RIDGE+5.4)], 6, SLATE)
lathe(qc, [(1.45, RIDGE+3.2), (.75, RIDGE+6.0), (.95, RIDGE+6.3), (.9, RIDGE+7.4), (1.15, RIDGE+7.6), (.12, RIDGE+14.0)], 8, SLATE, jitter=.06)
finial(qc, RIDGE+14.0, 1.0); box(q, D, RIDGE+15.0, RIDGE+16.4, .1, .1, GILT)

save('matthias_base', (((-1545, -420, 30), (-1562, -498, 22)), ((-1470, -520, 50), (-1555, -505, 14)), ((-1640, -450, 40), (-1570, -495, 24)), ((-1530, -440, 8), (-1578, -486, 34))), (-1560, -500))
