"""kaszino: see measures/kaszino.json"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
from facade import *
h = House('kaszino', 18027476); h.build(); h.save()
