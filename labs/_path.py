"""Lets a lab run as `python labs/<file>.py` from the main folder."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
