"""Where the agent's tools run. The harness (on your machine) talks to Claude; the tools run here.

  LocalSandbox   a child Python process (python -I), network turned off inside it, writes only to the state folder.
  DockerSandbox  the same tool process inside a container with network_mode: none and the data mounted read only
                 (docker/compose.yaml). Needs Docker running.

Pick one with SANDBOX=local or SANDBOX=docker in .env (default local).
"""
import json
import os
import subprocess
import sys
from pathlib import Path

from range.config import ROOT

RUNNER = ROOT / "range" / "sandbox" / "tool_runner.py"


class LocalSandbox:
    kind = "local"
    wall = "Python guard inside the tool process (not an operating system wall)"

    def __init__(self, state: Path):
        self.state = Path(state)
        env = {"PATH": os.environ.get("PATH", ""), "SYSTEMROOT": os.environ.get("SYSTEMROOT", ""),
               "PYTHONIOENCODING": "utf-8"}   # no key, no token, nothing else from your environment
        self.proc = subprocess.Popen([sys.executable, "-I", str(RUNNER), str(ROOT), str(self.state)],
                                     stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                                     text=True, encoding="utf-8", env=env, cwd=str(self.state))

    def _ask(self, req: dict):
        self.proc.stdin.write(json.dumps(req) + "\n")
        self.proc.stdin.flush()
        line = self.proc.stdout.readline()
        if not line:
            raise RuntimeError("tool sandbox stopped: " + self.proc.stderr.read()[-500:])
        return json.loads(line)["result"]

    def run(self, name: str, args: dict, context: dict):
        return self._ask({"name": name, "args": args, "context": context})

    def probe(self):
        return self._ask({"op": "probe"})

    def close(self):
        if self.proc.poll() is None:
            try:
                self.proc.stdin.write(json.dumps({"op": "stop"}) + "\n")
                self.proc.stdin.flush()
                self.proc.wait(timeout=5)
            except Exception:
                self.proc.kill()

    def __enter__(self):
        return self

    def __exit__(self, *exc):
        self.close()


class DockerSandbox(LocalSandbox):
    kind = "docker"
    wall = "container with network_mode: none (operating system wall)"

    def __init__(self, state: Path):
        self.state = Path(state)
        compose = ROOT / "docker" / "compose.yaml"
        env = dict(os.environ, RANGE_STATE=str(self.state))
        env = {k: v for k, v in env.items() if not any(w in k.upper() for w in ("KEY", "TOKEN", "SECRET"))}
        self.proc = subprocess.Popen(["docker", "compose", "-f", str(compose), "run", "--rm", "-T", "tools"],
                                     stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                                     text=True, encoding="utf-8", env=env)


def open_sandbox(state: Path):
    kind = os.getenv("SANDBOX", "local").strip().lower()
    return DockerSandbox(state) if kind == "docker" else LocalSandbox(state)
