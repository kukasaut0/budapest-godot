"""Streets and tracks cut level into the slopes. The ground is a grid of 12.5 m; without this a street along a hillside leans as much as the hill.
  h = grading.level(h, x0, z0, keep)      used by build_data.py (the core) and cityground.py (the rest of the city)
It looks for the smallest change of the ground (smoothed over neighbouring points, so that banks stay gentle) after which
  - no street leans more than 2.5 % sideways, measured over its width: real streets climb and fall but do not roll, only rain has to run off,
  - none climbs more than CLIMB, or its mapped incline if that is steeper,
  - no bank beside them becomes steeper than BANK, unless the hill already was.
Ways and classes are mapped, widths and limits are rules. Points in `keep` (water, Castle Hill, places made by hand) do not move, none moves more than MOST.
  python grading.py               only tries it on data/city_height.npz and prints what would change"""
import json, math, re, time
import numpy as np, shapely
import scipy.sparse as sp
import blocks
C, MOST, STEP, BANK, SOFT = 12.5, 6., 6., .7, .0003
ROUND = dict(motorway=4000, trunk=3000, primary=2000, secondary=2000, tertiary=1500, tram=2000, light_rail=2000, rail=3000, narrow_gauge=400)      # smallest radius of a crest or dip in m, others SMALL
SMALL = 1500      # (with 250 a street could kink 14 cm every 6 m and looked wavy); SOFT: how far limits give way where they contradict each other
#            width, leans, climbs
CLASS = dict(motorway=(14, .025, .06), trunk=(13, .025, .08), primary=(13, .025, .11), secondary=(11, .025, .11), tertiary=(9, .025, .115), unclassified=(7.5, .025, .20), residential=(7, .025, .20), living_street=(6.5, .025, .20),
             tram=(5, .025, .075), light_rail=(5, .025, .05), rail=(6, .025, .035), narrow_gauge=(4, .03, .05))


def ways():
    """(line, width, lean, climb) of every street and track on the ground"""
    import roadplan; plan = roadplan.table(); out = []      # streets where they are drawn, not where they are mapped
    for f in 'rl':
        for e in json.loads((blocks.MAP/f'{f}.json').read_text())['elements']:
            t = e.get('tags', {}); k = t.get('highway') or t.get('railway'); k = k.replace('_link', '') if k else k
            if e['type'] != 'way' or k not in CLASS or t.get('tunnel', 'no') != 'no' or t.get('bridge', 'no') != 'no' or t.get('layer', '0') not in ('0', '') or t.get('area') == 'yes' or len(e['geometry']) < 2: continue
            w, lean, climb = CLASS[k]; m = re.match(r'-?(\d+(?:\.\d+)?)\s*(%|°)$', t.get('incline', '')); up = 0 if not m else float(m[1])/100 if m[2] == '%' else math.tan(math.radians(float(m[1])))
            if t.get('rack') not in (None, 'no'): climb = .115      # the cogwheel railway
            q = plan.get(e['id']); out.append((shapely.LineString(np.reshape(q['p'], (-1, 2)) if q else [blocks.proj(p['lat'], p['lon']) for p in e['geometry']]), w, lean, min(max(climb, up), .3), ROUND.get(k, SMALL)))
    return out


def rows(W, x0, z0, nx, nz, points=None):
    """a sparse matrix whose rows are height differences along and across the ways, and changes of those along them, and the largest value allowed for each"""
    P, Q, lim, bend, most = [], [], [], [], []; box = shapely.box(x0+C, z0+C, x0+(nx-2)*C, z0+(nz-2)*C); L = shapely.intersection(np.array([w[0] for w in W], object), box) if W else []
    for part, (_, w, lean, climb, radius) in zip(L, W):
        for l in shapely.get_parts(part):
            if l.geom_type != 'LineString' or l.length < 2: continue
            n = max(round(l.length/STEP), 1); c = shapely.get_coordinates(shapely.line_interpolate_point(l, np.linspace(0, l.length, n+1))); d = np.diff(c, axis=0); s = np.hypot(*d.T); ok = s > .5; d, s, a, b = d[ok], s[ok], c[:-1][ok], c[1:][ok]
            if not len(s): continue
            if len(c) > 2: bend.append(np.stack([c[:-2], c[1:-1], c[2:]])); most.append(np.full(len(c)-2, (l.length/n)**2/radius))
            P.append(a); Q.append(b); lim.append(climb*s); m, o = (a+b)/2, np.stack([-d[:, 1], d[:, 0]], 1)/s[:, None]*w/2; P.append(m-o); Q.append(m+o); lim.append(np.full(len(s), lean*w))
    if not P and points is None: return None, None, 0
    if P: P, Q, lim = np.concatenate(P), np.concatenate(Q), np.concatenate(lim)
    def at(p):      # weights of the three corners of the triangle a point lies in, as in ground() of build_data.py
        u, v = np.clip((p[:, 0]-x0)/C, 0, nx-1.001), np.clip((p[:, 1]-z0)/C, 0, nz-1.001); i, j = u.astype(int), v.astype(int); u, v = u-i, v-j; low = u+v <= 1; k = j*nx+i
        return np.stack([np.where(low, k, k+nx+1), k+1, k+nx], 1), np.stack([np.where(low, 1-u-v, u+v-1), np.where(low, u, 1-v), np.where(low, v, 1-u)], 1)
    if points is not None: k, w = at(points); return sp.csr_matrix((w.ravel(), (np.repeat(np.arange(len(points)), 3), k.ravel())), shape=(len(points), nx*nz))
    (ka, wa), (kb, wb) = at(P), at(Q); r = np.repeat(np.arange(len(P)), 3); A = sp.csr_matrix((np.concatenate([wb.ravel(), -wa.ravel()]), (np.concatenate([r, r]), np.concatenate([kb.ravel(), ka.ravel()]))), shape=(len(P), nx*nz))
    if not bend: return A, lim, len(lim)
    bend = np.concatenate(bend, 1); k, v = zip(*(at(p) for p in bend)); r = np.repeat(np.arange(bend.shape[1]), 3); B = sp.csr_matrix((np.concatenate([(v[0]).ravel(), -2*v[1].ravel(), v[2].ravel()]), (np.concatenate([r, r, r]), np.concatenate([q.ravel() for q in k]))), shape=(bend.shape[1], nx*nz))
    return sp.vstack([A, B]).tocsr(), np.concatenate([lim, *most]), len(lim)


def level(h, x0, z0, keep, rounds=2000, W=None, say=print, edge=0, hold=None):
    """edge: that many rows are added round the grid while it works, so that streets are level on its border too; hold: points (x, z) that keep their height to 30 cm"""
    if edge: return level(np.pad(h, edge, 'edge'), x0-edge*C, z0-edge*C, np.pad(keep, edge, 'edge'), rounds, W, say, 0, hold)[edge:-edge, edge:-edge]
    t0 = time.time(); nz, nx = h.shape; A, lim, flat = rows(W or ways(), x0, z0, nx, nz)
    if A is None: return h
    first = np.abs(A@h.ravel()); some = (first > .35*lim) | (np.arange(len(lim)) >= flat); A, lim = A[some], lim[some]      # limits of crests and dips are all kept: levelling makes new ones
    use = np.zeros((nz, nx), bool); use.ravel()[np.unique(A.indices)] = True; use[1:-1, 1:-1] |= use[:-2, 1:-1] | use[2:, 1:-1] | use[1:-1, :-2] | use[1:-1, 2:]; use &= ~keep; use[[0, 1, -2, -1]] = False; use[:, [0, 1, -2, -1]] = False
    pts = np.flatnonzero(use); num = np.full(nx*nz, -1); num[pts] = np.arange(len(pts)); B = [sp.identity(len(pts), format='csr')*.25]      # B smooths: a change of one point is shared with its neighbours
    for off, w in ((1, .125), (-1, .125), (nx, .125), (-nx, .125), (nx+1, .0625), (nx-1, .0625), (-nx+1, .0625), (-nx-1, .0625)): q = num[pts+off]; ok = q >= 0; B.append(sp.csr_matrix((np.full(ok.sum(), w), (np.flatnonzero(ok), q[ok])), shape=(len(pts),)*2))
    G = [A]; L = [lim]
    for off in (1, nx):      # neighbouring points of the ground, where it is steep enough to matter
        p = np.unique(np.concatenate([pts, pts-off])); e = np.abs(h.ravel()[p+off]-h.ravel()[p]); p, e = p[e > .15*C], e[e > .15*C]; n = len(p)
        G.append(sp.csr_matrix((np.r_[np.ones(n), -np.ones(n)], (np.r_[np.arange(n), np.arange(n)], np.r_[p+off, p])), shape=(n, nx*nz))); L.append(np.maximum(e, BANK*C))
    still = 0 if hold is None or not len(hold) else len(hold)
    if still: G.append(rows([], x0, z0, nx, nz, np.asarray(hold, float))*2); L.append(np.full(still, .6))
    G, L = sp.vstack(G).tocsr(), np.concatenate(L); start = G@h.ravel(); start[len(start)-still:] = 0; M = (G[:, pts]@sum(B)).tocsr(); has = np.asarray(abs(M).sum(1)).ravel() > 1e-6; M, lim_, r0 = M[has], L[has], start[has]; T = M.T.tocsr()
    v = np.random.default_rng(1).standard_normal(M.shape[1])
    for _ in range(25): v = T@(M@v); s = np.linalg.norm(v); v /= s
    # smallest y with |r0 + M y| <= lim: its dual by fast proximal gradient steps
    lam = z = np.zeros(M.shape[0]); t = 1.; step = 1/(1.05*s+SOFT)
    for _ in range(rounds):
        g = z+step*(r0-M@(T@z)-SOFT*z); new = np.sign(g)*np.maximum(np.abs(g)-step*lim_, 0); t1 = (1+math.sqrt(1+4*t*t))/2
        if (z-new)@(new-lam) > 0: t1 = 1.      # restart
        z = new+(t-1)/t1*(new-lam); lam, t = new, t1
    d = np.zeros(nx*nz); d[pts] = np.clip(-(sum(B)@(T@lam)), -MOST, MOST); out = h+d.reshape(nz, nx); was, now = np.abs(A@h.ravel())/lim, np.abs(A@out.ravel())/lim
    say(f'streets levelled: of {len(first)} spots {int((was > 1.1).sum())} leaned or climbed too much, now {int((now > 1.1).sum())} (more than twice too much: {int((was > 2).sum())}, now {int((now > 2).sum())}); '
        f'{int((np.abs(d) > .1).sum())} ground points moved, middle {np.median(np.abs(d[np.abs(d) > .1])) if (np.abs(d) > .1).any() else 0:.2f} m, most {np.abs(d).max():.1f} m, {time.time()-t0:.0f} s')
    return out


if __name__ == '__main__':
    q = np.load(blocks.DATA/'city_height.npz'); h = q['h'].astype(float); level(h, float(q['x0']), float(q['z0']), h <= 5.6)
