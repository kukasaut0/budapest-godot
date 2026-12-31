"""Storeys for buildings whose map entry gives neither storeys nor height -> ../budapest_source/city/osm/levels.json {"w<id>" or "r<id>": storeys}.
  python storeys.py [--test]     needs mapdata.py, cityground.py and the Copernicus tiles; --test only measures
Learned from the mapped storeys: kind, size and shape of the house, how closely it is built, the storeys mapped nearby, land use, distance to
the centre, and how far the surface model (roofs) stands above the ground. The test leaves out whole squares of 400 m, neighbours included."""
import json, sys, time
import numpy as np, shapely
from shapely.strtree import STRtree
from scipy.ndimage import map_coordinates, maximum_filter, uniform_filter
from scipy.spatial import cKDTree
from sklearn.ensemble import HistGradientBoostingClassifier, HistGradientBoostingRegressor
import blocks, cityground as cg
OUT = blocks.MAP/'levels.json'; ROOFS = blocks.MAP/'roofs.json'; KIND = {k: i for i, k in enumerate('yes house detached residential apartments semidetached_house terrace garage garages shed industrial warehouse commercial retail office school kindergarten hospital church service roof hotel university public civic dormitory hut greenhouse bungalow supermarket farm_auxiliary static_caravan construction'.split())}
LAND = ['residential', 'industrial', 'commercial', 'retail', 'allotments', 'railway', 'farmyard']


def houses():
    R = []
    for e in cg.elements('b'):
        t = e['tags']
        if 'building' not in t or t.get('location') == 'underground': continue
        g = cg.area(e)
        if g.is_empty or g.area < 6: continue
        lv, h = cg.num(t.get('building:levels')), cg.num(t.get('height')); R.append(((e['type'][0])+str(e['id']), t, g, lv if lv and 0 < lv < 45 else round((h-1.5)/3.2) or 1 if h and 2 < h < 150 else None))
    return R
def old_rule(t, a, near):      # what build_data.py does without this file
    b = t['building']; small = b in ('garage', 'garages', 'service', 'shed', 'kiosk', 'container', 'hut', 'roof', 'greenhouse', 'toilets', 'carport', 'static_caravan') or a < 38
    lv = 1 if small else {'church': 4, 'house': 2, 'detached': 2, 'kindergarten': 2, 'supermarket': 1, 'warehouse': 2, 'industrial': 2, 'bungalow': 1, 'semidetached_house': 2}.get(b) or (near if near == near else 4); return min(lv, 2) if a < 90 else lv



FLAT, PITCHED = ('flat',), ('gabled', 'hipped', 'half-hipped', 'side_hipped', 'hipped-and-gabled', 'mansard', 'gambrel', 'pyramidal', 'many', 'mixed', 'saltbox', 'quadruple_saltbox', 'cross_gabled')
def roofs(R, base, a, c, y, pred, sq, fold, core, test, near, model, fr, known):
    """is the roof flat? learned from the mapped shapes, tested the same way -> roofs.json {id: [chance of flat, chance of gables if not flat]} in percent"""
    f = np.array([1. if (q := r[1].get('roof:shape')) in FLAT else 0. if q in PITCHED else np.nan for r in R]); have = np.flatnonzero(np.isfinite(f) & (a >= 38)); T = cKDTree(c[have])
    def around(to, apart):      # share of flat roofs mapped nearby
        d, j = T.query(c[to], k=16, distance_upper_bound=300); ok = np.isfinite(d); src = have[np.where(ok, j, 0)]; ok &= src != to[:, None]
        if apart: ok &= sq[src] != sq[to][:, None]
        W = np.where(ok, np.exp(-d/90), 0); s = W.sum(1); return np.where(s > 0, (W*f[src]).sum(1)/np.maximum(s, 1e-9), np.nan)
    lv = np.where(np.isfinite(y), y, pred); clf = lambda: HistGradientBoostingClassifier(max_iter=250, learning_rate=.06, max_leaf_nodes=31, min_samples_leaf=25, l2_regularization=2., categorical_features=[base.shape[1]+1], random_state=3)
    X = lambda to, apart, lv: np.column_stack([lv[to], around(to, apart), base[to]]); p = np.full(len(R), np.nan)
    for k in range(5): tr, te = have[fold[have] != k], have[fold[have] == k]; p[te] = clf().fit(X(tr, True, lv), f[tr]).predict_proba(X(te, True, lv))[:, 1]
    kind = np.array([r[1]['building'] for r in R]); old = (np.where(np.isfinite(lv), lv, 0) >= 9) | np.isin(kind, ('retail', 'commercial', 'construction', 'supermarket', 'industrial', 'garage', 'garages', 'service', 'shed', 'kiosk')) | (a > 6000)
    for name, m in (('outside the core', ~core), ('  1-3 storeys', ~core & (lv < 3.5)), ('  4-8 storeys', ~core & (lv >= 3.5) & (lv < 8.5)), ('  9 and more', ~core & (lv >= 8.5)), ('core', core)):
        s = have[m[have]]; print(f'  roofs, {name:18} {len(s):6}   flat {f[s].mean():4.0%}   right: old rule {np.mean(old[s] == f[s]):4.0%}, new {np.mean((p[s] > .5) == f[s]):4.0%}')
    # gable walls, or sloping on all sides? among the pitched ones
    e = np.array([1. if (q := r[1].get('roof:shape')) in ('gabled', 'saltbox') else 0. if q in ('hipped', 'half-hipped', 'side_hipped', 'hipped-and-gabled', 'mansard', 'pyramidal', 'quadruple_saltbox') else np.nan for r in R]); pit = np.flatnonzero(np.isfinite(e) & (a >= 38)); TP = cKDTree(c[pit])
    def like(to, apart):
        d, j = TP.query(c[to], k=16, distance_upper_bound=300); ok = np.isfinite(d); src = pit[np.where(ok, j, 0)]; ok &= src != to[:, None]
        if apart: ok &= sq[src] != sq[to][:, None]
        W = np.where(ok, np.exp(-d/90), 0); s = W.sum(1); return np.where(s > 0, (W*e[src]).sum(1)/np.maximum(s, 1e-9), np.nan)
    XE = lambda to, apart, lv: np.column_stack([lv[to], like(to, apart), base[to]]); g = np.full(len(R), np.nan)
    for k in range(5): tr, te = pit[fold[pit] != k], pit[fold[pit] == k]; g[te] = clf().fit(XE(tr, True, lv), e[tr]).predict_proba(XE(te, True, lv))[:, 1]
    for name, m in (('outside the core', ~core), ('core', core)): s = pit[m[pit]]; print(f'  gables, {name:17} {len(s):6}   gabled {e[s].mean():4.0%}   right: always gabled {e[s].mean():4.0%}, learned {np.mean((g[s] > .5) == e[s]):4.0%}, estimated share {np.mean(g[s] > .5):4.0%}')
    if test: return
    miss = np.flatnonzero(~np.isfinite(f) & (a >= 38)); full = lv.copy(); u = np.flatnonzero(~np.isfinite(full) & (a >= 38)); full[u] = np.exp(model().fit(np.column_stack([base[fr], near(fr, fr, True)]), np.log(y[fr])).predict(np.column_stack([base[u], near(u, known, False)])))
    ge = clf().fit(XE(pit, True, lv), e[pit]); G = lambda i: ge.predict_proba(XE(i, False, full))[:, 1]
    q = clf().fit(X(have, True, lv), f[have]).predict_proba(X(miss, False, full))[:, 1]; ROOFS.write_text(json.dumps({R[i][0]: [int(round(v*100)), int(round(w*100))] for i, v, w in zip(miss, q, G(miss))}, separators=(',', ':'))); print(f'  roofs estimated {len(miss)}, flat {np.mean(q > .5):.0%}, gabled {np.mean((q <= .5) & (G(miss) > .5)):.0%}')


def main():
    t0 = time.time(); say = lambda s: print(f'{time.time()-t0:4.0f} s  {s}', flush=True); R = houses(); n = len(R); G = np.array([r[2] for r in R], object); a = shapely.area(G); c = shapely.get_coordinates(shapely.centroid(G)); y = np.array([r[3] if r[3] else np.nan for r in R], float); say(f'{n} buildings, {np.isfinite(y).sum()} with mapped storeys or height')
    q = shapely.oriented_envelope(G); L = shapely.length(q)/2; A = shapely.area(q); w = (L-np.sqrt(np.maximum(L*L-4*A, 0)))/2; T = cKDTree(c); tree = STRtree(G)
    pair = tree.query(G, predicate='dwithin', distance=.4); touch = np.bincount(pair[0], minlength=n)-1; most = np.zeros(n); np.maximum.at(most, pair[0], a[pair[1]]); say('neighbours')
    cell = 25.; o = c.min(0)-200; sh = np.ceil((c.max(0)+200-o)/cell).astype(int); ij = ((c-o)/cell).astype(int); m = np.zeros(sh); np.add.at(m, (ij[:, 0], ij[:, 1]), a); k = np.zeros(sh); np.add.at(k, (ij[:, 0], ij[:, 1]), 1); dens = [uniform_filter(v, s)[ij[:, 0], ij[:, 1]] for v in (m, k) for s in (5, 13)]
    z = np.load(blocks.DATA/'city_height.npz'); H, hx, hz = z['h'].astype(float), float(z['x0']), float(z['z0']); gx, gz = np.meshgrid(hx+np.arange(H.shape[1])*12.5, hz+np.arange(H.shape[0])*12.5); D = cg.surface(gx, gz)-97-H; at = lambda v: map_coordinates(v, [(c[:, 1]-hz)/12.5, (c[:, 0]-hx)/12.5], order=1, mode='nearest'); roof = [at(D), at(maximum_filter(D, 5)), at(uniform_filter(D, 9)), at(H)]; say('roofs above ground')
    use = np.zeros(n)
    for e in cg.elements('u'):
        if e['tags'].get('landuse') in LAND and e['type'] != 'node': j = tree.query(cg.area(e), predicate='intersects'); use[j] = LAND.index(e['tags']['landuse'])+1
    kind = np.array([KIND.get(r[1]['building'], len(KIND)) for r in R]); flats = np.array([(cg.num(r[1].get('building:flats')) or 0) for r in R]); tent = np.array([('roof:shape' in r[1])+2*('shop' in r[1])+4*('name' in r[1]) for r in R]); hint = np.full((n, 4), np.nan)
    base = np.column_stack([hint, a, w, L-w, a/np.maximum(A, 1), touch, most, *dens, *roof, use, flats, tent, np.hypot(c[:, 0], c[:, 1]), c[:, 0], kind])
    known = np.flatnonzero(np.isfinite(y)); sq = (np.floor(c/400).astype(int)@np.array([1, 100003])); fold = (sq*2654435761 % 2**32 // 7) % 5; big = (a >= 60)
    def near(to, frm, apart):
        """storeys mapped nearby, from other squares only when apart: mean by distance, same for houses of like size, distance"""
        d, j = cKDTree(c[frm]).query(c[to], k=24, distance_upper_bound=400); ok = np.isfinite(d); j = np.where(ok, j, 0); src = frm[j]; ok &= src != to[:, None]
        if apart: ok &= sq[src] != sq[to][:, None]
        v = y[src]; W = np.where(ok, np.exp(-d/90), 0); W2 = W*np.exp(-np.abs(np.log(a[src]/a[to][:, None]))*2); s, s2 = W.sum(1), W2.sum(1); return np.column_stack([np.where(s > 0, (v*W).sum(1)/np.maximum(s, 1e-9), np.nan), np.where(s2 > 1e-6, (v*W2).sum(1)/np.maximum(s2, 1e-9), np.nan), np.where(ok, d, np.inf).min(1).clip(0, 400)])
    model = lambda: HistGradientBoostingRegressor(loss='squared_error', max_iter=350, learning_rate=.06, max_leaf_nodes=31, min_samples_leaf=25, l2_regularization=2., categorical_features=[base.shape[1]-1], random_state=3)
    fr = known[big[known] | (a[known] >= 30)]; core = (c[:, 0] > blocks.CX0) & (c[:, 0] < blocks.CX1) & (c[:, 1] > blocks.CZ0) & (c[:, 1] < blocks.CZ1); pred = np.full(n, np.nan); old = np.full(n, np.nan)
    for f in range(5):
        tr, te = fr[fold[fr] != f], fr[fold[fr] == f]; M = model().fit(np.column_stack([base[tr], near(tr, tr, True)]), np.log(y[tr])); N = near(te, tr, True); pred[te] = np.exp(M.predict(np.column_stack([base[te], N])))
        d, j = cKDTree(c[tr]).query(c[te], k=12, distance_upper_bound=110); v = np.where(np.isfinite(d), y[tr][np.where(np.isfinite(d), j, 0)], np.nan); med = np.array([np.median(q[np.isfinite(q)]) if np.isfinite(q).any() else np.nan for q in v]); old[te] = [old_rule(R[i][1], a[i], q) for i, q in zip(te, med)]
    for name, s in (('outside the core', fr[~core[fr]]), ('  tagged only "yes"', fr[~core[fr] & (kind[fr] == 0)]), ('  houses', fr[~core[fr] & np.isin(kind[fr], (1, 2, 5))]), ('  five and more', fr[~core[fr] & (y[fr] >= 5)]), ('core', fr[core[fr]])):
        g = lambda p: f'right {np.mean(np.round(p[s]) == np.round(y[s])):4.0%}, within one {np.mean(abs(np.round(p[s])-y[s]) <= 1):4.0%}, mean miss {np.mean(abs(p[s]-y[s])):.2f}, bias {np.mean(p[s]-y[s]):+.2f}'; print(f'  {name:20} {len(s):6}   old rule: {g(old)}   |   new: {g(pred)}')
    roofs(R, base, a, c, y, pred, sq, fold, core, '--test' in sys.argv, near, model, fr, known)
    if '--test' in sys.argv: return
    M = model().fit(np.column_stack([base[fr], near(fr, fr, True)]), np.log(y[fr])); miss = np.flatnonzero(~np.isfinite(y) & (a >= 30)); p = np.exp(M.predict(np.column_stack([base[miss], near(miss, known, False)])))
    OUT.write_text(json.dumps({R[i][0]: round(float(v), 1) for i, v in zip(miss, p)}, separators=(',', ':'))); o = ~core[miss]; say(f'{len(miss)} estimated, outside the core: '+', '.join(f'{k} storeys {np.mean(np.round(p[o]).clip(1, 5) == k):.0%}' for k in range(1, 6)))


if __name__ == '__main__': main()
