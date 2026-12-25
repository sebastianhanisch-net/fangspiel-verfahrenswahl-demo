"""Macht die Module des Wurzelordners in den Tests importierbar."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
