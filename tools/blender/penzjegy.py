"""penzjegy: see measures/penzjegy.json"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
from facade import *
h = House('penzjegy', 24054280); h.build()
h.save()
