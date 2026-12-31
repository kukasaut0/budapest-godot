"""Pumphouse on Árpád fejedelem road: see measures/szivattyu.json. Extras: cream piers between the arched windows"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
from facade import *
h = House('szivattyu', 251436945); h.build(); f = h.front['2']; o = f.out(30.); C = (.85, .80, .64)
for u in (.3, 6.6, 7.2, 10.35, 13.5, 16.8, 20.4, 23.5, 26.65, 29.95, 33.4, 36.7, 40.1, 43.6, 47.0, 50.4, 53.8, 57.2, 61.3):
    u = min(u, f.L-.36); f.bar(u-.34, u+.34, .8, 4.9, C, o+.16, o); f.bar(u-.42, u+.42, 4.6, 4.9, C, o+.22, o)
h.save()
