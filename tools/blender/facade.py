"""The kit for street fronts: makes the whole front from measures (tools/blender/measures/NAME.json), so that a building's own script only adds what is special to it.
  from facade import House;  h = House('NAME', ID);  h.build();  ... extras with h.front['3'] ...;  h.save()
measures.json as in overlay.py (height, edges, rows, bands), and for looks, all optional; put in "style" or, for one row, in the row itself:
 style: wall, trim, frame, door, base: colours [r,g,b] 0..1
        zones: [{"from": 0, "to": 4.6, "color": [..], "courses": .5, "block": 1.4}]   other colour, or stone courses (height of a course, length of a block; 0 = lines right through)
 row:   surround: width of the frame round the opening (.18; 0 = none) | crown: none, straight, triangle, segment, arch, or a list, one for each opening | apron: none, panel, balusters | sill_out .2 | key: true (keystone)
        pilasters: true (a thin pilaster at both sides of each opening) | blocks: true or a colour (the frame made of cut stones, long and short by turns; surround = their length, .3 to .6) | bars: [upright, level] glazing bars (1, 1) | deep: how far the glass lies back (.18) | blind: true (no glass, wall colour)
        kind door: two leaves with panels, a light above 3 m | kind arch: big shop arch | kind niche: blind and deep
 band:  out (.15), dentils: spacing or 0, brackets: spacing or 0, color, "u": [from, to] if not the whole front
 front: parts: [{"u0","u1","out"}] pieces that stand forward | balconies: [{"u0","u1","h","out","rail": "stone|iron","height": 1.0,"consoles": true}] | columns: [{"u","from","to","r","half": true|false,"flat": true for a pilaster}]
        quoins: [{"from","to","step": .5,"w": .7,"color", "at": u or left out = both ends}]   corner stones | discs: [{"u": [..],"h","r"}]   medallions
        style: colours and zones for this one wall only
        hoods: [{"u": [..],"w","from","to","foot","kind": "round|ogee","th","out"}]   one big moulding over a group of arches (from = where it springs, foot = lower end of its legs)
        swags: [{"u": [..],"w": 1.2,"h","drop": .35,"color"}]   garlands
        parapet: {"from","to","kind": "balustrade|solid"} | gables: [{"u0","u1","from","to","kind": "triangle|segment|wave"}]
A front with "like" takes everything from the other, fitted to its length; short pieces between two fronts (cut corners) are added by themselves."""
import json, math, random, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import numpy as np
from stone import GLASS, box, jit, lathe, quad, save
from classical import wall
HERE = Path(__file__).resolve().parent; ROOT = HERE.parents[1]; F = .25
mix = lambda c, k: tuple(min(1, x*k) for x in c)


class Front:
    """one wall; u metres from its left end seen from the street, h above ground, e out of the wall. ext: how far past each end the wall goes to meet the next one"""
    def __init__(s, A, B, n, m, style, turn):
        s.w = wall(A, B, n, F); s.L = s.w.L
        for p in m.get('parts', []): p['u0'], p['u1'] = (-9. if p['u0'] < .3 else p['u0']), (s.L+9. if p['u1'] > s.L-.3 else p['u1'])
        s.m, s.style, s.turn = m, style, turn; s.d, s.o = s.w.d, s.w.o; s.O = (s.o[0], 0, s.o[1])
    def __call__(s, u, h, e=0.): return s.w(u, h, e)
    def out(s, u):
        return next((p['out'] for p in s.m.get('parts', []) if p['u0'] <= u <= p['u1']), 0.)
    def ends(s, e):      # the wall's ends in a plane e out: mitred at corners, straight at neighbours
        t = [math.tan(a/2)*(F+e) if a else 0. for a in s.turn]; return -t[0], s.L+t[1]
    def rect(s, u0, u1, h0, h1, col, e=0.):
        if u1-u0 > 1e-3 and h1-h0 > 1e-3: s.w.rect(u0, u1, h0, h1, col, e)
    def bar(s, u0, u1, h0, h1, col, e1, e0=0., caps=True):
        """a block between the planes e0 and e1"""
        if u1-u0 < 1e-3 or h1-h0 < 1e-3: return
        s.rect(u0, u1, h0, h1, col, e1)
        for h, g in ((h0, -1), (h1, 1)): quad(s(u0, h, e0), s(u1, h, e0), s(u1, h, e1), s(u0, h, e1), col, (0, g, 0))
        if caps:
            for u, g in ((u0, -1), (u1, 1)): quad(s(u, h0, e0), s(u, h0, e1), s(u, h1, e1), s(u, h1, e0), col, (g*s.d[0], 0, g*s.d[1]))
    def cut(s, u0, u1):      # u0..u1 broken where parts stand forward
        c = sorted({u0, u1} | {q for p in s.m.get('parts', []) for q in (p['u0'], p['u1']) if u0 < q < u1}); return [(a, b, s.out((a+b)/2)) for a, b in zip(c, c[1:])]
    def band(s, h0, h1, out, col, u=None, dentils=0, brackets=0):
        a, b = u or s.ends(0.); full = u is None
        for x, y, e in s.cut(a, b):
            l, r = s.ends(e+out); l = l if full and x == a else x; r = r if full and y == b else y; s.rect(l, r, h0, h1, col, e+out)
            for h, g in ((h0, -1), (h1, 1)): quad(s(x, h, e-.02), s(y, h, e-.02), s(r, h, e+out), s(l, h, e+out), col, (0, g, 0))
            for q, z, g in ((l, x, -1), (r, y, 1)): quad(s(z, h0, e-.02), s(q, h0, e+out), s(q, h1, e+out), s(z, h1, e-.02), col, (g*s.d[0], 0, g*s.d[1]))
            for step, wd, dp, hh in ((dentils, .45, .55, .22), (brackets, .3, .85, .5)):
                if step:
                    n = max(1, round((y-x)/step)); st = (y-x)/n
                    for i in range(n): m = x+(i+.5)*st; s.bar(m-st*wd/2, m+st*wd/2, h0-hh, h0, col, e+out*dp, e)

    def head(s, r, u):
        """points of the opening's upper edge from left to right (u, h) and the height where it springs"""
        a, t, k = r['w']/2, r['top'], r.get('head', 'straight')
        if k == 'round': sp = max(t-a, r['sill']+.1); f = lambda x: sp+(t-sp)*math.sqrt(max(0, 1-x*x))
        elif k == 'segment': sp = t-.3*a; f = lambda x: sp+(t-sp)*(1-x*x)
        elif k == 'pointed': sp = max(t-1.5*a, r['sill']+.1); f = lambda x: sp+(t-sp)*math.sqrt(max(0, 1-abs(x)**1.6))
        else: return [(u-a, t), (u+a, t)], t
        n = 10; X = [-math.cos(math.pi*i/n) for i in range(n+1)]; return [(u+a*x, f(x)) for x in X], sp

    def opening(s, r, i):
        S = s.style; u, a, h0, t = r['u'][i], r['w']/2, r['sill'], r['top']; e = s.out(u); kind = r.get('kind', 'window'); deep = min(r.get('deep', .3 if kind == 'niche' else .18), F+e-.03); g = e-deep
        P, sp = s.head(r, u); trim = r.get('trim', S['trim']); frame = r.get('frame', S['frame']); th = r.get('surround', .18); wall_ = s.colour((h0+t)/2); blind = r.get('blind', kind == 'niche')
        for p, q in zip(P, P[1:]):
            if P[0][1] < t or len(P) > 2: quad(s(*p, e), s(*q, e), s(q[0], t, e), s(p[0], t, e), wall_, s.O)      # the wall beside the arch
            quad(s(*p, e), s(*q, e), s(*q, g), s(*p, g), trim, (0, -1, 0)); quad(s(p[0], sp, g), s(q[0], sp, g), s(*q, g), s(*p, g), mix(wall_, .8) if blind else GLASS, s.O)
        for x, k in ((u-a, 1), (u+a, -1)): quad(s(x, h0, e), s(x, h0, g), s(x, sp, g), s(x, sp, e), trim, (k*s.d[0], 0, k*s.d[1]))
        quad(s(u-a, h0, e), s(u+a, h0, e), s(u+a, h0, g), s(u-a, h0, g), trim, (0, 1, 0)); s.rect(u-a, u+a, h0, sp, mix(wall_, .8) if blind else GLASS, g)
        if kind == 'door':
            top = min(h0+max(2.3, (sp-h0)*.8), sp); D = r.get('door', S['door']); s.bar(u-a, u+a, top, top+.12, D, g+.1, g)
            for k in (-1, 1):
                x0, x1 = sorted((u+k*.02, u+k*a)); s.bar(x0, x1, h0, top, jit(D), g+.06, g); m = (x1-x0)*.16
                for y0, y1 in ((.1, .32), (.38, .66), (.72, .93)): s.bar(x0+m, x1-m, h0+(top-h0)*y0, h0+(top-h0)*y1, mix(D, 1.35), g+.1, g+.06)
        elif not blind:
            nu, nh = r.get('bars', (1, 1) if r['w'] < 2.2 else (3, 1)); b = .035; T = np.interp
            for k in (-1, 1): s.bar(*sorted((u+k*a, u+k*(a-.08))), h0, sp, frame, g+.07, g)
            s.bar(u-a, u+a, h0, h0+.09, frame, g+.07, g); X, Y = zip(*P)
            for j in range(nu): x = u-a+2*a*(j+1)/(nu+1); s.bar(x-b, x+b, h0, float(T(x, X, Y))-.02, frame, g+.06, g)
            for j in range(nh): y = h0+(sp-h0)*(.68 if nh == 1 and P[0][1] == t else (j+1)/nh if len(P) > 2 else (j+1)/(nh+1)); s.bar(u-a, u+a, y-b, y+b, frame, g+.065, g)
        if th and r.get('blocks'):
            near = min([abs(x-u) for x in r['u'] if x != u]+[99]); th = min(th, (near-r['w'])/3.05)      # neighbours close by: shorter stones
            c = r['blocks'] if isinstance(r['blocks'], (list, tuple)) else trim; n = max(2, round((sp-h0)/.42)); st = (sp-h0)/n
            for j in range(n):
                q = th*(1.5 if j % 2 else 1.)
                for k in (-1, 1): s.bar(*sorted((u+k*a, u+k*(a+q))), h0+j*st+.02, h0+(j+1)*st-.02, jit(c, .04), e+.1, e)
            if len(P) > 2:
                n = max(5, round(math.pi*a/.42)) | 1; X, Yy = zip(*P); at = lambda t_, d_, z_: (lambda x_: s(x_+(x_-u)/a*d_, float(np.interp(x_, X, Yy))+d_*math.sin(t_), z_))(u-a*math.cos(t_))
                for j in range(n):
                    t0, t1 = math.pi*j/n+.012, math.pi*(j+1)/n-.012; q = th*(1.9 if j == n//2 else 1.45 if j % 2 else 1.); k = jit(c, .04); z = e+(.16 if j == n//2 else .1); quad(at(t0, 0, z), at(t1, 0, z), at(t1, q, z), at(t0, q, z), k, s.O); quad(at(t0, q, e), at(t1, q, e), at(t1, q, z), at(t0, q, z), k, (0, 1, 0))
                    for t_, g_ in ((t0, -1), (t1, 1)): quad(at(t_, 0, e), at(t_, q, e), at(t_, q, z), at(t_, 0, z), k, (g_*s.d[0], 0, g_*s.d[1]))
            else: s.bar(u-a-th, u+a+th, t+.02, t+.4, c, e+.1, e); s.bar(u-.16, u+.16, t, t+.48, c, e+.16, e)
        elif th:
            z = e+.09; far = lambda p: (u+(p[0]-u)*(a+th)/a, p[1]+th*max(.0, (p[1]-sp)/max(t-sp, .01)) if len(P) > 2 else p[1]+th)
            for k in (-1, 1): s.bar(*sorted((u+k*a, u+k*(a+th))), h0, sp, trim, z, e)
            for p, q in zip(P, P[1:]):
                fp, fq = far(p), far(q); c = jit(trim, .015); quad(s(*p, z), s(*q, z), s(*fq, z), s(*fp, z), c, s.O); quad(s(*fp, e), s(*fq, e), s(*fq, z), s(*fp, z), c, (0, 1, 0)); quad(s(*p, e), s(*q, e), s(*q, z), s(*p, z), c, (0, -1, 0))
            if r.get('key', len(P) > 2): s.bar(u-.13, u+.13, t-.06, t+th+.1, trim, e+.16, e)
        w = a+th; top = t+th
        if kind not in ('door',) and h0 > .3 and r.get('sill_out', .2): s.bar(u-w-.08, u+w+.08, h0-.14, h0, trim, e+r.get('sill_out', .2), e)
        if r.get('pilasters'):
            for k in (-1, 1): x = u+k*(w+.13); s.bar(x-.13, x+.13, h0-.14, top, trim, e+.14, e); s.bar(x-.17, x+.17, top-.22, top, trim, e+.19, e)
            w += .28
        c = r.get('crown', 'none'); c = c[i % len(c)] if isinstance(c, list) else c
        if c != 'none':
            y = top+.12; s.bar(u-w-.02, u+w+.02, top, y, trim, e+.12, e); s.bar(u-w-.14, u+w+.14, y, y+.14, trim, e+.32, e); y += .14; H = {'triangle': .42, 'segment': .36, 'arch': .8}.get(c, 0)*min(w, 1.3); W = w+.14
            if H:
                n = 2 if c == 'triangle' else 10; f = (lambda x: 1-abs(x)) if c == 'triangle' else (lambda x: math.sqrt(max(0, 1-x*x))) if c == 'arch' else (lambda x: 1-x*x); X = [-1+2*j/n for j in range(n+1)]
                for x0, x1 in zip(X, X[1:]):
                    p = lambda x, k, z: s(u+W*x*(1 if k else .86), y+(f(x)*(H+.12)+.02 if k else f(x)*H*.86), z); quad(s(u+W*x0, y, e+.1), s(u+W*x1, y, e+.1), p(x1, 1, e+.1), p(x0, 1, e+.1), mix(trim, .94), s.O)
                    quad(p(x0, 0, e+.32), p(x1, 0, e+.32), p(x1, 1, e+.32), p(x0, 1, e+.32), trim, s.O); quad(p(x0, 1, e), p(x1, 1, e), p(x1, 1, e+.32), p(x0, 1, e+.32), trim, (0, 1, 0)); quad(p(x0, 0, e+.1), p(x1, 0, e+.1), p(x1, 0, e+.32), p(x0, 0, e+.32), trim, (0, -1, 0))
        q = r.get('apron', 'none'); y0 = h0-.14-r.get('apron_h', .7)
        if q == 'panel': s.bar(u-w, u+w, y0, h0-.14, trim, e+.07, e); s.bar(u-w+.15, u+w-.15, y0+.13, h0-.27, mix(wall_, 1.04), e+.11, e+.07)
        if q == 'balusters': s.rail(u-w, u+w, y0, .56, .1, trim)

    def rail(s, u0, u1, h, hh, e, col, e0=0.):
        """a balustrade: plinth, balusters, top rail; its middle e out"""
        b = s.out((u0+u1)/2)+e; s.bar(u0, u1, h, h+.13, col, b+.1, b-.1); s.bar(u0, u1, h+hh-.13, h+hh, col, b+.12, b-.12); n = max(1, round((u1-u0)/.34))
        for i in range(n):
            p = s(u0+(i+.5)*(u1-u0)/n, 0, b); lathe((p[0], p[2]), [(.05, h+.13), (.095, h+.13+(hh-.26)*.35), (.04, h+.13+(hh-.26)*.8), (.07, h+hh-.13)], 5, col, cap=False)

    def balcony(s, b):
        S = s.style; u0, u1, h, o, hh = b['u0'], b['u1'], b['h'], b.get('out', 1.), b.get('height', 1.); e = s.out((u0+u1)/2); c = S['trim']; s.bar(u0, u1, h-.22, h, c, e+o, e); s.bar(u0+.1, u1-.1, h-.36, h-.22, c, e+o-.12, e)
        if b.get('consoles', True):
            n = max(2, round((u1-u0)/1.6)+1)
            for i in range(n):
                u = u0+.3+(u1-u0-.6)*i/(n-1)
                for k, q in ((0, .8), (1, .55), (2, .3)): s.bar(u-.13, u+.13, h-.36-.24*(k+1), h-.36-.24*k, c, e+o*q, e)
        if b.get('rail', 'stone') == 'stone':
            s.rail(u0, u1, h, hh, o-.14, c)
            for u in (u0+.1, u1-.1): s.bar(u-.12, u+.12, h, h+hh, c, e+o-.02, e)
        else:
            I = (.08, .08, .08); s.bar(u0, u1, h+hh-.06, h+hh, I, e+o-.03, e+o-.09); s.bar(u0, u1, h+.08, h+.12, I, e+o-.04, e+o-.08); n = max(2, round((u1-u0)/.16))
            for i in range(n+1): u = u0+.02+(u1-u0-.04)*i/n; s.bar(u-.012, u+.012, h, h+hh-.06, I, e+o-.045, e+o-.075, caps=False)
            for u in (u0, u1-.04): s.bar(u, u+.04, h+hh-.06, h+hh, I, e+o-.05, e); s.bar(u, u+.04, h+.08, h+.12, I, e+o-.05, e)

    def column(s, c):
        u, h0, h1, r, t = c['u'], c['from'], c['to'], c.get('r', .3), c.get('color', s.style['trim']); e = s.out(u)
        if c.get('flat'): s.bar(u-r, u+r, h0, h1, t, e+.13, e); s.bar(u-r-.06, u+r+.06, h0, h0+.35, t, e+.19, e); s.bar(u-r-.06, u+r+.06, h1-.4, h1, t, e+.2, e); return
        p = s(u, 0, e+(.25*r if c.get('half', True) else 1.5*r)); lathe((p[0], p[2]), [(r*1.35, h0), (r*1.35, h0+.18), (r*1.05, h0+.32), (r, h0+.4), (r*.86, h1-.55), (r*.98, h1-.5), (r*1.35, h1-.14)], 12, t); box((p[0], p[2]), s.d, h1-.14, h1, r*2.9, r*2.9, t)

    def zone(s, h): return next((z for z in s.style.get('zones', []) if z['from'] <= h < z['to']), None)
    def colour(s, h): z = s.zone(h); return tuple(z.get('color', s.style['wall'])) if z else s.style['wall']

    def build(s, H):
        q = s.m.get('parapet', {}); H = q['from'] if q.get('kind') == 'balustrade' else H      # one sees the sky through a balustrade
        m, S = s.m, s.style; rows = m.get('rows', []); O = [(u-r['w']/2, u+r['w']/2, r['sill'], r['top'], r, i) for r in rows for i, u in enumerate(r['u'])]; a, b = s.ends(0.)
        hs = sorted({-1.5, H} | {round(q, 4) for o in O for q in o[2:4] if -1.5 < q < H} | {z['from'] for z in m.get('parts', []) if 0 < z.get('from', 0) < H} | {z[k] for z in S.get('zones', []) for k in ('from', 'to') if 0 < z[k] < H})
        def free(h0, h1, pad=0., u0=a, u1=b):      # what is left of the wall between the openings at this height
            g = [(u0, u1)]
            for x0, x1, y0, y1, *_ in O:
                if y0 < h1-1e-6 and y1 > h0+1e-6: g = [q for p0, p1 in g for q in ((p0, min(p1, x0-pad)), (max(p0, x1+pad), p1)) if q[1]-q[0] > 1e-3]
            return g
        for h0, h1 in zip(hs, hs[1:]):
            c = s.colour((h0+h1)/2) if h0 >= 0 else S.get('base', s.colour(.1))
            for x, y, e in s.cut(a, b):
                l, r = s.ends(e)
                own = next((tuple(z['color']) for z in m.get('parts', []) if 'color' in z and z['u0'] <= (x+y)/2 <= z['u1'] and h0 >= z.get('from', 0)-1e-6), c)      # a bay of another colour
                for p, q in free(h0, h1, 0., l if x == a else x, r if y == b else y): s.rect(p, q, h0, h1, own, e)
        for p in m.get('parts', []):      # the sides of what stands forward
            for u, g in ((p['u0'], -1), (p['u1'], 1)):
                if .05 < u < s.L-.05: quad(s(u, -1.5, 0), s(u, -1.5, p['out']), s(u, H, p['out']), s(u, H, 0), s.colour(H/2), (g*s.d[0], 0, g*s.d[1]))
        for u, t, g in ((0, s.turn[0], -1), (s.L, s.turn[1], 1)):
            if t: e = s.out(u); x = s.ends(e)[0 if g < 0 else 1]; quad(s(x, -1.5, -F), s(x, -1.5, e), s(x, H, e), s(x, H, -F), s.colour(H/2), (g*s.d[0], 0, g*s.d[1]))
            else: quad(s(u, -1.5, -F), s(u, -1.5, s.out(u)), s(u, H, s.out(u)), s(u, H, -F), s.colour(H/2), (g*s.d[0], 0, g*s.d[1]))
        quad(s(0, H, -F), s(s.L, H, -F), s(b, H, 0), s(a, H, 0), S['trim'], (0, 1, 0))
        for z in S.get('zones', []):
            if not z.get('courses'): continue
            n = max(1, round((z['to']-z['from'])/z['courses'])); st = (z['to']-z['from'])/n; c = tuple(z.get('color', S['wall'])); bl = z.get('block', 1.4)
            for k in range(n):
                y0, y1 = z['from']+k*st+.025, z['from']+(k+1)*st-.025
                for x, y, e in s.cut(0., s.L):
                    l, r = s.ends(e+.07); l, r = l if x == 0 else x, r if y == s.L else y
                    for p, q in free(y0, y1, .2, l, r):
                        if q-p < .12: continue
                        v = [p]
                        if bl:
                            j = math.ceil((p+.35-(k % 2)*bl/2)/bl)*bl+(k % 2)*bl/2
                            while j < q-.35: v.append(j); j += bl
                        v.append(q)
                        for i, (f, g) in enumerate(zip(v, v[1:])): s.bar(f+(.02 if i else 0), g-(.02 if i < len(v)-2 else 0), y0, y1, jit(c, .035), e+.07, e, caps=False)
        for x0, x1, y0, y1, r, i in O: s.opening(r, i)
        for q in m.get('bands', []): s.band(q['from'], q['to'], q.get('out', .15), tuple(q.get('color', S['trim'])), q.get('u'), q.get('dentils', 0), q.get('brackets', 0))
        for q in m.get('quoins', []):      # corner stones, long and short by turns
            for side in (0, 1) if q.get('at') is None else (0,):
                n = round((q['to']-q['from'])/q.get('step', .5)); st = (q['to']-q['from'])/n
                for j in range(n):
                    w = q.get('w', .7)*(1. if j % 2 else .62); x = q.get('at', 0. if side == 0 else s.L); e = s.out(min(max(x, .01), s.L-.01)); E = s.ends(e+.1)
                    if q.get('at') is None: x0, x1 = (E[0], w) if side == 0 else (s.L-w, E[1])
                    else: x0, x1 = x-w/2, x+w/2
                    s.bar(x0, x1, q['from']+j*st+.02, q['from']+(j+1)*st-.02, jit(tuple(q.get('color', S['trim'])), .04), e+.1, e)
        for q in m.get('discs', []):      # round stones or medallions
            for u in q['u']:
                e = s.out(u); r_ = q.get('r', .35); c = tuple(q.get('color', S['trim']))
                for rr, z in ((r_, .06), (r_*.7, .12)):
                    for j in range(12): t0, t1 = 2*math.pi*j/12, 2*math.pi*(j+1)/12; k = lambda t_, z_: s(u+rr*math.cos(t_), q['h']+rr*math.sin(t_), z_); quad(s(u, q['h'], e+z), k(t0, e+z), k(t1, e+z), k(t1, e+z), c, s.O); quad(k(t0, e), k(t1, e), k(t1, e+z), k(t0, e+z), c, (s.d[0]*math.cos(t0+.26), math.sin(t0+.26), s.d[1]*math.cos(t0+.26)))
        for q in m.get('hoods', []):      # one moulding over a group of arches: round, or ogee with a point and leaves on its back
            for u in q['u']:
                e = s.out(u); a_, y0, hh, th, z = q['w']/2, q['from'], q['to']-q['from'], q.get('th', .25), e+q.get('out', .2); c = tuple(q.get('color', S['trim'])); og = q.get('kind') == 'ogee'; N = 20
                def at(j, d_, z_):
                    x = -1+2*j/N; g = math.sqrt(max(0, 1-x*x)); y = g*.8+.2*max(0, 1-abs(x)/.3)**2 if og else g; k = (a_+d_)/a_; return s(u+x*a_*k, y0+y*(hh+d_)*(1 if d_ == 0 else 1+.04*og), z_)
                for j in range(N):
                    for d0, d1, zz in ((0, th*.55, z-.06), (th*.55, th, z)):
                        quad(at(j, d0, zz), at(j+1, d0, zz), at(j+1, d1, zz), at(j, d1, zz), c, s.O); quad(at(j, d1, e), at(j+1, d1, e), at(j+1, d1, zz), at(j, d1, zz), c, (0, 1, 0)); quad(at(j, d0, e), at(j+1, d0, e), at(j+1, d0, zz), at(j, d0, zz), c, (0, -1, 0))
                    if og and j % 2 and 2 < j < N-2: b = at(j, th, z-.09); box((b[0], b[2]), s.d, b[1]-.03, b[1]+.13, .13, .13, c)
                for x in (-1, 1): s.bar(u+x*(a_+th/2)-th/2, u+x*(a_+th/2)+th/2, q.get('foot', y0), y0, c, z, e)
                if og: b = at(N//2, th, z-.09); lathe((b[0], b[2]), [(.05, b[1]-.03), (.12, b[1]+.2), (.05, b[1]+.32), (.09, b[1]+.42), (0, b[1]+.62)], 6, c)
        for q in m.get('swags', []):      # garlands
            for u in q['u']:
                e = s.out(u); w, d_, c = q.get('w', 1.2)/2, q.get('drop', .35), tuple(q.get('color', S['trim'])); y = lambda x: q['h']-d_*(1-x*x)
                for j in range(8):
                    x0, x1 = -1+j/4, -1+(j+1)/4; t = lambda x: .06+.07*(1-x*x)
                    quad(s(u+w*x0, y(x0)-t(x0), e+.05), s(u+w*x1, y(x1)-t(x1), e+.05), s(u+w*x1, y(x1), e+.16), s(u+w*x0, y(x0), e+.16), c, s.O); quad(s(u+w*x0, y(x0), e+.16), s(u+w*x1, y(x1), e+.16), s(u+w*x1, y(x1)+t(x1), e+.03), s(u+w*x0, y(x0)+t(x0), e+.03), c, s.O)
                for k in (-1, 1): s.bar(u+k*w-.09, u+k*w+.09, q['h']-.3, q['h']+.12, c, e+.14, e)
        for q in m.get('columns', []): s.column(q)
        for q in m.get('balconies', []): s.balcony(q)
        q = m.get('parapet')
        if q:
            l, r = s.ends(-.1)
            if q.get('kind') == 'solid': s.bar(l, r, q['from'], q['to']-.15, s.colour(q['from']), 0., -F, caps=False); s.band(q['to']-.15, q['to'], .1, S['trim'])
            else:
                n = max(1, round(s.L/3.2))
                for i in range(n): s.rail(l+(r-l)*i/n+.2, l+(r-l)*(i+1)/n-.2, q['from'], q['to']-q['from'], -.12, S['trim'])
                for i in range(n+1): x = l+(r-l)*i/n; s.bar(max(l, x-.22), min(r, x+.22), q['from'], q['to']+.08, S['trim'], .02, -.26)
        for q in m.get('gables', []):
            u0, u1, h0, h1 = q['u0'], q['u1'], q['from'], q['to']; e = s.out((u0+u1)/2); k_ = q.get('kind', 'triangle'); n = 2 if k_ == 'triangle' else 24 if k_ == 'wave' else 12; f = (lambda x: 1-abs(x)) if n == 2 else (lambda x: float(np.interp(abs(x), (0, .15, .3, .45, .65, .85, 1), (1, .96, .8, .55, .4, .32, .2)))) if k_ == 'wave' else (lambda x: 1-x*x); X = [-1+2*j/n for j in range(n+1)]; c = S['trim']; p = lambda x, k, z: s((u0+u1)/2+(u1-u0)/2*x, h0+f(x)*(h1-h0)*k, z)
            for x0, x1 in zip(X, X[1:]):
                quad(p(x0, 0, e+.05), p(x1, 0, e+.05), p(x1, 1, e+.05), p(x0, 1, e+.05), s.colour(H-.1), s.O); quad(p(x1, 0, e-F), p(x0, 0, e-F), p(x0, 1, e-F), p(x1, 1, e-F), s.colour(H-.1), tuple(-v for v in s.O)); quad(p(x0, 1, e-F), p(x1, 1, e-F), p(x1, 1, e+.35), p(x0, 1, e+.35), c, (0, 1, 0)); quad(p(x0, .84, e+.35), p(x1, .84, e+.35), p(x1, 1, e+.35), p(x0, 1, e+.35), c, s.O); quad(p(x0, .84, e+.05), p(x1, .84, e+.05), p(x1, .84, e+.35), p(x0, .84, e+.35), c, (0, -1, 0))


def fit(m, L0, L):
    """the measures of one front, fitted to another length: the same rhythm, more or fewer axes"""
    k = L/L0; r = json.loads(json.dumps(m)); r.pop('like', None); r.pop('image', None); same = abs(k-1) < .18
    for q in r['rows']:
        u = q['u']; n = len(u); w = max(1, round(n*k)); q['guessed'] = []
        if same or n == 0: q['u'] = [x*k for x in u]
        elif n == 1: q['u'] = [u[0]*k] if q.get('kind') == 'door' or k > .5 else []
        else: a, b = min(u[0], L/(2*w)), min(L0-u[-1], L/(2*w)); q['u'] = [L/2] if w == 1 else list(np.linspace(a, L-b, w))
    doors = [(x, q['w'], q['sill'], q['top']) for q in r['rows'] if q.get('kind') == 'door' for x in q['u']] if L > 6 else []
    for q in r['rows']:
        if q.get('kind') == 'door': q['u'] = q['u'] if doors else []
        else: q['u'] = [x for x in q['u'] if all(abs(x-d) > (q['w']+w)/2+.4 or q['sill'] >= t or q['top'] <= b for d, w, b, t in doors if (d, w, b, t) not in [(y, q['w'], q['sill'], q['top']) for y in q['u']])]
        q['u'] = [x for x in q['u'] if x-q['w']/2 > .1 and x+q['w']/2 < L-.1]
    for key in ('parts', 'columns', 'balconies', 'gables', 'discs', 'hoods', 'swags'):
        if not same: r.pop(key, None); continue
        for q in r.get(key, []):
            for z in ('u', 'u0', 'u1'):
                if z in q: q[z] = [x*k for x in q[z]] if isinstance(q[z], list) else q[z]*k
    for q in r.get('bands', []):
        if 'u' in q: q['u'] = [x*k for x in q['u']]
    return r


class House:
    def __init__(s, name, id_, measures=None):
        random.seed(id_); s.name = name; s.m = json.loads(Path(measures or HERE/f'measures/{name}.json').read_text()); b = max((b for b in json.load(open(ROOT/'data/buildings.json')) if b['id'] == id_), key=lambda b: b['a']); P = np.reshape(b['r'][0], (-1, 2)).astype(float); N = len(P); s.H = s.m['height']
        st = {k: tuple(v) if k != 'zones' else v for k, v in s.m.get('style', {}).items() if isinstance(v, (list, tuple))}; s.style = dict(dict(wall=(.76, .71, .61), trim=(.84, .81, .73), frame=(.80, .79, .75), door=(.20, .13, .08)), **st); E = s.m['edges']; ln = lambda k: float(np.hypot(*(P[(k+1) % N]-P[k])))
        sg = np.sign(np.dot(P[:, 0], np.roll(P[:, 1], -1))-np.dot(P[:, 1], np.roll(P[:, 0], -1))); out = lambda k: (lambda d: np.array((d[1], -d[0]))*sg/np.hypot(*d))(P[(k+1) % N]-P[k])
        calm = lambda c: tuple(sum(c)/3+(x-sum(c)/3)*.62 for x in c)      # the city's light makes wall colours stronger than they are in daylight
        s.style['wall'] = calm(s.style['wall']); s.style['zones'] = [dict(z, **({'color': calm(z['color'])} if 'color' in z else {})) for z in s.style.get('zones', [])]
        for k in range(N):      # cut corners
            if str(k) not in E and .6 < ln(k) < 6 and str((k-1) % N) in E and str((k+1) % N) in E and b['e'][0][k] in (0, 1, 5): j = str((k-1) % N); E[str(k)] = {'like': E[j].get('like') or j, 'bend': True}
        s.front = {}
        def turn(k, step):      # the angle to the next modelled wall, 0 if there is none
            j = (k+step) % N
            if str(j) not in E: return 0.
            a, c = out(k), out(j); g = math.acos(max(-1, min(1, float(a@c)))); d = (P[(j+1) % N]-P[j])*step; return g if d@a < 0 else -g if g > .02 else 0.
        for e, f in E.items():
            k = int(e); A, B, o = P[k], P[(k+1) % N], out(k); t = [turn(k, -1), turn(k, 1)]
            if (B-A)@np.array((o[1], -o[0])) < 0: A, B = B, A; t.reverse()
            if f.get('like'): g = E[f['like']]; f = dict(fit(g, ln(int(f['like'])), ln(k)), **{q: v for q, v in f.items() if q not in ('like', 'bend')})
            own = dict(f.get('style', {}))
            if 'wall' in own: own['wall'] = calm(own['wall'])
            if 'zones' in own: own['zones'] = [dict(z, **({'color': calm(z['color'])} if 'color' in z else {})) for z in own['zones']]
            s.front[e] = Front(A, B, o, f, dict(s.style, **own), t)
    def build(s):
        for f in s.front.values(): f.build(s.H)
        return s
    def save(s):
        V = []; q = lambda f, u, h, e: (lambda p: (p[0], p[2], h))(f(u, h, e)); L = sorted(s.front.values(), key=lambda f: (not f.m.get('image'), -f.L))      # the front of the photograph first
        for f in L[:3]: d = max(f.L*1.12, s.H*1.75)+2; V.append((q(f, f.L/2, s.H*.5, d), q(f, f.L/2, s.H*.5, 0)))
        f = L[0]; V.append((q(f, -f.L*.25, 1.7, max(f.L*.7, 24)), q(f, f.L*.5, s.H*.45, 0))); p = L[0](L[0].L/2, 0, 0); save(s.name, V, (p[0], p[2]))


if __name__ == '__main__':      # Blender -b -P facade.py -- folder NAME ID : the bare front, without a script of its own
    a = sys.argv[sys.argv.index('--')+1:]; h = House(a[1], int(a[2])); h.build(); h.save()
