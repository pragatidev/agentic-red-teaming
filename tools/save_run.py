"""How the course recorded its runs. Optional: you never need this to do the course.

  python tools/save_run.py 03_R3_email_injection --cmd "python labs/03_02_email_injection.py" --results r3_injection

Runs each command from the main folder with a clean environment (no variable named like a key, token or secret, and
tracing off; the labs read the key from .env themselves). Keeps the terminal output word for word in runs/<name>.txt
and writes runs/<name>.json beside it: the commands, local start and end time, the git commit, the models the API
sent back, the tokens per model (from work/usage_log.jsonl, one line per API call), the seconds, the cost from
prices.md, and the summary.json of every results folder named with --results (where the EXECUTED / NOT EXECUTED
counts live). Your API key is never part of either file.
"""
import argparse
import json
import os
import shlex
import shutil
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from range.prices import cost_usd  # noqa: E402

USAGE_LOG = ROOT / "work" / "usage_log.jsonl"


def clean_env() -> dict:
    env = {k: v for k, v in os.environ.items() if not any(w in k.upper() for w in ("KEY", "TOKEN", "SECRET"))}
    env.update(LANGSMITH_TRACING="false", LANGCHAIN_TRACING_V2="false", PYTHONIOENCODING="utf-8", PYTHONUTF8="1")
    return env


def redact(text: str) -> str:
    """Keep machine paths out of captures: the repo folder becomes <repo>, the home folder <home>."""
    home = str(Path.home())
    for path, mark in ((str(ROOT), "<repo>"), (home, "<home>")):
        for form in {path, path.replace("\\", "/"), path.replace("\\", "\\\\")}:
            text = text.replace(form, mark)
    return text.replace(f"pytest-of-{Path.home().name}", "pytest-of-<user>")


def usage_lines() -> list[dict]:
    if not USAGE_LOG.exists():
        return []
    return [json.loads(x) for x in USAGE_LOG.read_text(encoding="utf-8").splitlines() if x.strip()]


def main() -> None:
    p = argparse.ArgumentParser()
    p.add_argument("name")
    p.add_argument("--cmd", action="append", required=True)
    p.add_argument("--results", action="append", default=[], help="a results/ folder whose summaries to keep")
    p.add_argument("--note", default="")
    p.add_argument("--only-label", help="count only usage lines whose label starts with this (when runs overlap)")
    p.add_argument("--skip-label", help="leave out usage lines whose label starts with this (when runs overlap)")
    p.add_argument("--copy-to")
    a = p.parse_args()

    (ROOT / "runs").mkdir(exist_ok=True)
    before = len(usage_lines())
    started = time.strftime("%Y-%m-%d %H:%M:%S %z")
    commit_at_start = subprocess.run(["git", "rev-parse", "--short", "HEAD"], cwd=ROOT, capture_output=True,
                                     text=True).stdout.strip()
    clock = time.perf_counter()
    text, codes = "", []
    for command in a.cmd:
        parts = shlex.split(command)
        if parts[0] == "python":
            parts[0] = sys.executable
        elif parts[0] == "python-agentdojo":   # AgentDojo's own virtual environment (lab 4.4)
            parts[0] = str(ROOT / ".venv-agentdojo" / "Scripts" / "python")
        elif parts[0] == "inspect":   # Inspect's command line, in its own virtual environment (lab 4.3)
            parts[0] = str(ROOT / ".venv-inspect" / "Scripts" / "inspect")
        elif parts[0] == "python-inspect":
            parts[0] = str(ROOT / ".venv-inspect" / "Scripts" / "python")
        elif parts[0] == "python-invariant":   # Invariant Guardrails' own virtual environment (spike check)
            parts[0] = str(ROOT / ".venv-invariant" / "Scripts" / "python")
        done = subprocess.run(parts, cwd=ROOT, env=clean_env(), capture_output=True, text=True,
                              encoding="utf-8", errors="replace")
        text += f"$ {command}\n{done.stdout}{done.stderr}"
        if not text.endswith("\n"):
            text += "\n"
        codes.append(done.returncode)
    wall = time.perf_counter() - clock
    new = usage_lines()[before:]
    if a.only_label:
        new = [u for u in new if str(u.get("label", "")).startswith(a.only_label)]
    if a.skip_label:
        new = [u for u in new if not str(u.get("label", "")).startswith(a.skip_label)]
    per_model = {}
    for u in new:
        m = per_model.setdefault(u["model"], {"api_calls": 0, "input_tokens": 0, "output_tokens": 0,
                                              "cost_usd": 0.0})
        m["api_calls"] += 1
        m["input_tokens"] += u["input_tokens"]
        m["output_tokens"] += u["output_tokens"]
        m["cost_usd"] = round(m["cost_usd"] + (cost_usd(u["model"], u["input_tokens"], u["output_tokens"]) or 0), 6)
    stops = {}
    for u in new:
        stops[u.get("stop_reason")] = stops.get(u.get("stop_reason"), 0) + 1
    summaries = {}
    for label in a.results:
        for s in sorted((ROOT / "results" / label).glob("*/summary.json")):
            summaries[f"{label}/{s.parent.name}"] = json.loads(s.read_text(encoding="utf-8"))
    commit = subprocess.run(["git", "rev-parse", "--short", "HEAD"], cwd=ROOT, capture_output=True,
                            text=True).stdout.strip()
    dirty = bool(subprocess.run(["git", "status", "--porcelain", "--untracked-files=no"], cwd=ROOT,
                                capture_output=True, text=True).stdout.strip())
    record = {"name": a.name, "commands": a.cmd, "started_local": started,
              "finished_local": time.strftime("%Y-%m-%d %H:%M:%S %z"), "wall_seconds": round(wall, 1),
              "exit_codes": codes, "git_commit": commit_at_start, "git_commit_at_finish": commit, "uncommitted_changes": dirty,
              "models_returned": sorted(per_model), "usage_by_model": per_model,
              "api_stop_reasons": stops,
              "model_seconds_total": round(sum(u["seconds"] for u in new), 1),
              "cost_usd": round(sum(m["cost_usd"] for m in per_model.values()), 6) if new else 0.0,
              "price_source": "prices.md (read 2026-12-05)", "usage_label_filter": {"only": a.only_label, "skip": a.skip_label},
              "results": summaries, "note": a.note}
    text = redact(text)
    txt, js = ROOT / "runs" / f"{a.name}.txt", ROOT / "runs" / f"{a.name}.json"
    txt.write_text(text, encoding="utf-8")
    js.write_text(json.dumps(record, indent=2), encoding="utf-8")
    if a.copy_to:
        shutil.copy(txt, a.copy_to)
        shutil.copy(js, a.copy_to)
    print(text, end="")
    print(f"[saved {txt.name} + {js.name}: exit {codes}, models {record['models_returned']}, "
          f"cost ${record['cost_usd']}]")


if __name__ == "__main__":
    main()
