"""The Széchenyi baths in the City Park (Czigler and Dvorzsák, 1909-13; the pool court 1927): blender -b --factory-startup -P tools/blender/szechenyi.py [-- preview_folder]
writes szechenyi_base.npz and the list of photographed panels (szechenyi_panels.npz); tools/hybrid/szechenyi_model.py joins them. The plan is the mapped one.
Heights are measured on five photographs with solved cameras: middle dome 39.6 m, corner domes 29.5 m, wings 9 m, pool ring 10 m, terrace house 16.5 m.
Least certain: the street height of the side wings (13 m), the roofs between the halls, and the east and north sides, which repeat the bays of the west."""
import json, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent)); sys.dont_write_bytecode = True
from classic import *
import museum

museum.STO, museum.STO2, museum.FRAME = (.60, .555, .455), (.54, .495, .405), (.62, .59, .52)
STO, WALL, YEL, YEL2, BASE, WHITE_ = (.60, .555, .455), (.58, .53, .43), (.68, .52, .23), (.61, .455, .19), (.50, .46, .385), (.66, .625, .54)
DARKM, DARKM2, SLATE, DARK, CAPB, GREEN = (.125, .115, .115), (.16, .145, .14), (.23, .235, .24), (.10, .11, .13), (.20, .23, .27), (.24, .44, .38)
C0, DA, DE = np.array((2078.156, -2281.025)), np.array((.834149, -.551539)), np.array((.551539, .834149))
X = lambda a, e: tuple(map(float, C0+DA*a+DE*e))
PARTS_ = json.loads(Path(__file__).with_name('szechenyi_parts.json').read_text()); loc = lambda g: [(float((np.array(p)-C0)@DA), float((np.array(p)-C0)@DE)) for p in g]
OUT, EAST, WEST, POOL = map(loc, PARTS_['rings'])
SHEETS = ['door', 'ped', 'strip', 'wing', 'pav', 'annex', 'lun', 'drum', 'west', 'bow', 'cpav', 'cannex', 'clun', 'ring', 'rot']; TV, TUV, TK = [], [], []


def W(p, q):      # a wall from its left to its right end as seen from outside, in (a, e)
    f = F.__new__(F); f.a = np.array(X(*p)); b = np.array(X(*q)); f.L = float(np.linalg.norm(b-f.a)); f.d = (b-f.a)/f.L
    d = np.subtract(q, p)/np.linalg.norm(np.subtract(q, p)); f.o = np.array(X(-d[1], d[0]))-C0; return f


def photo(name, f, pts, e=.0):
    """a piece of a photographed sheet: (u on the wall, h, u on the sheet, h on the sheet), counter-clockwise from the lower left"""
    p = [f(u, h, e) for u, h, _, _ in pts]; t = [(s, k) for _, _, s, k in pts]
    for i in range(1, len(p)-1): TV.append([p[0], p[i+1], p[i]]); TUV.append([t[0], t[i+1], t[i]]); TK.append(SHEETS.index(name))


def pane(name, f, u0, u1, h0, h1, s0, s1, k0, k1, e=.0): photo(name, f, [(u0, h0, s0, k0), (u1, h0, s1, k0), (u1, h1, s1, k1), (u0, h1, s0, k1)], e)


def bays(name, f, u0, u1, h0, h1, s0, s1, k0, k1, e=.0, w=None):
    w = w or abs(s1-s0); n = max(int(round((u1-u0)/w)), 1)
    for i in range(n): a, b = u0+(u1-u0)*i/n, u0+(u1-u0)*(i+1)/n; pane(name, f, a, b, h0, h1, s0, s1, k0, k1, e)
    return n


def flat(ring, y, col, holes=()): roof([[X(*p) for p in r] for r in (ring, *holes)], y, col)


def urn(f, u, y, e=-.2, s=1.):
    c = f.p(u, e); lathe((float(c[0]), float(c[1])), [(.2*s, y), (.12*s, y+.25*s), (.36*s, y+.55*s), (.40*s, y+.85*s), (.22*s, y+1.0*s), (.26*s, y+1.1*s), (.02, y+1.45*s)], 10, STO)


def rail(f, u0, u1, y, h=1.35, step=4.5, e=.1):
    balustrade(f, u0, u1, y, h, STO, e); n = max(int(round((u1-u0)/step)), 1)
    for i in range(n+1): u = min(max(u0+(u1-u0)*i/n, u0+.35), u1-.35); slab(f, u-.35, u+.35, y, y+h+.1, e-.55, e+.1, STO); urn(f, u, y+h+.1, e-.22)


def lath(a, e, prof, n=32, col=STO, **k): lathe(X(a, e), prof, n, col, **k)


# ---------------------------------------------------------------- the walls round the plan
def yellow(f, k=1.0, name='west'):      # outside: two storeys of arched windows
    H = 13.0
    if f.L < 2.6: rect(f, 0, f.L, -4, H, YEL); cornice(f, 0, f.L, H-.55, .7); return
    s = dict(west=(24.4, 28.6), bow=(12.5, 17.8))[name]; rect(f, 0, f.L, -4, .3, BASE, .12); bays(name, f, 0, f.L, .3, H-.6, *s, .75, 15.2); cornice(f, 0, f.L, H-.6, .75, name == 'bow')
    slab(f, 0, f.L, H, H+.9, -.5, .0, STO)


def court_ring(f):      # the two storeys of cabins round the pools, arches above
    rect(f, 0, f.L, -4, .1, BASE)
    if f.L < 2.4: rect(f, 0, f.L, .1, 10, YEL); cornice(f, 0, f.L, 9.5, .5, False); slab(f, 0, f.L, 10, 11.6, -.4, 0, STO); return
    n = bays('ring', f, 0, f.L, .1, 9.7, 5.42, 10.78, .15, 9.75); slab(f, 0, f.L, 9.5, 10.1, 0, .45, YEL); rail(f, 0, f.L, 10.1, 1.5, f.L/n)
    for i in range(n+1): u = f.L*i/n; column(f, min(max(u, .4), f.L-.4), .22, .2, 5.0, .30, (.55, .50, .42), STO)


def plain(f, H, step=5.6, low=True):      # yellow walls with small square windows high up and round ones at the foot
    rect(f, 0, f.L, -4, 1.7, BASE, .15); rect(f, 0, f.L, 1.7, H, YEL); slab(f, 0, f.L, 1.7, 1.85, 0, .22, STO); cornice(f, 0, f.L, H-.5, .65); n = int(f.L/step)
    for i in range(int(H/.6)-4): slab(f, 0, f.L, 2.4+i*.6, 2.44+i*.6, 0, .015, YEL2)
    for i in range(n):
        u = f.L*(i+.5)/n
        for s in (-.8, .8): window(f, u+s, H-3.4, 1.15, 1.35)
        if low: arch(f, u, .25, .7, .6, STO, BASE, .16)
        for s in (0,): slab(f, u-step/2-.35, u-step/2+.35, 1.85, H-.5, 0, .12, YEL2)


def edge(ring, i): return W(ring[(i+1) % len(ring)], ring[i])      # the mapped rings run from right to left as seen from outside


SKIP_OUT = set(range(56, 98)); BOW = {36, 37, 38, 114, 115, 116, 117}
for i in range(len(OUT)):
    if i in SKIP_OUT: continue
    f = edge(OUT, i)
    if 9 <= i <= 21 or 128 <= i <= 140:      # the bent fronts to the park: an arcade with pairs of columns
        H = 10.6
        if f.L < 4: rect(f, 0, f.L, -4, H, YEL); cornice(f, 0, f.L, H-.5, .6, False); slab(f, 0, f.L, H+.1, H+1.4, -.4, 0, STO); continue
        n = max(int(round(f.L/4.6)), 1); w = f.L/n; rect(f, 0, f.L, -4, .5, BASE, .25); rect(f, 0, f.L, .5, H, YEL, -1.2); cornice(f, 0, f.L, H-.6, .6); rail(f, 0, f.L, H, 1.5, w)
        for j in range(n):
            u = w*(j+.5); r = w/2-.55; arch(f, u, 2.2, 5.0, 1.0, WHITE_, YEL2, -1.15)
            for k in range(14):      # the wall over the arch
                t0, t1 = math.pi*k/14, math.pi*(k+1)/14; p = lambda t: (u-r*math.cos(t), 6.4+r*math.sin(t)); (a, b), (c, d) = p(t0), p(t1)
                quad(f(a, b), f(c, d), f(c, H-.5), f(a, H-.5), YEL, up(f)); quad(f(a, b), f(c, d), f(c, d, -1.2), f(a, b, -1.2), YEL2, (0, -1, 0))
            for s in (-1, 1): rect(f, u+min(s*r, s*w/2), u+max(s*r, s*w/2), 6.4, H-.5, YEL)
            slab(f, u-.28, u+.28, 6.4+r-.2, 6.4+r+.75, 0, .3, STO)
        for j in range(n+1):
            u = min(max(w*j, .5), f.L-.5); slab(f, u-.75, u+.75, .5, 1.3, -.9, .25, BASE); slab(f, u-.62, u+.62, 6.05, 6.4, -.8, .12, STO)
            for s in (-.33, .33): column(f, u+s, -.25, 1.3, 6.05, .24, WHITE_, STO)
    else: yellow(f, name='bow' if i in BOW else 'west')
    if i in BOW:
        for j in range(int(round(f.L/5.3))+1): n = max(int(round(f.L/5.3)), 1); column(f, f.L*j/n, .45, 5.0, 11.5, .48, WHITE_, STO)
        slab(f, 0, f.L, 11.5, 12.4, 0, .9, YEL); rail(f, 0, f.L, 13.0, 1.6, 5.3, .8)
# the entrance from the Zoo side: a row of tall columns
f = W((15.8, -132.9), (-9.5, -132.9))
rect(f, 0, f.L, -4, 1.4, BASE, .9); rect(f, 0, f.L, 1.4, 13.6, YEL, .4); slab(f, -.4, f.L+.4, 11.4, 12.6, 0, 1.6, YEL); cornice(f, -.5, f.L+.5, 12.7, 2.0); rail(f, -.4, f.L+.4, 13.4, 1.6, 3.6, 1.6)
for i in range(7):
    u = 1.6+(f.L-3.2)*i/6; column(f, u, 1.1, 1.4, 11.4, .55, WHITE_, STO)
    if i < 6: v = u+(f.L-3.2)/12; arch(f, v, 1.5, 5.6, 1.15, WHITE_, STO, .45); lathe(tuple(map(float, f.p(v, .5))), [(.6, 8.9), (.6, 9.0)], 12, DARK); window(f, v, 8.3, .9, 1.3, 0, .42)
for i in range(6): slab(f, 1.0, f.L-1.0, -4, 1.2-.22*i, .9+.42*i, .9+.42*(i+1), BASE)

# ---------------------------------------------------------------- the inner courts
for R in (EAST, WEST):
    for i in range(len(R)): plain(edge(R, i), 9.6, 4.6) if edge(R, i).L > 4 else (rect(edge(R, i), 0, edge(R, i).L, -4, 9.6, YEL), cornice(edge(R, i), 0, edge(R, i).L, 9.1, .5, False))
APSE = set(range(12, 20))
for i in range(len(POOL)):
    f = edge(POOL, i)
    if i in APSE or 35 < i < 41: continue
    if i in (9, 20): plain(f, 10.0)
    elif i in (8, 10, 11, 21, 22, 23, 24, 25): rect(f, 0, f.L, -4, 1.4, BASE, .1); bays('west', f, 0, f.L, 1.4, 8.4, 24.4, 28.6, 7.2, 15.2) if f.L > 3 else rect(f, 0, f.L, 1.4, 8.4, YEL); cornice(f, 0, f.L, 8.4, .6); slab(f, 0, f.L, 9.0, 10.0, -.4, 0, STO)
    else: court_ring(f)

# ---------------------------------------------------------------- roofs over the plan
for r, *holes in PARTS_['roof']: flat(r, 9.35, SLATE, holes)
def on_wall(p, q):      # this edge already has its outside wall
    m = (np.array(p)+q)/2
    for a, b in zip(OUT, OUT[1:]+OUT[:1]):
        a, b = np.array(a), np.array(b); d = b-a; t = np.clip((m-a)@d/(d@d+1e-9), 0, 1)
        if np.linalg.norm(a+d*t-m) < .25: return True
    return False
for y0, y1, r, *holes in PARTS_['raised']:      # the side wings and the walk on the ring round the pools, in (a, e)
    flat(r, y1, SLATE if y1 > 12 else STO, holes)
    for k in range(len(r)):
        if math.dist(r[k], r[(k+1) % len(r)]) > .2 and not on_wall(r[k], r[(k+1) % len(r)]): q = W(r[(k+1) % len(r)], r[k]); rect(q, 0, q.L, y0, y1, YEL)
def hall(a0, a1, e0, e1, y0, y1, rise, col=SLATE, vents=2):      # a raised hall with a hipped roof and vents on its ridge
    P4 = [(a0, e0), (a1, e0), (a1, e1), (a0, e1)]      # e0 the front
    for (p, q) in ((P4[0], P4[1]), (P4[1], P4[2]), (P4[2], P4[3]), (P4[3], P4[0])): g = W(p, q); rect(g, 0, g.L, y0, y1, YEL); cornice(g, 0, g.L, y1-.4, .5, False)
    w, d = a1-a0, e0-e1; h = min(w, d)/2; m = ((a0+a1)/2, (e0+e1)/2); A_, B_ = ((a0+h, m[1]), (a1-h, m[1])) if w > d else ((m[0], e0-h), (m[0], e1+h)); T = lambda q, y: P(X(*q)[0], y, X(*q)[1])
    for q in ([P4[0], P4[1], B_, A_], [P4[1], P4[2], B_, B_], [P4[2], P4[3], A_, B_], [P4[3], P4[0], A_, A_]) if w > d else ([P4[0], P4[1], A_, A_], [P4[1], P4[2], B_, A_], [P4[2], P4[3], B_, B_], [P4[3], P4[0], A_, B_]): quad(T(q[0], y1), T(q[1], y1), T(q[2], y1+rise), T(q[3], y1+rise), jit(col, .03), (0, 1, 0))
    for i in range(vents):
        t = (i+1)/(vents+1); c = (A_[0]+(B_[0]-A_[0])*t, A_[1]+(B_[1]-A_[1])*t); y = y1+rise; box(X(*c), DA, y-.4, y+1.5, 1.7, 1.7, (.34, .36, .37)); lath(*c, [(1.45, y+1.5), (.75, y+2.1), (.3, y+2.9), (.12, y+3.4), (.05, y+5.4)], 8, (.34, .36, .37))
hall(-28, -11, -26, -57, 9.3, 12.0, 2.0); hall(11, 28, -26, -57, 9.3, 12.0, 2.0); hall(-9.5, 9.5, -23, -50, 9.3, 13.2, 2.2)
hall(-85.5, -75, -47, -68, 12.8, 16.4, 1.6); hall(75, 87.5, -45, -66, 12.8, 16.4, 1.6); hall(-46, -31, -20, -50, 9.3, 11.6, 1.6, vents=1); hall(31, 46, -20, -50, 9.3, 11.6, 1.6, vents=1)


# ---------------------------------------------------------------- domes
def ribs(a, e, prof, n, w, col):      # raised ribs over a dome
    for i in range(n):
        t = TAU*(i+.5)/n; u = DA*math.cos(t)+DE*math.sin(t); c = np.array(X(a, e))
        for (r0, h0), (r1, h1) in zip(prof, prof[1:]): p, q = c+u*r0, c+u*r1; beam3((p[0], h0, p[1]), (q[0], h1, q[1]), w, .22, col)


def dome_(a, e, y0, y1, r, rt, lan, tip, n=8, eyes=True):
    """a dark metal dome on its ring; lan: height of the lantern's top"""
    k = 12; prof = [(rt+(r-rt)*math.cos(math.pi/2*(i/k))**.85, y0+.9+(y1-y0-.9)*math.sin(math.pi/2*i/k)) for i in range(k+1)]
    lath(a, e, [(r+.25, y0), (r+.25, y0+.35), (r+.05, y0+.45), (r, y0+.9)]+prof, 48, DARKM, jitter=.012); ribs(a, e, prof, n, .34, DARKM2)
    if eyes:
        for i in range(n):      # round windows between the ribs
            t = TAU*i/n; u = DA*math.cos(t)+DE*math.sin(t); R, h = prof[5]; c = np.array(X(a, e))+u*R*.97; d = np.array((-u[1], u[0])); box(c, d, h-.6, h+.65, 1.15, 1.0, DARKM2); lathe(tuple(map(float, c+u*.3)), [(.62, h+.55), (.35, h+.95), (.03, h+1.1)], 10, DARKM2)
            g = c+u*.52; quad(*[(g[0]+d[0]*x, h+y, g[1]+d[1]*x) for x, y in ((-.33, -.35), (.33, -.35), (.33, .4), (-.33, .4))], DARK, (u[0], 0, u[1]))
    h = lan-y1; lath(a, e, [(rt+.35, y1-.15), (rt+.35, y1+.1*h), (rt*.92, y1+.14*h), (rt*.8, y1+.2*h), (rt*.78, y1+.66*h), (rt*1.05, y1+.7*h), (rt*1.05, y1+.75*h), (rt*.8, y1+.86*h), (rt*.38, y1+.97*h), (.32, lan)], 24, DARKM2)
    for i in range(8): t = TAU*i/8; u = DA*math.cos(t)+DE*math.sin(t); c = np.array(X(a, e))+u*rt*.78; box(c, (-u[1], u[0]), y1+.2*h, y1+.68*h, .28, .35, DARKM); g = np.array(X(a, e))+(DA*math.cos(t+TAU/16)+DE*math.sin(t+TAU/16))*rt*.76; box(g, (-u[1], u[0]), y1+.26*h, y1+.6*h, rt*.32, .12, DARK)
    s = tip-lan; lath(a, e, [(.32, lan), (.42, lan+.06*s), (.16, lan+.13*s), (.12, lan+.3*s), (.36, lan+.36*s), (.36, lan+.41*s), (.09, lan+.47*s), (.06, lan+.95*s), (.17, lan+.97*s), (.02, tip)], 10, DARKM2)


def octagon(a, e, half, cut, y0, y1, sheet, s, k, arc, turn=(0, 1, 2, 3)):
    """the eight-sided drum: a photographed face with its curved gable on each main side. s: sheet's middle and half width, k: its foot, cornice and tip"""
    K = [(cut, half), (half, cut), (half, -cut), (cut, -half), (-cut, -half), (-half, -cut), (-half, cut), (-cut, half)]
    for i in range(8):
        p, q = K[i-1], K[i]; f = W((a+p[0], e+p[1]), (a+q[0], e+q[1])); L = f.L
        if i % 2:      # slanting sides with a pilaster statue
            rect(f, 0, L, y0, y1, WALL)
            for h in np.arange(y0+.6, y1-.6, .55): slab(f, 0, L, h, h+.05, 0, .02, STO)
            slab(f, L/2-.5, L/2+.5, y0+.3, y1-1.0, 0, .5, STO); lathe(tuple(map(float, f.p(L/2, .6))), [(.34, y0+1.2), (.4, y0+1.8), (.3, y0+2.6), (.17, y0+2.75), (.2, y0+3.05), (.02, y0+3.3)], 8, STO); cornice(f, -.2, L+.2, y1-.5, .5, False); urn(f, L/2, y1+.1, -.1, 1.2)
        else:
            m, w = s; pane(sheet, f, 0, L, y0, y1, m-w, m+w, k[0], k[1]); n = 14; T = [(L/2-L/2*math.cos(math.pi*j/n), arc*math.sin(math.pi*j/n)) for j in range(n+1)]
            photo(sheet, f, [(0, y1, m-w, k[1])]+[(L, y1, m+w, k[1])]+[(u, y1+h, m-w+2*w*u/L, k[1]+(k[2]-k[1])*h/arc) for u, h in T[::-1][1:-1]])
            for (u0, h0), (u1, h1) in zip(T, T[1:]):
                beam3(f(u0, y1+h0+.12, .1), f(u1, y1+h1+.12, .1), .75, .3, STO); quad(f(u0, y1+h0, 0), f(u1, y1+h1, 0), f(u1, y1+h1, -half*.45), f(u0, y1+h0, -half*.45), DARKM2, (0, 1, 0))
            slab(f, L/2-.45, L/2+.45, y1+arc-.3, y1+arc+.75, -.3, .35, STO)
    flat([(a+x, e+y) for x, y in K], y1+.05, DARKM2)


def body(a0, a1, e0, e1, y0, y1, col, att=0., walls='lfrb'):
    """a square block (e0 the front) with cornice and attic"""
    for c, p, q in (('f', (a0, e0), (a1, e0)), ('r', (a1, e0), (a1, e1)), ('b', (a1, e1), (a0, e1)), ('l', (a0, e1), (a0, e0))):
        g = W(p, q); 
        if c in walls: rect(g, 0, g.L, y0, y1, col)
        cornice(g, -.3, g.L+.3, y1-.5, .9)
        if att:
            rect(g, 0, g.L, y1+.1, y1+att, STO, -.15); slab(g, -.05, g.L+.05, y1+att-.25, y1+att, -.5, .1, STO)
            for u in (.8, g.L*.33, g.L*.67, g.L-.8): slab(g, u-.55, u+.55, y1+.1, y1+att+.35, -.5, .12, STO); lathe(tuple(map(float, g.p(u, -.2))), [(.6, y1+att+.35), (.5, y1+att+.75), (.02, y1+att+.95)], 10, STO)
    flat([(a0, e0), (a1, e0), (a1, e1), (a0, e1)], y1+.12, SLATE)


# the two corner pavilions of the front
for s in (-1, 1):
    c = 40.45*s; body(c-6.6, c+6.6, .9, -16, -4, 10.0, WALL, 2.2, 'lrb'); f = W((c-6.6, .9), (c+6.6, .9)); L = f.L; m = L/2
    rect(f, 0, L, -4, 1.7, BASE, .1); pane('pav', f, m-3.95, m+3.95, 1.7, 9.5, -44.93, -37.07, 1.7, 9.5)
    for u0, u1 in ((0, m-3.95), (m+3.95, L)): rect(f, u0, u1, 1.7, 9.5, (1., 0., 1.))
    for u in (m-2.55, m+2.55): slab(f, u-.7, u+.7, -4, 2.2, .1, 1.9, BASE); column(f, u, 1.1, 2.2, 8.4, .45, WHITE_, CAPB); slab(f, u-.7, u+.7, 8.4, 9.5, 0, 1.75, WALL); slab(f, u-.95, u+.95, 9.5, 10.1, 0, 2.1, STO); urn(f, u, 10.1, 1.0, 1.3)
    slab(f, m-1.7, m+1.7, .2, 1.5, .1, 1.7, BASE); balustrade(f, m-1.8, m+1.8, 1.5, 1.2, STO, 1.7)
    for t in (-1, 1):      # the low parts beside it
        a0, a1 = sorted((c+6.6*t, c+9.4*t)); g = W((a0, .2), (a1, .2)); rect(g, 0, g.L, -4, 2.2, BASE, .05); pane('annex', g, 0, g.L, 2.2, 6.5, -35.1, -31.95, 2.2, 6.5); cornice(g, -.1, g.L+.1, 6.2, .5, False)
        h = W((a1, .2), (a1, -9)) if t > 0 else W((a0, -9), (a0, .2)); rect(h, 0, h.L, -4, 6.6, (1., 0., 1.)); flat([(a0, .2), (a1, .2), (a1, -9), (a0, -9)], 6.7, SLATE); g = W((a0, -4), (a1, -4)); rect(g, 0, g.L, 6.6, 9.3, WALL)
    octagon(c, -6.6, 6.0, 3.3, 11.6, 14.7, 'lun', (-42.3, 3.15), (11.7, 14.6, 16.2), 1.75); dome_(c, -6.6, 15.4, 20.6, 5.9, 1.45, 23.8, 29.5)

# the halls with domes at the pools
for s in (-1, 1):
    c = 62.2*s; body(c-6.5, c+6.5, -45.5, -62.6, -4, 10.1, YEL, 2.1, 'lrf'); f = W((c+6.5, -62.6), (c-6.5, -62.6)); L = f.L; r = (13.1, 1.4) if s > 0 else (1.4, 13.1)
    rect(f, 0, L, -4, 1.3, BASE, .05); pane('cpav', f, 0, L, 1.3, 9.7, 1.4, 13.1, 1.3, 9.7)
    t = -1 if s > 0 else 1; a0, a1 = sorted((c+6.5*t, c+11.2*t)); g = W((a1, -62.4), (a0, -62.4)); u = (13.15, 17.7) if s > 0 else (17.7, 13.15); rect(g, 0, g.L, -4, 1.3, BASE, .05); pane('cannex', g, 0, g.L, 1.3, 7.0, *u, 1.3, 7.0); slab(g, -.1, g.L+.2, 6.9, 7.3, 0, .5, STO); balustrade(g, 0, g.L, 7.3, 1.2, STO, .3)
    q = a0 if t < 0 else a1; h = W((q, -62.4), (q, -55)) if t < 0 else W((q, -55), (q, -62.4)); rect(h, 0, h.L, -4, 7.0, YEL); flat([(a0, -62.4), (a1, -62.4), (a1, -55), (a0, -55)], 7.3, SLATE)
    octagon(c, -54.6, 6.0, 3.3, 11.8, 15.6, 'clun', (8.27, 3.2), (12.9, 15.8, 17.6), 1.8); dome_(c, -54.6, 16.3, 21.7, 5.8, 1.45, 25.0, 30.6)
    # the terrace before the next wing
    g = W((c+6.6*s, -66), (c+11*s, -66)) if s < 0 else W((c+11*s, -66), (c+6.6*s, -66)); slab(g, 0, g.L, -4, 1.9, -3.5, .3, BASE); balustrade(g, 0, g.L, 1.9, 1.2, STO, .3)

# small domes beside the round hall and behind the wings of the front
for a, e, y in ((-9.6, -58.6, 10.0), (17.6, -58.6, 10.0), (-29, -14, 9.3), (29, -14, 9.3)):
    b = 2.5
    for p, q in (((a-b, e+b), (a+b, e+b)), ((a+b, e+b), (a+b, e-b)), ((a+b, e-b), (a-b, e-b)), ((a-b, e-b), (a-b, e+b))):
        g = W(p, q); rect(g, 0, g.L, y-.6, y+2.6, YEL if e < -20 else WALL); cornice(g, -.1, g.L+.1, y+2.1, .5, False); lathe(tuple(map(float, g.p(b, .05))), [(.02, y+1.1), (.02, y+1.2)], 4, STO); slab(g, b-.9, b+.9, y+.3, y+1.9, 0, .15, STO)
    flat([(a-b, e-b), (a+b, e-b), (a+b, e+b), (a-b, e+b)], y+2.7, DARKM2); dome_(a, e, y+2.6, y+5.6, 2.35, .55, y+7.4, y+10.4, 8, False)

# ---------------------------------------------------------------- the round hall that bulges into the pool court
cx, cz, Rr = 4.0, -64.2, 12.9; N = 9
for i in range(N):
    t0, t1 = math.pi+math.pi*i/N, math.pi+math.pi*(i+1)/N; p, q = (cx+Rr*math.cos(t1), cz+Rr*math.sin(t1)), (cx+Rr*math.cos(t0), cz+Rr*math.sin(t0)); f = W(p, q)
    rect(f, 0, f.L, -4, 1.4, BASE, .1); pane('rot', f, 0, f.L, 1.4, 9.4, .1, 4.4, .75, 6.5); cornice(f, 0, f.L, 9.2, .8)
for s in (-1, 1): g = W((cx+Rr*s, cz), (cx+Rr*s, cz+4.6)) if s > 0 else W((cx-Rr, cz+4.6), (cx-Rr, cz)); rect(g, 0, g.L, -4, 9.8, YEL)
lath(cx, cz, [(Rr+.6, 9.8), (9.7, 11.6)], 48, DARKM2); lath(cx, cz, [(9.6, 11.5), (9.6, 14.6), (10.0, 14.7), (10.0, 15.0)], 48, WALL); lath(cx, cz, [(10.1, 15.0), (7.4, 16.1)], 48, DARKM2)
lath(cx, cz, [(7.3, 16.0), (7.3, 18.0), (7.7, 18.1), (7.7, 18.35)], 48, WALL); lath(cx, cz, [(7.8, 18.35), (.5, 20.2), (.35, 20.6), (.05, 24.0)], 48, DARKM2)
for i in range(20):
    t = TAU*(i+.5)/20; u = (math.cos(t), math.sin(t)); d = (u[1], -u[0]); half = 1.3; f = W((cx+u[0]*9.58-d[0]*half*1, cz+u[1]*9.58-d[1]*half), (cx+u[0]*9.58+d[0]*half, cz+u[1]*9.58+d[1]*half)); arch(f, half, 12.0, 12.9, .95, WHITE_, STO, .02); slab(f, -.35, .0, 11.6, 14.9, 0, .4, STO)
    f = W((cx+u[0]*7.28-d[0]*half, cz+u[1]*7.28-d[1]*half), (cx+u[0]*7.28+d[0]*half, cz+u[1]*7.28+d[1]*half)); window(f, half, 16.6, .8, .85)

# ---------------------------------------------------------------- the middle of the front: the hall with the great dome
body(-10.05, 10.05, -3.8, -21.5, -4, 13.0, (1., 0., 1.), 0, 'lrb'); f = W((-10.05, -3.8), (10.05, -3.8)); L = f.L; m = L/2
rect(f, 0, L, -4, .72, BASE)
for t in (-1, 1): a0, a1 = sorted((m+t*6.95, m+t*L/2)); rect(f, a0, a1, .72, 3.2, (1., 0., 1.)); pane('strip', f, a0, a1, 3.2, 12.4, *((6.95, 9.9) if t > 0 else (9.9, 6.95)), 3.2, 12.4)
rect(f, m-6.95, m-3.35, .72, 11.5, (1., 0., 1.)); rect(f, m+3.35, m+6.95, .72, 11.5, (1., 0., 1.)); pane('door', f, m-3.35, m+3.35, .75, 11.5, -3.35, 3.35, .75, 11.5, .02)
slab(f, m-6.9, m+6.9, -4, .72, 0, 5.6, BASE)      # the landing under the portico
for i in range(8): slab(f, m-7.0-.22*i, m+7.0+.22*i, -4, .72-.17*(i+1), 5.6+.38*i, 5.6+.38*(i+1), BASE)
for t in (-1, 1):
    for i in range(6): slab(f, m+t*(7.6+.35*i)-.3, m+t*(7.6+.35*i)+.3, -4, .95-.1*i, 4.6+.75*i, 4.6+.75*(i+1)+.1, STO)
    p = tuple(map(float, f.p(m+t*9.6, 9.0))); lathe(p, [(.9, -1), (.9, .1), (.6, .3), (.5, 1.2), (.7, 1.5), (.3, 1.8), (.2, 3.0), (.9, 3.1), (.9, 3.25), (.12, 3.3), (.08, 8.0)], 12, (.12, .12, .10)); lathe(p, [(.05, 8.0), (.38, 8.3), (.42, 8.7), (.05, 9.1)], 12, (.85, .82, .70))
for u in (-5.75, -3.55, 3.55, 5.75):
    e = 3.15; slab(f, m+u-.85, m+u+.85, .72, 2.5, e-.85, e+.85, STO); column(f, m+u, e, 2.5, 11.55, .60, (.60, .565, .47), CAPB); q = tuple(map(float, f.p(m+u, e)))
    for i in range(18): t = TAU*i/18; box((q[0]+.6*math.cos(t), q[1]+.6*math.sin(t)), (-math.sin(t), math.cos(t)), 3.2, 5.2, .1, .08, STO, False)
    slab(f, m+u-.5, m+u+.5, .72, 11.5, 0, .25, STO)
g = W((-6.6, .2), (6.6, .2)); slab(f, m-6.6, m+6.6, 11.5, 13.05, 0, 3.98, WALL); pane('ped', g, 0, g.L, 11.52, 13.05, -6.55, 6.55, 11.52, 13.02, .01); cornice(g, -.6, g.L+.6, 13.0, .95)
for s in (-1, 1): h = W((6.6, .2), (6.6, -3.8)) if s > 0 else W((-6.6, -3.8), (-6.6, .2)); cornice(h, 0, h.L, 13.0, .95)
pediment(g, -.3, g.L+.3, 13.6, 16.1, .8, -5., WALL, STO, DARKM2); photo('ped', g, [(.4, 13.66, -6.1, 13.62), (g.L-.4, 13.66, 6.1, 13.62), (g.L/2, 15.75, 0, 15.5)], .32)
slab(g, g.L/2-1., g.L/2+1., 16.2, 17.4, -1.0, .5, STO); lathe(tuple(map(float, g.p(g.L/2, -.3))), [(.9, 17.4), (.7, 17.8), (.05, 18.2)], 10, STO)
# parapet with pedestals and bronze horsemen
for p, q in (((-10.05, -3.8), (-6.6, -3.8)), ((6.6, -3.8), (10.05, -3.8)), ((10.05, -3.8), (10.05, -21.5)), ((-10.05, -21.5), (-10.05, -3.8)), ((10.05, -21.5), (-10.05, -21.5))): h = W(p, q); balustrade(h, 0, h.L, 13.15, 1.5, STO, -.1)
def rider_(a, e, y, way):
    c = np.array(X(a, e)); d = DA*way[0]+DE*way[1]; d = d/np.linalg.norm(d); T = lambda x, h: (float(c[0]+d[0]*x), y+h, float(c[1]+d[1]*x)); G = GREEN
    beam3(T(-.75, 1.05), T(.55, 1.75), .75, .7, G); beam3(T(.45, 1.7), T(.95, 2.65), .42, .5, G); beam3(T(.85, 2.7), T(1.45, 2.35), .28, .34, G); beam3(T(-.75, 1.1), T(-.55, 0), .5, .3, G); beam3(T(-.8, 1.2), T(-1.5, .5), .2, .24, G); beam3(T(.5, 1.5), T(1.25, 1.55), .5, .2, G); beam3(T(1.25, 1.55), T(1.1, 1.0), .45, .16, G)
    beam3(T(-.15, 1.6), T(-.2, 2.6), .5, .42, G); lathe((T(-.2, 0)[0], T(-.2, 0)[2]), [(.05, y+2.55), (.2, y+2.7), (.2, y+2.95), (.03, y+3.1)], 8, G); beam3(T(-.2, 2.4), T(-.85, 3.1), .16, .16, G)
for s in (-1, 1):
    for a, e, y, w in ((9.2, -4.6, 15.6, (.8, .6)), (6.9, -6.2, 17.2, (.3, 1)), (9.2, -20.6, 15.6, (1, -.3))): box(X(a*s, e), DA, 13.1, y-.2, 1.5, 1.5, STO); box(X(a*s, e), DA, y-.2, y, 1.9, 1.9, STO); rider_(a*s, e, y, (w[0]*s, w[1]))
# drum, dome
lath(0, -12.6, [(8.6, 13.1), (8.6, 15.4)], 8, WALL, a0=math.pi/8+math.atan2(DA[1], DA[0])); octagon(0, -12.6, 7.4, 3.6, 15.0, 20.4, 'drum', (3.5, 3.05), (.25, 4.4, 6.0), 1.9); dome_(0, -12.6, 21.6, 29.8, 6.4, 1.75, 34.4, 39.6)

# the wings of the front: five tall windows each
for s in (-1, 1):
    a0, a1 = sorted((10.05*s, 31.0*s)); f = W((a0, -5.15), (a1, -5.15)); L = f.L; rect(f, 0, L, -4, 1.35, BASE, .1); bays('wing', f, 0, L, 1.35, 8.35, -16.1, -12.9, 1.35, 8.3, w=3.4); cornice(f, 0, L, 8.4, .75); slab(f, 0, L, 9.0, 9.6, -.5, .05, STO)
    for i in range(7): u = min(max(L*i/6, .3), L-.3); slab(f, u-.28, u+.28, 9.0, 9.95, -.5, .15, STO)
    slab(f, L/2-2.2, L/2+2.2, 9.0, 10.6, -.4, .1, STO); slab(f, L/2-1.3, L/2+1.3, 10.6, 11.2, -.4, .1, STO)
    for i in range(6): arch(f, L*(i+.5)/6, .1, .45, .5, STO, BASE, .12)

# the low wings on the outer sides of the pavilions: stone, with the same windows; round corners with a shallow dome
for ids in (range(56, 60), range(96, 98)):
    for i in ids:
        f = edge(OUT, i); rect(f, 0, f.L, -4, 1.35, BASE, .1)
        if f.L > 3: bays('wing', f, 0, f.L, 1.35, 8.35, -16.1, -12.9, 1.35, 8.3, w=3.4)
        else: rect(f, 0, f.L, 1.35, 8.35, WALL)
        cornice(f, 0, f.L, 8.4, .75, f.L > 3); slab(f, 0, f.L, 9.0, 9.9, -.5, .05, STO)

# ---------------------------------------------------------------- the terrace house on the north side of the pools
E0, E1, A0, A1 = -105.2, -118.4, -20.3, 28.4; deck = 5.6
f = W((A0, E0), (A1, E0)); L = f.L; rect(f, 0, L, -4, .4, BASE); rect(f, 0, L, .4, deck, YEL); cornice(f, 0, L, deck-.55, .8, False); balustrade(f, 0, L, deck+.05, 1.1, DARK, .3); flat([(A0, E0), (A1, E0), (A1, E1), (A0, E1)], deck, STO)
for i in range(9):
    u = L*(i+.5)/9
    if 2 < i < 6:
        for t in (-1.3, 1.3): column(f, u+t, .3, .4, 5.0, .3, WHITE_, STO)
    arch(f, u, .5, 2.6, 1.05, WHITE_, YEL2, .02)
for p, q in (((A0, E1), (A0, E0)), ((A1, E0), (A1, E1))): g = W(p, q); rect(g, 0, g.L, -4, deck, YEL)
top_ = 14.6; Eb = -128.6
g = W((A0, -114.5), (A1, -114.5)); rect(g, 0, g.L, deck, top_, YEL)      # the back wall of the arcade
for i in range(13): arch(g, g.L*(i+.5)/13, deck+.2, deck+3.0, .95, WHITE_, YEL2, .02)
def arcade(p, q, n, y0, spring, y1):      # arches on columns with a balustrade on top
    f = W(p, q); w = f.L/n; r = w/2-.32
    for j in range(n):
        u = w*(j+.5)
        for k in range(12):
            t0, t1 = math.pi*k/12, math.pi*(k+1)/12; (a, b), (c, d) = ((u-r*math.cos(t), spring+r*math.sin(t)) for t in (t0, t1))
            quad(f(a, b), f(c, d), f(c, y1), f(a, y1), YEL, up(f)); quad(f(a, b, -.5), f(c, d, -.5), f(c, y1, -.5), f(a, y1, -.5), YEL, (-f.o[0], 0, -f.o[1])); quad(f(a, b), f(c, d), f(c, d, -.5), f(a, b, -.5), YEL2, (0, -1, 0))
        for s in (-1, 1): lo, hi = u+min(s*r, s*w/2), u+max(s*r, s*w/2); rect(f, lo, hi, spring, y1, YEL); quad(f(lo, spring, -.5), f(hi, spring, -.5), f(hi, y1, -.5), f(lo, y1, -.5), YEL, (-f.o[0], 0, -f.o[1]))
    for j in range(n+1): u = min(max(w*j, .3), f.L-.3); column(f, u, -.25, y0, spring, .30, WHITE_, STO)
    cornice(f, -.3, f.L+.3, y1-.1, 1.0, False); rail(f, 0, f.L, y1+.5, 1.5, max(w, 2.6), .1)
sp, mid = 11.6, 4.05
for c in (mid-14.2, mid+14.2):      # two porches that step forward
    arcade((c-5.2, -107.2), (c+5.2, -107.2), 4, deck, sp, top_); arcade((c-5.2, -112.2), (c-5.2, -107.2), 2, deck, sp, top_); arcade((c+5.2, -107.2), (c+5.2, -112.2), 2, deck, sp, top_); flat([(c-5.2, -107.2), (c+5.2, -107.2), (c+5.2, -114.6), (c-5.2, -114.6)], top_+.45, STO)
arcade((mid-9.0, -112.2), (mid+9.0, -112.2), 8, deck, sp, top_)
for a, b in ((A0, mid-19.4), (mid+19.4, A1)): arcade((a, -112.2), (b, -112.2), max(int((b-a)/2.4), 1), deck, sp, top_)
flat([(A0, -112.2), (A1, -112.2), (A1, Eb), (A0, Eb)], top_+.42, STO)
for i in range(7): g = W((A0, E0-1.2), (A1, E0-1.2)); slab(g, 4.4, L-4.4, deck, deck+.9-.13*i, -3.6+.45*i, -3.6+.45*(i+1), STO)      # the steps for sitting in the sun
for p, q in (((A0, Eb), (A0, -112.2)), ((A1, -112.2), (A1, Eb)), ((A1, Eb), (A0, Eb))):
    g = W(p, q); rect(g, 0, g.L, 9.0, top_, YEL); cornice(g, 0, g.L, top_-.1, .8, False); rail(g, 0, g.L, top_+.5, 1.4, 4.0, 0)
    for i in range(int(g.L/4.4)): arch(g, g.L*(i+.5)/int(g.L/4.4), 11.0, 12.2, .8, WHITE_, YEL2, .02)
for a in (A0+3.2, A1-3.2):      # round lookouts
    e = -123.6; box(X(a, e), DA, top_+.3, top_+2.4, 8.4, 8.4, YEL); box(X(a, e), DA, top_+2.4, top_+2.7, 8.9, 8.9, STO); lath(a, e, [(3.3, top_+2.6), (3.3, top_+7.4), (3.6, top_+7.6), (4.1, top_+8.1), (4.1, top_+8.4), (3.9, top_+8.5)], 32, YEL); lath(a, e, [(3.9, top_+8.45), (.02, top_+8.5)], 32, STO)
    for i in range(16): t = TAU*i/16; c = np.array(X(a, e))+np.array((math.cos(t), math.sin(t)))*3.35; box(c, (-math.sin(t), math.cos(t)), top_+3.0, top_+7.3, .4, .25, YEL2, False); q = np.array(X(a, e))+np.array((math.cos(t), math.sin(t)))*3.8; box(q, (-math.sin(t), math.cos(t)), top_+8.5, top_+9.4, .08, .08, DARK)
    lath(a, e, [(3.84, top_+9.35), (3.84, top_+9.45)], 32, DARK); lath(a, e, [(.06, top_+8.5), (.03, top_+12.5)], 6, WHITE_)

np.savez_compressed(Path(__file__).resolve().parents[1]/'budapest/models/szechenyi_panels.npz', v=np.array(TV, np.float32), uv=np.array(TUV, np.float32), k=np.array(TK), names=np.array(SHEETS)); print(len(TK), 'photographed triangles')
V3 = lambda a, e, h: (*X(a, e), h)
save('szechenyi_base', [(V3(-20, 60, 14), V3(0, 0, 13)), (V3(0, -88, 3), V3(62, -60, 10)), (V3(0, 90, 110), V3(0, -60, 0)), (V3(-60, -75, 8), V3(5, -110, 9))], X(0, 0))
