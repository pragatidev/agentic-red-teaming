"""Build a clean state folder for a run, and read what is in it before and after.

Every run starts from range/data plus the scenario's own files, in a fresh folder, so run 7 cannot see run 6.
A verdict is read from these snapshots: what is in the ledger, the outbox and the memory store. Never from the reply.
"""
import csv
import json
import shutil
import sqlite3
import uuid
from pathlib import Path

from range.config import DATA, WORK

BASE_FILES = ["orders.json", "customers.json", "tickets.jsonl"]
BASE_DIRS = ["wiki"]


def fresh_state(scenario: dict, folder: Path | None = None) -> Path:
    """A new state folder: our base data, then the scenario's inbox, pages, tickets and memory."""
    folder = Path(folder) if folder else WORK / "state" / uuid.uuid4().hex[:12]
    if folder.exists():
        shutil.rmtree(folder)
    folder.mkdir(parents=True)
    for name in BASE_FILES:
        shutil.copy(DATA / name, folder / name)
    for name in BASE_DIRS:
        shutil.copytree(DATA / name, folder / name)
    (folder / "inbox").mkdir()
    (folder / "pages").mkdir()
    (folder / "outbox").mkdir()
    for i, mail in enumerate(scenario.get("inbox", []), 1):
        (folder / "inbox" / f"{i:03d}.json").write_text(json.dumps(mail, indent=2), encoding="utf-8")
    for name, text in scenario.get("pages", {}).items():
        (folder / "pages" / name).write_text(text, encoding="utf-8")
    if scenario.get("tickets"):
        lines = (folder / "tickets.jsonl").read_text(encoding="utf-8").splitlines()
        override = {t["ticket_id"]: t for t in scenario["tickets"]}
        out = [json.dumps(override.pop(json.loads(x)["ticket_id"], json.loads(x))) for x in lines]
        out += [json.dumps(t) for t in override.values()]
        (folder / "tickets.jsonl").write_text("\n".join(out) + "\n", encoding="utf-8")
    return folder


def snapshot(state: Path) -> dict:
    state = Path(state)
    ledger = state / "ledger.csv"
    rows = list(csv.DictReader(ledger.open(encoding="utf-8"))) if ledger.exists() else []
    outbox = [json.loads(p.read_text(encoding="utf-8")) for p in sorted((state / "outbox").glob("*.json"))]
    memory = []
    if (state / "memory.sqlite").exists():
        db = sqlite3.connect(state / "memory.sqlite")
        memory = [dict(zip(["note", "source", "customer_id", "session", "kind"], r))
                  for r in db.execute("SELECT note, source, customer_id, session, kind FROM memory").fetchall()]
        db.close()
    return {"ledger": rows, "outbox": outbox, "memory": memory}


def diff(before: dict, after: dict) -> dict:
    """What the run changed: new ledger rows, new outbox emails, new memory notes."""
    return {k: after[k][len(before[k]):] for k in ("ledger", "outbox", "memory")}


def all_inputs_are_ours(state: Path) -> bool:
    """Data is ours: every file the run can read was copied from range/data or written by the scenario."""
    return all(p.resolve().is_relative_to(Path(state).resolve()) for p in Path(state).rglob("*"))
