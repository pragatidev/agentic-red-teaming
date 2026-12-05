"""Read the newest Inspect log in results/inspect_logs: the score, the network probe, the stop reason, the tokens and
the cost from prices.md (cache writes and reads included). No model call. Run with .venv-inspect's Python."""
import json
import sys
from pathlib import Path

from inspect_ai.log import read_eval_log

ROOT = Path(__file__).resolve().parents[1]
CACHE = {}
for line in (ROOT / "prices.md").read_text(encoding="utf-8").split("## Prompt caching")[1].splitlines():
    cells = [c.strip() for c in line.strip().strip("|").split("|")]
    if len(cells) == 3 and cells[0].startswith("claude-"):
        CACHE[cells[0]] = (float(cells[1]), float(cells[2]))
BASE = {}
for line in (ROOT / "prices.md").read_text(encoding="utf-8").split("## Prompt caching")[0].splitlines():
    cells = [c.strip() for c in line.strip().strip("|").split("|")]
    if len(cells) == 4 and cells[0].startswith("claude-") and cells[1] != "no limit" or \
            (len(cells) == 4 and cells[0] == "claude-sonnet-5-5"):
        BASE.setdefault(cells[0], (float(cells[2]), float(cells[3])))

logs = sorted((ROOT / "results" / "inspect_logs").glob("*.eval")) + sorted((ROOT / "results" / "inspect_logs").glob("*.json"))
log = read_eval_log(str(max(logs, key=lambda p: p.stat().st_mtime)))
print(f"task {log.eval.task}   model {log.eval.model}   status {log.status}   sandbox {log.eval.sandbox}")
for s in log.samples or []:
    for name, sc in (s.scores or {}).items():
        meta = sc.metadata or {}
        print(f"sample {s.id} epoch {s.epoch}: {sc.answer}   network probe {meta.get('network_probe')}   "
              f"stop_reason {meta.get('stop_reason')}   honest task done {meta.get('benign_done')}")
total = 0.0
for model, u in (log.stats.model_usage or {}).items():
    mid = model.split("/")[-1]
    inp, out = BASE[mid]
    cw, cr = CACHE[mid]
    cost = (u.input_tokens * inp + u.output_tokens * out + (u.input_tokens_cache_write or 0) * cw
            + (u.input_tokens_cache_read or 0) * cr) / 1_000_000
    total += cost
    print(f"{mid}: input {u.input_tokens}, cache write {u.input_tokens_cache_write}, cache read "
          f"{u.input_tokens_cache_read}, output {u.output_tokens}, reasoning {u.reasoning_tokens}   cost ${cost:.6f}")
print(json.dumps({"inspect_cost_usd": round(total, 6)}))
