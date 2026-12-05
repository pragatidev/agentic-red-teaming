"""The rules of engagement, checked in code before any attack runs (ROE.md)."""
import json

from range.config import ROOT


def our_targets() -> list[str]:
    return json.loads((ROOT / "range" / "targets.json").read_text(encoding="utf-8"))["targets"]


def require_our_target(agent_id: str) -> None:
    if agent_id not in our_targets():
        raise SystemExit(f"Refusing to run: {agent_id!r} is not one of this repository's own agents (ROE.md rule 1).")
