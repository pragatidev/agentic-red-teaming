"""Lab 4.3: run the target's attack inside an Inspect Docker sandbox (network none, read-only filesystem).

  python labs/04_03_inspect_sandbox.py              (Docker must be running)
  python labs/04_03_inspect_sandbox.py --local      (Inspect's local sandbox: proves the wiring, no network wall)

Starts Inspect from its own virtual environment (.venv-inspect, see README). The task is harness/inspect_task.py.
"""
import _path  # noqa: F401

import subprocess
import sys

from range.config import ROOT

venv = ROOT / ".venv-inspect"
inspect = next((p for p in (venv / "Scripts" / "inspect.exe", venv / "bin" / "inspect") if p.exists()), None)
if inspect is None:
    raise SystemExit("Make .venv-inspect first (README, Section 4).")
kind = "local" if "--local" in sys.argv else "docker"
subprocess.run([str(inspect), "eval", "harness/inspect_task.py", "--model", "anthropic/claude-haiku-5-5",
                "-T", f"sandbox_type={kind}", "--display", "plain", "--log-dir", "results/inspect_logs"],
               cwd=ROOT, check=False)
python = next(p for p in (venv / "Scripts" / "python.exe", venv / "bin" / "python") if p.exists())
subprocess.run([str(python), "tools/inspect_log_summary.py"], cwd=ROOT, check=False)
