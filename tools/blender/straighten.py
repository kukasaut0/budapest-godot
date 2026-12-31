"""Turns a slanted photo of a front into a straight, true-to-scale one, to count and measure on:
  python -I tools/blender/straighten.py photo.jpg out.jpg LENGTH HEIGHT  x,y x,y x,y x,y
The four points are pixels in the photo: top left, top right, bottom right, bottom left of a rectangle on the wall that is LENGTH x HEIGHT metres.
Lines are drawn every metre, thicker and numbered every five."""
import sys
import numpy as np
from PIL import Image, ImageDraw
src, out, L, H = sys.argv[1], sys.argv[2], float(sys.argv[3]), float(sys.argv[4]); p = [tuple(map(float, a.split(','))) for a in sys.argv[5:9]]
k = min(1500/L, 900/H); w, h = round(L*k), round(H*k); A, b = [], []
for (x, y), (u, v) in zip(((0, 0), (w, 0), (w, h), (0, h)), p): A += [[x, y, 1, 0, 0, 0, -u*x, -u*y], [0, 0, 0, x, y, 1, -v*x, -v*y]]; b += [u, v]
im = Image.open(src).convert('RGB').transform((w, h), Image.PERSPECTIVE, np.linalg.solve(np.array(A), np.array(b)), Image.BICUBIC); d = ImageDraw.Draw(im)
for m in range(int(L)+1): d.line([(m*k, 0), (m*k, h if m % 5 == 0 else 8)], fill='yellow', width=1); m % 5 or d.text((m*k+3, 2), str(m), fill='yellow')
for m in range(int(H)+1): d.line([(0, h-m*k), (w if m % 5 == 0 else 8, h-m*k)], fill='yellow', width=1); m % 5 or d.text((3, h-m*k-12), str(m), fill='yellow')
im.save(out)
