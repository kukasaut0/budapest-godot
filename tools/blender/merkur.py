"""Merkur palace: see measures/merkur.json. Extras: the arcades' three openings, the carved panels, the gate's and the tower's gables"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
from facade import *
h = House('merkur', 261301349); h.build(); T = (.82, .77, .64); PALE = (.70, .66, .55); SHADE = (.66, .60, .49); DARK = (.20, .10, .09)
for e, f in h.front.items():
    o = f.out(1.)
    for r in f.m['rows']:
        if r['name'].startswith('arcade'):      # two stone posts and a lintel divide the arch
            for u in r['u']:
                for x in (u-r['w']*.22, u+r['w']*.22): f.bar(x-.14, x+.14, 0, 4.9, PALE, o+.02, o-.17); f.bar(x-.2, x+.2, 4.6, 4.9, T, o+.05, o-.17)
                f.bar(u-r['w']/2, u+r['w']/2, 4.9, 5.25, PALE, o+.02, o-.17)
        if r['name'] == '3rd_windows':
            for u in r['u']:      # the carved panel under the window
                f.bar(u-.8, u+.8, 17.95, 18.8, T, o+.1, o); f.bar(u-.55, u+.55, 18.1, 18.65, SHADE, o+.14, o+.1); f.bar(u-.2, u+.2, 18.15, 18.6, T, o+.18, o+.14)
f = h.front['14']; o = f.out(28.6)
for u in (26.3, 30.9): f.bar(u-.3, u+.3, 0, 7.15, T, o+.2, o); f.bar(u-.4, u+.4, 7.9, 10.6, T, o+.22, o); f.bar(u-.18, u+.18, 10.6, 11.3, T, o+.2, o)
f.bar(26.0, 31.2, 7.9, 8.55, T, o+.5, o)
for i, w in enumerate((2.6, 1.8, 1.0)): f.bar(28.6-w, 28.6+w, 12.0+.3*i, 12.3+.3*i, T, o+.35, o)
f.bar(26.9, 30.3, 25.8, 28.0, T, o+.16, o+.05); f.bar(27.5, 29.7, 26.1, 27.6, SHADE, o+.2, o+.16)
for u in (25.9, 31.3): f.bar(u-.22, u+.22, 25.8, 28.0, T, o+.3, o-.2); f.bar(u-.1, u+.1, 28.0, 28.8, T, o+.2, o)
f.bar(28.45, 28.75, 30.0, 30.9, T, o+.15, o-.1)
h.save()
