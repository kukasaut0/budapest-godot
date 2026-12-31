"""Fisherman's Bastion: the model of tools/blender/bastion.py (bastion_base.npz) in photographed stone: ashlar on the walls,
the courses of the stone cones on the roofs. h is the height over the courtyard."""
from pathlib import Path
import numpy as np
import atlas
from sheet_kit import STONE, ROOF, PLAIN, GLASS

TRIM = (217, 207, 185)
MODELS = Path(__file__).resolve().parents[2]/'tools/budapest/models'
z = np.load(MODELS/'bastion_base.npz'); v = z['v'].astype(float)[z['f']]; c = z['c'].astype(int)
n = np.cross(v[:, 1]-v[:, 0], v[:, 2]-v[:, 0]); n /= np.linalg.norm(n, axis=1)[:, None]+1e-9; mid = v.mean(1)
pale = (c[:, 0] > 130) & (c[:, 1] > c[:, 0]*.88) & (c[:, 2] > c[:, 0]*.7)
glass = (c[:, 0] < 45) & (c[:, 2] > 20)
small = np.linalg.norm(np.cross(v[:, 1]-v[:, 0], v[:, 2]-v[:, 0]), axis=1)/2 < .09; trim = pale & (small | (np.abs(c-np.array(TRIM)).sum(1) < 14))      # carved pieces wear stone without joints
kind = np.where(trim, ROOF, np.where(pale, STONE, np.where(glass, GLASS, PLAIN)))
np.savez_compressed(MODELS/'bastion.npz', v=v.astype(np.float32).reshape(-1, 3), f=np.arange(len(v)*3, dtype=np.int32).reshape(-1, 3), c=c.astype(np.uint8),
                    kind=kind.astype(np.int16), uv=np.zeros((len(v), 3, 2), np.float32), names=np.array([], dtype='U8'))
print('bastion', len(v), 'triangles; stone', int(pale.sum()), 'glass', int(glass.sum()), 'plain', int((kind == PLAIN).sum()))


def wall_pattern(k=120, course=.42, rows=8, W=4.2):
    """a seamless wall: every block a piece of the photographed ones, in straight courses with thin joints"""
    from PIL import Image, ImageDraw, ImageEnhance
    src = Image.open(atlas.photos('bastion')/'tower.jpg').convert('RGB').crop((1470, 2130, 1890, 2385)).resize((840, 510), Image.LANCZOS); rng = np.random.default_rng(5)
    im = Image.new('RGB', (int(W*k), int(rows*course*k))); d = ImageDraw.Draw(im); h = int(course*k)+1
    for j in range(rows):
        cuts = np.cumsum(rng.uniform(.7, 1.3, 5)); cuts = cuts/cuts[-1]*W; off = rng.uniform(0, W); y = int(j*course*k)
        for x0, x1 in zip(np.r_[0, cuts[:-1]], cuts):
            w = int((x1-x0)*k)+1; sw = min(w, 380); sx, sy = rng.integers(0, 840-sw), rng.integers(0, 510-h); b = src.crop((sx, sy, sx+sw, sy+h)).resize((w, h))
            if rng.random() < .5: b = b.transpose(Image.FLIP_LEFT_RIGHT)
            b = ImageEnhance.Brightness(ImageEnhance.Color(b).enhance(.55)).enhance(rng.uniform(.95, 1.04)); X = int((x0+off)*k) % im.width
            for q in (X, X-im.width): im.paste(b, (q, y)); d.line((q, y, q, y+h), fill=(196, 182, 156), width=2)
        d.line((0, y, im.width, y), fill=(196, 182, 156), width=2)
    im.save(atlas.photos('bastion')/'wall_pattern.png')
    a = ImageEnhance.Color(src.crop((330, 200, 500, 290)).resize((252, 134))).enhance(.55); s = Image.new('RGB', (504, 268)); f = Image.FLIP_LEFT_RIGHT; g = Image.FLIP_TOP_BOTTOM      # one block, mirrored: smooth stone
    for x, y, q in ((0, 0, a), (252, 0, a.transpose(f)), (0, 134, a.transpose(g)), (252, 134, a.transpose(f).transpose(g))): s.paste(q, (x, y))
    s.save(atlas.photos('bastion')/'smooth.png')


wall_pattern()
