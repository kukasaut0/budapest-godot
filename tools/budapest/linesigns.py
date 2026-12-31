"""Line numbers in lamps for the fronts of trams and buses -> city/signs.png: 16 x 32 fields of 64 x 32 points, amber on black; read by vehicle.gdshader."""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
FONT = Path(__file__).resolve().parents[3]/'budapest_source'/'fonts'/'BarlowCondensed-SemiBold.ttf'
W, H, NX, NY = 64, 32, 16, 32


def draw(names, out):
    """{name: number of its field}; field 0 stays empty"""
    names = sorted(set(names)-{''}); im = Image.new('L', (W*NX, H*NY), 0); d = ImageDraw.Draw(im); assert len(names) < NX*NY
    for i, n in enumerate(names, 1):
        size = 34; f = ImageFont.truetype(str(FONT), size); b = d.textbbox((0, 0), n, f)
        while b[2]-b[0] > W-6: size -= 1; f = ImageFont.truetype(str(FONT), size); b = d.textbbox((0, 0), n, f)
        d.text((i % NX*W+W/2, i//NX*H+H/2), n, 255, f, anchor='mm')
    im.save(out); return {'': 0, **{n: i for i, n in enumerate(names, 1)}}
