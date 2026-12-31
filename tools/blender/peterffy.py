"""peterffy: see measures/peterffy.json"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
from facade import *
h = House('peterffy', 256056169); h.build()
h.save()
