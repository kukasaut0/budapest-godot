"""usage: monuments.py <osm_dir> <data_dir> <font.ttf>      run after build_data.py and traffic.py, before shops.py
Churches, synagogues, museums, ministries, theatres and statues. Stylised from what the map says (name, faith, year) and from
well-known proportions, not surveyed. Safe to run twice. Changes buildings.json (blank walls behind the new fronts, heights,
colours), roof_v.bin (steeper church roofs), inst.bin (statue types, roof clutter), trees, shrubs and walks where something now
stands; writes monuments.mesh, monfine.mesh, monument_spans.bin, blocked.json, names.png and names.bin/json."""
import json, sys, re, math, flatroofs
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFont
sys.path.insert(0, str(Path(__file__).parent)); OUT = Path(sys.argv[2]); FONT = sys.argv[3]
(OUT/'blocked.json').write_text('[]')
from citymap import *
from region import CORE
import boulevard, budavar, citypark, gellert, hegyvidek, innercity, island, jewish, kobanya, northpest, southpest, wekerle, ujpest, airport, eastpest, memento, southbuda, obuda, outerpest, pest, arenas, rozsadomb, ujbuda, newfronts
import meshio
VV, CC, FV, FC, NV, NA, SPAN, BLOCK = [], [], [], [], [], [], [], []; FINE = [False]      # FINE: small pieces, drawn only nearby
STONE, PALE, WHITE, GLASS, DOOR, GOLD, COPPER, SLATE, BRICK, TILE = (.80, .75, .63), (.83, .79, .69), (.84, .82, .76), (.05, .115, .125), (.20, .12, .07), (.74, .58, .20), (.36, .54, .46), (.30, .30, .30), (.60, .36, .26), (.52, .27, .18)
V = lambda x, y, z: np.array([x, y, z], float)
def tri(a, b, c, col): (FV if FINE[0] else VV).extend((a, b, c)); (FC if FINE[0] else CC).extend((col,)*3)
def quad(a, b, c, d, col): tri(a, b, c, col); tri(a, c, d, col)
def beam(p, q, w, h, col, up=(0, 1, 0)):
    p, q, up = (np.array(v, float) for v in (p, q, up)); f = q-p; n = np.linalg.norm(f)
    if n < 1e-6: return
    f /= n; r = np.cross(f, up); r = np.cross(f, (1, 0, 0)) if np.linalg.norm(r) < 1e-3 else r; r /= np.linalg.norm(r); u = np.cross(r, f); r *= w/2; u *= h/2; A = [p-r-u, p+r-u, p+r+u, p-r+u]; B = [v+q-p for v in A]
    quad(*A, col); quad(*B, col)
    for k in range(4): quad(A[k], A[(k+1) % 4], B[(k+1) % 4], B[k], col)
def lathe(x, z, y, prof, col, n=12, rot=0.):      # prof = [(radius, height)]
    a = np.arange(n+1)*2*math.pi/n+rot; c, s = np.cos(a), np.sin(a)
    for (r0, h0), (r1, h1) in zip(prof, prof[1:]):
        for k in range(n): quad((x+r0*c[k], y+h0, z+r0*s[k]), (x+r0*c[k+1], y+h0, z+r0*s[k+1]), (x+r1*c[k+1], y+h1, z+r1*s[k+1]), (x+r1*c[k], y+h1, z+r1*s[k]), col)
def ball(x, z, y, r, h, col, n=16, m=6): lathe(x, z, y, [(r*math.cos(t), h*math.sin(t)) for t in np.linspace(0, math.pi/2, m+1)], col, n)
def cross(x, z, y, s=1., d=(1, 0)): beam((x, y, z), (x, y+2.4*s, z), .16*s, .16*s, GOLD); beam((x-d[0]*.75*s, y+1.6*s, z-d[1]*.75*s), (x+d[0]*.75*s, y+1.6*s, z+d[1]*.75*s), .16*s, .16*s, GOLD); lathe(x, z, y-.5*s, [(0, 0), (.32*s, .3*s), (0, .6*s)], GOLD, 8)
def figure(x, z, y, h, col): lathe(x, z, y, [(h*.17, 0), (h*.13, h*.3), (h*.11, h*.52), (h*.15, h*.74), (h*.13, h*.80), (h*.045, h*.84), (h*.045, h*.86), (h*.075, h*.90), (h*.07, h*.97), (0, h)], col, 8)
class Wall:
    """drawing on a wall: u along it, v up from the pavement, z out of it"""
    def __init__(s, p0, d, o, L, y, low=0.): s.p, s.d, s.o, s.L, s.y, s.low = np.array(p0, float), np.array(d, float), np.array(o, float), L, y, low
    def at(s, u, v, z): p, d, o = s.p, s.d, s.o; return (p[0]+d[0]*u+o[0]*z, s.y+v, p[1]+d[1]*u+o[1]*z)
    def box(s, u0, u1, v0, v1, z0, z1, col, back=False):
        P = s.at; m = sorted((u1-u0, v1-v0, z1-z0)); old = FINE[0]; FINE[0] = old or m[1] < .13 or (m[2] < 1.05 and m[1] < .5); quad(P(u0, v0, z1), P(u1, v0, z1), P(u1, v1, z1), P(u0, v1, z1), col); quad(P(u0, v1, z0), P(u1, v1, z0), P(u1, v1, z1), P(u0, v1, z1), col); quad(P(u0, v0, z0), P(u1, v0, z0), P(u1, v0, z1), P(u0, v0, z1), col)
        for u in (u0, u1): quad(P(u, v0, z0), P(u, v0, z1), P(u, v1, z1), P(u, v1, z0), col)
        if back: quad(P(u0, v0, z0), P(u1, v0, z0), P(u1, v1, z0), P(u0, v1, z0), col)
        FINE[0] = old
    def arch(s, u, v, w, h, z, col=GLASS, trim=PALE, n=8, pointed=False, key=True):
        r = w/2; k = 1.7 if pointed else 1.; sp = h-r*k; P = s.at; quad(P(u-r, v, z), P(u+r, v, z), P(u+r, v+sp, z), P(u-r, v+sp, z), col); t = np.linspace(0, math.pi, n+1); f = lambda R, a: P(u+R*math.cos(a), v+sp+R*k*(math.sin(a) if not pointed else 1-abs(math.cos(a))**1.6), z)
        for a, b in zip(t, t[1:]): tri(P(u, v+sp, z), f(r, a), f(r, b), col); q0, q1, q2, q3 = f(r, a), f(r, b), f(r+.24, b), f(r+.24, a); e = s.o*.12; g = lambda q: (q[0]+e[0], q[1], q[2]+e[1]); quad(g(q0), g(q1), g(q2), g(q3), trim); FINE[0] = True; quad(q3, q2, g(q2), g(q3), trim); FINE[0] = False
        for m in (-1, 1): s.box(*sorted((u+m*r, u+m*(r+.24))), v, v+sp, z-.05, z+.12, trim)
        if w > 1.1 and col == GLASS: s.box(u-.04, u+.04, v, v+h-.1, z, z+.06, trim); s.box(u-r, u+r, v+sp-.05, v+sp+.05, z, z+.06, trim)
        if key: s.box(u-r-.3, u+r+.3, v-.18, v, z-.1, z+.25, trim)
    def window(s, u, v, w, h, z, col=GLASS, trim=PALE, top=0):      # top: 1 straight cornice, 2 pediment
        P = s.at; quad(P(u-w/2, v, z), P(u+w/2, v, z), P(u+w/2, v+h, z), P(u-w/2, v+h, z), col)
        for m in (-1, 1): s.box(*sorted((u+m*w/2, u+m*(w/2+.2))), v, v+h, z-.05, z+.14, trim)
        s.box(u-w/2-.2, u+w/2+.2, v+h, v+h+.24, z-.05, z+.16, trim); s.box(u-w/2-.3, u+w/2+.3, v-.18, v, z-.1, z+.3, trim); s.box(u-.04, u+.04, v, v+h, z, z+.06, trim); s.box(u-w/2, u+w/2, v+h*.68, v+h*.68+.08, z, z+.06, trim)
        if top: s.box(u-w/2-.35, u+w/2+.35, v+h+.42, v+h+.58, z-.05, z+.42, trim)
        if top == 2: s.gable(u-w/2-.35, u+w/2+.35, v+h+.58, .55, z-.05, z+.40, trim)
    def gable(s, u0, u1, v, h, z0, z1, col, roof=None):
        P = s.at; m = (u0+u1)/2; tri(P(u0, v, z1), P(u1, v, z1), P(m, v+h, z1), col); quad(P(u0, v, z0), P(u0, v, z1), P(m, v+h, z1), P(m, v+h, z0), roof or col); quad(P(u1, v, z0), P(u1, v, z1), P(m, v+h, z1), P(m, v+h, z0), roof or col)
    def column(s, u, z, v, r, h, col=PALE, n=12): q = s.p+s.d*u+s.o*z; lathe(q[0], q[1], s.y+v, [(r*1.45, 0), (r*1.45, .25), (r*1.2, .45), (r, .6), (r*.98, h*.4), (r*.84, h-1.0), (r*.95, h-.95), (r*.9, h-.75), (r*1.35, h-.2), (r*1.5, h-.2), (r*1.5, h)], col, n)
    def rail(s, u0, u1, v, z, col=PALE, h=1.0, post=4.5):
        s.box(u0, u1, v, v+.14, z-.16, z+.16, col); s.box(u0, u1, v+h-.16, v+h, z-.18, z+.18, col); m = max(int((u1-u0)/.75), 1)
        for k in range(m): u = u0+(k+.5)*(u1-u0)/m; s.box(u-.09, u+.09, v+.14, v+h-.16, z-.09, z+.09, col)
        m = max(round((u1-u0)/post), 1)
        for k in range(m+1): u = u0+k*(u1-u0)/m; s.box(u-.24, u+.24, v, v+h+.08, z-.24, z+.24, col)
    def rose(s, u, v, r, z, trim=PALE):
        P = s.at; t = np.linspace(0, 2*math.pi, 21)
        for k in range(20):
            a, b = t[k], t[k+1]; f = lambda R, q, e=0.: P(u+R*math.cos(q), v+R*math.sin(q), z+e); tri(f(0, 0), f(r, a), f(r, b), GLASS); quad(f(r, a, .12), f(r, b, .12), f(r+.3, b, .12), f(r+.3, a, .12), trim)
            if k % 2 == 0: beam(f(r*.2, a, .05), f(r, a, .05), .12, .1, trim)
    def flag(s, u, v, kind):
        a, b = np.array(s.at(u, v, .3)), np.array(s.at(u, v+2.3, 2.5)); beam(a, b, .07, .07, WHITE); e = b-a
        for k in range(3):
            q0, q1 = a+e*.38+(0, -k*.0, 0), a+e*.98; f = lambda t, w: a+e*(.38+.6*t)+np.array([0, -1.9*w, 0])+np.array([*(s.d*.10*math.sin(t*5+w*4)), 0])[[0, 2, 1]]; col = [(.70, .10, .12), (.92, .92, .90), (.12, .40, .22)][k] if kind == 'hu' else (.08, .18, .50)
            quad(f(k/3, 0), f((k+1)/3, 0), f((k+1)/3, 1), f(k/3, 1), col)
        if kind == 'eu': c = a+e*.68+(0, -.95, 0); [beam(c+np.array([0, .42*math.sin(t), 0])+e/np.linalg.norm(e)*.42*math.cos(t)-np.array([*(s.d*.03), 0])[[0, 2, 1]], c+np.array([0, .42*math.sin(t)+.08, 0])+e/np.linalg.norm(e)*.42*math.cos(t)+np.array([*(s.d*.03), 0])[[0, 2, 1]], .09, .09, GOLD) for t in np.linspace(0, 2*math.pi, 13)[:-1]]
    def arms(s, u, v, z):      # Hungarian coat of arms, simplified
        s.box(u-.62, u+.62, v, v+1.2, z, z+.12, PALE); P = s.at; tri(P(u-.62, v, z+.12), P(u+.62, v, z+.12), P(u, v-.55, z+.12), PALE)
        for k in range(8): s.box(u-.52, u-.02, v+.02+k*.14, v+.16+k*.14, z+.12, z+.15, (.62, .08, .10) if k % 2 == 0 else WHITE)
        s.box(u+.02, u+.52, v+.02, v+1.14, z+.12, z+.15, (.62, .08, .10)); s.box(u+.24, u+.30, v+.2, v+.98, z+.15, z+.18, WHITE); s.box(u+.13, u+.41, v+.70, v+.76, z+.15, z+.18, WHITE); s.box(u+.09, u+.45, v+.50, v+.56, z+.15, z+.18, WHITE); s.box(u-.4, u+.4, v+1.24, v+1.55, z, z+.2, GOLD); beam(P(u, v+1.55, z+.1), P(u+.05, v+1.85, z+.1), .06, .06, GOLD)
    def text(s, t, u, v, w, h, z, style):      # style 0 dark letters on the wall, 1 light letters on a bronze plate
        c = cell(t, style)
        if c is None: return
        left = (s.d[0]*s.o[1]-s.d[1]*s.o[0]) > 0; a, b = (c[0], c[2]) if left else (c[2], c[0]); q = [s.at(u-w/2, v-h/2, z), s.at(u+w/2, v-h/2, z), s.at(u+w/2, v+h/2, z), s.at(u-w/2, v+h/2, z)]; uv = [(a, c[3]), (b, c[3]), (b, c[1]), (a, c[1])]
        for k in (0, 1, 2, 0, 2, 3): NV.extend(q[k]); NA.extend((*uv[k], style, 0., 0.))
AT = Image.new('L', (4096, 4096), 0); AD = ImageDraw.Draw(AT); CELL_ = ({}, {})
def cell(t, style):      # building names 1024 x 64 below, statue names 256 x 48 above
    k = CELL_[style]
    if t not in k:
        n = len(k); cw, ch, y0, cols, top = (1024, 64, 2048, 4, 128) if style == 0 else (256, 48, 0, 16, 672)
        if n >= top: return None
        x, y = n % cols*cw, y0+n//cols*ch; s = int(ch*.80)
        while ImageFont.truetype(FONT, s).getlength(t) > cw-14: s -= 1
        AD.text((x+cw/2, y+ch/2+1), t, font=ImageFont.truetype(FONT, s), fill=255, anchor='mm'); k[t] = (x+1, y+1, x+cw-1, y+ch-1)
    return k[t]
tags = {}
for f in ('b', 'b2'):
    for e in json.load(open(SRC/f'{f}.json'))['elements']: tags[e['id']] = e.get('tags') or {}
RV = np.fromfile(OUT/'roof_v.bin', np.float32).reshape(-1, 3); IP = shapely.points(inst[:, [1, 3]].astype(float)); IT = STRtree(IP); keep = np.ones(len(inst), bool); ROOFK = {k: names.index(k) for k in flatroofs.ON_ROOF}
def roof_things(i, kinds, dy=0.):      # shift or (dy None) remove what stands on the roof
    if dy is None and 'turret' in kinds: rec[i].pop('tb', None)      # the bay below it
    for j in IT.query(G[i], predicate='contains'):
        if int(inst[j, 0]) in [ROOFK[k] for k in kinds]:
            if dy is None: keep[j] = False
            else: inst[j, 2] += dy
def raise_to(i, h):
    roof_things(i, ROOFK, h-rec[i]['h']); rec[i]['h'] = h
def steepen(i, rh):
    b = rec[i]
    if b['rh'] and b['rh'] > .5: RV[b['r0']:b['r0']+b['rn'], 1] *= rh/b['rh']; b['rh'] = rh
for i, b in enumerate(rec):      # start from the plain buildings when run again
    if 'was' in b: w = b.pop('was'); raise_to(i, w['h']); steepen(i, w['rh']) if w['rh'] else None; b.update(w)
WAS = {}
def note(i): b = rec[i]; WAS.setdefault(i, {k: json.loads(json.dumps(b[k])) for k in ('h', 'rh', 'e', 'c', 'rc', 'f', 's', 'shape')})
def free(i, p):      # is this point outside every other building?
    return not any(j != i and not rec[j]['part'] for j in build_t.query(Point(*p), predicate='intersects'))
def edges(i, least=3., tol=.35):
    P = shapely.geometry.polygon.orient(G[i].simplify(tol) if G[i].geom_type == 'Polygon' else max(G[i].geoms, key=lambda q: q.area).simplify(tol), 1); cc = np.array(P.exterior.coords)
    for a, b in zip(cc, cc[1:]):
        L = math.dist(a, b)
        if L >= least: d = (b-a)/L; o = np.array([d[1], -d[0]]); yield a, d, o, L
def wall(i, a, d, o, L):
    m = [level(*(a+d*L*f+o*.6)) for f in (.05, .5, .95)]; y = max(rec[i]['y'], m[1]-.03); return Wall(a, d, o, L, y, min(m)-y-.3)
def reach(w, u0, u1, want):      # how far out from the wall something may stand before it meets the road
    z = want
    while z > .1 and len(drive_t.query(Polygon([w.at(u, 0, q)[::2] for u, q in ((u0, 0), (u1, 0), (u1, z+.25), (u0, z+.25))]), predicate='intersects')): z -= .15
    return max(z, .1)
def solid(pts): BLOCK.append([[round(float(q), 2) for q in p] for p in pts])
# ---------------------------------------------------------------- churches
#   id: (towers, style, height)      styles: b baroque, g gothic, r romanesque, n white with a plain point, m modern, o orthodox, x no tower
KNOWN = {121661767: (1, 'n', 27), 251118761: (1, 'b', 43), 24322299: (0, 'b', 0), 24324325: (1, 'b', 62), 24711190: (2, 'b', 52), 25042160: (1, 'b', 40), 25049958: (1, 'b', 32), 25081122: (2, 'r', 48), 25215160: (1, 'b', 58), 25277227: (2, 'g', 74), 25420044: (1, 'g', 48), 26469311: (1, 'b', 40), 37135068: (1, 'b', 34), 54246264: (1, 'r', 62), 129917687: (1, 'b', 52), 134603218: (1, 'b', 38), 135109579: (1, 'm', 40), 164704143: (2, 'b', 44), 191191238: (1, 'g', 54), 215135898: (1, 'b', 46), 243689215: (2, 'b', 50), 248922965: (2, 'b', 44),
         249932064: (1, 'g', 60), 254158934: (1, 'g', 58), 257865568: (1, 'g', 46), 249666051: (1, 'b', 34), 3360093: (1, 'g', 44), 327597301: (1, 'b', 40), 250716920: (0, 'm', 0), 19293303: (0, 'm', 0), 244179622: (1, 'g', 38), 135109579: (1, 'p', 42), 257207951: (1, 'g', 64)}
FAITH = {'jewish': 'j'}; made = Counter(); FACING = Path(__file__).resolve().parents[3]/'budapest_source/city/osm/church.json'; FACING = json.loads(FACING.read_text()) if FACING.exists() else {}      # facing.py
from churches import LOOK
def spire(x, z, y, s, h, style, d, col):
    r = s/2; turn = math.pi/4+math.atan2(d[1], d[0])
    if style in 'qt':      # steep four-sided roof; t: with four small corner turrets
        lathe(x, z, y, [(r*1.62, 0), (r*1.05, h*.16), (.05, h)], col, 4, turn); cross(x, z, y+h, .9, d)
        for a, b in ((1, 1), (1, -1), (-1, 1), (-1, -1)) if style == 't' else (): p = (x+(d[0]*a-d[1]*b)*r*.86, z+(d[1]*a+d[0]*b)*r*.86); lathe(*p, y, [(r*.26, 0), (r*.26, h*.10), (r*.32, h*.10), (.04, h*.42)], col, 6)
        return
    if style == 'f': lathe(x, z, y, [(r*1.36, 0), (r*1.36, .5), (r*1.2, .5), (.05, .9)], col, 4, turn); return cross(x, z, y+.8, 1.1, d)      # flat top with a cross
    if style == 'd': lathe(x, z, y, [(r*1.02*math.cos(t), h*math.sin(t)) for t in np.linspace(0, 1.45, 7)]+[(.05, h)], col, 12); return cross(x, z, y+h, .9, d)      # low round cap
    if style == 's':      # gabled top
        o = (-d[1], d[0]); A = lambda a, b, v: (x+d[0]*a*r+o[0]*b*r, y+v, z+d[1]*a*r+o[1]*b*r); quad(A(-1.1, -1.1, 0), A(-1.1, 1.1, 0), A(0, 1.1, h), A(0, -1.1, h), col); quad(A(1.1, -1.1, 0), A(1.1, 1.1, 0), A(0, 1.1, h), A(0, -1.1, h), col); [tri(A(-1, e, 0), A(1, e, 0), A(0, e, h*.93), WHITE) for e in (-1, 1)]; return cross(x, z, y+h, .9, d)
    if style in 'bo':
        k = h/3.2; lathe(x, z, y, [(r*1.30, 0), (r*1.22, k*.12), (r*1.05, k*.45), (r*.78, k*.78), (r*.50, k*1.0), (r*.42, k*1.08)], col, 12); lathe(x, z, y+k*1.08, [(r*.36, 0), (r*.36, k*.5)], PALE, 8)
        for a in range(8): t = a*math.pi/4; beam((x+r*.4*math.cos(t), y+k*1.08, z+r*.4*math.sin(t)), (x+r*.4*math.cos(t), y+k*1.56, z+r*.4*math.sin(t)), .16, .16, PALE)
        lathe(x, z, y+k*1.56, [(r*.55, 0), (r*.60, k*.16), (r*.48, k*.42), (r*.24, k*.66), (r*.10, k*1.0), (.05, k*1.62)], col, 12); cross(x, z, y+h, .9 if s > 5 else .6, d)
    elif style == 'g':
        lathe(x, z, y, [(r*1.12, 0), (r*.9, h*.12), (.08, h)], col, 8, math.pi/8); cross(x, z, y+h, .9, d)
        for a in range(8):
            t = a*math.pi/4+math.pi/8
            for q in np.linspace(.15, .9, 8): R = r*.95*(1-q)+.08; c, e = math.cos(t), math.sin(t); beam((x+c*R, y+h*q, z+e*R), (x+c*(R+.3), y+h*q+.35, z+e*(R+.3)), .2, .2, PALE)
    elif style == 'p':      # an open cage of golden ribs with a ball: Pozsonyi út
        GILT = (.66, .50, .26); up = (d[0], 0, d[1]); beam((x, y-.3, z), (x, y+s*1.02, z), s*.80, s*.80, (.24, .20, .15), up); f = (-d[1], d[0])
        for m in np.linspace(-.46, .46, 8):
            for o, q in ((d, f), (f, d)):
                for e in (-.47, .47): beam((x+q[0]*m*s+o[0]*e*s, y-.9, z+q[1]*m*s+o[1]*e*s), (x+q[0]*m*s+o[0]*e*s, y+s*1.05, z+q[1]*m*s+o[1]*e*s), .26, .34, GILT, (o[0], 0, o[1]))
        beam((x, y+s*1.05, z), (x, y+s*1.13, z), s*1.0, s*1.0, GILT, up); lathe(x, z, y+s*1.13, [(r*.62, 0), (r*.24, s*.10), (r*.16, s*.24), (r*.30, s*.27), (r*.36, s*.36), (r*.26, s*.45), (.05, s*.48), (.05, s*.75)], (.30, .27, .22), 10)
    elif style == 'n': lathe(x, z, y, [(r*1.3, 0), (r*.86, h*.16), (.06, h)], col, 8, math.pi/8); cross(x, z, y+h, .9, d)      # a plain eight-sided point
    elif style == 'r': lathe(x, z, y, [(r*1.5, 0), (.05, h)], col, 4, math.pi/4+math.atan2(d[1], d[0])); cross(x, z, y+h, .9, d)
    else: cross(x, z, y+.4, 1.5, d)
def cupola(x, z, y, R, top, col, trim, roof, d):
    """dome on a drum with columns, lantern and cross; top = height of the lantern's foot plus its roof over sea level"""
    ln = R*.45; hd = max(top-ln-R*.92-y, 2.); lathe(x, z, y, [(R, 0), (R, hd), (R*1.08, hd), (R*1.08, hd+.6), (R, hd+.6)], col, 28); h0 = y+hd+.6
    for k in range(16):
        t = (k+.5)*math.pi/8; c, e = math.cos(t), math.sin(t); beam((x+c*R*1.02, y+hd*.12, z+e*R*1.02), (x+c*R*1.02, y+hd, z+e*R*1.02), R*.07, R*.09, trim, (c, 0, e)); t = k*math.pi/8; c, e = math.cos(t), math.sin(t); beam((x+c*R*1.005, y+hd*.28, z+e*R*1.005), (x+c*R*1.005, y+hd*.82, z+e*R*1.005), R*.18, .12, GLASS, (c, 0, e))
    lathe(x, z, h0, [(R*math.cos(t), R*.92*math.sin(t)) for t in np.linspace(0, 1.40, 9)], roof, 28); h1 = h0+R*.90
    for k in range(16): t = k*math.pi/8; q = [(R*1.01*math.cos(a), R*.93*math.sin(a)) for a in np.linspace(0, 1.40, 6)]; [beam((x+math.cos(t)*r0, h0+v0, z+math.sin(t)*r0), (x+math.cos(t)*r1, h0+v1, z+math.sin(t)*r1), .22, .16, trim) for (r0, v0), (r1, v1) in zip(q, q[1:])]
    lathe(x, z, h1, [(R*.17, 0), (R*.17, ln*.6), (R*.21, ln*.6), (R*.15, ln*.85), (.05, ln)], trim, 12); cross(x, z, h1+ln, 1.2, d)
def tower(c, d, o, s, y, eave, T, style, col, trim, roof, cap=None):
    """square tower centred at c, front facing o; eave = height of the church wall, T = total height"""
    x, z = c; hs = {'b': s*1.45, 'o': s*1.45, 'g': T*.42, 'n': s*2.1, 'r': s*1.0, 'm': 0., 'p': s*1.75, 'q': s*1.9, 't': s*2.3, 'f': 0., 'd': s*.75, 's': s*.7}[cap or style]; hb = T-hs; up = (d[0], 0, d[1]); beam((x, y-1.5, z), (x, y+hb, z), s, s, col, up)
    for h in ([eave, hb-s*1.25, hb-.4] if style not in 'mp' else [hb-.3]): beam((x, y+h, z), (x, y+h+.55, z), s+.9, s+.9, trim, up)
    for e, f in ((o, d), (-o, d), (d, o), (-d, o)):
        w = Wall(np.array(c)+e*s/2-f*s/2, f, e, s, y)
        if style not in 'mp':
            for u in (.35, s-.35): w.box(u-.35, u+.35, 0, hb-.4, 0, .22, trim)
        v = hb-s*1.05; bh = s*.78
        if style in 'bon': w.arch(s/2, v, s*.34, bh, .06, DOOR, trim)
        elif style in 'gr': [w.arch(s/2+m*s*.17, v, s*.22, bh, .06, DOOR, trim, pointed=style == 'g') for m in (-1, 1)]
        elif style == 'm': [w.box(s*.2, s*.8, v+k*.8, v+k*.8+.25, 0, .1, DOOR) for k in range(int(bh/.8))]
        if style in 'bgo' and hb-s*1.4 > eave+s*.5:      # clock
            q = hb-s*1.72; r = s*.20; t = np.linspace(0, 2*math.pi, 17)
            if q-r > eave:
                for a, b in zip(t, t[1:]): tri(w.at(s/2, q, .1), w.at(s/2+r*math.cos(a), q+r*math.sin(a), .1), w.at(s/2+r*math.cos(b), q+r*math.sin(b), .1), (.93, .92, .86)); beam(w.at(s/2+r*math.cos(a), q+r*math.sin(a), .1), w.at(s/2+r*math.cos(b), q+r*math.sin(b), .1), .12, .16, SLATE)
                beam(w.at(s/2, q, .16), w.at(s/2+r*.5, q+r*.35, .16), .1, .05, SLATE); beam(w.at(s/2, q, .16), w.at(s/2, q+r*.85, .16), .08, .05, SLATE)
    if style == 'g' and cap in (None, 'g'):
        for a, b in ((1, 1), (1, -1), (-1, 1), (-1, -1)): p = np.array(c)+d*a*s*.46+o*b*s*.46; beam((p[0], y+hb, p[1]), (p[0], y+hb+s*.5, p[1]), s*.16, s*.16, trim, up); lathe(p[0], p[1], y+hb+s*.5, [(s*.12, 0), (.02, s*.8)], trim, 4)
    spire(x, z, y+hb, s, hs, cap or style, d, roof)
def church(i):
    note(i); b = rec[i]
    if b['id'] in MODELLED:      # the whole church is modelled in Blender, roof and all
        h, wc, rc = {26469311: (13.2, [.91, .84, .58], [.62, .27, .16]), 24324325: (13.2, [.87, .86, .81], [.25, .21, .19]), 249932064: (10., [.64, .33, .235], [.55, .25, .16]), 248922965: (16., [.86, .85, .81], [.45, .24, .17]), 254158934: (13., [.80, .755, .65], [.27, .30, .33]), 25215160: (15.6, [.93, .80, .45], [.50, .27, .19])}.get(b['id'], (13.4, [.82, .79, .65], [.28, .37, .52])); raise_to(i, h); roof_things(i, ROOFK, None); b['c'] = wc; b['rc'] = rc; b['shape'] = 'flat'; b['e'] = [[2]*len(e) for e in b['e']]; b['f'] = 1
        if b['rh']: steepen(i, .05)      # its own roof lies flat under the vault
        m = np.load(Path(__file__).parent/f'models/{MODELLED[b["id"]][0]}.npz')
        for q, c in zip(m['v'][m['f']], m['c']/255): tri(*[(float(p[0]), float(p[1])+b['y'], float(p[2])) for p in q], tuple(c))
        made['churches modelled'] += 1; return
    t = tags.get(b['id'], {}); P = G[i] if G[i].geom_type == 'Polygon' else max(G[i].geoms, key=lambda q: q.area); yr = int((re.findall(r'\d{4}', t.get('start_date', '')) or [0])[0]) or b['yr']; faith = t.get('religion')
    n, st, T = KNOWN.get(b['id'], (1, 'm' if yr > 1922 else 'g' if yr > 1858 else 'b', 0)); look = LOOK.get(b['id'], {}); n, st, T = (look.get(k, v) for k, v in (('n', n), ('st', st), ('T', T))); small = b['a'] < 230 and not look
    q = np.array(P.minimum_rotated_rectangle.exterior.coords)[:4]; e0, e1 = q[1]-q[0], q[2]-q[1]; ax, ay = (e0, e1) if np.hypot(*e0) > np.hypot(*e1) else (e1, e0); LA, LB = np.hypot(*ax), np.hypot(*ay); ax, ay = ax/LA, ay/LB; c = q.mean(0); ends = []
    for s in (-1, 1):
        def cut(k): g = P.intersection(LineString([c+ax*s*(LA/2-k)-ay*LB, c+ax*s*(LA/2-k)+ay*LB])); return g.length, (np.array(g.centroid.coords[0]) if g.length else c)
        wd = cut(1.2)[0]; f = c+ax*s*(LA/2+4); r = road_at(*f, 80); ends.append((wd/LB+(0 if free(i, f) else -2)-(math.hypot(*(r[1]-f))/60 if r else 1), s, cut(min(3., LA*.1))))
    known = FACING.get(str(b['id'])); _, s, (fw, fc) = max(ends, key=lambda e: (ax*e[1]) @ np.array(known[:2]) if known else e[0]); o = ax*s; d = np.array([-o[1], o[0]]); front = fc+o*(LA/2-abs((fc-c)@o)); fw = max(fw, 4.)
    cage = st == 'p'; st = 'm' if cage else st; mapped, tiles = b['c'], b['rc']
    col, trim, roof = {'b': [((.86, .76, .56), PALE, COPPER), ((.84, .81, .73), WHITE, COPPER), ((.80, .66, .48), PALE, COPPER)][b['id'] % 3], 'g': [((.62, .40, .30), PALE, SLATE), ((.76, .71, .60), PALE, SLATE)][b['id'] % 2], 'r': ((.80, .75, .62), PALE, TILE), 'n': ((.86, .84, .78), PALE, SLATE), 'm': ((.84, .83, .79), WHITE, SLATE), 'o': ((.84, .76, .58), WHITE, COPPER)}[st]
    if b['id'] == 249932064: col, roof = (.62, .33, .24), (.28, .42, .26)
    if mapped: col = tuple(mapped)
    if tiles: roof = tuple(tiles)
    col, trim, roof, tiles = look.get('col', col), look.get('trim', trim), look.get('cap_col', roof), look.get('rc') or tiles; side = look.get('side', 1 if st == 'm' else 0)
    big = max(LB, 6); H = b['h'] if b['h'] > 7 and b['h'] < 24 else min(max(big*.62, 5), 13)
    if small: H = min(H, max(4., LB*.75))
    H = look.get('H') or min(H, 14 if b['a'] < 1300 else 16.); raise_to(i, round(H, 2)); roof_things(i, ROOFK, None); b['c'] = list(col); b['e'] = [[2]*len(e) for e in b['e']]; b['f'] = 1
    if b['shape'] != 'flat' and st != 'm': steepen(i, min(LB*(.62 if st == 'g' else .42), 11.)); b['rc'] = list(tiles or TILE)      # front piece and roof alike
    gothic = st == 'g'; y = min(level(*(front+o)), b['y']+1.5)
    for a, e, u, L in edges(i, 2.5):
        w = wall(i, a, e, u, L); mid = a+e*L/2; is_front = u @ o > .8 and (mid-front) @ o > -2.5
        if not free(i, mid+u*.8): continue
        w.box(0, L, w.low, .7, 0, .25, trim); hh = b['y']+H-w.y; w.box(0, L, hh-.65, hh-.1, 0, .5, trim)
        if is_front or L < 4: continue
        m = max(int(L/(4.8 if not small else 3.2)), 1); bw = L/m; ww = min(bw*.34, 1.8); wh = hh*.56
        for k in range(m):
            w.arch((k+.5)*bw, hh*.24, ww, wh, .06, GLASS, trim, pointed=gothic) if st != 'm' else w.window((k+.5)*bw, hh*.3, ww, wh, .06, GLASS, trim)
        for k in range(m+1):
            x = min(max(k*bw, .45), L-.45)
            if gothic: w.box(x-.4, x+.4, w.low, hh*.55, 0, 1.0, col); w.box(x-.35, x+.35, hh*.55, hh*.86, 0, .6, col); w.box(x-.45, x+.45, hh*.55, hh*.60, 0, 1.05, trim)
            elif st != 'm': w.box(x-.35, x+.35, .7, hh-.6, 0, .2, trim)
    fl = Wall(front-d*fw/2, d, o, fw, y); hh = b['y']+H-y; rise = max(b['rh'] or 0, fw*.30); dw = min(max(fw*.16, 1.5), 3.2)
    if n != 0 or st != 'm':
        if st != 'm': fl.box(0, fw, -1, hh, -.6, .3, col); fl.gable(-.2, fw+.2, hh, rise+.8, -.6, .35, col, trim); fl.gable(-.1, fw+.1, hh, rise+.35, -min(LA*.35, fw*.75), -.5, col, tuple(tiles or TILE)); beam(fl.at(-.2, hh, .3), fl.at(fw/2, hh+rise+.8, .3), .5, .35, trim); beam(fl.at(fw+.2, hh, .3), fl.at(fw/2, hh+rise+.8, .3), .5, .35, trim); fl.box(-.1, fw+.1, hh-.3, hh+.2, 0, .65, trim)
        dh = min(hh*.42, dw*1.9); z = .4
        if side and st != 'm': fl.rose(fw/2, hh*.80, min(fw*.13, 1.9), .4, trim) if st in 'gr' else fl.arch(fw/2, hh*.52, 1.7, hh*.30, .36, GLASS, trim)
        if side or not (n == 1 and st != 'm' and not small and fw < 9): fl.box(fw/2-dw*1.5, fw/2+dw*1.5, -.6, .16, 0, reach(fl, fw/2-dw*1.5, fw/2+dw*1.5, 1.6), STONE); fl.arch(fw/2, .16, dw, dh, z, DOOR, trim, pointed=gothic); fl.gable(fw/2-dw, fw/2+dw, dh+.7, dw*.55, 0, .8, trim)
    s_ = min(max(fw*(.30 if n == 2 else .36), 2.2 if small else 4.4), 8.5); s_ = look.get('s', s_); T = T or (H+rise+(4 if small else 16))
    if small: T = min(T, H+rise+5); s_ = min(s_, 2.6)
    if n == 2:
        for m in (-1, 1): tower(front-o*(s_/2-min(.7, reach(fl, 0, fw, .7)))+d*m*(fw/2-s_/2+.3), d, o, s_, y, hh, T, st, col, trim, roof, look.get('cap'))
        fl.rose(fw/2, hh*.74, min(fw*.13, 2.4), .4, trim)
    elif n == 1 and not small:
        off = side*(fw/2-s_/2) if abs(side) < 2 else math.copysign(fw/2+s_/2-.3, side); tc = front-o*(s_/2-min(1.0, reach(fl, fw/2+off-s_/2, fw/2+off+s_/2, 1.)))+d*off-o*look.get('back', 0)*LA; tower(tc, d, o, s_, y, hh, T, 'p' if cage else st, col, trim, roof, look.get('cap')); w = Wall(tc+o*s_/2-d*s_/2, d, o, s_, y); dw = min(s_*.42, 2.8)
        if st != 'm' and not side: w.box(s_/2-dw, s_/2+dw, -.6, .16, 0, reach(w, s_/2-dw, s_/2+dw, 1.6), STONE); w.arch(s_/2, .16, dw, min(hh*.42, dw*2), .1, DOOR, trim, pointed=gothic); w.gable(s_/2-dw*.9, s_/2+dw*.9, min(hh*.42, dw*2)+.8, dw*.55, 0, .6, trim); w.rose(s_/2, hh*.72, s_*.22, .1, trim) if gothic else w.arch(s_/2, hh*.58, s_*.26, hh*.28, .1, GLASS, trim)
        if fw > s_+5: [fl.arch(u, hh*.28, 1.2, hh*.45, .36, GLASS, trim, pointed=gothic) for u in ((fw-s_)/4, fw-(fw-s_)/4)] if st != 'm' else 0
    elif n == 1: q = front-o*(s_/2+.2); y1 = b['y']+H+rise*.55; w1 = s_*.8; beam((q[0], y1, q[1]), (q[0], y1+3.2, q[1]), w1, w1, col, (d[0], 0, d[1])); [Wall(q+e*w1/2-f*w1/2, f, e, w1, y1).arch(w1/2, 1., w1*.45, 1.8, .05, DOOR, trim) for e, f in ((o, d), (-o, d), (d, o), (-d, o))]; spire(q[0], q[1], y1+3.2, w1, w1*1.7, 'g' if gothic else 'b', d, roof)
    elif st == 'b' and (not look or look.get('portico')):      # classical front without a tower
        dp = reach(fl, fw*.12, fw*.88, 3.4); fl.box(fw*.12, fw*.88, -.8, .5, 0, dp, STONE); [fl.column(fw*(.2+.2*k), max(dp-.9, .1), .5, .48, hh-1.8, PALE) for k in range(4)]; fl.box(fw*.14, fw*.86, hh-1.3, hh, 0, max(dp-.2, .3), trim); fl.gable(fw*.12, fw*.88, hh, fw*.13, 0, max(dp-.1, .35), trim, SLATE); solid([fl.at(u, 0, z)[::2] for u, z in ((fw*.12, 0), (fw*.88, 0), (fw*.88, dp), (fw*.12, dp))])
    if 'dome' in look: cupola(*c, b['y']+H-.5, look['dome'][0], b['y']+look['dome'][1], col, trim, roof, d)
    if b['n']: fl.box(fw*.5+dw*1.1+.5, fw*.5+dw*1.1+2.3, 1.55, 1.98, .3, .42, (.20, .16, .10)); fl.text(re.sub('Alexandriai |Árpád-házi |Avilai Nagy ', '', b['n']).split(' és ')[0][:34], fw*.5+dw*1.1+1.4, 1.765, 1.72, .32, .44, 1)
    made['churches '+st] += 1
def synagogue(i):
    note(i); b = rec[i]; dohany = b['id'] == 223530620; red, yel = (.66, .36, .25), (.84, .70, .46); b['c'] = list(yel); b['e'] = [[2]*len(e) for e in b['e']]; roof_things(i, ROOFK, None)
    if b['h'] > 26: raise_to(i, 20.)
    fr = sorted(((w[0], w) for w in FRONT[i]), key=lambda q: -q[0]); best = fr[0][1] if fr else None
    for a, e, u, L in edges(i, 2.5):
        w = wall(i, a, e, u, L); hh = b['y']+b['h']-w.y
        if not free(i, a+e*L/2+u*.8): continue
        for k in range(int(hh/1.3)): w.box(0, L, .6+k*1.3, 1.05+k*1.3, 0, .07, red)
        w.box(0, L, hh-.9, hh, 0, .5, PALE); m = max(int(L/4.4), 1); bw = L/m
        for k in range(m):
            [w.arch((k+.5)*bw+g*bw*.17, hh*.42, bw*.24, hh*.36, .14, GLASS, PALE) for g in (-1, 1)]; w.arch((k+.5)*bw, .8, bw*.36, hh*.24, .14, GLASS, PALE)
        for k in range(m*2): x = (k+.5)*bw/2; w.box(x-.3, x+.3, hh, hh+.9, 0, .35, yel)
    if not dohany and best and b['a'] > 300:
        _, p0, d, o, _ = best; L = best[0]; w = wall(i, p0, d, o, L); hh = b['y']+b['h']-w.y
        for u in (1.1, L-1.1): q = w.at(u, 0, -1.25+min(.65, reach(w, u-1, u+1, .65))); lathe(q[0], q[2], w.y, [(1.25, -1), (1.25, hh+3.5), (1.5, hh+3.6), (1.5, hh+4.1), (1.0, hh+4.1), (1.0, hh+5.6), (1.3, hh+5.7)], yel, 8); lathe(q[0], q[2], w.y+hh+5.7, [(1.1, 0), (1.45, .7), (1.2, 1.6), (.4, 2.5), (.05, 3.6)], (.25, .35, .33), 12); [lathe(q[0], q[2], w.y+k*1.3+.6, [(1.28, 0), (1.28, .45)], red, 8) for k in range(int(hh/1.3)+2)]
        w.rose(L/2, hh*.80, min(L*.08, 1.7), .3); w.arch(L/2, .2, 2.6, 4.6, .3, DOOR, PALE)
    if dohany:      # the two towers with onion domes, and the front between them
        tw = [np.array([407.2, 182.1]), np.array([422.9, 194.2])]; j = [next(k for k in range(len(rec)) if rec[k]['id'] == q) for q in (223530622, 223530621)]; tw = [np.array(G[k].centroid.coords[0]) for k in j]
        for k, c in zip(j, tw):
            note(k); r = rec[k]; top = r['y']+r['h']; r['c'] = list(yel); r['e'] = [[2]*len(e) for e in r['e']]; R = math.sqrt(G[k].area/math.pi)
            for h in np.arange(1.5, r['h'], 1.6): lathe(c[0], c[1], r['y']+h, [(R*1.05, 0), (R*1.05, .5)], red, 8, math.pi/8)
            for h in (r['h']-7.5, r['h']-.6): lathe(c[0], c[1], r['y']+h, [(R*1.05, 0), (R*1.35, .4), (R*1.35, .8), (R, .8)], PALE, 16)
            lathe(c[0], c[1], top, [(R*.95, 0), (R*1.25, 1.2), (R*1.32, 2.4), (R*1.05, 4.0), (R*.5, 5.4), (R*.16, 6.4), (.05, 8.2)], (.20, .26, .25), 16)
            for a in range(8):
                t = a*math.pi/4; pr = [(R*.95, 0), (R*1.25, 1.2), (R*1.32, 2.4), (R*1.05, 4.0), (R*.5, 5.4), (R*.16, 6.4)]
                for (r0, h0), (r1, h1) in zip(pr, pr[1:]): beam((c[0]+math.cos(t)*r0*1.02, top+h0, c[1]+math.sin(t)*r0*1.02), (c[0]+math.cos(t)*r1*1.02, top+h1, c[1]+math.sin(t)*r1*1.02), .16, .16, GOLD)
            lathe(c[0], c[1], top+8, [(0, 0), (.4, .4), (0, .8)], GOLD, 8)
    made['synagogues'] += 1
# ---------------------------------------------------------------- state and public buildings
def dress(i, w, grand, centre=None, seed=0):
    """monumental front: rusticated ground floor, giant pilasters, tall windows, cornice and balustrade"""
    b = rec[i]; L = w.L; hh = b['y']+b['h']-w.y; gh = min(max(hh*.30, 3.6), 6.2); n = max(round(L/4.7), 1); bw = L/n; r = np.random.default_rng(b['id'] % 2**31); tr = [PALE, STONE, WHITE][int(r.integers(3))]; round_top = r.random() < .5
    w.box(0, L, w.low, .9, 0, .4, STONE)
    for v in np.arange(.95, gh-.3, .72): w.box(0, L, v, v+.60, 0, .22, tr)
    ww = min(bw*.36, 2.0); v1 = gh+1.1; room = hh-1.6-v1; two = room > 8.6; wh = min(room*(.50 if two else .74), 5.4)
    for k in range(n):
        u = (k+.5)*bw; inside = centre and centre[0] < u < centre[1]
        if not inside: w.arch(u, 1.25, ww, gh-1.9, .26, GLASS, tr)
        (w.arch(u, v1, ww, wh, .08, GLASS, tr) if round_top else w.window(u, v1, ww*.9, wh, .08, GLASS, tr, 2 if k % 2 else 1))
        if two: w.window(u, v1+wh+1.5, ww*.8, room-wh-2.1, .08, GLASS, tr, 0)
    w.box(0, L, gh, gh+.45, 0, .5, tr)
    for k in range(n+1): u = min(max(k*bw, .45), L-.45); w.box(u-.42, u+.42, gh+.45, hh-1.5, 0, .34, tr); w.box(u-.56, u+.56, hh-2.1, hh-1.5, 0, .5, tr); w.box(u-.52, u+.52, gh+.45, gh+.85, 0, .46, tr)
    w.box(0, L, hh-1.5, hh-.85, 0, .46, tr); w.box(-.1, L+.1, hh-.45, hh, 0, 1.0, tr)
    m = int(L/1.1)
    for k in range(m): u = (k+.5)*L/m; w.box(u-.2, u+.2, hh-.85, hh-.45, 0, .78, tr)
    if L > 7: w.rail(.2, L-.2, hh, .6, tr)
    if grand:
        for k in range(n+1):
            if abs(k-n/2) <= 3 or k in (0, n): q = w.at(min(max(k*bw, .5), L-.5), hh+1.1, .6); figure(q[0], q[2], q[1], 2.6, tr)
    return gh, hh, tr
def portico(i, w, uc, n, W, pod, dep, name, sculpt=True, col=PALE):
    hh = rec[i]['y']+rec[i]['h']-w.y; u0, u1 = uc-W/2, uc+W/2; ch = hh-pod-1.6; r = min(ch*.058, .95); steps = max(int(pod/.32), 2); run = dep+1.2; tread = .42; room = reach(w, u0-1.9, u1+1.9, run+steps*tread)
    if room < run+steps*tread-.05:      # tight street: shallower porch, lower steps
        pod = min(pod, .5); ch = hh-pod-1.6; r = min(r, max(room*.28, .25)); steps = 1 if room > 1.6 else 0; tread = .32; run = max(room-steps*tread, .2); dep = min(dep, max(run-r*1.6, .1))
    w.box(u0-1.2, u1+1.2, w.low, pod, 0, run, STONE)
    for k in range(steps): w.box(u0-1.2, u1+1.2, w.low, pod-(k+1)*pod/(steps+1), run+k*tread, run+(k+1)*tread, STONE)
    for m in (u0-1.9, u1+1.2): w.box(m, m+.7, w.low, pod+.1, 0, run+steps*tread*.7, STONE)
    for k in range(n): w.column(u0+.9+(W-1.8)*k/(n-1), dep, pod, r, ch, col, 14); w.box(u0+.5+(W-1.8)*k/(n-1), u0+1.3+(W-1.8)*k/(n-1), pod, hh-1.6, .1, .45, col)
    if n >= 8: [w.column(u0+.9+(W-1.8)*k/(n-1), dep*.45, pod, r, ch, col, 10) for k in (0, n-1)]
    w.box(u0-.3, u1+.3, hh-1.6, hh, 0, dep+r*1.3, col, True); w.box(u0-.8, u1+.8, hh, hh+.4, 0, dep+r*1.3+.5, col); ph = W*.155; zf = dep+r*1.3; w.gable(u0-.8, u1+.8, hh+.4, ph, 0, zf+.1, (.74, .70, .60), SLATE)
    for a in (u0-.8, u1+.8): beam(w.at(a, hh+.4, zf+.3), w.at(uc, hh+.4+ph, zf+.3), .8, .45, col)
    if sculpt:
        for k in range(9): x = (k-4)/4.6; h = (1-abs(x))*ph*.84; q = w.at(uc+x*W*.46, hh+.45, zf+.25); figure(q[0], q[2], q[1], max(h, .5), WHITE)
        for a, h in ((u0-.4, 2.0), (uc, 2.8), (u1+.4, 2.0)): q = w.at(a, hh+.4+(ph if a == uc else .1), zf-.2); figure(q[0], q[2], q[1], h, WHITE)
    w.arch(uc, pod, min(W*.11, 3.4), min(ch*.62, 7.), .5, DOOR, col); w.text(name.upper(), uc, hh-.78, min(W*.86, 16), min(W*.86, 16)/16, zf+.03, 0)
    solid([w.at(a, 0, z)[::2] for a, z in ((u0-1.9, 0), (u1+1.9, 0), (u1+1.9, run+steps*tread), (u0-1.9, run+steps*tread))])
def portal(w, uc, gh, tr, name, flags, arms):
    dw = 2.9; w.box(uc-3.1, uc+3.1, w.low, .16, 0, reach(w, uc-3.1, uc+3.1, 1.5), STONE); w.box(uc-3.0, uc+3.0, .16, gh, 0, .5, tr); w.arch(uc, .16, dw, gh-1.0, .56, DOOR, tr); w.box(uc-.05, uc+.05, .16, gh-1.4, .5, .62, GOLD)
    for m in (-2.25, 2.25) if reach(w, uc-3.1, uc+3.1, 1.5) > 1.4 else (): w.column(uc+m, 1.0, .16, .30, gh-.36, tr, 10)
    w.box(uc-3.3, uc+3.3, gh-.2, gh+.5, 0, 1.45, tr); w.rail(uc-3.1, uc+3.1, gh+.5, 1.25, tr, .95, 3.1)
    if arms: w.arms(uc, gh+6.6 if w.hh > gh+10 else gh+2.2, .55)
    if flags: w.flag(uc-2.6, gh+1.7, 'hu'); w.flag(uc+2.6, gh+1.7, 'eu')
    if name: W = min(max(len(name)*.27, 3.5), 9.); w.box(uc-W/2-.2, uc+W/2+.2, gh-.13, gh+.43, .4, 1.50, tr); w.text(name.upper(), uc, gh+.15, W*16/max(16*len(name)*.27/W*.0+16, 1), W/16*1.0, 1.52, 0)
def side(i, to=None):
    """the front wall: towards a point, or the longest one on a street"""
    c = np.array(G[i].centroid.coords[0]); best = None
    for a, d, o, L in edges(i, 6.):
        mid = a+d*L/2
        if not free(i, mid+o*1.): continue
        if to is None: s = L if any(math.dist(mid, f[1]+f[2]*f[0]/2) < 6 for f in FRONT[i]) else L*.2
        else: v = np.array(to, float)-c; v /= np.hypot(*v); s = (o @ v > .86)*(10+min(L, 40)*.6+(mid-c) @ v-.35*abs((mid-c) @ np.array([-v[1], v[0]])))
        if best is None or s > best[0]: best = (s, a, d, o, L)
    return best and best[1:]
FRONT = defaultdict(list)
#   id: name, looks towards, new height, portico (columns, width, podium, depth) or None, extras
GRAND = {259555837: ('Rumbach zsinagóga', (250, 10), 19.5, None, ''), 24052098: ('Duna Palota', (-430, -335), 17.0, None, ''), 144657695: ('Olasz Kultúrintézet', (585, 660), 16.0, None, ''), 3257756: ('Unger-ház', (450, 430), 17.0, None, ''), 18173: ('Piarista központ', (-300, 560), 22.0, None, ''), 3360098: ('Andrássy-palota', (-1070, -340), 23.0, None, ''), 259000755: ('Klauzál téri vásárcsarnok', (830, -360), 9.5, None, ''), 188329198: ('Operettszínház', (360, -690), 19.0, None, ''), 11845: ('Kúria', (-235, -1250), 23.5, None, ''), 3228039: ('Hét választófejedelem ház', (-215, 270), 18.6, None, ''), 254459742: ('Tündérpalota', (3430, 2200), 13.6, None, ''), 18135: ('Főposta', (-140, 380), 23.6, None, ''), 12697: ('Roosevelt Irodaház', (-700, -340), 28.6, None, ''), 241012661: ('MTA könyvtára', (-654, -530), 22.0, None, ''), 12022: ('Pesti Központi Kerületi Bíróság', (-244, -1340), 24.6, None, ''), 12024: ('Fővárosi Törvényszék', (-150, -1330), 23., None, ''), 24324326: ('Egyetemi Könyvtár', (90, 600), 18.6, None, ''), 12963: ('Magyar Nemzeti Múzeum', (440, 660), 19., (8, 31, 4.6, 7.), ''), 25216718: ('Szépművészeti Múzeum', (1741, -1990), 18., (8, 37, 2.6, 7.5), ''), 25216715: ('Műcsarnok', (1741, -1935), 15., (6, 27, 1.8, 6.), 'gold'),
         11766: ('Igazságügyi Palota', (-690, -1070), 22., (8, 34, 3.2, 5.5), 'quadriga towers'), 2897635: ('Ludovika', (2200, 1720), 19., (6, 24, 2.6, 5.), ''), 7700814: ('Agrárminisztérium', (-690, -1000), 21., None, ''), 11832: ('Tőzsdepalota', (-330, -720), 27., (6, 26, 2., 4.), 'towers'), 11844: ('Magyar Nemzeti Bank', (-330, -700), 24., None, ''),
         11772: ('Magyar Tudományos Akadémia', (-600, -330), 23., None, ''), 24054231: ('Vígszínház', None, 18., (4, 17, 1.2, 4.5), 'dome'), 156392: ('Zeneakadémia', (640, -560), 23., None, ''), 188329204: ('Budapesti Operettszínház', None, 19., None, ''), 24038230: ('Pesti Vigadó', (-520, 190), 24., None, ''),
         12939: ('Városháza', None, 17., None, ''), 240902171: ('Iparművészeti Múzeum', None, 21., None, 'bigdome'), 165910: ('Sándor-palota', (-1190, -70), 13.5, (6, 16, .6, 2.6), ''), 12022: ('Pesti Központi Kerületi Bíróság', None, 22., None, ''), 11898: ('Belügyminisztérium', (-620, -170), 22., None, ''), 11895: ('Pénzügyminisztérium', None, 24., None, ''),
         24727135: ('Műegyetem', (250, 1700), 27., (8, 30, 3., 3.5), 'dome'), 12942: ('Pest Vármegyeháza', (-200, 400), 16., None, ''), 3360096: ('Lánchíd Palota', (-1080, 0), 21., None, ''), 11898: ('Belügyminisztérium', (-600, -190), 23., None, ''), 3508792: ('Kilián laktanya', (1000, 1300), 18., None, ''), 24322704: ('Deák Téri Evangélikus Gimnázium', (-68, 140), 22., None, ''), 315142849: ('Hadtörténeti Múzeum', None, 19., None, ''), 25540067: ('Magyar Nemzeti Levéltár', None, 19., None, ''), 234250234: ('Budai Vigadó', None, 19., None, ''), 753428261: ('Királyi Lovarda', (-1200, 60), 0, None, ''), 753428262: ('Főőrség', (-1200, 60), 0, None, ''), 165911: ('Honvéd Főparancsnokság', (-1290, -90), 0, None, ''), 1251095752: ('József főhercegi palota', (-1290, -10), 0, None, ''), 17222009: ('Vöröskereszt-székház', (-1440, -190), 0, None, ''), 3361182: ('Batthyány-palota', (-1450, -210), 0, None, ''), 3333854: ('Károlyi-palota', (180, 700), 15.6, None, ''), 3361228: ('Mailáth-palota', (-1850, -556), 10.8, None, '')}
PUB = re.compile('Miniszt|Kúria|Kormány|Polgármester|Önkormányzat|nagykövetség|Törvényszék|Bíróság|Ügyészség|Rendőr|Akadémia|Városháza|Hivatal|Múzeum|Színház|Egyetem|Levéltár|Könyvtár|Főposta|Statiszt|Karmelita|palota$', re.I); STATE = re.compile('Miniszt|Kúria|Kormány|Polgármester|Önkormányzat|Törvényszék|Bíróság|Ügyészség|Rendőr|Városháza|Hivatal|palota$|Karmelita|Statiszt', re.I)
def dome(x, z, y, r, col, drumh=4., gold=True): lathe(x, z, y, [(r*1.06, 0), (r*1.06, .5), (r*.94, .5), (r*.94, drumh), (r*1.1, drumh), (r*1.1, drumh+.6)], PALE, 20); [beam((x+math.cos(t)*r, y+.5, z+math.sin(t)*r), (x+math.cos(t)*r, y+drumh, z+math.sin(t)*r), .5, .5, PALE) for t in np.arange(12)*math.pi/6]; ball(x, z, y+drumh+.6, r, r*1.05, col, 20); lathe(x, z, y+drumh+.6+r*1.0, [(r*.22, 0), (r*.22, r*.35), (r*.3, r*.36), (.05, r*.75)], GOLD if gold else PALE, 10)
def porch_feet():      # the two piers under the Budai Vigadó's porch (budaivigado.py)
    a, e = np.array((-1283.7, -607.8)), np.array((-1241.7, -616.5)); L = math.dist(a, e); d = (e-a)/L; o = np.array((.203, .979))
    return [[tuple(a+d*(L/2+x+u)+o*(3.6+v)) for u, v in ((-.6, -.6), (.6, -.6), (.6, .6), (-.6, .6))] for x in (-3.4, 3.4)]
KERULETI = [(-284.3, -1296.4), (-255.1, -1289.5), (-254.2, -1293.4), (-233.0, -1288.4), (-233.9, -1284.6), (-199.8, -1276.6), (-217.9, -1199.2), (-253.2, -1207.4), (-254.0, -1204.2), (-273.3, -1208.7), (-272.6, -1211.9), (-302.4, -1218.9)]
MODELLED = {11844: ('mnb', []), 11832: ('tozsde', []), 11772: ('mta', []), 25215160: ('terezvaros', []), 254158934: ('orokimadas', []), 18173: ('piarista', []), 144657695: ('olasz', []), 24052098: ('dunapalota', []), 259555837: ('rumbach', []), 3257756: ('unger', []), 156392: ('zene', []), 3360098: ('andrassypalota', []), 26469311: ('katalin', []), 24324325: ('ferences', []), 259000755: ('klauzal', []), 11845: ('kuria', []), 188329198: ('operett', []), 3228039: ('valaszto', []), 254459742: ('tunderpalota', []), 18135: ('foposta', []), 12697: ('roosevelt', []), 241012661: ('mtakonyvtar', []), 12022: ('keruleti', []), 54246264: ('bakats', []), 12024: ('torvenyszek', []), 248922965: ('ortodox', []), 24324326: ('konyvtar', []), 11766: ('justice', [[(-525.7, -1136.), (-529.1, -1136.), (-530.1, -1168.), (-526.7, -1168.)]]), 234250234: ('budaivigado', porch_feet()), 12942: ('county', []), 3360096: ('lanchidpalota', []), 11898: ('ministry', []), 3508792: ('barracks', []), 24322704: ('deakiskola', []), 24322299: ('deaktemplom', []), 25042160: ('szervita', []), 25049958: ('szentmihaly', []), 3333854: ('karolyi', []), 249932064: ('szilagyi', []), 3361228: ('mailath', [])}      # justice.py, on Kossuth tér; budaivigado.py, on Corvin tér; county.py, on Városház utca; lanchidpalota.py, by the Chain Bridge; ministry.py, on Széchenyi tér; barracks.py, on Üllői út; deakiskola.py and deaktemplom.py, by Deák tér; szervita.py, on Szervita tér
def public(i, spec=None):
    note(i); b = rec[i]; name, to, h, port, extra = spec or (b['n'], None, 0, None, ''); s = side(i, to)
    if s is None: return
    if h: raise_to(i, h); roof_things(i, ('dormer', 'turret'), None)
    full = spec is not None or (b['a'] > 1300 and b['h'] > 10); a, d, o, L = s; w = wall(i, a, d, o, L); w.hh = b['y']+b['h']-w.y; uc = L/2; kinds = tags.get(b['id'], {}); state = bool(STATE.search(name)) or b['t'] in ('government', 'courthouse')
    if b['id'] not in MODELLED and len(drive_t.query(LineString([w.at(uc-3, 0, 1.6)[::2], w.at(uc+3, 0, 1.6)[::2]]), predicate='intersects')): return
    if full:
        roof_things(i, ('turret',), None); cc = np.reshape(b['r'][0], (-1, 2)); m = len(cc); done = []
        for a1, d1, o1, L1 in edges(i, 3.5):
            mid = a1+d1*L1/2; is_main = math.dist(mid, a+d*L/2) < .5
            if b['id'] == 259555837 and o1[0]*-.604+o1[1]*.797 > .9 or b['id'] == 24052098 and max(o1[0]*-.152-o1[1]*.988, o1[0]*.99-o1[1]*.134, o1[0]*.6-o1[1]*.8) > .9 or b['id'] == 144657695 and o1[0]*.273+o1[1]*.962 > .9 or b['id'] == 3257756 and o1[0]*.931-o1[1]*.366 > .9 or b['id'] == 156392 and o1[0]*-.767+o1[1]*.642 > .9 or b['id'] == 18173 and o1[0]*-.88+o1[1]*.476 > .9 and abs((mid[0]+239.3)*-.88+(mid[1]-496.4)*.476) < 4 or b['id'] == 3360098 and o1[0]*.975-o1[1]*.224 > .9 and mid[0] > -1126 or b['id'] == 259000755 and o1[0]*.772-o1[1]*.635 > .9 and abs((mid[0]-746.9)*.772-(mid[1]+343.1)*.635) < 3 or b['id'] in (11844, 11845, 241012661, 12697, 18135, 3228039, 254459742) or b['id'] == 188329198 and o1[0]*-.74+o1[1]*.67 > .9 or b['id'] == 12022 and any(math.dist(mid[:2], (q[0]+(r[0]-q[0])*t, q[1]+(r[1]-q[1])*t)) < 2.5 for q, r in zip(KERULETI, KERULETI[1:]+KERULETI[:1]) for t in [max(0., min(1., ((mid[0]-q[0])*(r[0]-q[0])+(mid[1]-q[1])*(r[1]-q[1]))/((r[0]-q[0])**2+(r[1]-q[1])**2)))]) or b['id'] == 12024 and any(o1[0]*n[0]+o1[1]*n[1] > .95 and abs((mid[0]-q[0])*n[0]+(mid[1]-q[1])*n[1]) < 3.5 for q, n in (((-183.6, -1280.6), (.21, -.98)), ((-110.5, -1264.9), (.987, .163)), ((-135, -1146.5), (.122, .993)), ((-214.4, -1141.5), (-.976, -.216)))) or b['id'] == 24324326 and mid[1] > 547 and max(-o1[0]*.816+o1[1]*.578, o1[0]*.486+o1[1]*.874, -o1[0]*.156+o1[1]*.988) > .95 or b['id'] == 11766 and o1[0] < -.9 and mid[0] < -515 or b['id'] == 234250234 and o1[1] > .9 or b['id'] == 12942 and o1[0] < -.8 and mid[0] < 95 and mid[1] > 320 or b['id'] == 3360096 and o1[1] > -.8 or b['id'] == 11898 and (o1[0] < -.6 or o1[1] > .6) or b['id'] == 3508792 and (o1[0] < -.8 or o1[1] < -.7) or b['id'] == 24322704 and (abs(o1[0]) > .6 or o1[1] > .6) or b['id'] == 3333854 and mid[0] < 283 and (o1[0]*-.806+o1[1]*.592 > .95 or o1[0]*-.578+o1[1]*-.817 > .95) or b['id'] == 3361228 and max(o1[0]*.622-o1[1]*.782, -o1[0]*.69-o1[1]*.724, -o1[0]*.598+o1[1]*.802) > .95: done.append((a1, a1+d1*L1)); continue      # a modelled front
            if not free(i, mid+o1*1.) or not (is_main or spec and L1 > 4 or any(math.dist(mid, f[1]+f[2]*f[0]/2) < 8 for f in FRONT[i])): continue
            w1 = w if is_main else wall(i, a1, d1, o1, L1); W = (port[1]/2 if port else 2.6); W = min(W, L/2-.5); r = dress(i, w1, is_main and spec is not None, (uc-W, uc+W) if is_main else None); done.append((a1, a1+d1*L1))
            if is_main: gh, hh, tr = r
        ds = shapely.union_all([LineString(q).buffer(.6) for q in done])
        for k in range(m):
            if ds.contains(LineString([cc[k], cc[(k+1) % m]])): b['e'][0][k] = 2
    else: gh, tr = min(4.0, w.hh*.42), STONE; w.hh = b['y']+b['h']-w.y
    if b['id'] in MODELLED:      # the front is modelled in Blender; what stands out of the wall is solid
        if b['id'] == 11844: b['rh'] = 2.0      # a low roof behind the balustrade
        if b['id'] == 259000755: b['e'] = [[2]*len(e) for e in b['e']]      # no shop windows before the hall's front
        stem, stops = MODELLED[b['id']]; import landmarks
        if not landmarks.skinned(stem, (0, b['y'], 0), (1., 0.), OUT):      # else its photographs are laid on it (tools/hybrid)
            m = np.load(Path(__file__).parent/f'models/{stem}.npz')
            for t, c in zip(m['v'][m['f']], m['c']/255): tri(*[(float(p[0]), float(p[1])+b['y'], float(p[2])) for p in t], tuple(c))
        for q in stops: solid(q)
        made['porticoes'] += 1; return
    if port and L >= port[1]*.8: portico(i, w, uc, port[0], min(port[1], L-1), port[2], port[3], name, col=(.84, .73, .52) if 'gold' in extra else PALE); made['porticoes'] += 1
    elif L > 8:
        if not full: SPAN.append((*w.at(uc-3.4, 0, 0)[::2], *w.at(uc+3.4, 0, 0)[::2], 0.)); solid([w.at(a, 0, z)[::2] for a, z in ((uc-3.3, .1), (uc+3.3, .1), (uc+3.3, 1.5), (uc-3.3, 1.5))])
        portal(w, uc, gh, tr, name[:44], state, state and w.hh > 11); made['portals'] += 1
    if port and state: w.flag(uc-port[1]/2-3, 6, 'hu'); w.flag(uc+port[1]/2+3, 6, 'eu')
    top = b['y']+b['h']; back = lambda u, z: w.at(u, 0, z)[::2]
    if 'towers' in extra:
        for u in (5.5, L-5.5): x, z = back(u, -5.); beam((x, top-1, z), (x, top+5, z), 9, 9, PALE, (d[0], 0, d[1])); lathe(x, z, top+5, [(5.4, 0), (5.4, .6), (3.4, .6), (3.4, 6.), (4.6, 6.), (4.6, 6.6)], PALE, 16); [lathe(x+4.1*math.cos(t), z+4.1*math.sin(t), top+5.6, [(.42, 0), (.34, 5.4)], PALE, 8) for t in np.arange(10)*math.pi/5]; ball(x, z, top+11.6, 4.0, 3.6, COPPER, 16); cross_ = lathe(x, z, top+15.2, [(.4, 0), (.05, 3)], GOLD, 6)
    if 'quadriga' in extra:
        x, z = back(uc, 2.); y = top+2+port[1]*.155; beam((x, y-2.5, z), (x, y, z), 7, 5, PALE, (d[0], 0, d[1])); BZ = (.26, .33, .27)
        for k in (-2.1, -.7, .7, 2.1): q = np.array([x, z])+d*k+o*1.6; f = lambda a_, h: (q[0]+o[0]*a_, y+h, q[1]+o[1]*a_); beam(f(-1, 1.5), f(.8, 1.7), .6, .75, BZ); beam(f(.7, 1.8), f(1.3, 2.8), .35, .5, BZ); beam(f(1.2, 2.8), f(1.8, 2.5), .28, .35, BZ); [beam(f(a_, 0), f(a_*.9, 1.4), .18, .2, BZ) for a_ in (-.9, .7, 1.1)]
        q = np.array([x, z])-o*1.2; beam((q[0], y, q[1]), (q[0], y+1.2, q[1]), 1.6, 1.8, BZ, (d[0], 0, d[1])); figure(q[0], q[1], y+1., 3., BZ)
    if 'bigdome' in extra: b['rc'] = [.27, .47, .30]; x, z = back(uc, -11.); dome(x, z, top-1, 7.5, (.24, .46, .28), 7.); [dome(*back(uc+k, -4.), top, 2.4, (.24, .46, .28), 3.) for k in (-13, 13)]
    elif 'dome' in extra: x, z = back(uc, -10.); dome(x, z, top-.5, 6., COPPER, 4.)
PORCHES = {243687958: ('alkotmany', []), 3508430: ('fonciere', []), 4238044: ('saxlehner', []), 3361229: ('primas', []), 20144871: ('madach', []), 165810: ('lukacs', [])}     # only an entrance or pavilion modelled in Blender: the house stays the city's
NEWER = {}      # fronts/<id>.json: put in by front.py without a build, and here in a full one
for i in range(len(rec)):
    f = Path(__file__).parent/f"fronts/{rec[i]['id']}.json"
    if f.exists() and rec[i]['a'] == max(q['a'] for q in rec if q['id'] == rec[i]['id']):
        q = json.loads(f.read_text()); note(i); rec[i]['e'] = [list(e) for e in rec[i]['e']]; NEWER[rec[i]['id']] = PORCHES[rec[i]['id']] = (q['model'], [])
        for k in q['edges']: rec[i]['e'][0][k] = 2
        if 'h' in q: raise_to(i, q['h'])
for i in range(len(rec)):
    if rec[i]['id'] == 3508430: note(i); rec[i]['c'] = [.66, .61, .55]     # Fonciere palace: grey stone
for i in range(len(rec)):
    if rec[i]['id'] == 4238044: note(i); rec[i]['e'] = [list(e) for e in rec[i]['e']]; rec[i]['e'][0][1] = 2     # Saxlehner palace: the Blender front covers this wall
    if rec[i]['id'] == 3361229: note(i); rec[i]['e'] = [list(e) for e in rec[i]['e']]; rec[i]['e'][0][1] = rec[i]['e'][0][3] = 2     # Primate's palace: Úri utca
    if rec[i]['id'] == 20144871: note(i); rec[i]['e'] = [list(e) for e in rec[i]['e']]; rec[i]['e'][0][0] = 2     # Madách Theatre: the körút front
    if rec[i]['id'] == 165810: note(i); rec[i]['e'] = [list(e) for e in rec[i]['e']]; rec[i]['e'][0][3] = 2     # Lukács Baths: the garden front
for i in range(len(rec)):
    b = rec[i]
    if b['id'] in PORCHES and b['a'] == max(q['a'] for q in rec if q['id'] == b['id']):
        m = np.load(Path(__file__).parent/f'models/{PORCHES[b["id"]][0]}.npz'); v = m['v']; y = level(float(v[:, 0].mean()), float(v[:, 2].mean()))      # once: every m[...] unpacks the file again
        for t, c in zip(v[m['f']], m['c']/255): tri(*[(float(p[0]), float(p[1])+y, float(p[2])) for p in t], tuple(c))
        for q in PORCHES[b['id']][1]: solid(q)
SHELLS = {(1316931872, 1316931873, 1316931874): ('sohaz', 10.0),      # whole houses from Blender over their mapped parts, which stay as a blank core this high
          (1553474218, 1553474219, 1553474220, 1553474221, 1553474222): ('kocsiszin', 5.5),
          (24711190,): ('egyetemi', 12.0),
          (26829510,): ('erkel', 10.0),
          (130102072,): ('lehel', 11.0),
          (215135898,): ('havas', 11.0),
          (223530623,): ('temple', 12.7),
          (25419754,): ('magyar', 22.0)}
for ids, (stem, core) in SHELLS.items():
    parts = [i for i in range(len(rec)) if rec[i]['id'] in ids]
    if {rec[i]['id'] for i in parts} != set(ids): continue          # one id may come in several pieces
    for i in parts: note(i); b = rec[i]; b['e'] = [[2]*len(e) for e in b['e']]; b['h'], b['rh'], b['shape'] = core, 0., 'flat'
    m = np.load(Path(__file__).parent/f'models/{stem}.npz'); y = level(float(m['v'][:, 0].mean()), float(m['v'][:, 2].mean()))
    for t, c in zip(m['v'][m['f']], m['c']/255): tri(*[(float(p[0]), float(p[1])+y, float(p[2])) for p in t], tuple(c))
for i in range(len(rec)):
    b = rec[i]; t = tags.get(b['id'], {})
    if any(b['id'] in k for k in SHELLS) or b['id'] in (4238044, 3361229, 20144871, 165810) or b['id'] in NEWER: continue
    if b['part'] or b.get('big') or b['m'] or b['a'] < 30 or CORE and b['id'] in citypark.PLAIN | budavar.PLAIN | hegyvidek.PLAIN | gellert.PLAIN | innercity.PLAIN | boulevard.PLAIN | jewish.PLAIN | island.PLAIN | pest.PLAIN or b["id"] in rozsadomb.PLAIN | obuda.PLAIN | kobanya.PLAIN | wekerle.PLAIN | southpest.PLAIN | ujpest.PLAIN | airport.PLAIN | eastpest.PLAIN | memento.PLAIN | southbuda.PLAIN | outerpest.PLAIN | northpest.PLAIN | ujbuda.PLAIN | newfronts.PLAIN | arenas.MUPAS: continue
    if b['id'] in GRAND or b['t'] in ('church', 'chapel', 'cathedral', 'synagogue', 'government', 'public', 'museum', 'civic', 'university', 'theatre', 'palace', 'courthouse') or t.get('amenity') in ('place_of_worship', 'townhall', 'courthouse', 'theatre', 'police', 'library', 'embassy') or t.get('office') in ('government', 'diplomatic') or (b['n'] and PUB.search(b['n'])): FRONT[i] = fronts(i)
seen = set()
for i in list(FRONT):
    b = rec[i]; t = tags.get(b['id'], {}); worship = t.get('amenity') == 'place_of_worship' or b['t'] in ('church', 'chapel', 'cathedral', 'synagogue'); name = b['n']
    if b['id'] in GRAND:
        if b['a'] == max(q['a'] for q in rec if q['id'] == b['id']): public(i, GRAND[b['id']])
    elif t.get('religion') == 'jewish' or b['t'] == 'synagogue': synagogue(i)
    elif worship and (b['t'] in ('church', 'chapel', 'cathedral') or re.search('templom|kápolna|bazilika', name, re.I)) and not re.search('romja|kolostor', name): church(i)
    elif name and name not in seen and not worship and (b['t'] not in ('apartments', 'residential', 'house', 'detached', 'hotel', 'kindergarten') or STATE.search(name) and b['t'] == 'residential') and b['s'] in (1, 5) and (b['yr'] or 0) < 1935 and 7 < b['h'] < 34 and b['a'] > 300 and FRONT[i] and not re.search('^.{0,3} ?épület|^\\d|autó|raktár|garázs|porta', name, re.I) and ground(*G[i].centroid.coords[0]) < 110: seen.add(name); public(i)
for i, b in enumerate(rec):      # the MOM cultural centre is mapped as two parts; mom.py models both
    if b['id'] in (1504148285, 517367470):
        b['e'] = [[2]*len(e) for e in b['e']]; b['f'] = 1; b['c'] = [.82, .77, .64] if b['id'] == 1504148285 else [.46, .41, .36]; b['rc'] = [.36, .35, .34]
    if b['id'] == 1504148285:
        m = np.load(Path(__file__).parent/'models/mom.npz')
        for q, c in zip(m['v'][m['f']], m['c']/255): tri(*[(float(p[0]), float(p[1])+b['y'], float(p[2])) for p in q], tuple(c))
# ---------------------------------------------------------------- statues
KN = [m+k for m in ('st_', 'sts_') for k in ('stand', 'orator', 'rider', 'seat', 'bust', 'eagle', 'animal')]; names.extend(k for k in KN if k not in names); old_st = [names.index('statue')]+[names.index(k) for k in KN]
F = [e for e in json.load(open(SRC/'f.json'))['elements'] if 'lat' in e and (e['tags'].get('historic') in ('memorial', 'monument') or e['tags'].get('memorial') or e['tags'].get('artwork_type') or e['tags'].get('tourism') == 'artwork')]; FT = STRtree([Point(*proj(e['lat'], e['lon'])) for e in F]); kinds = Counter()
SEAT = re.compile('Liszt|Vörösmarty|Arany János|József Attila|Jókai|Széchenyi Ferenc|Bartók|Kodály|Ülő|Anonymus|Podmaniczky|Szentágothai|Washington|Kiskirály|Karinthy|Márai', re.I)
if CORE: import castle; RAMP = castle.plateau(SRC, proj).exterior
else: RAMP = LineString([(0, 9e6), (1, 9e6)])
for j in np.flatnonzero(np.isin(inst[:, 0], old_st)):
    x, z = inst[j, [1, 3]].astype(float); k = FT.query_nearest(Point(x, z), max_distance=9.5, all_matches=False); t = F[k[0]]['tags'] if len(k) else {}; n = t.get('name', ''); mat = t.get('material', '')
    kind = 'rider' if t.get('statue') == 'equestrian' or re.search('lovas|huszár', n, re.I) else 'eagle' if 'Turul' in n else 'animal' if t.get('statue') == 'animal' else 'bust' if t.get('memorial') == 'bust' or 'bust' in t.get('artwork_type', '') else 'seat' if SEAT.search(n) else ('orator' if (hash_ := int(abs(x)*13+abs(z)*7)) % 3 == 0 else 'stand')
    tight = lambda q: near(drive_t, x, z, q) or near(build_t, x, z, q) or near(walks, x, z, q)
    if kind in ('rider', 'eagle', 'seat') and tight({'rider': 1.8, 'eagle': 1.05, 'seat': 1.3}[kind]): kind = 'stand'
    if kind in ('stand', 'orator') and tight(.93): kind = 'bust'
    wd = RAMP.distance(Point(x, z)); need = 3.0 if kind == 'rider' else 1.9
    if wd < need: q = RAMP.interpolate(RAMP.project(Point(x, z))); v = np.array([x-q.x, z-q.y])/max(wd, 1e-3); x, z = np.array([x, z])+v*(need-wd); inst[j, [1, 3]] = x, z      # clear of the rampart
    inst[j, 2] = level(x, z)
    stone = ('stone' in mat or 'marble' in mat) and 'bronze' not in mat; inst[j, 0] = names.index(('sts_' if stone else 'st_')+kind); inst[j, 6] = 1.; kinds[kind] += 1
    if n:      # the name on the front of the plinth
        yaw = float(inst[j, 4]); o = np.array([math.sin(yaw), math.cos(yaw)]); d = np.array([o[1], -o[0]]); z0, wd, v = {'rider': (1.715, 1.5, 1.3), 'bust': (.262, .44, 1.0), 'animal': (.812, .7, .4), 'eagle': (.612, 1.0, 1.3), 'seat': (.912, 1.3, .7)}.get(kind, (.54, .96, 1.1)); q = Wall(np.array([x, z])-d*wd/2, d, o, wd, float(inst[j, 2])); q.text(n[:30], wd/2, v, wd, wd*48/256, z0, 1)
# ---------------------------------------------------------------- places made by hand
LATE = []
if CORE:
    import castle; castle.build(globals()); LANES = json.loads((OUT/'byways.json').read_text()); roads += LANES      # for the hills: service roads and stairs, their ground keeps still under these
    import kissvab; kissvab.build(globals())
    import sashegy; sashegy.build(globals())
    import svabhegy; svabhegy.build(globals()); del roads[len(roads)-len(LANES):]      # szechenyi.py saves the list of roads
    import szechenyi; szechenyi.build(globals())
    roads += LANES; import orom; orom.build(globals()); del roads[len(roads)-len(LANES):]
    import villas; villas.build(globals())
# ---------------------------------------------------------------- save
for i, w in WAS.items(): rec[i]['was'] = w
def clear_of(path, cols, u):
    a = np.fromfile(OUT/path, np.float32).reshape(-1, cols); bad = np.unique(STRtree(shapely.points(a[:, u].astype(float))).query(BU, predicate='intersects')[1]); a = np.delete(a, bad, 0); a.tofile(OUT/path); return len(bad)
BU = np.array([Polygon(p).buffer(.8) for p in BLOCK], object); n1, n2 = clear_of('trees.bin', 4, [0, 2]), clear_of('shrubs.bin', 4, [0, 2]); fixed = np.isin(inst[:, 0], list(ROOFK.values())); keep[[j for j in np.unique(IT.query(BU, predicate='intersects')[1]) if not fixed[j] and j not in LATE]] = False
np.asarray(inst[keep], np.float32).tofile(OUT/'inst.bin'); json.dump(names, open(OUT/'inst_kinds.json', 'w')); RV.astype(np.float32).tofile(OUT/'roof_v.bin'); json.dump(rec, open(OUT/'buildings.json', 'w')); (OUT/'blocked.json').write_text(json.dumps(BLOCK))
tr = json.load(open(OUT/'traffic.json')); wl = [LineString(np.reshape(w['p'], (-1, 3))[:, [0, 2]]) for w in tr['walks']]; cut = set(STRtree(wl).query(np.array([Polygon(p) for p in BLOCK], object), predicate='intersects')[1].tolist()); tr['walks'] = [w for k, w in enumerate(tr['walks']) if k not in cut]; json.dump(tr, open(OUT/'traffic.json', 'w'), separators=(',', ':'))
for n, v, c in (('monuments', VV, CC), ('monfine', FV, FC)): meshio.save_mesh(OUT, n, v, c)
np.asarray(SPAN, np.float32).tofile(OUT/'monument_spans.bin'); streets.pack(OUT, 'names', NV, NA); AT.save(OUT/'names.png')
print('monuments', dict(made), 'tris', len(VV)//3, 'fine', len(FV)//3, 'statues', dict(kinds), 'names', [len(c) for c in CELL_], '\nremoved: trees', n1, 'shrubs', n2, 'objects', int((~keep).sum()), 'walks', len(cut))
