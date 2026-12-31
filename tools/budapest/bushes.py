"""Every low thicket of the city from the same heights as the trees: python bushes.py <folder of the GeoTIFF files>  -> ../budapest_source/city/bushes.npy: x, z, height.
Source: as crowns.py (Meta and World Resources Institute, CC BY 4.0). A bush is growth of 2 m, with the 1 m beside it, that lies clear of every crown, one for each 1.6 m of a patch of at least 2.5 m².
Growth of only 1 m is a thin line round the crowns and left out as noise.
Low growth beside a crown is its edge, seen from above, and left out: bushes under trees stay a guess (gardens.py). Hedges narrower than about a metre do not show either."""
import sys
from pathlib import Path
import numpy as np
import crowns
FILE = crowns.FILE.with_name('bushes.npy'); LEAST = 2.5


def find(X, Z, H):
    from scipy import ndimage as nd
    far = nd.distance_transform_edt(H < 3)*crowns.STEP > 1.6; low = (H >= 1) & (H <= 2) & far; core = (H == 2) & far; low &= nd.binary_dilation(core, np.ones((3, 3)))
    lab, n = nd.label(low, np.ones((3, 3)))
    if not n: return np.zeros((0, 3), np.float32)
    k = np.arange(1, n+1); low &= np.concatenate([[False], (np.bincount(lab.ravel(), minlength=n+1)[1:]*crowns.STEP**2 >= LEAST) & (nd.sum_labels(core, lab, k) >= 2)])[lab]
    r, c = len(Z)//2*2, len(X)//2*2; q = (low[:r, :c]*(H[:r, :c]+np.random.default_rng(5).random((r, c))*.9)).reshape(r//2, 2, c//2, 2).transpose(0, 2, 1, 3).reshape(r//2, c//2, 4); k = q.argmax(2); a, b = np.nonzero(q.max(2) > 0); k = k[a, b]      # the highest of four points
    i, j = a*2+k//2, b*2+k % 2; full = nd.uniform_filter(low.astype(np.float32), 5)[i, j]      # in the middle of a thicket bushes grow higher than at its edge
    return np.column_stack([X[j], Z[i], H[i, j]*(.75+.35*full)]).astype(np.float32)


def square_km(a):
    d, x, z = a
    if not hasattr(square_km, 'S'): square_km.S = [crowns.Sheet(f) for f in sorted(Path(d).glob('*.tif'))]
    T = find(*crowns.window(square_km.S, x-crowns.EDGE, z-crowns.EDGE, x+crowns.KM+crowns.EDGE, z+crowns.KM+crowns.EDGE)); return T[(T[:, 0] >= x) & (T[:, 0] < x+crowns.KM) & (T[:, 1] >= z) & (T[:, 1] < z+crowns.KM)]


def near(box):
    """the measured bushes in x0, z0, x1, z1"""
    if not FILE.exists(): return np.zeros((0, 3))
    a = np.load(FILE, mmap_mode='r'); return np.array(a[(a[:, 0] > box[0]) & (a[:, 1] > box[1]) & (a[:, 0] < box[2]) & (a[:, 1] < box[3])], float)


if __name__ == '__main__':
    import blocks, time; from concurrent.futures import ProcessPoolExecutor
    t = time.time(); KM = crowns.KM; B = np.array([b[:4] for b in blocks.plan().values()]+[[blocks.CX0, blocks.CZ0, blocks.CX1, blocks.CZ1]], float); lo, hi = np.floor(B[:, :2].min(0)/KM)*KM, B[:, 2:].max(0)
    J = [(sys.argv[1], x, z) for x in np.arange(lo[0], hi[0], KM) for z in np.arange(lo[1], hi[1], KM) if ((B[:, 0] < x+KM) & (B[:, 2] > x) & (B[:, 1] < z+KM) & (B[:, 3] > z)).any()]
    with ProcessPoolExecutor(3) as ex: T = np.concatenate(list(ex.map(square_km, J, chunksize=4)))
    np.save(FILE, T); print(len(J), 'square kilometres,', len(T), 'bushes,', round(len(T)/len(J)), 'in each, heights', np.percentile(T[:, 2], [5, 50, 95]).round(2), FILE.stat().st_size//1024, 'KB', round(time.time()-t), 's')
