"""bethlen: see measures/bethlen.json"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
from facade import *
h = House('bethlen', 3363266); h.build()
h.save()
