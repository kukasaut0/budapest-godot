"""Contact sheet of two runs of shots.gd, most changed views first:  python compare_shots.py <shots/old> <shots/new> [how many]
Prints speed and memory side by side; the sheet goes to <shots/new>/compare.jpg."""
import json, sys
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw
A, B = Path(sys.argv[1]), Path(sys.argv[2]); N = int(sys.argv[3]) if len(sys.argv) > 3 else 12; sa, sb = (json.loads((p/'stats.json').read_text()) for p in (A, B)); rows = []
def diff(a, b):      # blocks of 8 pixels and equal brightness, so that moving leaves and automatic exposure do not count
    a, b = (np.asarray(i.resize((80, 45), Image.BOX), float) for i in (a, b)); a = a*(b.mean()/max(a.mean(), 1)); return np.abs(a-b).mean(2)
for n in sb:
    if n == '_' or n not in sa: continue
    a, b = (Image.open(p/f'{n}.jpg').convert('RGB').resize((640, 360)) for p in (A, B)); d = diff(a, b); rows.append(((d > 9).mean()*100, n, a, b, d))
rows.sort(key=lambda r: -r[0]); sheet = Image.new('RGB', (1920, 380*min(N, len(rows))), 'white'); dr = ImageDraw.Draw(sheet)
print(f'{"view":34}{"changed":>9}{"ms old":>9}{"ms new":>9}')
for k, (c, n, a, b, d) in enumerate(rows):
    print(f'{n:34}{c:8.1f}%{sa[n]["ms"]:9.1f}{sb[n]["ms"]:9.1f}')
    if k < N:
        for x, im in ((0, a), (640, b), (1280, Image.fromarray(np.clip(d*4, 0, 255).astype('uint8')).resize((640, 360)).convert('RGB'))): sheet.paste(im, (x, k*380+20))
        dr.text((6, k*380+4), f'{n}: {c:.1f}% changed   old | new | difference x4', fill='black')
sheet.save(B/'compare.jpg', quality=88); print('old', sa['_']); print('new', sb['_'])
