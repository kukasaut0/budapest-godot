"""Budapest rail cars: Tatra, Ganz and Hanover trams, HÉV, the metro of lines M2/M4 and M3.
Measures and colours as in transit_kit.gd, which still adds bogies, pantographs, mirrors and destination signs.
blender -b --factory-startup -P tools/blender/rail.py"""
import math, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import bmesh
import export as E
from export import lerp, spans, hollow, seat, text

# half of the cross-section from below (pro), colours by height (rows: upper edge, material), sides (words as in transit_kit.side),
# nose: (height, how far forward of the middle of the car, how boxy in plan), mask and screen of the windscreen: (height, half width)
CARS = {}


def flat(pro, kh, kw):
    """the same cross-section with a tighter edge between side and roof: the corner is kh as high and kw as wide"""
    W = max(w for _, w in pro); top = pro[-1][0]; i = max(i for i, (_, w) in enumerate(pro) if w >= .975*W); hs, ws = pro[i]
    return pro[:i+1]+[(top-(top-hs)*kh, ws)]+[(top-(top-h)*kh, W-(W-w)*kw if w else 0.0) for h, w in pro[i+1:]]


def car(name, **d):
    k = (.8, .85) if name in ('wagon', 'coach') else (.55, .65)      # the coaches of the express really are round
    d['pro'] = flat(d['pro'], *k)
    if 'nose' in d: d['nose'] = [(y, f, box*1.6) for y, f, box in d['nose']]
    d['o'] = {'cab': d['o']['sill'], **d['o']}; CARS[name] = d


def words(end, mid):
    return (end, mid)


# ---- Tatra T5C5K2
_t = 'c0.78 f1.30 p0.08 W1.42 W1.42 p0.10 f1.30 p0.10 W1.42 W1.42 p0.08 f1.30 p* '
car('tatra', pro=[(.60, 1.17), (.72, 1.205), (1.36, 1.25), (2.60, 1.235), (2.86, 1.20), (3.00, 1.08), (3.07, .80), (3.10, 0.0)],
    rows=[(1.34, 'honey'), (1.39, 'ink'), (2.98, 'ivory'), (9, 'stone')], o=dict(sill=1.52, head=2.52, foot=.62, door=2.50, low=.98, leaf='ivory', cab=1.46),
    z=(-6.45, 6.45), right=_t+'c0.78', left='c0.78 p0.12 '+_t.replace('c0.78 ', '').replace(' p* ', '')+' c0.78', ends=(1, 1),
    nose=[(.60, 7.14, 5.0), (.80, 7.28, 5.5), (1.28, 7.30, 5.5), (1.40, 7.24, 5.5), (2.52, 6.90, 5.0), (2.62, 6.91, 5.0), (2.95, 6.88, 4.5), (3.10, 6.63, 4.0)],
    mask=[(1.44, 1.02), (1.50, 1.05), (2.94, 1.02)], screen=[(1.51, .99), (2.47, .97)], seats='rows', number='4011')
# ---- Ganz KCSV7: end car and middle car
_ganz = dict(pro=[(.42, 1.06), (.55, 1.095), (1.42, 1.10), (2.45, 1.085), (2.72, 1.05), (2.92, .94), (3.06, .74), (3.13, .42), (3.15, 0.0)],
    rows=[(.86, 'tango'), (.90, 'plate'), (1.40, 'tango'), (1.46, 'wine'), (9, 'ivory')], o=dict(sill=1.50, head=2.46, foot=.50, door=2.44, low=1.36, leaf='tango', cab=1.40), seats='rows')
car('ganz_end', z=(-4.30, 3.45), right='c0.80 f1.25 p0.10 W* W* f1.25 p0.12 W1.10 p0.15', ends=(1, 0),
    nose=[(.42, 4.28, 3.6), (.55, 4.36, 3.8), (.9, 4.39, 4.0), (1.42, 4.37, 4.0), (1.9, 4.28, 4.0), (2.55, 4.06, 3.8), (2.9, 3.88, 3.4), (3.15, 3.50, 3.0)],
    mask=[(1.44, .72), (1.50, .80), (2.38, .79), (2.46, .72)], screen=[(1.50, .68), (1.55, .745), (2.34, .735), (2.41, .68)], number='1314', **_ganz)
car('ganz_mid', z=(-4.20, 4.20), right='p0.15 W1.25 W* f1.25 p0.10 W* W* p0.15', ends=(0, 0), **_ganz)
# ---- TW 6000 from Hanover
car('tw_end', pro=[(.52, 1.08), (.66, 1.13), (1.55, 1.20), (2.80, 1.185), (3.02, 1.12), (3.16, .98), (3.25, .70), (3.29, 0.0)],
    rows=[(9, 'tw')], o=dict(sill=1.62, head=2.78, foot=.56, door=2.72, low=1.30, leaf='tw', cab=1.50),
    z=(-4.75, 6.0), right='c0.80 e0.85 p0.08 W1.30 d1.35 W1.25 W1.25 d1.35 W* p0.12', ends=(1, 0), stub=(-6.94, -5.10, 'p0.10 W* p0.02'),
    nose=[(.52, 6.73, 4.0), (.70, 6.80, 4.4), (1.45, 6.83, 4.6), (2.2, 6.73, 4.6), (2.95, 6.59, 4.4), (3.15, 6.45, 4.0), (3.29, 6.05, 3.4)],
    mask=[(1.54, .74), (1.62, .84), (2.98, .82), (3.06, .72)], screen=[(1.58, .70), (1.66, .79), (2.94, .77), (3.02, .68)], seats='rows', number='1570')
# ---- HÉV MXA
_hev = dict(pro=[(.72, 1.24), (.86, 1.29), (1.70, 1.30), (2.90, 1.285), (3.15, 1.25), (3.32, 1.14), (3.45, .90), (3.52, .50), (3.55, 0.0)],
    rows=[(1.12, 'fern'), (1.70, 'chalky'), (3.32, 'fern'), (9, 'fernroof')], o=dict(sill=1.86, head=2.76, foot=.86, door=2.82, low=1.72, leaf='fern', cab=1.86), seats='rows')
car('hev_end', z=(-8.53, 7.75), right='c0.95 p0.55 d1.30 p0.25 W0.92 W0.92 W0.92 p* d1.30 p0.25 W0.92 W0.92 W0.92 p* d1.30 p0.30 W0.92 p0.25', ends=(1, 0),
    nose=[(.72, 8.49, 6.0), (.90, 8.57, 6.5), (1.70, 8.57, 6.5), (2.0, 8.52, 6.5), (2.75, 8.33, 6.0), (3.15, 8.23, 5.5), (3.40, 8.13, 4.5), (3.55, 7.80, 4.0)],
    mask=[(1.84, 1.06), (1.90, 1.10), (2.72, 1.08), (2.78, 1.04)], screen=[(1.90, 1.05), (2.72, 1.03)], number='823', **_hev)
car('hev_mid', z=(-8.53, 8.53), right='p0.30 W0.92 W0.92 p0.25 d1.30 p* W0.92 W0.92 W0.92 p* d1.30 p* W0.92 W0.92 W0.92 p* d1.30 p0.25 W0.92 p0.25', ends=(0, 0), **_hev)
# ---- Alstom Metropolis, M2 and M4
_m2 = dict(pro=[(.80, 1.28), (.95, 1.33), (1.70, 1.37), (2.75, 1.345), (3.10, 1.27), (3.32, 1.08), (3.46, .72), (3.53, .30), (3.55, 0.0)],
    rows=[(1.02, 'slate'), (3.10, 'snow'), (9, 'stone')], o=dict(sill=1.72, head=2.74, foot=.98, door=2.90, low=1.22, dark='ink', leaf='slate', cab=1.62), seats='bench')
car('m2_end', z=(-9.75, 8.75), right='c1.10 e0.70 p0.15 d1.40 w* w* d1.40 w* w* d1.40 w* w* d1.40 w*', ends=(1, 0),
    nose=[(.80, 9.78, 3.2), (1.05, 9.92, 3.4), (1.60, 9.90, 3.6), (2.3, 9.70, 3.6), (2.95, 9.42, 3.4), (3.35, 9.14, 3.0), (3.55, 8.80, 2.8)],
    mask=[(1.62, .84), (1.72, .92), (3.06, 1.02), (3.20, .96)], screen=[(1.86, .86), (2.76, .94)], number='361', **_m2)
car('m2_mid', z=(-9.75, 9.75), right='w* d1.40 w* w* d1.40 w* w* d1.40 w* w* d1.40 w*', ends=(0, 0), **_m2)
# ---- Metrowagonmash 81-717/714.2K, M3
_m3 = dict(pro=[(.82, 1.29), (.95, 1.335), (1.70, 1.36), (2.80, 1.345), (3.12, 1.27), (3.38, 1.02), (3.53, .62), (3.60, 0.0)],
    rows=[(1.62, 'navy'), (1.70, 'chalky'), (3.12, 'silver'), (9, 'stone')], o=dict(sill=1.80, head=2.72, foot=.96, door=2.86, low=1.74, leaf='silver', cab=1.80), seats='bench')
car('m3_end', z=(-9.45, 8.95), right='c0.90 e0.65 p0.25 d1.30 p0.12 W* W* p0.12 d1.30 p0.12 W* W* p0.12 d1.30 p0.12 W* W* p0.12 d1.30 p0.12 W1.3 p0.12', ends=(1, 0),
    nose=[(.82, 9.46, 5.0), (1.0, 9.56, 5.5), (1.66, 9.55, 5.5), (2.3, 9.45, 5.0), (2.95, 9.34, 4.6), (3.35, 9.20, 4.0), (3.60, 8.88, 3.4)],
    mask=[(1.62, 1.10), (1.70, 1.18), (2.95, 1.12), (3.10, .98)], screen=[(1.76, 1.08), (2.66, 1.05)], number='201', **_m3)
car('m3_mid', z=(-9.45, 9.45), right='p0.12 W1.3 p0.12 d1.30 p0.12 W* W* p0.12 d1.30 p0.12 W* W* p0.12 d1.30 p0.12 W* W* p0.12 d1.30 p0.12 W1.3 p0.12', ends=(0, 0), **_m3)


# ---- Stadler FLIRT of the suburban lines: end car and middle car
_emu = dict(pro=[(.52, 1.36), (.70, 1.43), (1.60, 1.44), (2.90, 1.42), (3.30, 1.36), (3.62, 1.20), (3.84, .90), (3.93, .45), (3.95, 0.0)],
    rows=[(.86, 'graphite'), (3.42, 'snow'), (9, 'stone')], o=dict(sill=1.62, head=2.76, foot=.62, door=2.82, low=.94, dark='midnight', leaf='gold', cab=1.70), seats='rows')
_blue = [(.86, 'graphite'), (1.12, 'snow'), (3.02, 'navy'), (3.42, 'snow'), (9, 'stone')]
car('emu_end', z=(-9.0, 6.55), right='c1.15 p0.35 p0.12 w* d1.36 w* w* w* w* d1.36 w* w*', ends=(1, 0), band=(_blue, -9.0, 5.05),
    nose=[(.52, 9.15, 2.7), (.80, 9.40, 2.7), (1.20, 9.42, 2.7), (1.75, 9.12, 2.7), (2.5, 8.35, 2.7), (3.2, 7.65, 2.8), (3.65, 7.20, 2.8), (3.95, 6.70, 2.6)],
    mask=[(1.50, .86), (1.60, .96), (3.04, 1.06), (3.38, .66)], screen=[(1.62, .80), (1.72, .88), (2.40, 1.0), (2.96, .98)], number='415 001', **_emu)
car('emu_mid', z=(-9.0, 9.0), right='w* w* d1.36 w* w* w* w* d1.36 w* w*', ends=(0, 0), band=(_blue, -9.0, 9.0), **_emu)
# ---- electric engine V43
car('engine', pro=[(.92, 1.40), (1.06, 1.46), (2.0, 1.48), (3.05, 1.46), (3.35, 1.36), (3.62, 1.12), (3.82, .72), (3.92, 0.0)],
    rows=[(1.06, 'black'), (1.72, 'engrey'), (1.78, 'chalky'), (3.42, 'deep'), (9, 'dull')], o=dict(sill=2.02, head=2.86, foot=1.02, door=2.92, low=2.05, leaf='deep', cab=2.02), seats='none',
    z=(-8.1, 8.1), right='c0.80 e0.72 p0.45 l1.30 l1.30 p0.20 l1.30 l1.30 p0.20 l1.30 l1.30 p* e0.72 c0.80', ends=(1, 1),
    nose=[(.92, 8.96, 4.6), (1.10, 9.06, 5.0), (1.90, 9.08, 5.0), (2.10, 9.02, 5.0), (2.85, 8.74, 4.6), (3.30, 8.58, 4.0), (3.70, 8.30, 3.4), (3.92, 7.90, 3.0)],
    mask=[(2.02, 1.14), (2.10, 1.20), (2.80, 1.14), (2.88, 1.08)], screen=[(2.08, 1.12), (2.80, 1.08)], number='431 137')
# ---- coach of an express train
car('wagon', pro=[(.90, 1.36), (1.05, 1.41), (2.0, 1.42), (3.10, 1.40), (3.45, 1.28), (3.72, 1.04), (3.92, .66), (4.02, 0.0)],
    rows=[(1.74, 'deep'), (3.45, 'pearl'), (9, 'stone')], o=dict(sill=1.96, head=2.96, foot=.98, door=3.0, low=2.0, leaf='deep'), seats='rows',
    z=(-13.0, 13.0), right='p0.30 e0.95 p0.5 w0.7 W* W* W* W* W* W* W* W* W* W* w0.7 p0.5 e0.95 p0.30', ends=(0, 0), gang=(.65, 1.0, 3.10, .25))
# ---- Children's Railway: engine Mk45 and closed coach
car('loco', pro=[(.55, 1.10), (.70, 1.20), (1.6, 1.22), (2.45, 1.20), (2.72, 1.10), (2.92, .80), (3.02, .36), (3.04, 0.0)],
    rows=[(.74, 'engrey'), (1.34, 'scarlet'), (1.50, 'cobalt'), (2.72, 'chalky'), (9, 'stone')], o=dict(sill=1.72, head=2.36, foot=.66, door=2.42, low=1.72, leaf='chalky', cab=1.72), seats='none',
    z=(-4.35, 4.35), right='c0.80 e0.70 p0.15 l1.05 l1.05 p0.10 l1.05 l1.05 p* e0.70 c0.80', ends=(1, 1),
    nose=[(.55, 4.95, 4.2), (.8, 5.04, 4.6), (1.6, 5.04, 4.6), (2.4, 4.84, 4.2), (2.8, 4.66, 3.6), (3.04, 4.30, 3.0)],
    mask=[(1.70, .92), (2.36, .88)], screen=[(1.75, .87), (2.31, .83)], number='2001')
car('coach', pro=[(.62, 1.02), (.74, 1.08), (1.6, 1.10), (2.40, 1.09), (2.62, 1.0), (2.82, .70), (2.94, 0.0)],
    rows=[(1.34, 'scarlet'), (1.44, 'cobalt'), (2.52, 'chalky'), (9, 'stone')], o=dict(sill=1.50, head=2.34, foot=.66, door=2.38, low=1.50, leaf='scarlet'), seats='rows',
    z=(-5.3, 5.3), right='p0.15 e0.75 p0.12 W* W* W* W* W* W* p0.12 e0.75 p0.15', ends=(0, 0), gang=(.40, .70, 2.50, .12))
# ---- SGP car of the cogwheel railway
car('cog', pro=[(.62, 1.22), (.78, 1.28), (1.6, 1.30), (2.75, 1.27), (3.05, 1.18), (3.25, .94), (3.40, .50), (3.45, 0.0)],
    rows=[(1.48, 'scarlet'), (1.62, 'chalky'), (2.86, 'scarlet'), (9, 'pale')], o=dict(sill=1.76, head=2.70, foot=.70, door=2.72, low=1.10, leaf='scarlet', cab=1.70), seats='rows',
    z=(-6.55, 5.85), right='c0.85 p0.20 d1.25 p0.10 W* W* W* p0.10 d1.25 p0.10 W* W* p0.12', ends=(1, 0),
    nose=[(.62, 6.50, 4.2), (.82, 6.61, 4.6), (1.62, 6.61, 4.6), (2.6, 6.39, 4.4), (3.1, 6.23, 3.8), (3.45, 5.95, 3.2)],
    mask=[(1.68, 1.02), (1.76, 1.08), (2.66, 1.04), (2.74, .98)], screen=[(1.76, 1.02), (2.66, .98)], number='64')


def nose_at(c, h, col=1):
    return lerp([(y, v[col-1]) for y, *v in c['nose']], h)


def end_at(c, x, h, e=1):
    """how far from the middle the front (e = 1) or back (e = -1) cab is at x, h"""
    tip = c['z'][1] if e > 0 else -c['z'][0]
    f = min(abs(x)/max(lerp(c['pro'], h), .01), 1); box = nose_at(c, h, 2)
    return tip+(nose_at(c, h)-tip)*max(1-f**box, 0)**(1/box)


def film(c, R, out, mat, e=1):
    F = [R[0]]
    for a, b in zip(R, R[1:]):
        n = max(math.ceil((b[0]-a[0])/.12), 1)
        F += [tuple(a[i]+(b[i]-a[i])*k/n for i in range(3)) for k in range(1, n+1)]
    n = max(1, min(int(max(r[2]-r[1] for r in F)/.11)+1, 22)); V = []
    for h, x0, x1 in F:
        for k in range(n+1):
            x = x0+(x1-x0)*k/n; V.append((x, e*(end_at(c, x, h, e)+out), h))
    faces = []
    for i in range(len(F)-1):
        for k in range(n):
            q = (i*(n+1)+k, i*(n+1)+k+1, (i+1)*(n+1)+k+1, (i+1)*(n+1)+k); faces.append(q if e > 0 else q[::-1])
    return E.mesh('film', V, faces, [mat]*len(faces))


def both(c, R, out, mat, e=1):
    return [film(c, R, out, mat, e), film(c, [(h, -b, -a) for h, a, b in R], out, mat, e)]


def disc(c, x, h, r, mat, ring='steel', e=1):
    f = end_at(c, x, h, e)
    return [E.rod('rim', (x, e*(f-.05), h), (x, e*(f+.016), h), r*1.28, ring, 14), E.rod('bulb', (x, e*(f-.05), h), (x, e*(f+.030), h), r, mat, 14)]


def tone(c, h, z=None):
    rows = c['rows']
    if z is not None and 'band' in c and c['band'][1] <= z <= c['band'][2]: rows = c['band'][0]
    return next(m for up, m in rows if h < up)


def side_paint(c, h, z, parts):
    o = c['o']; a, b, foot, door = o['sill'], o['head'], o['foot'], o['door']; dark = o.get('dark'); body = tone(c, h, z)
    k, z0, z1 = next(((k, p, q) for k, p, q in parts if p <= z <= q), ('p', -99, 99))
    d, mid = min(z-z0, z1-z), (z0+z1)/2
    if k in 'def':
        if h < foot or h > door: return 'ink' if dark and door < h < b+.10 else body
        if d < .03: return 'rubber'
        n = {'d': 2, 'e': 1, 'f': 4}[k]; w = (z1-z0-.06)/n; q = (z-z0-.03) % w
        if n > 1 and min(q, w-q) < .012 and .04 < d: return 'rubber'
        stile = .075 if n < 4 else .05
        if o['low'] < h < door-.07 and min(q, w-q) > stile: return 'glass'
        return o['leaf']
    if k in 'wWc':
        low = o.get('cab', a) if k == 'c' else a
        if low < h < b and d > .035:
            if d < .07 or h < low+.035 or h > b-.035: return 'rubber'
            if k == 'W' and (b-.42 < h < b-.375 or h > b-.40 and abs(z-mid) < .02): return 'rubber'
            return 'glass'
    if dark and k not in 'pl' and (o.get('cab', a)-.08 if k == 'c' else a-.10) < h < b+.10: return dark
    return body


def shell(c, z0, z1, right, left, ends):
    o = c['o']; pro = c['pro']; B, top = pro[0][0], pro[-1][0]
    heights = {y for y, _ in pro} | {u for u, _ in c['rows']+c.get('band', [[]])[0] if u < top} | {o['foot'], o['door'], o['door']-.07, o['low'], o['sill'], o['sill']+.035, o['head'], o['head']-.035, o['cab'], o['cab']+.035, o['cab']-.08, o['sill']-.10, o['head']+.10, o['head']-.42, o['head']-.40, o['head']-.375}
    if ends != (0, 0): heights |= {y for t in (c['mask'], c['screen']) for y, _ in t}
    heights = sorted(h for h in heights if B <= h <= top); heights = [h for i, h in enumerate(heights) if not i or h-heights[i-1] > .004]
    ring = [(1, h) for h in heights]+[(-1, h) for h in heights[::-1][1:]]; m = len(ring)
    zs = {z0, z1} | set(c.get('band', (0,))[1:])
    for parts in (right, left):
        for k, p, q in parts:
            mid = (p+q)/2; zs |= {p, q}
            if k in 'def':
                n = {'d': 2, 'e': 1, 'f': 4}[k]; w = (q-p-.06)/n; stile = .075 if n < 4 else .05; zs |= {p+.03, q-.03}
                for i in range(n): u = p+.03+i*w; zs |= {u, u+.012, u+stile, u+w-stile, u+w-.012}
            if k in 'wWc': zs |= {p+.035, q-.035, p+.07, q-.07} | ({mid-.02, mid+.02} if k == 'W' else set())
    zs = sorted(z for z in zs if z0 <= z <= z1); zs = [z for i, z in enumerate(zs) if not i or z-zs[i-1] > .004]
    if zs[-1] != z1: zs[-1] = z1

    def cols(h):
        w = max(lerp(pro, h), .05); M = min(lerp(c['mask'], h)/w, .96); C = max(min(lerp(c['screen'], h)/w, M-.025), 0)
        return [1, .996, .982, (1+M)/2, M, (M+C)/2, C, C*.75, C*.48, C*.22, 0]

    def cap(j, e):
        return [(s*lerp(pro, h)*cols(h)[j], e*end_at(c, s*lerp(pro, h)*cols(h)[j], h, e), h) for s, h in ring]
    rings = []
    if ends[1]: rings += [('rear', j, cap(j, -1)) for j in range(10, 0, -1)]
    rings += [('side', z, [(s*lerp(pro, h), z, h) for s, h in ring]) for z in zs]
    if ends[0]: rings += [('front', j, cap(j, 1)) for j in range(1, 11)]
    V = [v for _, _, r in rings for v in r]; F, M = [], []
    for j in range(len(rings)-1):
        (ka, a, _), (kb, b, _) = rings[j], rings[j+1]
        for k in range(m):
            (s0, h0), (s1, h1) = ring[k], ring[(k+1) % m]; h = (h0+h1)/2
            if k == m-1: mat = 'black'
            elif ka == 'side' and kb == 'side':
                s = s0 if k != len(heights)-1 else 1
                mat = side_paint(c, h, (a+b)/2, left if s > 0 else right)
            else:
                i = (b-1 if kb == 'front' else a-1 if ka == 'front' else a-1 if ka == 'rear' else b-1)
                mat = 'screen' if i >= 6 and c['screen'][0][0] < h < c['screen'][-1][0] else 'ink' if i >= 4 and c['mask'][0][0] < h < c['mask'][-1][0] else tone(c, h)
            F.append((j*m+k, (j+1)*m+k, (j+1)*m+(k+1) % m, j*m+(k+1) % m)); M.append(mat)
    if not ends[1]: F.append(tuple(range(m))); M.append('black')
    if not ends[0]: F.append(tuple((len(rings)-1)*m+k for k in range(m))[::-1]); M.append('black')
    ob = E.mesh('body', V, F, M)
    bm = bmesh.new(); bm.from_mesh(ob.data)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=.0005); bmesh.ops.dissolve_degenerate(bm, edges=bm.edges, dist=.0005); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.normal_update()
    glass = hollow(bm); bm.to_mesh(ob.data); bm.free(); return [ob, glass[1]], glass[0]


def inside(c, z0, z1, right, ends):
    o = c['o']; floor = o['sill']-.88; up = floor-.345; w = c['pro'][2][1]; doors = [(p, q) for k, p, q in right if k in 'def']
    front, back = z1-.02, z0+.02; mid, long = (front+back)/2, front-back; ceil = o['head']+.28
    P = [E.box('floor', (0, mid, floor), (2*w-.14, long, .04), 'floor'), E.box('ceiling', (0, mid, ceil), (1.5*w, long-.3, .035), 'lining')]
    for x in (-.45*w, .45*w): P.append(E.box('strip', (x, mid, ceil-.025), (.14, long-.9, .02), 'ceil'))
    rail = floor+1.85
    for x in (-.45*w, .45*w): P.append(E.rod('rail', (x, back+.4, rail), (x, front-(1.4 if ends[0] else .4), rail), .018, 'pole', 8))
    for p, q in doors:
        for z in (p-.06, q+.06):
            if z0+.2 < z < z1-.2: P += [E.rod('post', (-w+.3, z, floor), (-w+.3, z, ceil), .019, 'pole', 8), E.rod('post', (w-.3, z, floor), (w-.3, z, ceil), .019, 'pole', 8), E.box('glassframe', (-w+.17, z, floor+.62), (.26, .03, .60), 'shell', .01)]
    start = back+(1.3 if ends[1] else .5); stop = front-(1.3 if ends[0] else .5)
    if c['seats'] == 'bench':      # along the walls, between the doors
        edges = [start-.2]+[v for p, q in sorted(doors) for v in (p-.15, q+.15)]+[stop]
        for a, b in zip(edges[::2], edges[1::2]):
            if b-a < .7: continue
            for x in (-1, 1):
                P += [E.box('base', (x*(w-.34), (a+b)/2, floor+.20), (.36, b-a, .40), 'plate'), E.box('cushion', (x*(w-.36), (a+b)/2, floor+.45), (.44, b-a, .09), 'seat', .035),
                      E.box('rest', (x*(w-.17), (a+b)/2, floor+.80), (.08, b-a, .50), 'seat', .035)]
                for z in (a, b): P.append(E.rod('end', (x*(w-.55), z, floor), (x*(w-.55), z, rail), .016, 'pole', 8))
    elif c['seats'] == 'rows':
        z, n = start, 0
        while z < stop:
            for x in (-w+.36, w-.75, w-.32):
                if any(a-.35 < z < b+.35 for a, b in doors): continue
                for ob in seat(x, z, 1): ob.location.z += up; P.append(ob)
            if n % 3 == 0: P.append(E.rod('post', (-.12, z-.3, floor+.65), (-.12, z-.3, rail), .017, 'pole', 8))
            z += .80; n += 1
    for e in ((1,) if ends == (1, 0) else (1, -1) if ends == (1, 1) else ()):      # the driver
        zc = nose_at(c, o['sill']); x = .45*e
        P += [E.box('wall', (0, e*(zc-1.55), floor+1.0), (2*w-.2, .06, 2.0), 'shell', .02), E.box('desk', (x*.6, e*(zc-.42), floor+.82), (1.5, .34, .18), 'black', .07), E.box('dash', (x*.6, e*(zc-.34), floor+.45), (1.5, .16, .66), 'black', .06),
              E.box('display', (x*.8, e*(zc-.40), floor+.98), (.24, .05, .14), 'shell', .015), E.box('display', (x*1.6, e*(zc-.46), floor+.98), (.16, .05, .16), 'shell', .015),
              E.box('chair', (x, e*(zc-1.05), floor+.55), (.46, .44, .12), 'black', .05), E.box('chairback', (x, e*(zc-1.28), floor+.92), (.44, .09, .68), 'black', .04), E.rod('leg', (x, e*(zc-1.05), floor), (x, e*(zc-1.05), floor+.5), .05, 'iron', 10)]
    return P


def trim(c, z0, z1, right, left):
    o = c['o']; w = c['pro'][2][1]; foot, door = o['foot'], o['door']; P = []
    wide = lambda h: lerp(c['pro'], h)
    for x, parts in ((-1, right), (1, left)):
        for k, p, q in parts:
            mid = (p+q)/2
            if k in 'def':
                n = {'d': 2, 'e': 1, 'f': 4}[k]; lw = (q-p-.06)/n
                P += [E.box('step', (x*(wide(foot)-.02), mid, foot-.012), (.09, q-p, .03), 'zinc'), E.box('gutter', (x*(wide(door)+.008), mid, door+.035), (.035, q-p+.06, .025), 'black'),
                      E.box('lamp', (x*(wide(door+.09)+.006), mid, door+.09), (.02, .10, .045), 'tail', .01), E.rod('button', (x*(wide(1.25+foot*.3)-.02), p-.08, 1.25+foot*.3), (x*(wide(1.25+foot*.3)+.02), p-.08, 1.25+foot*.3), .04, 'green', 12)]
                for i in range(n):
                    u = p+.03+i*lw
                    for g in ([u+lw-.10] if i % 2 == 0 and n > 1 else [u+.10]):
                        P.append(E.rod('handle', (x*(wide(foot+.6)+.012), g, foot+.55), (x*(wide(foot+1.25)+.012), g, foot+1.25), .013, 'zinc', 8))
                    for v in (u+.02, u+lw-.02): P.append(E.rod('seal', (x*(wide(foot+.03)+.004), v, foot+.03), (x*(wide(door-.1)+.004), v, door-.04), .008, 'rubber', 6))
            if k == 'l':
                for i in range(9): h = o['sill']+(i+.4)*(o['head']-o['sill'])/9; P.append(E.box('slat', (x*(wide(h)+.008), mid, h), (.02, q-p-.16, .035), 'black', .008))
            if k in 'wWc' and not o.get('dark'):
                for h in (o['cab' if k == 'c' else 'sill']-.012, o['head']+.012):
                    P.append(E.rod('frame', (x*(wide(h)+.003), p+.05, h), (x*(wide(h)+.003), q-.05, h), .010, 'zinc', 6))
            if q < z1-.01 and p > z0+.01 and k in 'wW' :
                lo, hi = c['pro'][0][0]+.03, o['sill']-.14
                P.append(E.rod('seam', (x*(wide(lo)+.001), p, lo), (x*(wide(hi)+.001), p, hi), .004, 'ink', 4))
        for z in [z0+.8+i*3.1 for i in range(7) if z0+.8+i*3.1 < z1-.4]:
            if not any(p-.1 < z < q+.1 for k, p, q in parts if k in 'def'):
                h = c['pro'][0][0]+.18; P.append(E.box('marker', (x*(wide(h)+.008), z, h), (.02, .10, .05), 'amber', .008))
    return P


def pod(z, l, w, y, h, mat):
    P = [E.box('pod', (0, z, y+h/2), (w, l, h), mat, min(h*.2, .045))]
    for x in (-1, 1):
        for i in range(int((l-.4)/.11)):
            if (i//7) % 2 == 0: P.append(E.box('louvre', (x*(w/2+.004), z-l/2+.25+i*.11, y+h*.45), (.012, .05, h*.45), 'black'))
    if l > 2.0:
        for q in (-l/4, l/4): P += [E.rod('fan', (0, z+q, y+h), (0, z+q, y+h+.02), min(w*.2, .28), 'black', 16), E.rod('hub', (0, z+q, y+h+.02), (0, z+q, y+h+.035), .06, 'steel', 10)]
    return P


def bellows(c, z, way):
    """folds at an end without a cab, reaching towards the next car"""
    if 'gang' in c:      # a corridor connection, narrower than the car
        w, low, top, l = c['gang']
        return [E.box('wall', (0, z+way*.02, (top+low)/2), (2*c['pro'][2][1]-.08, .05, top-low), c['rows'][0][1]), E.box('fold', (0, z+way*l/2, (top+low)/2-.1), (2*w, l, top-low-.3), 'rubber', .05)]
    top = c['pro'][-1][0]; low = c['pro'][0][0]; w = c['pro'][2][1]*.90; l = .22 if c['pro'][0][0] > .7 else .36
    return [E.box('fold', (0, z+way*(i+.5)*.072, (top+low)/2-.05), (2*w-(.12 if i % 2 else 0), .072, top-low-.12-(.1 if i % 2 else 0)), 'black', .07) for i in range(int(l/.072))]


def cab_details(c, name, e):
    P = []; D = lambda *a, **k: disc(c, *a, e=e, **k); F = lambda *a: film(c, *a, e=e); B = lambda *a: both(c, *a, e=e)

    def wiper(x0, y0, x1, y1):
        a = (x0, e*(end_at(c, x0, y0, e)+.05), y0); b = (x1, e*(end_at(c, x1, y1, e)+.045), y1)
        P.append(E.rod('wiper', a, b, .011, 'black', 6))
        u, v = x1+(x1-x0)*.25, y1+(y1-y0)*.25; s, t = x1-(x1-x0)*.55, y1-(y1-y0)*.55
        P.append(E.rod('blade', (s, e*(end_at(c, s, t, e)+.035), t), (u, e*(end_at(c, u, v, e)+.035), v), .015, 'black', 6))

    def coupler(h, reach):
        z = nose_at(c, max(h, c['pro'][0][0]))
        P.extend([E.rod('coupler', (0, e*(z-.4), h), (0, e*(z+reach), h), .055, 'iron', 8), E.box('head', (0, e*(z+reach+.04), h), (.28, .12, .18), 'iron', .03)])

    def number(h, mat='ink', x=0.0, size=.14):
        o = text(c['number'], (x, e*(end_at(c, x, h, e)+.022), h), size, mat, 0)
        if e < 0:      # turned to be read from behind
            for v in o.data.vertices: v.co.x = 2*x-v.co.x
        P.append(o)
    head, tail = ('lamp', 'tail')
    if name == 'tatra':
        for x in (-.74, .74): P += D(x, .98, .095, 'lamp' if e > 0 else 'amber')
        P += B([(1.17, .58, .90), (1.26, .58, .90)], .012, 'amber' if e > 0 else 'tail')+[F([(.60, -1.12, 1.12), (.74, -1.12, 1.12)], .03, 'rubber')]
        wiper(-.62, 1.54, -.20, 2.1); wiper(.36, 1.54, .72, 2.1); coupler(.50, .36); number(.96)
    elif name == 'ganz_end':
        P.append(F([(.44, -.80, .80), (.66, -.84, .84)], .030, 'ivory')); P.append(F([(.86, -1.02, 1.02), (.90, -1.02, 1.02)], .012, 'zinc'))
        P += D(0, 1.00, .085, 'lamp')+D(-.72, 1.28, .05, 'amber')+D(.72, 1.28, .05, 'amber')+D(0, .76, .04, 'tail'); wiper(.42, 2.34, .05, 1.86); coupler(.52, .42); number(1.20, 'white', -.34)
    elif name == 'tw_end':
        P += B([(.98, .52, .84), (1.01, .48, .88), (1.23, .48, .88), (1.26, .52, .84)], .010, 'rubber')+B([(.53, .40, 1.0), (.70, .40, 1.0)], .012, 'black')
        for x in (-.76, .76): P += D(x, 1.12, .09, 'lamp')
        for x in (-1.0, 1.0): P += D(x*.56, 1.18, .034, 'tail')+D(x*.56, 1.06, .034, 'tail')
        wiper(.12, 1.56, -.42, 2.0); wiper(.02, 1.56, -.52, 2.0); coupler(.50, .40); number(1.38, 'white', 0)
        P.append(E.box('skirt', (0, e*6.4, .40), (1.9, .10, .34), 'slate', .03))
    elif name == 'hev_end':
        for x in (-.585, .585): P.append(F([(1.90, x-.035, x+.035), (2.72, x-.035, x+.035)], .006, 'fern'))
        for x in (-1.0, 1.0): P += D(x, 1.42, .085, 'lamp')+D(x*.74, 1.42, .085, 'tail')
        P.append(F([(1.44, -.40, .40), (1.50, -.16, .16), (1.53, -.10, .10)], .012, 'iron')); P.append(F([(2.90, -.44, .44), (3.03, -.44, .44)], .010, 'rubber'))
        wiper(.10, 1.95, .46, 2.35); wiper(.98, 1.95, .70, 2.35); coupler(.80, .40); number(1.24, 'ink', 0, .18)
        P.append(E.box('plough', (0, e*(8.25), .56), (1.9, .10, .26), 'iron', .03))
    elif name == 'm2_end':
        P.append(F([(1.14, -.60, .60), (1.20, -.66, .66), (1.42, -.66, .66), (1.48, -.60, .60)], .010, 'ink')); P.append(F([(.82, -1.10, 1.10), (.96, -1.14, 1.14)], .010, 'slate'))
        for x in (-1.0, 1.0): P += D(x*.50, 1.31, .075, 'lamp')+D(x*.26, 1.31, .055, 'tail')
        wiper(.1, 1.90, .55, 2.4); coupler(.62, .25); number(1.55, 'ink', 0, .16)
    elif name == 'm3_end':
        for x in (-.41, .41): P.append(F([(1.70, x-.012, x+.012), (2.95, x-.012, x+.012)], .020, 'black'))
        P += B([(1.16, .62, 1.06), (1.40, .62, 1.06)], .010, 'rubber')
        for x in (-1.0, 1.0): P += D(x*.95, 1.28, .08, 'lamp')+D(x*.74, 1.28, .07, 'tail')
        wiper(.95, 1.80, .55, 2.25); coupler(.66, .24); number(1.45, 'white', 0, .18)
    elif name == 'emu_end':
        P.append(F([(.56, -1.00, 1.00), (.90, -1.08, 1.08), (1.50, -1.10, 1.10)], .006, 'graphite'))
        P += B([(1.10, .74, 1.02), (1.20, .66, 1.16), (1.36, .74, 1.20), (1.44, .96, 1.20)], .012, 'ink')
        for x in (-1.0, 1.0): P += D(x*.88, 1.26, .075, 'lamp')+D(x*1.05, 1.32, .05, 'tail')
        P.append(F([(.60, -.34, .34), (.92, -.34, .34)], .012, 'black')); wiper(-.10, 1.66, .55, 2.2); coupler(.76, .22); number(1.30, 'white', 0, .16)
        P.extend(both(c, [(.54, .40, 1.24), (.72, .40, 1.30)], .014, 'black', e))
    elif name == 'engine':
        P += [F([(1.80, -1.27, 1.27), (2.0, -1.27, 1.27)], .007, 'yolk'), F([(2.90, -1.20, 1.20), (3.10, -1.18, 1.18), (3.30, -1.02, 1.02)], .007, 'yolk'), F([(2.02, -.06, .06), (2.88, -.06, .06)], .012, 'deep'), F([(1.52, -.42, .42), (1.70, -.42, .42)], .012, 'black')]
        P += B([(2.0, 1.17, 1.27), (2.90, 1.13, 1.20)], .007, 'yolk')
        for x in (-.98, .98): P += D(x, 1.46, .095, head if e > 0 else 'white')
        for x in (-.72, .72): P += D(x, 1.44, .060, tail)
        P += D(0, 3.12, .095, 'lamp'); wiper(.60, 2.06, .30, 2.55); wiper(-.60, 2.06, -.90, 2.55); number(1.34, 'white', 0, .20)
    elif name == 'loco':
        P.append(F([(1.72, -.04, .04), (2.36, -.04, .04)], .012, 'chalky'))
        for x in (-.80, .80): P += D(x, 1.10, .080, 'lamp')
        for x in (-.60, .60): P += D(x, 1.10, .050, 'tail')
        P += D(0, 2.58, .075, 'lamp'); wiper(.45, 1.76, .2, 2.15); wiper(-.45, 1.76, -.7, 2.15); number(1.18, 'white', 0, .16)
    elif name == 'cog':
        P.append(F([(1.76, -.03, .03), (2.66, -.03, .03)], .012, 'black'))
        for x in (-.86, .86): P += D(x, 1.16, .090, 'lamp')
        for x in (-.62, .62): P += D(x, 1.16, .055, 'tail')
        wiper(.6, 1.74, .30, 2.25); number(1.36, 'white', 0, .16)
    return P


def roof(c, name, z0, z1):
    P = []
    if name == 'tatra':
        for x in (-.72, .72):
            P.append(E.box('bar', (x, 0, 3.16), (.05, 11.0, .05), 'zinc'))
            for k in range(9): P.append(E.box('foot', (x, -5.2+k*1.3, 3.10), (.04, .04, .10), 'zinc'))
        P += pod(-3.6, 2.2, 1.1, 3.06, .26, 'plate')+pod(-.2, 1.8, 1.1, 3.06, .22, 'plate')
    elif name == 'ganz_end': P += pod(.3, 6.0, 1.62, 3.08, .36, 'silver')
    elif name == 'ganz_mid': P += pod(1.4, 4.4, 1.55, 3.08, .34, 'stone')
    elif name == 'tw_end': P += pod(1.4, 2.8, 1.25, 3.24, .24, 'tw')+pod(-2.9, 1.7, 1.25, 3.24, .22, 'plate')
    elif name.startswith('hev'):
        for z in (-5.4, -2.2, 1.6, 5.2): P += pod(z, 1.5, 1.1, 3.50, .22, 'fernroof')
        for x in (-.8, .8): P.append(E.box('bar', (x, 0, 3.53), (.06, 13.0, .06), 'iron'))
        if name == 'hev_end': P += pod(7.0, .9, 1.0, 3.48, .26, 'fernroof')
    elif name.startswith('m2'): P += pod(-4.0, 3.6, 1.6, 3.50, .14, 'plate')+pod(3.6, 3.6, 1.6, 3.50, .14, 'plate')
    elif name.startswith('emu'):
        P += pod(-4.5, 5.6, 1.9, 3.86, .34, 'plate')+pod(2.4, 4.2, 1.9, 3.86, .34, 'plate')
    elif name == 'engine': P += pod(0.0, 8.0, 1.7, 3.86, .18, 'plate')
    elif name == 'wagon':
        for z in (-9.0, -4.5, 0.0, 4.5, 9.0): P += pod(z, .7, .5, 3.99, .12, 'plate')
    elif name == 'loco': P += pod(0.0, 2.6, 1.2, 3.0, .20, 'plate')+[E.rod('exhaust', (.4, 1.9, 3.0), (.4, 1.9, 3.36), .09, 'iron', 10)]
    elif name == 'cog': P += pod(-1.2, 3.0, 1.3, 3.40, .26, 'plate')
    elif name.startswith('m3'):
        for z in (-6.5, -2.2, 2.2, 6.5): P += pod(z, 1.3, 1.2, 3.52, .16, 'plate')
    return P


def vehicle(name):
    c = CARS[name]; E.clear(); z0, z1 = c['z']; ends = c['ends']
    right = spans(c['right'], z1, z0); left = spans(c.get('left', c['right']), z1, z0)
    P, glass = shell(c, z0, z1, right, left, ends); panes = [glass]
    P += inside(c, z0, z1, right, ends)+trim(c, z0, z1, right, left)+roof(c, name, z0, z1)
    if ends[0]: P += cab_details(c, name, 1)
    if ends[1]: P += cab_details(c, name, -1)
    if not ends[1]: P += bellows(c, z0, -1)
    if not ends[0]: P += bellows(c, z1, 1)
    if 'stub' in c:      # the short section in the middle of an articulated tram
        a, b, w = c['stub']; parts = spans(w, b, a)
        Q, g = shell(c, a, b, parts, parts, (0, 0)); P += Q+trim(c, a, b, parts, parts); panes.append(g)
    return E.corners(P), E.corners(panes)


if __name__ == '__main__':
    only = sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else list(CARS)
    made = {}
    for n in only: made[n], made[n+'+glass'] = vehicle(n)
    E.save(made)
