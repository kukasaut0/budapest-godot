"""eiffel: see measures/eiffel.json"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
from facade import *
h = House('eiffel', 2931014); h.build()
h.save()
