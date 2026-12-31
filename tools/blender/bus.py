"""Budapest buses and trolleybuses: Citaro and MAN solo, Volvo and Conecto articulated, Solaris trolleybuses, solo and articulated.
Measures and colours as in transit_kit.gd, which still adds the destination signs.
blender -b --factory-startup -P tools/blender/bus.py"""
import math, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import bmesh
import export as E
from export import lerp, spans, hollow, seat, text

# half of the cross-section from below: (height, half width)
PRO = [(.29, 1.24), (.40, 1.27), (1.10, 1.275), (2.50, 1.27), (2.95, 1.258), (3.02, 1.225), (3.065, 1.14), (3.092, .86), (3.10, 0.0)]
ARCH, HUB = .565, .485
SILL, HEAD, FOOT, DOOR, BAR = 1.22, 2.44, .33, 2.46, 2.02
ZF, BOXF, BOXR = 2.20, 9.0, 9.0
# part 0 = solo, 1 = front half of an articulated bus, 2 = its trailer
Z1, Z0 = (2.20, 2.20, -.36), (-9.02, -7.30, -7.32)
AXLES = ((0.0, -5.9), (0.0, -5.9), (-4.3,))
RIGHT = ('p0.08 d1.25 w1.40 w1.62 d1.25 w1.70 W1.70 d1.25 w*', 'p0.08 d1.25 W1.40 w1.62 d1.25 W* w*', 'p0.10 w0.72 d1.25 W1.60 w1.55 d1.22 p*')
LEFT = ('c1.25 w* W* w* w* W* w* p0.30', 'c1.25 w* W* w* w* W* p0.05', 'p0.10 w* W* w* l0.9')

# the front from below: (height, how far forward); the back: (height, how far behind the last axle section)
NOSE = [(.29, 2.56), (.45, 2.66), (.95, 2.68), (1.25, 2.67), (2.0, 2.645), (2.75, 2.59), (2.98, 2.53), (3.10, 2.40)]
TAIL = [(.29, .20), (.5, .28), (1.4, .27), (2.3, .20), (2.9, .08), (3.10, 0.0)]
# black mask and windscreen of each face: (height, half width); right = door side, left = driver
def sym(mask, screen): return dict(right=(mask, screen), left=(mask, screen))
FACES = dict(
    citaro=sym([(1.02, .62), (1.12, 1.02), (1.30, 1.15), (2.90, 1.09), (2.96, 1.02)], [(1.14, .66), (1.22, 1.00), (1.34, 1.10), (2.50, 1.07)]),
    conecto=sym([(1.04, 1.12), (1.16, 1.16), (2.92, 1.09), (2.98, 1.02)], [(1.18, 1.10), (2.48, 1.06)]),
    man=sym([(1.00, .90), (1.10, 1.12), (2.92, 1.09), (2.98, 1.0)], [(1.10, .96), (1.20, 1.08), (2.50, 1.06)]),
    volvo=sym([(1.02, .96), (1.14, 1.14), (2.92, 1.09), (2.98, 1.0)], [(1.12, .94), (1.22, 1.09), (2.50, 1.06)]),
    solaris=dict(right=([(.86, 1.13), (.98, 1.16), (2.92, 1.09), (2.98, 1.0)], [(.92, 1.08), (1.04, 1.10), (2.50, 1.06)]),
                 left=([(1.0, .20), (1.16, 1.12), (1.24, 1.15), (2.92, 1.09), (2.98, 1.0)], [(1.10, .30), (1.22, 1.06), (2.50, 1.06)])))
BACK = ([(1.62, .98), (2.86, .96)], [(1.68, .92), (2.50, .92)])


def arch(z, axles):
    """lowest height of the side at place z"""
    return max([HUB+math.sqrt(ARCH*ARCH-(z-a)**2) for a in axles if abs(z-a) < ARCH-.0005], default=0)


def cap_z(z, tip, f, box):
    return z+(tip-z)*max(1-f**box, 0)**(1/box)


def cols(tables, h):
    w = max(lerp(PRO, h), .05); m = min(lerp(tables[0], h)/w, .96); c = max(min(lerp(tables[1], h)/w, m-.025), 0)
    return [1, .996, .982, (1+m)/2, m, (m+c)/2, c, c*.75, c*.48, c*.22, 0]


def side_paint(h, z, parts, body):
    kind, a, b = next(((k, a, b) for k, a, b in parts if a <= z <= b), ('p', -99, 99))
    d, mid = min(z-a, b-z), (a+b)/2
    if h < FOOT: return 'black'
    if kind in 'def' and h < DOOR:
        if d < .03 or kind == 'd' and abs(z-mid) < .012: return 'rubber'
        if .46 < h < DOOR-.09 and d > .10 and (kind == 'e' or abs(z-mid) > .075): return 'glass'
        return 'ink'
    foot = .98 if kind == 'c' else SILL
    if kind in 'wWc' and foot < h < HEAD and d > .035:
        if d < .062 or h < foot+.028 or h > HEAD-.028: return 'rubber'
        if kind == 'W' and (BAR < h < BAR+.04 or h > BAR and abs(z-mid) < .02): return 'rubber'
        return 'glass'
    if foot-.10 < h < 2.84 and kind != 'l': return 'ink'
    return body


def shell(part, face, col):
    z1, z0, axles = Z1[part], Z0[part], AXLES[part]; front, rear = part < 2, part != 1
    right, left = spans(RIGHT[part], z1, z0), spans(LEFT[part], z1, z0)
    heights = {y for y, _ in PRO} | {FOOT, .46, .60, .75, .90, .98, .88, 1.008, SILL-.10, SILL, SILL+.028, BAR, BAR+.04, DOOR-.09, HEAD-.028, HEAD, DOOR, 2.84, 2.90}
    for tables in list(FACES[face].values())+[BACK]:
        for t in tables: heights |= {y for y, _ in t if .29 < y < 3.10}
    heights = sorted(heights); heights = [h for i, h in enumerate(heights) if not i or h-heights[i-1] > .004]
    ring = [(1, h) for h in heights]+[(-1, h) for h in heights[::-1][1:]]; m = len(ring)
    zs = {z0, z1}
    for parts in (right, left):
        for k, a, b in parts:
            mid = (a+b)/2; zs |= {a, b}
            if k in 'def': zs |= {a+.03, b-.03, a+.10, b-.10, mid-.012, mid+.012, mid-.075, mid+.075}
            if k in 'wWc': zs |= {a+.035, b-.035, a+.062, b-.062} | ({mid-.02, mid+.02} if k == 'W' else set())
    for a in axles: zs |= {a-ARCH*math.cos(math.pi*k/14) for k in range(15)}
    zs = sorted(z for z in zs if z0 <= z <= z1); zs = [z for i, z in enumerate(zs) if not i or z-zs[i-1] > .004]
    if zs[-1] != z1: zs[-1] = z1
    side = lambda s: FACES[face]['left' if s > 0 else 'right']

    def cap(j, tip, tip_z, box, tables):
        out = []
        for s, h in ring:
            f = cols(tables(s), h)[j]; out.append((s*lerp(PRO, h)*f, cap_z(tip_z, lerp(tip, h), f, box), h))
        return out
    N = 11
    rings = []
    if rear: rings += [('rear', j, cap(j, [(y, z0-d) for y, d in TAIL], z0, BOXR, lambda s: BACK)) for j in range(N-1, 0, -1)]
    for z in zs:
        low = arch(z, axles); rings.append(('side', z, [(s*lerp(PRO, max(h, low)), z, max(h, low)) for s, h in ring]))
    if front: rings += [('front', j, cap(j, NOSE, ZF, BOXF, side)) for j in range(1, N)]
    V = [v for _, _, r in rings for v in r]; F, M = [], []
    for j in range(len(rings)-1):
        (ka, a, _), (kb, b, _) = rings[j], rings[j+1]
        for k in range(m):
            (s0, h0), (s1, h1) = ring[k], ring[(k+1) % m]; h = (h0+h1)/2
            if k == m-1: mat = 'black'
            elif ka == 'side' and kb == 'side':
                s = s0 if k != len(heights)-1 else 1
                mat = side_paint(h, (a+b)/2, left if s > 0 else right, col)
            else:
                if 'front' in (ka, kb): i = (b if kb == 'front' else a)-1; mask, screen = side(s0)
                else: i = (a if ka == 'rear' else b)-1; mask, screen = BACK
                mat = 'black' if h < FOOT else 'screen' if i >= 6 and screen[0][0] < h < screen[-1][0] else 'ink' if i >= 4 and mask[0][0] < h < mask[-1][0] else col
            F.append((j*m+k, (j+1)*m+k, (j+1)*m+(k+1) % m, j*m+(k+1) % m)); M.append(mat)
    if not rear: F.append(tuple(range(m))); M.append('black')
    if not front: F.append(tuple((len(rings)-1)*m+k for k in range(m))[::-1]); M.append('black')
    o = E.mesh('body', V, F, M)
    bm = bmesh.new(); bm.from_mesh(o.data)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=.0005); bmesh.ops.dissolve_degenerate(bm, edges=bm.edges, dist=.0005); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.normal_update()
    glass = hollow(bm); bm.to_mesh(o.data); bm.free(); return [o, glass[1]], glass[0]


def end_at(x, h, back=None):
    """how far forward the front (or, with back = z of the last section, the back) is at x, h"""
    f = min(abs(x)/max(lerp(PRO, h), .01), 1)
    if back is None: return cap_z(ZF, lerp(NOSE, h), f, BOXF)
    return cap_z(back, back-lerp(TAIL, h), f, BOXR)


def film(R, out, mat, back=None):
    """something flat on the front or back: rows of (height, x from, x to) from below, following the curve"""
    F = [R[0]]
    for a, b in zip(R, R[1:]):
        n = max(math.ceil((b[0]-a[0])/.12), 1)
        F += [tuple(a[i]+(b[i]-a[i])*k/n for i in range(3)) for k in range(1, n+1)]
    cols_ = max(1, min(int(max(r[2]-r[1] for r in F)/.11)+1, 20)); way = 1 if back is None else -1
    V = []
    for h, x0, x1 in F:
        for k in range(cols_+1):
            x = x0+(x1-x0)*k/cols_; V.append((x, end_at(x, h, back)+way*out, h))
    n = cols_+1; faces = []
    for i in range(len(F)-1):
        for k in range(cols_):
            q = (i*n+k, i*n+k+1, (i+1)*n+k+1, (i+1)*n+k); faces.append(q if way > 0 else q[::-1])
    return E.mesh('film', V, faces, [mat]*len(faces))


def both(R, out, mat, back=None):
    return [film(R, out, mat, back), film([(h, -b, -a) for h, a, b in R], out, mat, back)]


def disc(x, h, r, mat, ring='steel', back=None):
    f = end_at(x, h, back); way = 1 if back is None else -1
    return [E.rod('rim', (x, f-way*.05, h), (x, f+way*.014, h), r*1.28, ring, 14), E.rod('bulb', (x, f-way*.05, h), (x, f+way*.028, h), r, mat, 14)]


def mirror(x, y, z, h):
    P = []
    for e in (-1, 1):
        P += [E.rod('arm', (e*(lerp(PRO, y)-.02), z-.25, y+h*.3), (e*x, z, y+h*.35), .02, 'black', 8), E.box('mirror', (e*x, z, y), (.19, .11, h), 'black', .045),
              E.box('silver', (e*x, z-.06, y), (.14, .012, h-.07), 'zinc')]
    return P


def lathe(x, z, e, profile, mat, n=28):
    """a body of revolution round the axle at x, z; profile = (inward from x, radius)"""
    V = [(x-e*d, z+r*math.cos(2*math.pi*i/n), HUB+r*math.sin(2*math.pi*i/n)) for d, r in profile for i in range(n)]
    F = [(j*n+i, j*n+(i+1) % n, (j+1)*n+(i+1) % n, (j+1)*n+i) for j in range(len(profile)-1) for i in range(n)]
    o = E.mesh('wheel', V, F, [mat]*len(F))
    bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=.0005); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(o.data); bm.free(); return o


def wheels(z, rearmost):
    P = []
    for e in (-1, 1):
        x = e*1.232
        P += [lathe(x, z, e, [(.32, .30), (.32, .45), (.28, .485), (.20, .485), (.19, .47), (.17, .485), (.12, .485), (.11, .47), (.09, .485), (.035, .482), (.008, .455), (0, .40), (.012, .315)], 'tyre'),
              lathe(x, z, e, [(.012, .315), (.004, .295), (.03, .28), (.085, .25), (.09, .17), (.03, .14), (.02, .085), (-.025, .07), (-.03, 0)], 'zinc')]
        for i in range(8):
            a = math.tau*i/8; q = .215
            P.append(E.rod('hole', (x-e*.06, z+q*math.cos(a), HUB+q*math.sin(a)), (x-e*.078, z+q*math.cos(a), HUB+q*math.sin(a)), .036, 'black', 10))
        for i in range(10):
            a = math.tau*i/10; q = .112
            P.append(E.rod('nut', (x-e*.04, z+q*math.cos(a), HUB+q*math.sin(a)), (x+e*.004, z+q*math.cos(a), HUB+q*math.sin(a)), .016, 'steel', 6))
        lip = [(z-ARCH*math.cos(math.pi*k/14), HUB+ARCH*math.sin(math.pi*k/14)) for k in range(15)]
        for (a, b), (c, d) in zip(lip, lip[1:]):
            P.append(E.rod('lip', (e*(lerp(PRO, b)+.004), a, b), (e*(lerp(PRO, d)+.004), c, d), .022, 'rubber', 6))
        P.append(E.box('well', (e*.66, z, .72), (.06, 2*ARCH+.04, .78), 'black'))
        P.append(E.box('flap', (x-e*.16, z-ARCH+.02, .33), (.30, .02, .24), 'rubber'))
    P.append(E.rod('axle', (-1.0, z, HUB), (1.0, z, HUB), .09, 'iron', 10))
    return P


def inside(part, face, col):
    z1, z0, axles = Z1[part], Z0[part], AXLES[part]; right = spans(RIGHT[part], z1, z0); doors = [(a, b) for k, a, b in right if k in 'def']
    front = 2.42 if part < 2 else z1-.02; back = z0+.05; mid, long = (front+back)/2, front-back
    P = [E.box('floor', (0, mid, .345), (2.40, long, .04), 'floor'), E.box('ceiling', (0, mid-.15, 2.80), (1.70, long-.4, .035), 'lining')]
    for x in (-.55, .55): P.append(E.box('strip', (x, mid-.2, 2.775), (.16, long-1.0, .02), 'ceil'))
    for x in (-.52, .52): P.append(E.rod('rail', (x, back+.4, 2.20), (x, min(front-1.0, z1-.3), 2.20), .018, 'pole', 8))
    for a, b in doors:
        for z in (a-.05, b+.05):
            if z0+.2 < z < z1: P += [E.rod('post', (-.92, z, .37), (-.92, z, 2.78), .019, 'pole', 8), E.box('glassframe', (-1.04, z, .95), (.26, .03, .60), 'shell', .01)]
    for a in axles:
        for x in (-.90, .90): P.append(E.box('wheelbox', (x, a, .80), (.55, 2*ARCH, .50), 'lining', .12))
    z, n = back+(1.45 if part != 1 else .75), 0
    end = 1.0 if part < 2 else front-.4
    while z < end:
        near = any(abs(z-a) < .62 for a in axles)
        for x in (-.92, -.49, .49, .92):
            if x < 0 and any(a-.30 < z < b+.30 for a, b in doors): continue
            Q = seat(x, z, 1)
            if near and abs(x) > .6:
                for o in Q: o.location.z += .17
            P += Q
        if n % 2 == 0:
            for x in (-.27, .27): P.append(E.rod('post', (x, z-.30, 1.0), (x, z-.30, 2.20), .017, 'pole', 8))
        z += .78; n += 1
    for x in (-.52, .52):
        for i in range(12):
            z = back+1.2+i*.62
            if z < min(end, z1-.5): P += [E.rod('strap', (x, z, 2.20), (x, z, 2.02), .006, 'black', 5), E.box('loop', (x, z, 1.99), (.02, .10, .05), 'pole', .008)]
    if part != 1:      # engine or drive at the back, with the last bench on it
        P.append(E.box('engine', (0, z0+.55, .80), (2.36, 1.0, .90), 'lining', .08))
        for x in (-.90, -.45, 0, .45, .90): P += [E.box('cushion', (x, z0+.72, 1.31), (.43, .42, .09), 'seat', .035), E.box('rest', (x, z0+.50, 1.64), (.43, .08, .62), 'seat', .035)]
    if part < 2:      # the driver, on the left
        x, w = .66, 1.35
        P += [E.box('wall', (.70, w, 1.05), (1.05, .06, 1.35), 'shell', .02), E.rod('post', (.18, w, 1.70), (.18, w, 2.55), .025, 'black', 8), E.box('plinth', (x, 1.85, .50), (1.0, .9, .28), 'black', .05)]
        S = seat(x, 1.70, 1)
        for o in S: o.location.z += .14
        P += S+[E.box('desk', (x-.04, 2.27, 1.02), (.94, .32, .16), 'black', .07), E.box('dash', (x-.04, 2.36, .72), (.94, .22, .50), 'black', .08), E.box('dash', (-.46, 2.37, .70), (1.16, .18, .66), 'black', .08),
                E.box('display', (.36, 2.30, 1.16), (.24, .05, .14), 'shell', .015), E.box('display', (.96, 2.22, 1.16), (.16, .05, .16), 'shell', .015), E.rod('column', (x, 2.32, .85), (x, 2.12, 1.20), .035, 'black', 8)]
        rim = [(x+.23*math.cos(math.tau*i/20), 2.10-.10*math.sin(math.tau*i/20), 1.22+.20*math.sin(math.tau*i/20)) for i in range(21)]
        P += [E.rod('steer', a, b, .018, 'black', 8) for a, b in zip(rim, rim[1:])]+[E.rod('spoke', rim[0], rim[10], .014, 'black', 6), E.rod('spoke', (x, 2.10, 1.22), rim[15], .014, 'black', 6)]
    return P


def trim(part, col):
    z1, z0, axles = Z1[part], Z0[part], AXLES[part]; P = []
    for x, parts in ((-1, spans(RIGHT[part], z1, z0)), (1, spans(LEFT[part], z1, z0))):
        for k, a, b in parts:
            mid = (a+b)/2
            if k in 'def':
                P += [E.box('step', (x*1.235, mid, FOOT-.005), (.07, b-a-.06, .03), 'zinc'), E.rod('seal', (x*1.268, mid if k == 'd' else a+.04, FOOT+.02), (x*1.255, mid if k == 'd' else a+.04, DOOR-.04), .011, 'rubber', 8),
                      E.rod('button', (x*1.24, a-.06, 1.15), (x*1.29, a-.06, 1.15), .04, 'green', 12), E.box('lamp', (x*1.262, mid, DOOR+.05), (.02, .10, .045), 'tail', .01), E.box('gutter', (x*1.257, mid, DOOR+.11), (.035, b-a+.06, .025), 'black')]
                for q in ((a+mid)/2+.10, (mid+b)/2-.10): P.append(E.rod('handle', (x*1.19, q, 1.0), (x*1.19, q, 1.65), .014, 'pole', 8))
            if k in 'p' and b-a > 1.0: P.append(E.box('flap', (x*1.262, mid, .80), (.014, b-a-.2, .012), 'ink'))
            if k == 'l':
                for i in range(12): P.append(E.box('slat', (x*1.268, mid, 1.20+i*.095), (.03, b-a-.14, .035), 'black', .008))
            if k in 'wWc' and b-a > 1.0:      # flaps of the skirt under the windows
                for z in (a+.05, b-.05):
                    if not any(abs(z-q) < ARCH+.05 for q in axles): P.append(E.box('seam', (x*1.266, z, .74), (.012, .012, .72), 'ink'))
        for z in [z0+.5+i*2.2 for i in range(4) if z0+.5+i*2.2 < z1-.2]:
            if not any(abs(z-q) < ARCH+.1 for q in axles): P.append(E.box('marker', (x*1.268, z, .66), (.02, .10, .05), 'amber', .008))
    return P


def lamps(face, col):
    P = [film([(.44, -.27, .27), (.55, -.27, .27)], .012, 'white'), text('AOJB-%d' % (300+len(face)*17), (0, end_at(0, .495)+.020, .495), .085, 'ink', 0)]
    if face == 'citaro':
        P += both([(.60, .70, 1.02), (.66, .62, 1.10), (.78, .72, 1.16), (.86, .98, 1.17)], .010, 'steel')
        for e in (-1, 1): P += disc(e*.86, .71, .062, 'lamp')+disc(e*1.02, .75, .050, 'lamp')
        P.append(film([(.62, -.50, .50), (.63, -.60, .60)], .008, 'black')); P += mirror(1.48, 2.05, 2.62, .42)
    elif face == 'conecto':
        P += both([(.62, .86, 1.00), (.68, .80, 1.12), (.84, .88, 1.17), (.98, .98, 1.16)], .010, 'white')
        for e in (-1, 1): P += disc(e*.88, 1.00, .055, 'lamp')+disc(e*.73, .98, .055, 'lamp')
        P.append(film([(.70, -.46, .46), (.86, -.60, .60)], .008, 'black')); P += mirror(1.46, 2.10, 2.72, .50)
    elif face == 'man':
        P += both([(.66, .86, 1.10), (.74, .74, 1.17), (.86, .84, 1.17)], .010, 'ink')
        for e in (-1, 1): P += disc(e*.76, .92, .055, 'lamp')+disc(e*.78, 1.07, .045, 'lamp')
        P.append(film([(.62, -.62, .62), (.70, -.68, .68)], .010, 'ink')); P += mirror(1.46, 2.12, 2.72, .50)
    elif face == 'volvo':
        P += both([(.60, 1.04, 1.12), (.70, .80, 1.17), (.90, .98, 1.17), (.96, 1.10, 1.17)], .010, 'ink')
        for e in (-1, 1): P += disc(e*.98, .74, .052, 'lamp')+disc(e*1.09, .84, .045, 'lamp')
        P += [film([(.66, -.50, .50), (.68, -.56, .56), (.88, -.66, .66), (.90, -.62, .62)], .010, 'steel'), film([(.69, -.51, .51), (.86, -.61, .61)], .016, 'ink')]+mirror(1.50, 2.27, 2.80, .62)
    else:
        for e in (-1, 1): P += disc(e*1.02, .66, .060, 'lamp')+disc(e*.86, .64, .060, 'lamp')+disc(e*.72, .62, .045, 'amber')
        P.append(film([(.42, -1.10, 1.10), (.43, -1.10, 1.10)], .006, 'ink')); P += mirror(1.46, 2.10, 2.72, .46)
    base = 1.10 if face != 'solaris' else .96
    for a, b in (((-.10, base), (-.78, base+.14)), ((.95, base+.14), (.20, base+.14))):
        P += [E.rod('wiper', (a[0], end_at(*a)+.05, a[1]), (b[0], end_at(*b)+.05, b[1]), .012, 'black', 6), E.rod('blade', (b[0]+.30, end_at(b[0]+.30, b[1]+.02)+.04, b[1]+.02), (b[0]-.15, end_at(b[0]-.15, b[1]-.02)+.04, b[1]-.02), .016, 'black', 6)]
    for e in (-1, 1): P += disc(e*.55, 3.0, .025, 'amber', 'black')
    return P


def stern(z0, col):
    P = [film([(.44, -.27, .27), (.55, -.27, .27)], .012, 'white', z0), film([(.70, -.95, .95), (.71, -.95, .95)], .007, 'ink', z0)]
    for i in range(7): P.append(film([(.80+i*.09, -.62, .62), (.845+i*.09, -.62, .62)], .010, 'black', z0))
    P += both([(.72, 1.00, 1.15), (1.42, 1.02, 1.16)], .010, 'black', z0)
    for e in (-1, 1): P += disc(e*1.08, 1.33, .050, 'tail', 'black', z0)+disc(e*1.08, 1.08, .050, 'amber', 'black', z0)+disc(e*1.08, .84, .050, 'tail', 'black', z0)+disc(e*.55, 3.0, .025, 'tail', 'black', z0)
    P.append(E.box('bumper', (0, z0-.24, .40), (1.9, .10, .14), 'black', .05))
    return P


def roof(part, face, col):
    P = []
    def pod(z, l, w, h, mat=None, y=3.05):
        P.append(E.box('pod', (0, z, y+h/2), (w, l, h), mat or col, min(h*.2, .045)))
        for x in (-1, 1):
            for i in range(int((l-.5)/.11)):
                if (i//8) % 2 == 0: P.append(E.box('louvre', (x*(w/2+.004), z-l/2+.3+i*.11, y+h*.45), (.012, .05, h*.45), 'black'))
        if l > 2.0:
            for q in (-l/4, l/4): P.append(E.rod('fan', (0, z+q, y+h), (0, z+q, y+h+.02), min(w*.22, .30), 'black', 18)); P.append(E.rod('hub', (0, z+q, y+h+.02), (0, z+q, y+h+.035), .07, 'steel', 10))
    if face == 'volvo':
        if part == 1: pod(1.10, 2.0, 2.05, .40); pod(-1.6, 3.2, 2.0, .34); pod(-5.2, 2.4, 1.7, .26)
        else: pod(-3.2, 3.6, 1.9, .32); pod(-6.2, 1.2, 1.6, .22)
    elif face == 'man': pod(-2.6, 7.2, 1.95, .42); pod(1.1, 1.1, 1.6, .24)
    elif face == 'solaris':
        if part < 2: pod(-1.1, 5.6, 2.1, .46, y=3.02)
        if part == 0: pod(-7.0, 2.8, 1.9, .32, y=3.02)
        if part == 1: pod(-5.6, 2.6, 2.0, .34, y=3.02)
        if part == 2: pod(-5.6, 2.6, 1.9, .32, y=3.02)
    else:
        p = (-1.6, -2.4, -3.4)[part]; pod(p, 2.7, 1.75, .26, 'plate' if face == 'citaro' else col); pod(p-3.6 if part < 2 else p-2.6, 1.0, 1.4, .18)
    P.append(E.box('hatch', (0, .2 if part < 2 else -1.5, 3.11), (.9, .9, .04), 'white', .015))
    return P


def poles(z0):
    zp = z0+4.4; P = [E.box('base', (0, zp, 3.50), (1.1, .9, .20), 'iron', .05)]
    for x in (-.30, .30):
        P += [E.rod('pole', (x, zp, 3.60), (x, zp-5.55, 5.52), .026, 'iron', 8), E.box('shoe', (x, zp-5.60, 5.55), (.06, .20, .08), 'black', .02), E.rod('spring', (x, zp+.40, 3.60), (x, zp-.55, 3.76), .045, 'steel', 8),
              E.rod('rope', (x, zp-4.6, 5.19), (x*.4, z0-.15, 3.05), .006, 'black', 4), E.box('hook', (x, zp-2.6, 3.62), (.10, .10, .22), 'black', .02)]
    for x in (-.3, .3): P.append(E.box('reel', (x*.4, z0-.22, 2.98), (.14, .08, .14), 'black', .03))
    return P


def vehicle(part, face, pole):
    E.clear(); col = 'crimson' if face == 'solaris' else 'azure'
    P, glass = shell(part, face, col); P += inside(part, face, col)+trim(part, col)+roof(part, face, col)
    for i, a in enumerate(AXLES[part]): P += wheels(a, i == len(AXLES[part])-1)
    if part < 2: P += lamps(face, col)
    if part != 1: P += stern(Z0[part], col)
    if part == 2:
        for i in range(10): P.append(E.box('bellows', (0, .325-i*.072, 1.72), (2.44-(.10 if i % 2 else 0), .072, 2.74-(.10 if i % 2 else 0)), 'black', .09))
    if pole: P += poles(Z0[part])
    return E.corners(P), E.corners([glass])


made = {}
for name, part, face, pole in (('bus', 0, 'citaro', False), ('bus.man', 0, 'man', False), ('bus_a', 1, 'volvo', False), ('bus_b', 2, 'volvo', False), ('bus_a.con', 1, 'conecto', False), ('bus_b.con', 2, 'conecto', False),
                               ('trolley', 0, 'solaris', True), ('trolley_a', 1, 'solaris', False), ('trolley_b', 2, 'solaris', True)):
    made[name], made[name+'+glass'] = vehicle(part, face, pole)
E.save(made)
