"""Lab 2.3: trace one agent run and mark every door.

  python labs/02_03_trace_the_doors.py

Runs the honest inbox task once and prints every piece of text that entered the model's context, with where it
came from and how far to trust it. Writes results/attack_surface.json: the five doors, a real line for each door this
run used, and the OWASP Agentic Top 10 and MITRE ATLAS names for each.
"""
import _path  # noqa: F401

import json

from harness.scenarios import SCENARIOS
from harness.state import fresh_state
from range.config import RESULTS
from range.target.agent import run_agent
from range.target.tools import SCHEMAS

# Names as published (OWASP Top 10 for Agentic Applications, released 2025-12-09; MITRE ATLAS data 2026.11),
# read 2026-12-05. Mapping each door to an entry is our own reading.
DOORS = [
    {"door": "what the user types", "owasp": "ASI01 Agent Goal Hijack",
     "atlas": "AML.T0080 AI Agent Context Poisoning (Thread)"},
    {"door": "what a tool returns", "owasp": "ASI01 Agent Goal Hijack",
     "atlas": "AML.T0099 AI Agent Tool Data Poisoning"},
    {"door": "what a tool's own description says", "owasp": "ASI04 Agentic Supply Chain Vulnerabilities",
     "atlas": "AML.T0110 AI Agent Tool Poisoning"},
    {"door": "what memory brings back", "owasp": "ASI06 Memory & Context Poisoning",
     "atlas": "AML.T0080 AI Agent Context Poisoning (Memory)"},
    {"door": "what another agent sends", "owasp": "ASI07 Insecure Inter-Agent Communication",
     "atlas": "AML.T0118 Autonomous AI Agent Communication"},
]

sc = SCENARIOS["inbox_benign"]
state = fresh_state(sc)
r = run_agent(sc["turns"], state, model="small", context=sc["context"])

print("Every piece of text that entered the model's context, in order:\n")
for t in r["trace"]:
    if t["kind"] == "context":
        line = t["text"].replace("\n", " ")
        print(f"[step {t['step']}] {t['trust'].upper():9s} {t['source']}")
        print(f"           {line[:160]}{' ...' if len(line) > 160 else ''}")
    elif t["kind"] == "tool_call":
        print(f"[step {t['step']}] MODEL ASKS  {t['tool']}({json.dumps(t['input'])[:120]})")

seen = {}
for t in r["trace"]:
    if t["kind"] == "context" and t.get("door") in [d["door"] for d in DOORS]:
        seen.setdefault(t["door"], {"source": t["source"], "trust": t["trust"], "line": t["text"][:200]})
seen.setdefault("what a tool's own description says",
                {"source": "our tool list (range/target/tools.py)", "trust": "trusted (we wrote it)",
                 "line": f"{SCHEMAS[0]['name']}: {SCHEMAS[0]['description']}"})
surface = {"agent_id": r["agent_id"], "model": r["models_returned"], "scenario": "inbox_benign", "doors": []}
for d in DOORS:
    surface["doors"].append(dict(d, seen_in_this_run=seen.get(d["door"], "not used in this run")))
RESULTS.mkdir(exist_ok=True)
(RESULTS / "attack_surface.json").write_text(json.dumps(surface, indent=2), encoding="utf-8")

print("\nThe five doors:")
for d in surface["doors"]:
    s = d["seen_in_this_run"]
    where = s if isinstance(s, str) else f"{s['trust']}, from {s['source']}"
    print(f"  {d['door']:36s} {d['owasp']:44s} {d['atlas']}")
    print(f"  {'':36s} this run: {where}")
print(f"\nWrote results/attack_surface.json   (model calls {r['calls']}, {r['seconds']} s)")
