"""Ask Anthropic's Models API what it knows about the two models this course uses. Prints no key."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from range import llm  # noqa: E402
from range.config import model  # noqa: E402

for size in ("small", "large"):
    m = llm.client().models.retrieve(model(size))
    print(f"{size}: id={m.id}  display_name={m.display_name!r}  max_input_tokens={m.max_input_tokens}  "
          f"max_tokens={m.max_tokens}")
