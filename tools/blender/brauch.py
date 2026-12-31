"""brauch: see measures/brauch.json"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
from facade import *
h = House('brauch', 230057549); h.build()
h.save()
