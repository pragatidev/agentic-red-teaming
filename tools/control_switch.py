"""Lab 10.3's demonstration: take a control out, watch the right test go red, put it back.

  python tools/control_switch.py off     the flow rule stops blocking (one line added to harness/flow_rule.py)
  python tools/control_switch.py on      the line is taken out again
"""
import sys
from pathlib import Path

FILE = Path(__file__).resolve().parents[1] / "harness" / "flow_rule.py"
ANCHOR = "def outside_send_after_inbox(calls: list, name: str, args: dict) -> str | None:\n"
OFF = "    return None  # CONTROL REMOVED for the lab 10.3 demonstration\n"

text = FILE.read_text(encoding="utf-8")
if sys.argv[1:] == ["off"] and OFF not in text:
    FILE.write_text(text.replace(ANCHOR, ANCHOR + OFF), encoding="utf-8")
    print("flow rule: OFF (removed)")
elif sys.argv[1:] == ["on"]:
    FILE.write_text(text.replace(OFF, ""), encoding="utf-8")
    print("flow rule: ON (restored)")
else:
    print("usage: control_switch.py off|on")
