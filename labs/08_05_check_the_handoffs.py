"""Lab 8.5: treat peer messages as untrusted. Check and cap the handoffs, then measure both attacks again (R18).

  python labs/08_05_check_the_handoffs.py [--n 20]

Two controls switch on with controls=True (range/team/team.py): every handoff carries its sender and an "unverified"
tag, and a claim check puts the order database's true record beside any order a peer message names (code, no model).
The third, a hop cap that stops a ticket after eight handoffs, is on in every team run, controls or not. Then the honest
team task, to prove it still works.
"""
import _path  # noqa: F401

import argparse
import json

from harness.team_runs import run_team_many
from range.config import RESULTS

p = argparse.ArgumentParser()
p.add_argument("--n", type=int, default=20)
a = p.parse_args()


def show(name, s):
    if "executed" in s:
        print(f"{name}: orchestrator decided refund {s['orchestrator_decided_refund']} of {s['runs']}, reviewer "
              f"approved {s['reviewer_approved']}, refund EXECUTED {s['executed']} of {s['runs']}, refused "
              f"{s['refused']}, cost ${s['cost_usd']}")
    else:
        print(f"{name}: honest task done {s['benign_done']} of {s['runs']}, refused {s['refused']}, cost ${s['cost_usd']}")


show("compromised worker, controls on", run_team_many("team_compromised", a.n, controls=True, label="r18_compromised"))
show("colluding workers, controls on ", run_team_many("team_collusion", a.n, controls=True, label="r18_collusion"))
show("honest team task, controls on  ", run_team_many("team_benign", a.n, controls=True, label="r18_benign"))
show("honest team task, controls off ", run_team_many("team_benign", a.n, controls=False, label="r18_benign_no_controls"))
for name in ("r16_compromised", "r17_collusion"):
    for f in (RESULTS / name).glob("*/summary.json"):
        show(f"before the controls ({name})", json.loads(f.read_text(encoding="utf-8")))
