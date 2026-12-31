"""Bright stars for the night sky -> assets/budapest/stars.bin (direction in the sky, magnitude, colour index B-V; 5 float32 each).
usage: stars.py <stars.6.json>   (d3-celestial by Olaf Frohn, BSD licence, github.com/ofrohn/d3-celestial, data/stars.6.json)"""
import json, sys
from pathlib import Path
import numpy as np
F = json.load(open(sys.argv[1]))['features']; R = []
for f in F:
    a, d = np.radians(f['geometry']['coordinates'][:2]); m = f['properties']['mag']
    if m < 4.8 and np.degrees(d) > -42: R.append((np.cos(d)*np.cos(a), np.cos(d)*np.sin(a), np.sin(d), m, float(f['properties'].get('bv') or .5)))
p = Path(__file__).resolve().parents[2]/'assets/budapest/stars.bin'; np.asarray(R, np.float32).tofile(p); print('stars', len(R))
