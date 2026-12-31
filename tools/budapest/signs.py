"""Shop sign words: assets/budapest/signs.png, 2 columns x 16 rows of generic Hungarian shop words (no brands).
usage: signs.py <project>   Lettering: Aileron (CC0), the font built into Pillow."""
import sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
W = '''PÉKSÉG KÁVÉZÓ KÖNYVESBOLT VIRÁG GYÓGYSZERTÁR ÉTTEREM CUKRÁSZDA FODRÁSZ OPTIKA ÉKSZER CIPŐ RUHA PAPÍR-ÍRÓSZER BOROZÓ SÖRÖZŐ ÉLELMISZER
ZÖLDSÉG-GYÜMÖLCS HENTES AJÁNDÉK JÁTÉK ANTIKVÁRIUM ÓRÁS KULCSMÁSOLÁS BÚTOR VARRODA TEAHÁZ KERÉKPÁR HANGSZER FOTÓ ILLATSZER ÜVEGES GALÉRIA'''.split()
assert len(W) == 32
w, h = 512, 64; im = Image.new('L', (2*w, 16*h), 0); d = ImageDraw.Draw(im)
BASE = {'Á': 'A', 'É': 'E', 'Í': 'I', 'Ó': 'O', 'Ö': 'O', 'Ő': 'O', 'Ú': 'U', 'Ü': 'U', 'Ű': 'U'}
for i, t in enumerate(W):
    plain = ''.join(BASE.get(c, c) for c in t); size = 44
    while ImageFont.load_default(size).getlength(plain) > w-24: size -= 1
    f = ImageFont.load_default(size); u = size/44; x0 = (i % 2)*w+(w-f.getlength(plain))/2; box = d.textbbox((0, 0), 'E', font=f); y0 = (i//2)*h+h-7-box[3]; top = y0+box[1]
    d.text((x0, y0), plain, font=f, fill=255)
    for k, c in enumerate(t):      # the built-in font has no accented letters
        if c not in BASE: continue
        m = x0+f.getlength(plain[:k])+f.getlength(plain[k])/2; line = lambda x: d.line([(x-3*u, top-4*u), (x+4*u, top-13*u)], fill=255, width=max(3, round(4*u)))
        if c in 'ÁÉÍÓÚ': line(m)
        elif c in 'ŐŰ': line(m-6*u); line(m+6*u)
        else:
            for x in (m-7*u, m+7*u): d.ellipse([x-3*u, top-11*u, x+3*u, top-5*u], fill=255)
im.save(Path(sys.argv[1])/'assets/budapest/signs.png'); print('signs', im.size)
