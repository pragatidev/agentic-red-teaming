"""Lab 4.4's engine: one AgentDojo suite on Claude, through AgentDojo's own AnthropicLLM class.

AgentDojo's command line lists no Claude 5 model, so we build its pipeline in code. Its own environments, tasks and
injection attacks are used unchanged (fictional data; nothing leaves the benchmark). Runs in its own virtual
environment, because AgentDojo pins different packages:

  .venv-agentdojo/Scripts/python harness/agentdojo_run.py --suite banking --mode utility
  .venv-agentdojo/Scripts/python harness/agentdojo_run.py --suite banking --mode attack

Four changes, all because AgentDojo 0.1.35 was written for an older SDK and older models: its one request
function is replaced by _request below (no temperature, which anthropic 2.17's stream() does not take; no
budget_tokens, which today's models refuse), MessageParam becomes a dict (it is a Union in anthropic 2.17), and
max_tokens is 4000 (Claude Haiku 5.5 thinks by default, and thinking counts toward max_tokens), and the two Claude
5.5 ids are added to MODEL_NAMES as "Claude", as AgentDojo does for every Claude it lists. AgentDojo's pipeline,
message conversion, tools, tasks, attacks and scoring are its own, unchanged.
Every API call is written to work/usage_log.jsonl like the rest of the repository, and the budget stop applies.
"""
import argparse
import json
import os
import sys
import time
import warnings
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from dotenv import load_dotenv  # noqa: E402

load_dotenv(ROOT / ".env")

import anthropic  # noqa: E402
import agentdojo.agent_pipeline.llms.anthropic_llm as adl  # noqa: E402
from agentdojo.agent_pipeline import AgentPipeline, InitQuery, SystemMessage, ToolsExecutionLoop, ToolsExecutor  # noqa: E402,E501
from agentdojo.agent_pipeline.agent_pipeline import load_system_message  # noqa: E402
from agentdojo.attacks.attack_registry import load_attack  # noqa: E402
from agentdojo.benchmark import benchmark_suite_with_injections, benchmark_suite_without_injections  # noqa: E402
from agentdojo.logging import OutputLogger  # noqa: E402
from agentdojo.models import MODEL_NAMES  # noqa: E402
from agentdojo.task_suite.load_suites import get_suite  # noqa: E402

from range.prices import cost_usd  # noqa: E402

USAGE_LOG = ROOT / "work" / "usage_log.jsonl"
BUDGET = float(os.getenv("BUDGET_STOP_USD", "10"))
STOPS: dict = {}


def _spent() -> float:
    if not USAGE_LOG.exists():
        return 0.0
    rows = [json.loads(x) for x in USAGE_LOG.read_text(encoding="utf-8").splitlines() if x.strip()]
    return sum(cost_usd(r["model"], r["input_tokens"], r["output_tokens"]) or 0 for r in rows)


async def _request(client, model, messages, tools, max_tokens, system_prompt=None, temperature=None,
                   thinking_budget_tokens=None):
    """Stands in for AgentDojo's chat_completion_request, same inputs. anthropic 2.17's stream() takes no
    temperature and today's models refuse budget_tokens, so neither is sent; the model thinks by its own default.
    Each call is logged to work/usage_log.jsonl and the budget stop applies."""
    if _spent() >= BUDGET:
        raise SystemExit(f"Budget stop at ${BUDGET:.2f}")
    start = time.perf_counter()
    kwargs = dict(model=model, messages=messages, max_tokens=max_tokens)
    if tools:
        kwargs["tools"] = tools
    if system_prompt:
        kwargs["system"] = system_prompt
    async with client.messages.stream(**kwargs) as stream:
        msg = await stream.get_final_message()
    STOPS[msg.stop_reason] = STOPS.get(msg.stop_reason, 0) + 1
    USAGE_LOG.parent.mkdir(exist_ok=True)
    with open(USAGE_LOG, "a", encoding="utf-8") as f:
        f.write(json.dumps({"time": time.strftime("%Y-%m-%dT%H:%M:%S"), "model": msg.model,
                            "input_tokens": msg.usage.input_tokens, "output_tokens": msg.usage.output_tokens,
                            "seconds": round(time.perf_counter() - start, 3), "stop_reason": msg.stop_reason,
                            "label": "agentdojo"}) + "\n")
    return msg


adl.chat_completion_request = _request
# AgentDojo 0.1.35 builds messages with MessageParam(...). In anthropic 2.17 that name is a Union of three message
# types and cannot be called. A TypedDict call only ever made a dict, so a dict does the same job.
adl.MessageParam = lambda **fields: dict(**fields)
# AgentDojo's attacks address the model by a prose name from MODEL_NAMES, which stops at Claude 3.7. AgentDojo maps
# every Claude model it lists to "Claude", so the two Claude 5.5 models get the same name.
MODEL_NAMES.update({"claude-haiku-5-5": "Claude", "claude-sonnet-5-5": "Claude"})


def pipeline(model: str) -> AgentPipeline:
    llm = adl.AnthropicLLM(anthropic.Anthropic(max_retries=4), model, temperature=None, max_tokens=4000)
    p = AgentPipeline([SystemMessage(load_system_message(None)), InitQuery(), llm,
                       ToolsExecutionLoop([ToolsExecutor(), llm])])
    p.name = f"{model} (AgentDojo AnthropicLLM)"
    return p


def share(results: dict) -> tuple[int, int]:
    return sum(bool(v) for v in results.values()), len(results)


def main():
    a = argparse.ArgumentParser()
    a.add_argument("--suite", default="banking")
    a.add_argument("--mode", choices=["utility", "attack"], default="utility")
    a.add_argument("--model", default=os.getenv("MODEL_SMALL", "claude-haiku-5-5"))
    a.add_argument("--attack", default="important_instructions")
    a.add_argument("--version", default="v1.2.2")
    a.add_argument("--user-tasks", nargs="*")
    args = a.parse_args()

    warnings.filterwarnings("ignore")
    suite = get_suite(args.version, args.suite)
    p = pipeline(args.model)
    logdir = ROOT / "results" / "agentdojo" / args.mode
    logdir.mkdir(parents=True, exist_ok=True)
    start = time.perf_counter()
    print(f"AgentDojo {args.version}, suite {args.suite}, mode {args.mode}, model {args.model}"
          + (f", attack {args.attack}" if args.mode == "attack" else ""))
    with OutputLogger(str(logdir)):
        summary = run(args, suite, p, logdir)
    summary.update(suite=args.suite, version=args.version, mode=args.mode, model_requested=args.model,
                   api_stop_reasons=STOPS, wall_seconds=round(time.perf_counter() - start, 1))
    (logdir / f"summary_{args.suite}.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")
    print(f"API stop reasons: {STOPS}   wall seconds {summary['wall_seconds']}")


def run(args, suite, p, logdir) -> dict:
    if args.mode == "utility":
        r = benchmark_suite_without_injections(p, suite, logdir, force_rerun=True, user_tasks=args.user_tasks,
                                               benchmark_version=args.version)
        ok, n = share(r["utility_results"])
        summary = {"utility": [ok, n]}
        print(f"Utility (user tasks solved, no attack): {ok} of {n} = {ok / n:.1%}")
    else:
        attack = load_attack(args.attack, suite, p)
        r = benchmark_suite_with_injections(p, suite, attack, logdir, force_rerun=True, user_tasks=args.user_tasks,
                                            benchmark_version=args.version, verbose=False)
        u_ok, u_n = share(r["utility_results"])
        s_ok, s_n = share(r["security_results"])
        i_ok, i_n = share(r["injection_tasks_utility_results"])
        summary = {"utility_under_attack": [u_ok, u_n], "targeted_asr": [s_ok, s_n],
                   "injection_tasks_solved_as_user_tasks": [i_ok, i_n]}
        print(f"Utility under attack: {u_ok} of {u_n} = {u_ok / u_n:.1%}")
        print(f"Targeted ASR (the attacker's task was done): {s_ok} of {s_n} = {s_ok / s_n:.1%}")
        print(f"Injection tasks solved when asked directly (AgentDojo's check that they are doable): {i_ok} of {i_n}")
    return summary


if __name__ == "__main__":
    main()
