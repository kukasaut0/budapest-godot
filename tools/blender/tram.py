"""The yellow low-floor trams, Siemens Combino (lines 4 and 6) and CAF Urbos 3: an end section and a middle one of each.
Measures and colours as in transit_kit.gd, which still adds bogie, pantograph, mirrors and the destination sign.
blender -b --factory-startup -P tools/blender/tram.py"""
import math, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import bmesh, bpy
import export as E
from export import lerp, spans, hollow, seat, text

L = 4.4
# half of the cross-section from below: (height, half width)
PRO = [(.17, 1.15), (.30, 1.19), (1.15, 1.20), (2.40, 1.20), (3.02, 1.19), (3.15, 1.165), (3.24, 1.10), (3.32, .90), (3.37, .50), (3.40, 0.0)]
# the front from below: (height, how far forward)
TIP = [(.17, L+.10), (.60, L+.24), (.95, L+.24), (1.45, L+.18), (2.2, L+.02), (2.95, L-.20), (3.25, L-.34), (3.40, L-.55)]
CAF = False
ZF, BOXY = 3.55, 5.5      # where the front begins to curve, how square it is in plan
# one side from the front back: p plain, w window, W window with a tilting upper part, d double door, c cab window; * = equal share of the rest
END = 'c0.95 d1.30 p0.12 W* p0.10 d1.30 p0.10 w0.95 p0.12'
MID = 'p0.15 W* W* p0.10 d1.30 p0.10 W* p0.15'
SILL, HEAD, BAR = 1.02, 2.62, 2.22      # windows; BAR = the rail of the tilting part


CAF_PRO = [(.16, 1.14), (.32, 1.19), (1.0, 1.20), (2.45, 1.20), (3.00, 1.185), (3.15, 1.14), (3.25, 1.03), (3.33, .76), (3.38, .38), (3.40, 0.0)]
CAF_TIP = [(.16, 3.34), (.45, 3.52), (.85, 3.60), (1.35, 3.57), (2.1, 3.41), (2.8, 3.15), (3.2, 2.92), (3.40, 2.66)]
CAF_SCREEN = [(1.27, .62), (1.36, .84), (1.6, .89), (2.52, .875), (2.62, .84)]
CAF_MASK = [(.44, .22), (.50, .50), (.62, .72), (.82, .88), (1.1, .95), (1.9, .95), (2.6, .93), (3.0, .85), (3.2, .72), (3.33, .50)]


def use(kind):
    """the measures of one make"""
    global CAF, L, PRO, TIP, ZF, BOXY, END, MID, SILL, HEAD, BAR
    CAF = kind == 'caf'
    if CAF:
        L, PRO, TIP, ZF, BOXY = 3.3, CAF_PRO, CAF_TIP, 2.35, 4.0
        END, MID = 'c1.05 p0.10 e0.80 p0.05 w* w* p0.10', 'p0.05 w* d1.30 w* p0.05'; SILL, HEAD, BAR = 1.05, 2.60, 2.22


def side_paint(h, z, parts):
    """material of the side at height h, place z"""
    kind, a, b = next(((k, a, b) for k, a, b in parts if a <= z <= b), ('p', -9, 9))
    d, mid = min(z-a, b-z), (a+b)/2
    if kind in 'de' and .30 < h < 2.66:
        if d < .02 or kind == 'd' and abs(z-mid) < .012 or h > HEAD: return 'ink'
        if (.42 if CAF else .62) < h < HEAD-.08 and d > .11 and (kind == 'e' or abs(z-mid) > .08): return 'glass'
        return 'ink' if CAF else 'honey'
    foot = SILL-.04 if kind == 'c' else SILL
    if kind in 'wWc' and foot < h < HEAD and d > .045:
        if d < .075 or h < foot+.035 or h > HEAD-.035: return 'rubber'
        if kind == 'W' and (BAR < h < BAR+.04 or h > BAR and abs(z-mid) < .02): return 'rubber'
        return 'glass'
    if h < .30: return 'black'
    if CAF:
        if 2.70 < h < 2.80: return 'ink'
        return 'honey' if h < 3.20 else 'stone'
    if 2.74 < h < 2.88: return 'stripe'
    return 'honey' if h < 3.10 else 'stone'


def front_paint(h, f):
    """material of the front at height h, f of the half width from the middle"""
    if CAF:
        if 1.27 < h < 2.62 and f < lerp(CAF_SCREEN, h): return 'screen'
        if .44 < h < 3.33 and f < lerp(CAF_MASK, h): return 'ink'
        return 'black' if h < .30 else 'honey'
    if 1.50 < h < 2.70 and f < .93 and not (h < 1.54 and f > .86): return 'screen'
    if 1.40 < h < 3.24 and f < (.985 if 1.5 < h < 3.0 else .955 if h < 3.0 or h < 1.5 else .74): return 'ink'
    if .68 < h < .86: return 'rubber'
    if h < .30: return 'black'
    if 2.74 < h < 2.88: return 'stripe'
    return 'honey' if h < 3.10 else 'stone'


def body(end):
    z1 = ZF if end else L; parts = spans(END if end else MID, z1, -L)
    heights = {y for y, _ in PRO} | {.30, .62, .68, .86, SILL-.04, SILL, SILL+.035, 1.40, 1.50, 1.54, BAR, BAR+.04, HEAD-.08, HEAD-.035, HEAD, 2.66, 2.70, 2.74, 2.88, 3.0, 3.10, 3.24}
    if CAF: heights |= {.42, .44, .50, .82, 1.1, 1.27, 1.36, 1.6, 2.52, 2.62, 2.80, 3.20, 3.33}
    heights = sorted(heights); half = [(h, lerp(PRO, h)) for h in heights]; n = len(half)
    ring = [(1, h, w) for h, w in half]+[(-1, h, w) for h, w in half[::-1][1:]]; m = len(ring)
    zs = {-L, z1}
    for k, a, b in parts:
        mid = (a+b)/2; zs |= {a, b}
        if k in 'de': zs |= {a+.02, b-.02, a+.11, b-.11, mid-.012, mid+.012, mid-.08, mid+.08}
        if k in 'wWc': zs |= {a+.045, b-.045, a+.075, b-.075} | ({mid-.02, mid+.02} if k == 'W' else set())
    zs = sorted(zs); zs = [z for i, z in enumerate(zs) if not i or z-zs[i-1] > .004]
    fs = [1, .995, .985, .97, .955, .93, .86, .74, .60, .42, .22, 0] if end else []
    V = [(s*w, z, h) for z in zs for s, h, w in ring]
    def cols(h):      # the CAF's columns follow the edges of its black mask and screen, so these stay smooth
        if not CAF: return fs
        m = lerp(CAF_MASK, h); c = min(lerp(CAF_SCREEN, h), m-.03); return [1, (1+m)/2, m, (m+c)/2, c, c*.78, c*.52, c*.25, 0]
    if end and CAF: fs = cols(1.6)
    of = [cols(h) for s, h, w in ring] if end else []
    for j in range(1, len(fs)):
        V += [(s*w*of[k][j], ZF+(lerp(TIP, h)-ZF)*(1-of[k][j]**BOXY)**(1/BOXY), h) for k, (s, h, w) in enumerate(ring)]
    F, M = [], []
    for j in range(len(zs)+len(fs)-2):
        for k in range(m):
            (s0, h0, _), (s1, h1, _) = ring[k], ring[(k+1) % m]; h = (h0+h1)/2
            if k == m-1: mat = 'black'
            elif j < len(zs)-1: mat = side_paint(h, (zs[j]+zs[j+1])/2, parts)
            else:
                i = j-len(zs)+1; mat = front_paint(h, (fs[i]+fs[i+1])/2)
                if CAF: mat = 'black' if h < .30 else 'screen' if i >= 4 and 1.27 < h < 2.62 else 'ink' if i >= 2 and .44 < h < 3.33 else 'honey'
            F.append((j*m+k, (j+1)*m+k, (j+1)*m+(k+1) % m, j*m+(k+1) % m)); M.append(mat)
    F.append(tuple(range(m))); M.append('black')
    if not end: F.append(tuple((len(zs)-1)*m+k for k in range(m))[::-1]); M.append('black')
    o = E.mesh('body', V, F, M)
    bm = bmesh.new(); bm.from_mesh(o.data)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=.0005); bmesh.ops.dissolve_degenerate(bm, edges=bm.edges, dist=.0005); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.normal_update()
    glass = hollow(bm); bm.to_mesh(o.data); bm.free(); return o, glass


def front_at(x, h):
    """how far forward the front is at x, h"""
    f = min(abs(x)/max(lerp(PRO, h), .01), 1); return ZF+(lerp(TIP, h)-ZF)*(1-f**BOXY)**(1/BOXY)


def disc(x, h, r, mat, ring='steel'):
    f = front_at(x, h)
    return [E.rod('rim', (x, f-.05, h), (x, f+.012, h), r*1.28, ring, 16), E.rod('bulb', (x, f-.05, h), (x, f+.026, h), r, mat, 16)]


def inside(end):
    parts = spans(END if end else MID, ZF if end else L, -L); front = ZF-1.0 if end else L-.05
    P = [E.box('floor', (0, (front-L+(ZF+.35-front if end else 0))/2, .48), (2.26, front+L+(ZF+.35-front if end else 0), .04), 'floor'), E.box('ceiling', (0, (front-L)/2, 2.86), (1.55, front+L-.1, .04), 'lining')]
    for x in (-.55, .55): P.append(E.box('strip', (x, (front-L)/2, 2.835), (.16, front+L-.4, .02), 'ceil'))
    for x in (-.45, .45): P.append(E.rod('rail', (x, -L+.2, 2.28), (x, front-.1, 2.28), .018, 'pole', 8))
    for k, a, b in parts:
        if k in 'de':
            for x in (-1, 1):
                for z in (a-.04, b+.04): P.append(E.rod('post', (x*.95, z, .50), (x*.95, z, 2.84), .019, 'pole', 8))
                P.append(E.rod('post', (x*.45, (a+b)/2, .50), (x*.45, (a+b)/2, 2.84), .019, 'pole', 8))
    z, n = -L+.55, 0
    while z < front-.45:
        if not any(k in 'de' and a-.35 < z < b+.35 for k, a, b in parts):
            for x in (-.90, -.45, .45, .90): P += seat(x, z, 1 if n % 4 else -1)
            n += 1
        z += .86
    for x in (-.45, .45):
        for i in range(-4, 4):
            z = i*1.02+.3
            if z < front-.3: P += [E.rod('strap', (x, z, 2.28), (x, z, 2.10), .006, 'black', 5), E.box('loop', (x, z, 2.07), (.02, .11, .05), 'pole', .008)]
    if end:      # the driver behind a half glazed wall
        w = ZF-.95
        P += [E.box('wall', (0, w, 1.05), (2.26, .07, 1.14), 'lining', .02), E.box('wall', (0, w, 2.72), (2.26, .07, .28), 'lining', .02)]
        for x in (-1.08, -.36, .36, 1.08): P.append(E.rod('post', (x, w, 1.60), (x, w, 2.60), .025, 'black', 8))
        P += seat(0, ZF-.10, 1)+[E.box('desk', (0, ZF+.47, 1.28), (1.60, .42, .26), 'black', .07), E.box('display', (.34, ZF+.37, 1.47), (.30, .06, .18), 'shell', .02), E.box('display', (-.34, ZF+.37, 1.47), (.30, .06, .18), 'shell', .02),
            E.box('lever', (-.60, ZF+.25, 1.45), (.07, .07, .12), 'red', .02), E.box('dash', (0, ZF+.65, 1.02), (1.90, .30, .90), 'black', .10)]
    return P


def roof(end):
    P = []
    def unit(z, l, w, h, mat='plate'):
        P.append(E.box('unit', (0, z, 3.36+h/2), (w, l, h), mat, .025))
        for x in (-1, 1):
            for i in range(int((l-.3)/.11)): P.append(E.box('louvre', (x*(w/2+.004), z-l/2+.2+i*.11, 3.36+h*.55), (.012, .05, h*.55), 'black'))
        for q in (-l/4, l/4): P.append(E.rod('fan', (0, z+q, 3.36+h), (0, z+q, 3.385+h), min(w*.28, .34), 'black', 20)); P.append(E.rod('hub', (0, z+q, 3.385+h), (0, z+q, 3.40+h), .08, 'steel', 12))
    if CAF:
        unit(-.5, 3.0, 1.50, .28)
        if end: unit(1.6, .8, 1.30, .22, 'white')
    else:
        unit(-2.6, 1.7, 1.50, .30); unit(-.35, 1.9, 1.30, .24, 'white')
        if end: unit(1.75, 1.3, 1.45, .26)
    for x in (-.78, .84):
        P.append(E.rod('cable', (x, -L+.2, 3.34), (x, ZF-1.15 if end else L-.2, 3.34), .035, 'black', 8))
        for i in range(9):
            z = -L+.5+i*.85
            if z < (ZF-1.15 if end else L-.3): P.append(E.box('clip', (x, z, 3.33), (.10, .06, .07), 'steel'))
    for x in (-.55, .55):
        for z in (() if CAF else (.95, 1.15)): P += [E.rod('insulator', (x, z, 3.38), (x, z, 3.52), .045, 'brown', 10), E.rod('bus', (x, z-.2, 3.53), (x, z+.2, 3.53), .012, 'steel', 6)]
    return P


def trim(end):
    """what stands proud of the sides: door seals, push buttons, step edges, seams of the skirt"""
    P = []
    for k, a, b in spans(END if end else MID, ZF if end else L, -L):
        mid = (a+b)/2
        for x in (-1, 1):
            if k in 'de':
                P += [E.rod('seal', (x*1.212, mid if k == 'd' else a+.03, .32), (x*1.205, mid if k == 'd' else a+.03, 2.60), .012, 'rubber', 8), E.box('step', (x*1.175, mid, .295), (.06, b-a-.06, .035), 'steel'),
                      E.rod('button', (x*1.195, mid-.14, 1.12), (x*1.222, mid-.14, 1.12), .045, 'steel', 14), E.rod('button', (x*1.20, mid-.14, 1.12), (x*1.228, mid-.14, 1.12), .028, 'green', 14),
                      E.box('runner', (x*1.19, mid, 2.70), (.035, b-a+.08, .045), 'black')]
            else:
                for z in ([a+.02] if b-a > .5 else []): P.append(E.box('seam', (x*1.172, z, .66), (.012, .014, .68), 'ink'))
                if b-a > 1.0: P.append(E.box('flap', (x*1.180, mid, .52), (.012, .70, .014), 'ink'))
        if k in 'wW':
            for x in (-1, 1): P.append(E.box('drip', (x*1.188, mid, HEAD+.045), (.03, b-a-.06, .018), 'steel'))
    return P


def combino_front():
    P = []
    for x in (-1, 1):
        P += disc(x*.83, 1.17, .095, 'lamp')+disc(x*.83, .97, .075, 'rear', 'black')+disc(x*.90, 1.31, .035, 'amber', 'black')
    for a, b in (((-.18, 1.45), (-.72, 2.15)), ((-.50, 1.90), (-.86, 2.30))):
        P.append(E.rod('wiper', (a[0], front_at(*a)+.04, a[1]), (b[0], front_at(*b)+.04, b[1]), .011, 'black', 6))
        P.append(E.rod('blade', (b[0]+.02, front_at(*b)+.045, b[1]-.28), (b[0]-.02, front_at(*b)+.045, b[1]+.22), .016, 'black', 6))
    P.append(E.box('coupler', (0, L+.20, .40), (.55, .16, .20), 'black', .05)); P.append(E.rod('coupler', (0, L+.1, .40), (0, L+.36, .40), .07, 'plate', 12))
    P.append(text('2017', (0, front_at(0, 1.12)+.008, 1.12), .15, 'ink', 0))
    for x in (-1, 1): P.append(text('2017', (x*1.207, 2.9, .78), .14, 'ink', x)); P.append(text('BKK', (x*1.209, 2.9, .62), .12, 'iron', x))
    return P


def wipers(pairs):
    P = []
    for a, b in pairs:
        P.append(E.rod('wiper', (a[0], front_at(*a)+.04, a[1]), (b[0], front_at(*b)+.04, b[1]), .011, 'black', 6))
        P.append(E.rod('blade', (b[0]+.02, front_at(*b)+.045, b[1]-.25), (b[0]-.02, front_at(*b)+.045, b[1]+.20), .016, 'black', 6))
    return P


def caf_front():
    P = disc(.74, 1.12, .055, 'lamp')+disc(.58, 1.12, .045, 'lamp')+disc(.72, .94, .055, 'rear')+disc(.56, .93, .055, 'amber')+disc(-.74, 1.12, .055, 'lamp')+disc(-.58, 1.12, .045, 'lamp')+disc(-.72, .94, .055, 'rear')+disc(-.56, .93, .055, 'amber')
    P += wipers((((.35, 1.30), (.72, 1.95)), ((.28, 1.30), (.66, 1.98))))
    for x in (-1, 1):
        P.append(E.rod('stalk', (x*1.17, ZF+.02, 2.66), (x*1.30, ZF+.10, 2.64), .025, 'black', 8)); P.append(E.box('camera', (x*1.31, ZF+.12, 2.62), (.12, .24, .15), 'black', .05))
        P.append(E.rod('seam', (x*.55, front_at(x*.55, .40)+.006, .40), (x*.62, front_at(x*.62, 1.0)+.006, 1.0), .006, 'iron', 6))
    P.append(text('2224', (0, max(front_at(0, h) for h in (.60, .68, .76))+.028, .68), .13, 'white', 0))
    for x in (-1, 1): P.append(text('2224', (x*1.207, ZF-.55, .84), .13, 'ink', x)); P.append(text('BKK', (x*1.209, ZF-.55, .69), .11, 'iron', x))
    return P


def section(end):
    E.clear(); shell, glass_and_lining = body(end); glass, lining = glass_and_lining; P = [shell, lining]+inside(end)+roof(end)+trim(end)
    for i in range(5):      # bellows towards the next section, rib by rib
        P.append(E.box('bellows', (0, -L-.036-i*.072, 1.77), (2.16-(.09 if i % 2 else 0), .072, 2.90-(.09 if i % 2 else 0)), 'black', .09))
    if end: P += caf_front() if CAF else combino_front()
    return E.corners(P), E.corners([glass])


made = {}
for kind, name in (('combino', 'tram'), ('caf', 'caf')):
    if kind == 'caf': use(kind)
    for part, end in (('_end', True), ('_mid', False)): made[name+part], made[name+part+'+glass'] = section(end)
E.save(made)
