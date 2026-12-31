"""almassy: see measures/almassy.json"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
from facade import *
h = House('almassy', 254044424); h.build()
h.save()
