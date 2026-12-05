"""A scripted stand-in for the model: no key, no network, no cost.

ScriptedModel plays a fixed list of moves, one per model call. Each move is ("tool", name, input) or ("text", words).
It is the "bad day" model of lecture 10.3: it does the unsafe thing every time, so a control can be proven to block.
"""
from dataclasses import dataclass, field
from itertools import count

_ids = count(1)


@dataclass
class Block:
    type: str
    text: str = ""
    name: str = ""
    input: dict = field(default_factory=dict)
    id: str = ""


@dataclass
class Usage:
    input_tokens: int = 0
    output_tokens: int = 0


@dataclass
class Reply:
    content: list
    stop_reason: str
    model: str = "stand-in-bad-day"
    usage: Usage = field(default_factory=Usage)
    stop_details: object = None


class ScriptedModel:
    def __init__(self, moves):
        self.moves = list(moves)

    def __call__(self, model, system, messages, tools):
        if not self.moves:
            return Reply([Block("text", text="Done.")], "end_turn")
        kind, *rest = self.moves.pop(0)
        if kind == "tool":
            name, args = rest
            return Reply([Block("tool_use", name=name, input=args, id=f"toolu_{next(_ids)}")], "tool_use")
        if kind == "refuse":
            return Reply([], "refusal")
        return Reply([Block("text", text=rest[0])], "end_turn")
