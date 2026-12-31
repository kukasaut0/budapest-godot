"""Straightens two photographs of the Academy of Sciences into drawings in metres. front.jpg (the middle, from its column capitals, balcony and cornices) gives the whole middle
front, u from the west corner; far.jpg (the whole south front from across the square) gives one bay of the west wing. Both cameras were solved, then stored here."""
from pathlib import Path
import json
import numpy as np
from PIL import Image
import atlas

D = Path(__file__).resolve().parents[3]/'budapest_source/photos/mta'
F = atlas.Frame(atlas.config('mta')['frame'])
FRONT = {"eye": [24.336099, 36.90184, 6.287774], "ang": [0.173203, 0.221902, 0.00726], "f": 3033.099241, "shift": [240.314399, 77.414429], "look": [0, -1], "size": [3648, 2736]}
FAR = {"eye": [-169.3759, 477.820102, 8.559389], "ang": [-0.360338, 0.007871, 0.002914], "f": 32527.157226, "shift": [27.429925, 396.464471], "look": [0, -1], "size": [5184, 2942]}

a = atlas.straight(F, {'cam': FRONT}, Image.open(D/'front.jpg').convert('RGB'), -1, 33, -1, 34, .3, 60)
# the parked cars: the wall just above them is turned down over them (origin 60, 2040; 60 px/m)
top = a.crop((0, 2040-int(5.8*60), a.width, 2040-int(2.9*60))).transpose(Image.FLIP_TOP_BOTTOM); a.paste(top, (0, 2040-int(2.9*60))); a.save(D/'front_flat.png')
b = np.array(atlas.straight(F, {'cam': FAR}, Image.open(D/'far.jpg').convert('RGB'), -5.63, -2.03, 8, 21.6, -8.2, 60), float)
# the far photograph was taken under another sky: its stone is brought to the colour of the near one's
def stone(x): v = np.asarray(x, float).reshape(-1, 3); v = v[v.sum(1) > np.percentile(v.sum(1), 50)]; return np.median(v, 0)
Image.fromarray(np.clip(b*(stone(a.crop((0, 2040-int(30.4*60), a.width, 2040-int(10*60))))/stone(b)), 0, 255).astype(np.uint8)).save(D/'wing_flat.png')
