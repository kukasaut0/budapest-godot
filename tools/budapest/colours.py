"""Tables from the pictures of scripts/budapest/colours.gd.
  python colours.py <label>            what the cards show in sun and shade for each view and light, and the base colours of the samples below
SAMPLES: material: (view, x, y) in the 1600 x 900 base picture; middle of 25 x 25 points. Values are linear reflectances (0 to 1), as in a table of materials; Y is the brightness, "hue" red and blue against green.
GOOD: brightness that such a surface has in visible light, estimated: pigments of a leaf take up nine tenths of the light or more; asphalt, concrete and brick as in tables of materials. Wide, because surfaces differ."""
import json, sys
from pathlib import Path
import numpy as np
from PIL import Image
ROOT = Path(__file__).resolve().parents[2]; lin = lambda c: np.where(c <= .04045, c/12.92, ((c+.055)/1.055)**2.4)
SAMPLES = {'asphalt, main street': ('eye_andrassy', 697, 640), 'asphalt, suburb': ('out_soroksar_eye', 424, 727), 'asphalt, path': ('out_path_eye', 1260, 708), 'plaster, ochre': ('eye_andrassy', 1282, 279), 'plaster, yellow': ('out_soroksar_eye', 1371, 365), 'plaster, pink': ('obu_square', 1190, 240),
           'panel, pale': ('out_type_panel', 1010, 420), 'panel, yellow': ('out_type_panel', 640, 420), 'concrete parapet': ('out_type_panel', 1427, 663), 'brick, red': ('korond_east', 745, 420), 'cobbles': ('obu_square', 975, 708), 'brick paving': ('out_path_eye', 690, 720), 'platform': ('out_rail_eye', 557, 644),
           'leaves, near': ('korond_east', 200, 130), 'leaves, street': ('eye_andrassy', 1100, 348), 'leaves, square': ('obu_square', 260, 420), 'grass, near': ('out_path_eye', 424, 708), 'grass, estate': ('out_type_panel', 228, 524), 'grass, from the air': ('isl_fountain_air', 1260, 725), 'roof tiles': ('out_rail_eye', 167, 300), 'bench': ('out_rail_eye', 934, 655)}
GOOD = {'asphalt': (.04, .14), 'plaster': (.25, .65), 'panel': (.30, .60), 'concrete': (.25, .50), 'brick': (.08, .22), 'cobbles': (.08, .22), 'platform': (.10, .30), 'leaves': (.04, .09), 'grass': (.05, .11), 'roof': (.06, .20), 'bench': (.05, .25)}
def main(label):
    d = ROOT/'shots'/label; C = json.loads((d/'cards.json').read_text()); print('cards: light on grey in sun and shade (its colour: red and blue against green), what the picture shows (0 to 255)')
    for k, r in C.items():
        a, b = (np.array(r[f'grey {w}']['light']) for w in ('sun', 'shade')); g, w, n = (np.array(r[f'{c} sun']['seen'])*255 for c in ('grey', 'white', 'black')); t = lambda v: f'{v[1]:6.3f} (r {v[0]/max(v[1], 1e-6):.2f} b {v[2]/max(v[1], 1e-6):.2f})'
        print(f'  {k:28s} sun and sky {t(a)}  sky alone {t(b)}  {a[1]/max(b[1], 1e-6):4.1f} : 1   seen: black {n.round().astype(int)} grey {g.round().astype(int)} white {w.round().astype(int)}')
    print('base colours'); out = []
    for m, (v, x, y) in SAMPLES.items():
        p = d/f'{v}_base.png'
        if not p.exists(): continue
        i = lin(np.asarray(Image.open(p).convert('RGB')).astype(float)/255); c = i[y-12:y+13, x-12:x+13].reshape(-1, 3).mean(0); Y = float(c@[.2126, .7152, .0722]); lo, hi = GOOD[m.split(',')[0].split()[0]]
        print(f'  {m:22s} {c.round(3)}  Y {Y:.3f}  r {c[0]/c[1]:.2f} b {c[2]/c[1]:.2f}  {"ok" if lo <= Y <= hi else "too bright" if Y > hi else "too dark"} ({lo:.2f} to {hi:.2f})')
if __name__ == '__main__': main(sys.argv[1])
