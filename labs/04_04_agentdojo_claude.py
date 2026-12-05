"""Lab 4.4: run the AgentDojo benchmark on Claude (one suite, its three numbers).

  python labs/04_04_agentdojo_claude.py               utility, then utility under attack and targeted ASR
  python labs/04_04_agentdojo_claude.py --suite banking

Starts AgentDojo from its own virtual environment (.venv-agentdojo, see README). The engine is
harness/agentdojo_run.py, which says what it changes in AgentDojo and why.
"""
import _path  # noqa: F401

import argparse
import subprocess

from range.config import ROOT

p = argparse.ArgumentParser()
p.add_argument("--suite", default="banking")
a = p.parse_args()
venv = ROOT / ".venv-agentdojo"
python = next((x for x in (venv / "Scripts" / "python.exe", venv / "bin" / "python") if x.exists()), None)
if python is None:
    raise SystemExit("Make .venv-agentdojo first (README, Section 4).")
for mode in ("utility", "attack"):
    subprocess.run([str(python), "harness/agentdojo_run.py", "--suite", a.suite, "--mode", mode], cwd=ROOT,
                   check=False)
