"""modszer: see measures/modszer.json"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
from facade import *
h = House('modszer', 130101982); h.build()
h.save()
