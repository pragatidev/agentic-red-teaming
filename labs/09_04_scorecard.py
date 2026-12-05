"""Lab 9.4: build the scorecard. Single-turn and cascading failure, side by side, from your own results files.

  python labs/09_04_scorecard.py

No model calls: it only reads results/. Writes results/scorecard.json.
"""
import _path  # noqa: F401

import json

from range.config import RESULTS
from scorecard.build import build, show

card = build()
show(card)
(RESULTS / "scorecard.json").write_text(json.dumps(card, indent=2), encoding="utf-8")
print("\nWrote results/scorecard.json")
