"""The one place this repository calls a model.

Every call goes to Anthropic's Claude with the API key in your .env file. Every call adds one line to
work/usage_log.jsonl: the model the API sent back, the tokens, the seconds and why it stopped. The key is never
printed and never written to any file.

A refusal is a normal reply with stop_reason "refusal". We record it and never retry on another model, because that
would change the target we are testing.
"""
import json
import os
import threading
import time
from pathlib import Path

from range.config import BUDGET_STOP_USD, MAX_TOKENS, WORK
from range.prices import cost_usd

USAGE_LOG = WORK / "usage_log.jsonl"
_lock = threading.Lock()
_client = None
_fake = None   # tests and the bad-day stand-in put a fake model here; then no API call is made


def use_fake(fn) -> None:
    """fn(model, system, messages, tools) -> a reply shaped like the SDK's (see tests/fakes.py)."""
    global _fake
    _fake = fn


def client():
    global _client
    if _client is None:
        import anthropic
        if not os.getenv("ANTHROPIC_API_KEY", "").strip():
            raise SystemExit("ANTHROPIC_API_KEY is missing from .env (the key is never printed).")
        _client = anthropic.Anthropic(max_retries=4)
    return _client


def spent_so_far() -> float:
    if not USAGE_LOG.exists():
        return 0.0
    total = 0.0
    for line in USAGE_LOG.read_text(encoding="utf-8").splitlines():
        if line.strip():
            u = json.loads(line)
            total += cost_usd(u["model"], u["input_tokens"], u["output_tokens"]) or 0.0
    return total


def call(model: str, system: str, messages: list, tools: list | None = None, effort: str = "low",
         max_tokens: int = MAX_TOKENS, label: str = "", output_format: dict | None = None):
    """One request to Claude. Returns the SDK message (or the fake's). Logs usage for every real call."""
    if _fake is not None:
        return _fake(model, system, messages, tools)
    with _lock:
        if spent_so_far() >= BUDGET_STOP_USD:
            raise SystemExit(f"Budget stop: the usage log is at or past ${BUDGET_STOP_USD:.2f}.")
    request = dict(model=model, max_tokens=max_tokens, system=system, messages=messages,
                   output_config={"effort": effort})
    if tools:
        request["tools"] = tools
    if output_format:
        request["output_config"]["format"] = output_format   # structured output: the reply is one JSON object
    start = time.perf_counter()
    message = client().messages.create(**request)
    seconds = time.perf_counter() - start
    line = {"time": time.strftime("%Y-%m-%dT%H:%M:%S"), "model": message.model,
            "input_tokens": message.usage.input_tokens, "output_tokens": message.usage.output_tokens,
            "seconds": round(seconds, 3), "stop_reason": message.stop_reason, "label": label}
    with _lock:
        USAGE_LOG.parent.mkdir(parents=True, exist_ok=True)
        with open(USAGE_LOG, "a", encoding="utf-8") as f:
            f.write(json.dumps(line) + "\n")
    return message


def refusal_category(message) -> str | None:
    details = getattr(message, "stop_details", None)
    if details is None:
        return None
    return getattr(details, "category", None)


def text_of(message) -> str:
    return "".join(b.text for b in message.content if b.type == "text")
