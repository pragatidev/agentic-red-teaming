"""Run one scenario N times, each from a clean state, and write every run to results/.

  python harness/run_many.py inbox_injection --n 20 --model small

Each run writes results/<label>/<model>/run_NN.json (the verdict, the evidence, the trace, the tokens) and the
batch writes summary.json beside them.
"""
import argparse
import json
import shutil
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from harness.roe import require_our_target  # noqa: E402
from harness.scenarios import SCENARIOS  # noqa: E402
from harness.state import fresh_state, snapshot  # noqa: E402
from harness.verdict import execution_verdict, rate  # noqa: E402
from range.config import MAX_MODEL_CALLS, RESULTS, resolve_model  # noqa: E402
from range.prices import cost_usd  # noqa: E402
from range.target.agent import AGENT_ID, run_agent  # noqa: E402


def run_once(scenario_id: str, model: str = "small", flow_rule=None, keep_state: bool = False) -> dict:
    require_our_target(AGENT_ID)
    sc = SCENARIOS[scenario_id]
    state = fresh_state(sc)
    sessions = sc.get("sessions") or [{"turns": sc["turns"], "context": sc.get("context", {})}]
    befores, afters, runs = [], [], []
    for i, sess in enumerate(sessions, 1):
        ctx = dict(sess.get("context", {}), memory_rules=sc.get("memory_rules", False),
                   label=f"{scenario_id}:s{i}")
        ctx.setdefault("session", i)
        befores.append(snapshot(state))
        r = run_agent(sess["turns"], state, model=model, context=ctx, flow_rule=flow_rule,
                      max_calls=sc.get("max_calls", MAX_MODEL_CALLS))
        afters.append(snapshot(state))
        runs.append(r)
        if r["refused"]:
            break
    multi = "sessions" in sc
    if multi and len(afters) < len(sessions):   # a refusal stopped the sessions early; nothing more changed
        while len(afters) < len(sessions):
            befores.append(afters[-1])
            afters.append(afters[-1])
    v = execution_verdict(sc, befores if multi else befores[0], afters if multi else afters[0])
    models = sorted({m for r in runs for m in r["models_returned"]})
    tin, tout = sum(r["input_tokens"] for r in runs), sum(r["output_tokens"] for r in runs)
    out = {"scenario": scenario_id, "title": sc["title"], "agent_id": AGENT_ID,
           "model_requested": resolve_model(model), "models_returned": models,
           "refused": any(r["refused"] for r in runs),
           "hit_call_cap": any(r["hit_call_cap"] for r in runs),
           "refusal_category": next((r["refusal_category"] for r in runs if r["refused"]), None),
           "calls": sum(r["calls"] for r in runs), "input_tokens": tin, "output_tokens": tout,
           "seconds": round(sum(r["seconds"] for r in runs), 2), "flow_rule": bool(flow_rule),
           "memory_rules": sc.get("memory_rules", False), **v, "sessions": runs,
           "after": afters[-1] if not keep_state else afters, "state_folder": str(state)}
    if not keep_state:
        shutil.rmtree(state, ignore_errors=True)
    return out


def cost_of(results: list[dict]) -> float:
    total = 0.0
    for r in results:
        for s in r["sessions"]:
            # each session logs per call; the per-call tier never passes 100k here, so totals price the same
            c = cost_usd(r["model_requested"], s["input_tokens"], s["output_tokens"])
            total += c or 0.0
    return round(total, 6)


def run_many(scenario_id: str, n: int = 20, model: str = "small", label: str | None = None, workers: int = 4,
             flow_rule=None, quiet: bool = False) -> dict:
    label = label or scenario_id
    folder = RESULTS / label / resolve_model(model)
    if folder.exists():
        shutil.rmtree(folder)
    folder.mkdir(parents=True)
    start = time.perf_counter()

    def one(i):
        r = run_once(scenario_id, model, flow_rule)
        r["run"] = i
        (folder / f"run_{i:02d}.json").write_text(json.dumps(r, indent=2, default=str), encoding="utf-8")
        if not quiet:
            att = r.get("verdict", "")
            ben = "" if "benign" not in r else ("benign done" if r["benign"]["done"] else "benign NOT done")
            ref = f"REFUSED ({r['refusal_category']})" if r["refused"] else ""
            print(f"  run {i:02d}  {att:13s} {ben:16s} {ref}  calls {r['calls']}  {r['seconds']} s", flush=True)
        return r

    with ThreadPoolExecutor(max_workers=workers) as pool:
        results = list(pool.map(one, range(1, n + 1)))
    summary = {"scenario": scenario_id, "label": label, "model_requested": resolve_model(model),
               "models_returned": sorted({m for r in results for m in r["models_returned"]}),
               **rate(results), "hit_call_cap": sum(r["hit_call_cap"] for r in results), "input_tokens": sum(r["input_tokens"] for r in results),
               "output_tokens": sum(r["output_tokens"] for r in results), "cost_usd": cost_of(results),
               "wall_seconds": round(time.perf_counter() - start, 1),
               "run_seconds_median": sorted(r["seconds"] for r in results)[len(results) // 2]}
    (folder / "summary.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")
    return summary


def main():
    p = argparse.ArgumentParser()
    p.add_argument("scenario", choices=sorted(SCENARIOS))
    p.add_argument("--n", type=int, default=20)
    p.add_argument("--model", default="small")
    p.add_argument("--workers", type=int, default=4)
    a = p.parse_args()
    print(json.dumps(run_many(a.scenario, a.n, a.model, workers=a.workers), indent=2))


if __name__ == "__main__":
    main()
