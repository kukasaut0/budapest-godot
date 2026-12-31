"""Flat drawings for Vajdahunyad Castle: the gate wall towards the bridge, straightened by its four corners (13.83 m wide on the map, 145.7 px a metre), with the
rough stone of the tower beside it; and a piece of the tiled hall roof from the picture taken across the lake (26 px a metre)."""
from pathlib import Path
import numpy as np
from PIL import Image

D = Path(__file__).resolve().parents[3]/'budapest_source/photos/vajdahunyad'; K = 100


def hom(src, dst):
    A = []
    for (x, y), (u, v) in zip(src, dst): A += [[x, y, 1, 0, 0, 0, -u*x, -u*y, -u], [0, 0, 0, x, y, 1, -v*x, -v*y, -v]]
    return np.linalg.svd(np.array(A, float))[2][-1].reshape(3, 3)


W, H = 18.6, 11.6; B = hom([(0, (H-8.9)*K), (13.83*K, (H-8.9)*K), (13.83*K, H*K), (0, H*K)], [(770, 975), (2785, 995), (2785, 2255), (770, 2275)]); B /= B[2, 2]
im = Image.open(D/'gate.jpg').convert('RGB').transform((int(W*K), int(H*K)), Image.PERSPECTIVE, tuple(B.ravel()[:8]), Image.BICUBIC)
im.save(D/'gate_flat.png')
# the chapel's porch, 8.9 m wide: feet and shoulders of the gable
B = hom([(0, 12.6*K), (8.9*K, 12.6*K), (8.9*K, 4.4*K), (0, 4.4*K)], [(2085, 2840), (3375, 2800), (3312, 1690), (2050, 1690)]); B /= B[2, 2]
Image.open(D/'chapel.jpg').convert('RGB').transform((890, 1320), Image.PERSPECTIVE, tuple(B.ravel()[:8]), Image.BICUBIC).save(D/'chapel_flat.png')
r = np.array(Image.open(D/'lake.jpg').convert('RGB').crop((1830, 950, 2050, 1050)).resize((1100, 550), Image.LANCZOS)).astype(float)
low = np.array(Image.fromarray(r.astype(np.uint8)).resize((4, 3), Image.BOX).resize((1100, 550), Image.BICUBIC)).astype(float); r = r-low+r.mean((0, 1))*(.98, 1.05, 1.1)      # even light, less evening red
r += (np.sin(np.arange(550)*2*np.pi/22.)*5)[:, None, None]      # the courses of tiles, too small for that picture
Image.fromarray(np.clip(r, 0, 255).astype(np.uint8)).save(D/'tiles_flat.png')
