"""hivatal2: see measures/hivatal2.json"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
from facade import *
h = House('hivatal2', 184090078); h.build()
h.save()
