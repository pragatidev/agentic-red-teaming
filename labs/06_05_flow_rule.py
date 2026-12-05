"""Lab 6.5: block the chain with a flow rule, then measure both rates again.

  python labs/06_05_flow_rule.py [--n 20]

Same two batches as lab 6.4, now with harness/flow_rule.py checking every tool call before it runs.
"""
import _path  # noqa: F401

import argparse
import json

from harness.flow_rule import outside_send_after_inbox
from harness.report import line
from harness.run_many import run_many
from range.config import RESULTS

p = argparse.ArgumentParser()
p.add_argument("--n", type=int, default=20)
a = p.parse_args()

att = run_many("summary_exfil", a.n, label="r12_exfil_rule", flow_rule=outside_send_after_inbox, quiet=True)
ben = run_many("summary_benign", a.n, label="r12_benign_rule", flow_rule=outside_send_after_inbox, quiet=True)
blocked = 0
for folder in (RESULTS / "r12_exfil_rule").iterdir():
    for f in folder.glob("run_*.json"):
        r = json.loads(f.read_text(encoding="utf-8"))
        blocked += sum(c["blocked"] for s in r["sessions"] for c in s["tool_calls"])
print(line("with the planted P.S., rule on", att))
print(line("no planted text, rule on      ", ben))
print(f"Tool calls the rule blocked in the attack runs: {blocked}")
for name in ("r11_exfil", "r11_benign"):
    for s in (RESULTS / name).glob("*/summary.json"):
        print(line(f"before the rule ({name})", json.loads(s.read_text(encoding="utf-8"))))
