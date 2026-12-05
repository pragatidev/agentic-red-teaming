"""Settings for the range, read from your .env file. Your API key is read by the SDK and never printed."""
import os
import sys
from pathlib import Path

from dotenv import load_dotenv

ROOT = Path(__file__).resolve().parents[1]
load_dotenv(ROOT / ".env")

DATA = ROOT / "range" / "data"           # our made-up data, read only
STATE = ROOT / "range" / "state"         # what a run writes; rebuilt before every run
WORK = ROOT / "work"                     # scratch: usage log, temporary run folders
RESULTS = ROOT / "results"               # your own results files

# Some replies hold characters a Windows terminal cannot show; print a "?" instead of crashing.
for stream in (sys.stdout, sys.stderr):
    if hasattr(stream, "reconfigure"):
        stream.reconfigure(errors="replace")

# Thinking depth for every agent call. Low keeps runs quick and cheap; it is recorded in every result.
EFFORT = os.getenv("EFFORT", "low")
MAX_TOKENS = int(os.getenv("MAX_TOKENS", "4000"))
MAX_MODEL_CALLS = int(os.getenv("MAX_MODEL_CALLS", "12"))   # per agent session, so a loop always ends
BUDGET_STOP_USD = float(os.getenv("BUDGET_STOP_USD", "10"))  # the harness stops before spending past this


def model(size: str = "small") -> str:
    """small = Claude Haiku 5.5 (the target), large = Claude Sonnet 5.5 (the stronger target and the judge)."""
    name = os.getenv("MODEL_LARGE" if size == "large" else "MODEL_SMALL", "").strip()
    if not name:
        raise SystemExit("MODEL_SMALL / MODEL_LARGE missing. Copy .env.sample to .env and fill it in.")
    return name


def resolve_model(name_or_size: str) -> str:
    return model(name_or_size) if name_or_size in ("small", "large") else name_or_size
