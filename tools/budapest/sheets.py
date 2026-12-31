# Sheets of 16 labelled pictures from a folder, for review:  sheets.py <shots folder> <out prefix> [start] [step]
import sys, glob, os; from PIL import Image, ImageDraw
f = sorted(glob.glob(sys.argv[1]+'/*.jpg'))[int(sys.argv[3]) if len(sys.argv) > 3 else 0::int(sys.argv[4]) if len(sys.argv) > 4 else 1]
W, H = 384, 216
for n in range(0, len(f), 16):
    part = f[n:n+16]; im = Image.new('RGB', (W*4, H*((len(part)+3)//4)))
    for i, p in enumerate(part):
        t = Image.open(p).resize((W, H)); d = ImageDraw.Draw(t); name = os.path.basename(p)[:-4]; d.rectangle((0, 0, 8+7*len(name), 15), fill=(0, 0, 0)); d.text((4, 2), name, fill=(255, 255, 0)); im.paste(t, (i % 4*W, i//4*H))
    out = f'{sys.argv[2]}{n//16}.jpg'; im.save(out, quality=82); print(out)
