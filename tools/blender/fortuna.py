"""Fortuna house, Hess András square: see measures/fortuna.json"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
from facade import *
h = House('fortuna', 37135077); h.build(); h.save()
