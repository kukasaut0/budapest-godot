"""The National Bank from two photographs: the upper storeys of the front from across Szabadság tér (the viewer's right half, mirrored,
as trees hide the left) and one corner bay with its reliefs from close by, for all the corner bays; s and h as tools/blender/mnb.py lays them out."""
import numpy as np
from PIL import Image
import atlas
D = atlas.photos('mnb'); STONE = np.array((194, 173, 138), np.uint8)


def sheet(name, S0, S1, TOPH, S, x, y, tint=(1, 1, 1), sky=False):
    a = np.array(Image.open(D/name[0]).convert('RGB').resize(name[1], Image.LANCZOS))
    w, h = int((S1-S0)*S), int(TOPH*S); s, H = np.meshgrid(S0+(np.arange(w)+.5)/S, TOPH-(np.arange(h)+.5)/S)
    out = a[np.clip(y(s, H).astype(int), 0, a.shape[0]-1), np.clip(x(s, H).astype(int), 0, a.shape[1]-1)]
    if sky:
        c = out.astype(int); out[(c[..., 2] > c[..., 0]+10) & (c.sum(2) > 540)] = STONE
    return Image.fromarray(np.clip(out*np.array(tint), 0, 255).astype(np.uint8))


dx = lambda s: np.interp(np.abs(s), [0, 7, 27.05, 33], [0, 217, 700, 835])
HS = [0, 17.5, 18.4, 20.4, 21.6, 23.2, 27.7, 31]


def upper(s, h):
    d = dx(s); y = np.interp(h, HS, [1150, 705, 682, 631, 619, 576, 448, 323])-(700-d)*.06
    middle = np.interp(h, [23.2, 28.35, 31], [536, 365, 277])     # the middle gable stands higher
    return np.where((d < 150) & (h > 23.2), middle, y)


sheet(('front.jpg', (2212, 1659)), -33, 33, 31, 32, lambda s, h: 1101+dx(s), upper, (.93, .88, .81), sky=True).save(D/'front_flat.png')
sheet(('frieze.jpg', (2353, 1568)), -6, 6, 17, 96, lambda s, h: np.clip(1140+170*s, 135, np.where(h > 12.7, 2055, 2130)),
      lambda s, h: 1275-185*(h-9.2), (.88, .91, .93)).save(D/'bay_flat.png')

