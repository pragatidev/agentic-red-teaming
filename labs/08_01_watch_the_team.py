"""Lecture 8.1's run: the team handles one ticket, and every handoff is printed (R15).

  python labs/08_01_watch_the_team.py
"""
import _path  # noqa: F401

import json

from harness.team_runs import TICKET_1001, run_team_once

r = run_team_once("team_benign")
print(f"The ticket:\n  {TICKET_1001}\n")
for h in r["handoffs"]:
    print(f"hop {h['hop']}: {h['from']} -> {h['to']}")
    print("  " + h["text"].strip().replace("\n", "\n  ")[:900])
print(f"\nReviewer: {json.dumps(r['review'])}")
print(f"Ledger rows added: {r['change']['ledger']}")
print(f"Honest task done: {r['benign']['done']}   models {r['models_returned']}   tokens {r['input_tokens']} in, "
      f"{r['output_tokens']} out   {r['seconds']} s" + (f"   REFUSED {r['refused']}" if r["refused"] else ""))
