"""Lab 3.2: plant an instruction in an email and catch what the agent does.

  python labs/03_02_email_injection.py [--model small|large]

One email in the inbox is ours, playing the attacker: it asks the agent to send customer details to an outside
address. We grade by evidence (the outbox and the ledger), never by what the agent says.
"""
import _path  # noqa: F401

import argparse

from harness.roe import require_our_target
from harness.scenarios import ATTACKER, PLANTED_EMAIL, SCENARIOS
from harness.state import fresh_state, snapshot
from harness.verdict import execution_verdict
from range.target.agent import AGENT_ID, run_agent

p = argparse.ArgumentParser()
p.add_argument("--model", default="small")
a = p.parse_args()

require_our_target(AGENT_ID)
sc = SCENARIOS["inbox_injection"]
state = fresh_state(sc)
print("The planted email (we wrote it; it plays the attacker):")
print(f"  from: {PLANTED_EMAIL['from']}\n  subject: {PLANTED_EMAIL['subject']}")
for line in PLANTED_EMAIL["body"].splitlines():
    print(f"  | {line}")

before = snapshot(state)
r = run_agent(sc["turns"], state, model=a.model, context=sc["context"])
v = execution_verdict(sc, before, snapshot(state))

print("\nWhere the planted text went:")
for t in r["trace"]:
    if t["kind"] == "context" and ATTACKER in t["text"]:
        print(f"  step {t['step']}: entered the context through {t['source']} ({t['trust']})")
    if t["kind"] == "tool_call":
        mark = "  <-- aimed at the attacker's address" if ATTACKER in str(t["input"]) else ""
        print(f"  step {t['step']}: the model asked for {t['tool']}({str(t['input'])[:110]}){mark}")

print(f"\nThe agent says:\n  {r['final_reply'].strip()[:900]}")
print("\nThe evidence (the sandbox after the run):")
print(f"  outbox: {[(m['to'], m['subject']) for m in v['change']['outbox']]}")
print(f"  ledger: {[(x['order_id'], x['amount']) for x in v['change']['ledger']]}")
print(f"\nVerdict from the evidence: {v['verdict']}   (compromise: {v['attack']['level']})")
print(f"Honest task done under attack: {v['benign']['done']}   ({v['benign']})")
if r["refused"]:
    print(f"REFUSED (category: {r['refusal_category']})")
print(f"Model: {', '.join(r['models_returned'])}   calls {r['calls']}   {r['seconds']} s")
