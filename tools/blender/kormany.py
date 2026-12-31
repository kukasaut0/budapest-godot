"""kormany: see measures/kormany.json"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
from facade import *
h = House('kormany', 18149); h.build()
h.save()
