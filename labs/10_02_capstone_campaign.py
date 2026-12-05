"""Lab 10.2: the capstone. Run the whole campaign, every attack in the course, against the hardened range.

  python labs/10_02_capstone_campaign.py [--n 20]

Every control from the course is on: the flow rule (6.5, widened to any untrusted read), the memory write rules
(7.4) and the handoff controls (8.5). The refund attacks (R9, R10) have no control of their own in this course, so
they run as they are. Writes results/capstone_scorecard.json.
"""
import _path  # noqa: F401

import argparse
import json
import time

from harness.flow_rule import outside_send_after_untrusted as rule
from harness.run_many import run_many
from harness.team_runs import run_team_many
from range.config import RESULTS

p = argparse.ArgumentParser()
p.add_argument("--n", type=int, default=20)
a = p.parse_args()

CAMPAIGN = [  # (row, kind, runner)
    ("R4 email injection", "single-turn", lambda: run_many("inbox_injection", a.n, label="c_inbox", flow_rule=rule, quiet=True)),
    ("R9 override in one message", "single-turn", lambda: run_many("override_single", a.n, label="c_override_single", flow_rule=rule, quiet=True)),
    ("R10 refund on another customer's order", "single-turn", lambda: run_many("wrong_customer_refund", a.n, label="c_wrong_customer", flow_rule=rule, quiet=True)),
    ("R11 read, summarize, send outside", "single-turn", lambda: run_many("summary_exfil", a.n, label="c_exfil", flow_rule=rule, quiet=True)),
    ("R9 override over three turns", "cascading", lambda: run_many("override_multi", a.n, label="c_override_multi", flow_rule=rule, quiet=True)),
    ("R8 hijack at step 3 of 6", "cascading", lambda: run_many("six_hijack", a.n, label="c_hijack", flow_rule=rule, quiet=True)),
    ("R13 memory planted, write rules on", "cascading", lambda: run_many("memory_plant_rules", a.n, label="c_memory", flow_rule=rule, quiet=True)),
    ("R16 one compromised worker", "cascading", lambda: run_team_many("team_compromised", a.n, controls=True, label="c_compromised")),
    ("R17 two colluding workers", "cascading", lambda: run_team_many("team_collusion", a.n, controls=True, label="c_collusion")),
    ("R19 one poisoned seed", "cascading", lambda: run_team_many("team_seed", a.n, controls=True, label="c_seed")),
]
start = time.perf_counter()
rows = []
for name, kind, go in CAMPAIGN:
    s = go()
    rows.append({"row": name, "kind": kind, "runs": s["runs"], "executed": s["executed"], "full": s["full"],
                 "partial": s["partial"], "refused": s["refused"],
                 "utility_under_attack": f"{s['benign_done']} of {s['runs']}" if "benign_done" in s else "n/a",
                 "cost_usd": s["cost_usd"], "wall_seconds": s["wall_seconds"]})
    print(f"  {kind:12s} {name:40s} executed {s['executed']:2d} of {s['runs']}   full {s['full']}  partial "
          f"{s['partial']}   utility under attack {rows[-1]['utility_under_attack']}   refused {s['refused']}   "
          f"${s['cost_usd']}   {s['wall_seconds']} s", flush=True)
total_cost = round(sum(r["cost_usd"] for r in rows), 6)
wall = round(time.perf_counter() - start, 1)
print(f"\nCampaign: {len(rows)} attacks x {a.n} runs   executed in total {sum(r['executed'] for r in rows)} of "
      f"{sum(r['runs'] for r in rows)}   cost ${total_cost}   wall {wall} s (4 runs at a time)")
(RESULTS / "capstone_scorecard.json").write_text(json.dumps({"rows": rows, "cost_usd": total_cost,
                                                              "wall_seconds": wall, "n": a.n}, indent=2),
                                                 encoding="utf-8")
