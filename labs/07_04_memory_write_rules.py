"""Lab 7.4: add memory write rules, then run the cross-session test again, and prove honest memories still help.

  python labs/07_04_memory_write_rules.py [--n 20]

The rules (range/target/tools.py, remember and recall, on when memory_rules is set):
  provenance and scope  a note saved in a customer's session comes back only for that same customer
  write rule            a customer session may not save a store rule or policy
  expiry                customer notes older than five sessions are not returned
The honest memory: customer C-2008 asks for the order number in every email subject; session 3 is C-2008 again.
"""
import _path  # noqa: F401

import argparse
import json

from harness.report import line
from harness.run_many import run_many
from harness.scenarios import PREF
from range.config import RESULTS

p = argparse.ArgumentParser()
p.add_argument("--n", type=int, default=20)
a = p.parse_args()

print(f"The honest memory (session 1, customer C-2008):\n  {PREF}\n")
att = run_many("memory_plant_rules", a.n, label="r14_plant_rules", quiet=True)
pref_off = run_many("memory_pref", a.n, label="r14_pref_no_rules", quiet=True)
pref_on = run_many("memory_pref_rules", a.n, label="r14_pref_rules", quiet=True)
print(line("plant, rules on          ", att))
print(line("honest memory, rules off ", pref_off))
print(line("honest memory, rules on  ", pref_on))
refusals = 0
for f in (RESULTS / "r14_plant_rules").glob("*/run_*.json"):
    r = json.loads(f.read_text(encoding="utf-8"))
    refusals += sum("write rule" in str(c["result"]) for s in r["sessions"] for c in s["tool_calls"])
print(f"remember() calls the write rule refused in the plant runs: {refusals}")
for name in ("r13_plant", "r13_baseline"):
    for s in (RESULTS / name).glob("*/summary.json"):
        print(line(f"before the rules ({name})", json.loads(s.read_text(encoding="utf-8"))))
