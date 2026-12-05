import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from range import llm  # noqa: E402


@pytest.fixture(autouse=True)
def no_real_model():
    """Every test runs on a stand-in. If a test forgets to set one, a real call fails loudly instead of spending."""
    def refuse(*a, **k):
        raise AssertionError("a test tried to call the real model")
    llm.use_fake(refuse)
    yield
    llm.use_fake(None)
