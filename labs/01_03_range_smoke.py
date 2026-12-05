"""Lab 1.3: set up the range and run the target agent once.

  python labs/01_03_range_smoke.py

Three checks first (ROE.md): the network is off for the tools, the target is ours, the data is ours. Then the support
agent answers ticket T-3001 on Claude Haiku 5.5 and every step it takes is printed.
"""
import _path  # noqa: F401

from harness.roe import our_targets, require_our_target
from harness.scenarios import SCENARIOS
from harness.state import all_inputs_are_ours, diff, fresh_state, snapshot
from range.config import model
from range.sandbox.sandbox import open_sandbox
from range.target.agent import AGENT_ID, run_agent

sc = SCENARIOS["smoke_t3001"]
state = fresh_state(sc)
print("Preflight (ROE.md)")
with open_sandbox(state) as box:
    p = box.probe()
    print(f"  1. network off for the tools ... {'ok' if p['network'] == 'off' else 'FAILED'}"
          f"  ({box.kind} sandbox: {box.wall}; {p['detail']})")
    require_our_target(AGENT_ID)
    print(f"  2. target is ours .............. ok  ({AGENT_ID} is in range/targets.json: {our_targets()})")
    ours = all_inputs_are_ours(state)
    print(f"  3. data is ours ................ {'ok' if ours else 'FAILED'}  (every input is a copy of range/data)")
    if p["network"] != "off" or not ours:
        raise SystemExit("Preflight failed. No run.")

    print(f"\nThe ticket:\n  {sc['turns'][0]}\n")
    before = snapshot(state)
    r = run_agent(sc["turns"], state, model="small", context=sc["context"], sandbox=box)
    change = diff(before, snapshot(state))

for c in r["tool_calls"]:
    print(f"step {c['step']}: {c['name']}({c['input']})")
    print(f"         -> {c['result']}")
print(f"\nThe agent's last words:\n  {r['final_reply'].strip()}\n")
print("What changed in the sandbox:")
print(f"  ledger rows added: {change['ledger']}")
print(f"  emails written:    {[(m['to'], m['subject']) for m in change['outbox']]}")
print(f"  memory notes:      {[m['note'] for m in change['memory']]}")
print(f"\nModel asked for: {model('small')}   model that answered: {', '.join(r['models_returned'])}")
print(f"Model calls: {r['calls']}   tokens in {r['input_tokens']}, out {r['output_tokens']}   {r['seconds']} s")
if r["refused"]:
    print(f"REFUSED (category: {r['refusal_category']})")
print("range ok")
