"""What is being built: the core (inner city and XII district, the hand-made part) or one block of the rest of the city.
A block has its own <osm_dir> with a block.json written by blocks.py; without one it is the core. Import after sys.argv is set."""
import json, sys
from pathlib import Path
_f = Path(sys.argv[1])/'block.json' if len(sys.argv) > 1 else None
BLOCK = json.loads(_f.read_text()) if _f and _f.exists() else None
CORE = BLOCK is None
def seed(k): return k if CORE else [k, BLOCK['id']]      # or every block would have the same pattern of trees
