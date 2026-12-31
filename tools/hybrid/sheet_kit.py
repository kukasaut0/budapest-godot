"""Models whose walls wear straightened photographs ("sheets"). A sheet is a flat drawing cut from a photograph in metres
(tools/hybrid/<sight>.json, "sheets"); the model says for every corner which place of which sheet it shows, so a wall has one source from end to end.
Kinds of triangle: 0.. a sheet, STONE the repeated piece of wall, ROOF the repeated tiles, PLAIN the colour alone, GLASS a pane that mirrors the sky."""
import math
import numpy as np
STONE, ROOF, PLAIN, GLASS = -1, -2, -3, -4
LIGHT, SHADE, RED, LEAD, GREEN, DARK = (.80, .76, .67), (.42, .39, .34), (.36, .19, .16), (.34, .34, .33), (.25, .33, .29), (.13, .15, .14)


class Model:
    """places are (s, e, h): along the front, out of it, up; frame: an atlas.Frame"""
    def __init__(self, frame, sheets):
        self.F, self.sheets, self.names = frame, sheets, list(sheets); self.v, self.c, self.k, self.uv = [], [], [], []

    def tri(self, pts, col, kind, uv=((0, 0),)*3):
        self.v.append([self.F.place(*p) for p in pts]); self.c.append(col); self.k.append(kind); self.uv.append(uv)

    def quad(self, a, b, c, d, col=LIGHT, kind=STONE, uv=((0, 0),)*4):
        self.tri((a, b, c), col, kind, (uv[0], uv[1], uv[2])); self.tri((a, c, d), col, kind, (uv[0], uv[2], uv[3]))

    def panel(self, name, a, b, u0, u1, y0, y1, out=0.0, holes=True):
        """an upright face from a to b (s, e) that shows u0..u1 of a sheet; below the sheet it is plain stone. The sheet's openings are cut out and set back"""
        q = self.sheets[name]; off = q.get('off', 0.0); foot = q['h'][0]+off+.05; w = self.outward(a, b); a = np.add(a, w*out); b = np.add(b, w*out); K = self.names.index(name)
        if y0 < foot-.01:
            m = min(foot, y1); self.quad((*a, y0), (*b, y0), (*b, m), (*a, m)); y0 = m
        if y1 <= y0: return
        at = lambda u, y, back=0.0: (*(a+(b-a)*(u-u0)/(u1-u0)-w*back), y); lo, hi = min(u0, u1), max(u0, u1)
        open_ = [o for o in q.get('openings', []) if holes and o['u']-o['w']/2 > lo+.05 and o['u']+o['w']/2 < hi-.05 and o['h'][0]+off > y0+.02 and o['h'][-1]+off < y1-.02]
        if not open_: self.quad(at(u0, y0), at(u1, y0), at(u1, y1), at(u0, y1), LIGHT, K, ((u0, y0-off), (u1, y0-off), (u1, y1-off), (u0, y1-off))); return
        import shapely
        rings = [self.opening(o) for o in open_]; face = shapely.box(lo, y0-off, hi, y1-off).difference(shapely.union_all([shapely.Polygon(r) for r in rings]))
        for g in shapely.get_parts(face):
            for t in shapely.constrained_delaunay_triangles(g).geoms: c = list(t.exterior.coords)[:3]; self.tri([at(u, h+off) for u, h in c], LIGHT, K, c)
        for o, r in zip(open_, rings):
            deep = o.get('deep', .3)
            for t in shapely.constrained_delaunay_triangles(shapely.Polygon(r)).geoms if o.get('back', True) else (): c = list(t.exterior.coords)[:3]; self.tri([at(u, h+off, deep) for u, h in c], LIGHT, K, c)
            for (u, h), (v, g) in zip(r, r[1:]+r[:1]): self.quad(at(u, h+off), at(v, g+off), at(v, g+off, deep), at(u, h+off, deep), SHADE if deep > 1 else LIGHT)

    @staticmethod
    def opening(o):
        """u middle, w width, h: (sill, top), (sill, spring, tip of a pointed arch) or, with round, (sill, top) of a circle"""
        u, w, h = o['u'], o['w'], o['h']
        if o.get('round'): r = w/2; return [(u+r*math.cos(t), h[0]+r+r*math.sin(t)) for t in np.linspace(0, 2*math.pi, 21)[:-1]]
        if len(h) == 2: return [(u-w/2, h[0]), (u+w/2, h[0]), (u+w/2, h[1]), (u-w/2, h[1])]
        n = 10 if w > 1.5 else 5; rise = h[2]-h[1]; R = (rise*rise+w*w/4)/w; T = math.atan2(rise, R-w/2) if R > w/2 else math.pi/2
        right = [(u+w/2-R+R*math.cos(T*i/n), h[1]+R*math.sin(T*i/n)) for i in range(n+1)]; right[-1] = (u, h[2]); return [(u-w/2, h[0]), (u+w/2, h[0])]+right+[(2*u-x, y) for x, y in right[-2::-1]]

    @staticmethod
    def outward(a, b):
        """right of the way from a to b, seen from above with s to the right and e up: walls are given so that this looks out"""
        d = np.subtract(b, a).astype(float); d /= max(np.hypot(*d), 1e-9); return np.array((d[1], -d[0]))

    def box(self, c, d, y0, y1, w, t, col=LIGHT, kind=STONE, top=True):
        d = np.array(d, float); d /= np.hypot(*d); n = np.array((d[1], -d[0])); c = np.array(c, float)
        K = [c+d*i*w/2+n*j*t/2 for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
        for i in range(4): self.quad((*K[i], y0), (*K[(i+1) % 4], y0), (*K[(i+1) % 4], y1), (*K[i], y1), col, kind)
        if top: self.quad(*[(*k, y1) for k in K], col, kind)

    def lathe(self, c, profile, n=8, col=LIGHT, kind=STONE, a0=None, sheet=None):
        """profile: (radius, height) from the foot up. sheet (name, u of the middle): each quarter shows the drawing as seen from its side"""
        a0 = math.pi/n if a0 is None else a0; A = [a0+2*math.pi*i/n for i in range(n+1)]
        for (r0, h0), (r1, h1) in zip(profile, profile[1:]):
            for i in range(n):
                p = [(c[0]+r*math.cos(A[j]), c[1]+r*math.sin(A[j]), h) for r, h, j in ((r0, h0, i), (r0, h0, i+1), (r1, h1, i+1), (r1, h1, i))]
                if sheet:
                    m = (A[i]+A[i+1])/2; q = round((m-1e-3)/(math.pi/2))*math.pi/2; t = (-math.sin(q), math.cos(q)); off = self.sheets[sheet[0]].get('off', 0.0)
                    self.quad(*p, col, self.names.index(sheet[0]), [(sheet[1]+(x-c[0])*t[0]+(y-c[1])*t[1], h-off) for x, y, h in p])
                else: self.quad(*p, col, kind)

    def spire(self, c, y, s, h, d=(1, 0)):
        """a pinnacle: shaft, a collar and a four-sided point"""
        self.box(c, d, y, y+h*.36, s, s, top=False); a = math.atan2(d[1], d[0])+math.pi/4
        self.lathe(c, [(s*.95, y+h*.33), (s*.95, y+h*.40), (s*.62, y+h*.41), (.04, y+h)], 4, a0=a)

    def wall(self, name, a, b, u0, u1, y0, y1, bays=(), butt=(.9, .7), pin=4.0, gables=(), rail=0.0, top=None):
        """a stretch of front: the drawing, real buttresses at bays (u), a proud gallery of height rail, gables (u, half width, foot, tip), pinnacles"""
        a, b = np.array(a, float), np.array(b, float); L = np.hypot(*(b-a)); d = (b-a)/L; n = self.outward(a, b)
        at = lambda u: a+d*L*(u-u0)/(u1-u0); k = (u1-u0)/L; off = self.sheets[name].get('off', 0.0); K = self.names.index(name)
        self.panel(name, a, b, u0, u1, y0, y1-rail)
        if rail:      # the gallery stands a little forward on its cornice
            self.panel(name, a, b, u0, u1, y1-rail-.5, y1, .35); f = n*.35
            self.quad((*(a+f), y1), (*(b+f), y1), (*(b-n*.15), y1), (*(a-n*.15), y1)); self.quad((*(a-n*.15), y1), (*(b-n*.15), y1), (*(b-n*.15), y1-rail), (*(a-n*.15), y1-rail))
            self.quad((*(a+f), y1-rail-.5), (*(b+f), y1-rail-.5), (*b, y1-rail-.5), (*a, y1-rail-.5))
        for u, half, foot, tip in gables:
            c = at(u); w = half/abs(k); l, r = c-d*w+n*.4, c+d*w+n*.4; m = c+n*.4; bk = -n*.5; hu = half*np.sign(k)
            self.tri(((*l, foot), (*r, foot), (*m, tip)), LIGHT, K, ((u-hu, foot-off), (u+hu, foot-off), (u, tip-off)))
            self.tri(((*(l+bk), foot), (*(r+bk), foot), (*(m+bk), tip)), LIGHT, STONE)
            for p in (l, r): self.quad((*p, foot), (*(p+bk), foot), (*(m+bk), tip), (*m, tip))
            self.spire(m+bk/2, tip-.4, .26, 1.5, d)
        for u in bays:
            c = at(u); w, t = butt; g = w/2*k
            for lo, hi, tt in ((y0, y0+(y1-y0)*.45, t), (y0+(y1-y0)*.45, y1-rail*.5, t*.7)):
                l, r = c-d*w/2, c+d*w/2; f = n*tt; lo1 = max(lo, self.sheets[name]['h'][0]+off+.05); S = lambda q, h: (q, h-off)
                if lo1 > lo: self.box(c+f/2, d, lo, lo1, w, tt, top=False)
                self.quad((*(l+f), lo1), (*(r+f), lo1), (*(r+f), hi), (*(l+f), hi), LIGHT, K, (S(u-g, lo1), S(u+g, lo1), S(u+g, hi), S(u-g, hi)))
                for p in (l, r): self.quad((*p, lo1), (*(p+f), lo1), (*(p+f), hi), (*p, hi), LIGHT, K, (S(u-g*.8, lo1), S(u+g*.8, lo1), S(u+g*.8, hi), S(u-g*.8, hi)))
                self.quad((*l, hi+t*.5), (*r, hi+t*.5), (*(r+f), hi), (*(l+f), hi))
            if pin: self.spire(c+n*t*.35, y1-rail*.5, min(w, .62), pin+rail*.5, d)

    def mansard(self, s0, s1, e0, e1, y0, y1, inset, foot=0.0, band=.7, rail=True, col=RED):
        """steep red roof with a green band, a flat top and an iron railing; inset: (along s, along e)"""
        A = [(s0+foot, e0+foot), (s1-foot, e0+foot), (s1-foot, e1-foot), (s0+foot, e1-foot)]; i, j = inset; B = [(s0+i, e0+j), (s1-i, e0+j), (s1-i, e1-j), (s0+i, e1-j)]
        for q in range(4):
            r = (q+1) % 4; self.quad((*A[q], y0), (*A[r], y0), (*B[r], y1), (*B[q], y1), col, ROOF); self.bar((*A[q], y0), (*B[q], y1), .24, DARK)
        c = ((s0+s1)/2, (e0+e1)/2); w, t = s1-s0-2*i, e1-e0-2*j
        if w > .3 and t > .3:
            self.box(c, (1, 0), y1-.1, y1+band, w+.3, t+.3, GREEN, PLAIN); self.quad(*[(*b, y1+band+.02) for b in B], LEAD, PLAIN)
            if rail: self.railing(B, y1+band)

    def railing(self, ring, y):
        for a, b in zip(ring, ring[1:]+ring[:1]):
            a, b = np.array(a, float), np.array(b, float); L = np.hypot(*(b-a))
            if L < .5: continue
            self.bar((*a, y+.75), (*b, y+.75), .09, DARK); self.box(a, b-a, y, y+1.5, .12, .12, DARK, PLAIN)

    def gabled(self, a, b, half, y0, y1, col=RED):
        """a ridge from a to b"""
        a, b = np.array(a, float), np.array(b, float); d = (b-a)/np.hypot(*(b-a)); n = np.array((d[1], -d[0]))*half
        for s in (1, -1): self.quad((*(a+n*s), y0), (*(b+n*s), y0), (*b, y1), (*a, y1), col, ROOF)
        for p in (a, b): self.tri(((*(p+n), y0), (*(p-n), y0), (*p, y1)), LIGHT, STONE)
        self.bar((*a, y1), (*b, y1), .22, DARK)

    def tent(self, s0, s1, e0, e1, y0, y1, hip):
        """a small steep hipped roof; the ridge runs along the longer side"""
        c = ((s0+s1)/2, (e0+e1)/2); long_e = e1-e0 > s1-s0; A = [(s0, e0), (s1, e0), (s1, e1), (s0, e1)]
        p, q = ((c[0], e0+hip), (c[0], e1-hip)) if long_e else ((s0+hip, c[1]), (s1-hip, c[1]))
        R = [p, p, q, q] if long_e else [p, q, q, p]
        for i in range(4): j = (i+1) % 4; self.quad((*A[i], y0), (*A[j], y0), (*R[j], y1), (*R[i], y1), RED, ROOF)
        self.bar((*p, y1), (*q, y1), .2, DARK)

    def bar(self, a, b, th, col=LIGHT, kind=PLAIN):
        a, b = np.array(a, float), np.array(b, float); u = b-a; s = np.cross(u, (0, 0, 1.)); s = s if np.linalg.norm(s) > 1e-6 else np.array((1., 0, 0)); s = s/np.linalg.norm(s)*th/2; t = np.cross(s, u); t = t/np.linalg.norm(t)*th/2
        for p, q in ((s, t), (t, -s), (-s, -t), (-t, s)): self.quad(tuple(a+p), tuple(b+p), tuple(b+q), tuple(a+q), col, kind)

    def flat(self, ring, holes, y, col=LEAD):
        import shapely
        for t in shapely.constrained_delaunay_triangles(shapely.Polygon(ring, holes)).geoms: self.tri([(*p, y) for p in list(t.exterior.coords)[:3]], col, PLAIN)

    def save(self, path):
        v = np.array(self.v, np.float32).reshape(-1, 3); c = (np.clip(self.c, 0, 1)*255+.5).astype(np.uint8)
        np.savez_compressed(path, v=v, f=np.arange(len(v), dtype=np.int32).reshape(-1, 3), c=c, kind=np.array(self.k, np.int16), uv=np.array(self.uv, np.float32), names=np.array(self.names)); print(path, len(c), 'triangles')
