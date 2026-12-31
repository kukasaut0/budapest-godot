"""Straightens a photograph of one of Nyugati's front pavilions into drawings in metres (u to the right from its middle, h up from the pavement). The camera was solved from the iron
colonettes, the arches and the gallery floor, the pavilion 21.6 m between its corner colonettes; the corner bays stand 0.8 m before the middle. The picture is shifted as well as
turned, so the lens centre is free in the solution. The two pavilions are alike and both wear this photograph."""
from pathlib import Path
import numpy as np
from PIL import Image

D = Path(__file__).resolve().parents[3]/'budapest_source/photos/termini_nyugati'
CAM = [21.74, 35.61, 1.762, -.548, .107, -.009, 5.13, -.13, .37]     # x, y, z, yaw, pitch, roll, f/1000, lens centre off/1000


def cam(p, q, size):
    q = np.array(q, float)-p[:3]; c, s = np.cos(p[3]), np.sin(p[3]); x, d = q[:, 0]*c+q[:, 1]*s, -q[:, 1]*c+q[:, 0]*s
    c, s = np.cos(p[4]), np.sin(p[4]); y, d = q[:, 2]*c-d*s, d*c+q[:, 2]*s; f = p[6]*1000; x, y = f*x/d, -f*y/d; c, s = np.cos(p[5]), np.sin(p[5])
    return np.stack((size[0]/2+p[7]*1000+x*c-y*s, size[1]/2+p[8]*1000+x*s+y*c), 1)


def plane(name, e, u0, u1, h0, h1, k):
    im = Image.open(D/'pav.jpg').convert('RGB'); s = (int((u1-u0)*k), int((h1-h0)*k)); dst = cam(CAM, [(u, e, h) for u, h in ((u0, h0), (u1, h0), (u1, h1), (u0, h1))], im.size); A = []
    for (x, y), (u, v) in zip([(0, s[1]), s, (s[0], 0), (0, 0)], dst): A += [[x, y, 1, 0, 0, 0, -u*x, -u*y, -u], [0, 0, 0, x, y, 1, -v*x, -v*y, -v]]
    B = np.linalg.svd(np.array(A))[2][-1]; im.transform(s, Image.PERSPECTIVE, tuple((B/B[8])[:8]), Image.BICUBIC).save(D/f'{name}_flat.png')


plane('mid', 0, -12, 12, 0, 27, 60); plane('side', .8, -12, 12, 0, 27, 60); plane('tower', -2.2, -12, 12, 16, 40, 60)

# whatever stands in front is painted out, in metres (u, h) on the drawings (origin 720,1620; 60 px/m)
def box_(u0,u1,h0,h1): return (int(round(720+u0*60)), int(round(1620-h1*60)), int(round(720+u1*60)), int(round(1620-h0*60)))
def patch(name, edits):
    from PIL import Image
    path=D/f'{name}_flat.png'; im=Image.open(path).convert('RGB')
    for src, to, flip in edits:
        a=im.crop(box_(*src))
        if flip=='x': a=a.transpose(Image.FLIP_LEFT_RIGHT)
        if flip=='y': a=a.transpose(Image.FLIP_TOP_BOTTOM)
        im.paste(a, box_(to[0], to[0], to[1], to[1])[:2])
    im.save(path)
# side: the clean right corner bay's traffic light is mirrored away, the street's feet become the wall above, then the bay takes the left one's place too
patch('side', [((8.38,9.7,1.9,4.0), (7.06,4.0), 'x'), ((5.8,11.0,2.0,4.0), (5.8,2.0), 'y'), ((5.8,11.0,0,19.0), (-11.2,19.0), '')])
# mid: the right door stands in for the middle one behind the signals; then the feet
patch('mid', [((2.45,4.95,0,5.4), (-1.3,5.4), ''), ((-6.3,6.15,2.2,4.4), (-6.3,2.2), 'y')])
