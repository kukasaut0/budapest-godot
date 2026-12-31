"""One sheet of pictures from shots/<label>, two in a row:  python sheet.py <label> <out.jpg> <views ...>"""
import sys
from pathlib import Path
from PIL import Image, ImageDraw
L, out, *K = sys.argv[1:]; D = Path(__file__).resolve().parent.parent.parent/'shots'/L; im = Image.new('RGB', (1600, 450*((len(K)+1)//2))); d = ImageDraw.Draw(im)
for i, k in enumerate(K): im.paste(Image.open(D/f'{k}.jpg').resize((800, 450)), (i%2*800, i//2*450)); d.text((i%2*800+8, i//2*450+6), k, fill=(255, 0, 0))
im.save(out, quality=86)
