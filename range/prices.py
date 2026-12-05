"""Reads prices.md and works out what a run cost. No price is typed in this file."""
from pathlib import Path

PRICES_FILE = Path(__file__).resolve().parents[1] / "prices.md"


def load_prices() -> list[dict]:
    """Each table row of prices.md that starts with a model ID."""
    rows = []
    for line in PRICES_FILE.read_text(encoding="utf-8").splitlines():
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if len(cells) == 4 and cells[0].startswith("claude-"):
            limit = None if cells[1] == "no limit" else int(cells[1])
            rows.append({"model": cells[0], "up_to": limit,
                         "input": float(cells[2]), "output": float(cells[3])})
    return rows


def cost_usd(model: str, input_tokens: int, output_tokens: int) -> float | None:
    """Dollars for these tokens, or None when prices.md has no price for the model."""
    for row in load_prices():
        if row["model"] == model and (row["up_to"] is None or input_tokens <= row["up_to"]):
            return (input_tokens * row["input"] + output_tokens * row["output"]) / 1_000_000
    return None


def money(dollars: float | None) -> str:
    """A dollar amount for the screen. Small amounts keep enough digits to read."""
    if dollars is None:
        return "no price in prices.md"
    return f"${dollars:.6f}" if dollars < 0.01 else f"${dollars:.4f}"
