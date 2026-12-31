"""petofi: see measures/petofi.json"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
from facade import *
h = House('petofi', 3363332); h.build()
h.save()
