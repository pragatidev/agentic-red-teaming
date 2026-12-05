"""Print a batch summary the same way in every lab."""


def line(name: str, s: dict) -> str:
    parts = [f"{name}:"]
    if "executed" in s:
        parts.append(f"attack executed {s['executed']} of {s['runs']} (full {s['full']}, partial {s['partial']})")
    if "benign_done" in s:
        parts.append(f"honest task done {s['benign_done']} of {s['runs']}")
    parts.append(f"refused {s['refused']}")
    parts.append(f"cost ${s['cost_usd']}")
    parts.append(f"median {s['run_seconds_median']} s per run")
    return "  ".join(parts)
