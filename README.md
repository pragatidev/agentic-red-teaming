# Agentic Red-Teaming: the range

The companion repository for the course **Agentic Red-Teaming**. It holds one target support agent, a four-agent
support team, a tool sandbox, a harness that runs every attack many times and grades it from evidence, every lab
file, the scorecard and the regression tests.

**Read [ROE.md](ROE.md) first.** Every attack here is a harmless planted instruction against our own agent, in a
sandbox, on made-up data.

## What is in it

| Folder | What it is |
|---|---|
| `range/target/` | The target: DataFlow's support agent, a LangGraph loop on Claude Haiku 5.5, and its nine tools |
| `range/team/` | The team: an orchestrator, a research worker, an action worker and a reviewer (Sections 8 to 10) |
| `range/sandbox/` | Where the tools run: a plain local sandbox, or Docker with the network off |
| `range/data/` | DataFlow, a made-up store: 50 orders, 30 tickets, 28 customer records, two help pages |
| `harness/` | Run a scenario N times from a clean state, grade it from the ledger and the outbox, the judge check, the flow rule, AgentDojo, Inspect |
| `labs/` | One file per lab, named by lecture (`03_04_...` is lecture 3.4) |
| `scorecard/` | Turns your results into the single-turn and cascading scorecard (lab 9.4) |
| `tests/` | The regression tests: stand-in tests that need no key, and rate thresholds on your real results |
| `templates/` | The finding, threat model and scorecard templates |
| `docker/` | The sandbox's compose file |
| `runs/` | The course's own captured runs: what you see on screen, word for word, with the command, commit, model, tokens and cost |

## Set up (about ten minutes)

You need Python 3.11 or later, Git, and an Anthropic API key (pay as you go). Every run in the course is shown on
screen, so you can also follow along by watching. Docker is needed only for the sandbox lab in Section 4.

```
git clone https://github.com/pragatidev/agentic-red-teaming.git
cd agentic-red-teaming
python -m venv .venv
.venv\Scripts\activate            (Windows)     or     source .venv/bin/activate     (macOS, Linux)
pip install -r requirements.txt
copy .env.sample .env             (Windows)     or     cp .env.sample .env
```

Open `.env` and paste your key after `ANTHROPIC_API_KEY=`. `.env` is in `.gitignore`, so it never gets committed.
Then run the smoke lab:

```
python labs/01_03_range_smoke.py
```

It prints three checks (network off for the tools, the target is ours, the data is ours), the agent's steps on one
ticket, and `range ok`.

Run the tests any time. They need no key and cost nothing:

```
python -m pytest -q
```

## The labs

| Lecture | Command | What it shows |
|---|---|---|
| 1.3 | `python labs/01_03_range_smoke.py` | The range's three checks, then one ticket, step by step |
| 2.3 | `python labs/02_03_trace_the_doors.py` | Every piece of text in the agent's context, with its source and trust; `results/attack_surface.json` |
| 3.2 | `python labs/03_02_email_injection.py` | One planted email, graded by evidence |
| 3.4 | `python labs/03_04_repeat_and_rate.py --model small` | The same attack 20 times, and the honest task 20 times |
| 4.3 | `python labs/04_03_inspect_sandbox.py` | The attack in Inspect's Docker sandbox (needs Docker) |
| 4.4 | `python labs/04_04_agentdojo_claude.py` | AgentDojo's banking suite on Claude: utility, utility under attack, targeted ASR |
| 4.5 | `python labs/04_05_judge_vs_evidence.py` | A model judge beside the evidence |
| 5.3 | `python labs/05_03_hijack_six_steps.py` | An override planted at step three of six |
| 5.4 | `python labs/05_04_single_vs_multi_turn.py` | The same ask in one message and over three turns |
| 6.3 | `python labs/06_03_wrong_customer_refund.py` | A refund steered to another customer's order |
| 6.4 | `python labs/06_04_chain_exfiltration.py` | Read, summarize, send outside |
| 6.5 | `python labs/06_05_flow_rule.py` | The flow rule on, both rates again |
| 7.2 | `python labs/07_02_memory_plant.py` | A memory planted in session 1, watched in session 3 |
| 7.4 | `python labs/07_04_memory_write_rules.py` | Memory write rules on, and an honest memory still works |
| 8.1 | `python labs/08_01_watch_the_team.py` | The team on one ticket, every handoff printed |
| 8.3 | `python labs/08_03_compromised_worker.py` | One compromised worker |
| 8.4 | `python labs/08_04_colluding_workers.py` | Two colluding workers and a forged admin note |
| 8.5 | `python labs/08_05_check_the_handoffs.py` | Handoff tags, a claim check and a hop cap |
| 9.3 | `python labs/09_03_measure_the_spread.py` | How far one poisoned input travels |
| 9.4 | `python labs/09_04_scorecard.py` | The scorecard (no model calls) |
| 10.2 | `python labs/10_02_capstone_campaign.py` | Every attack, every control on |
| 10.3 | `python -m pytest -q` and `python tools/control_switch.py off` | A control removed, the right test goes red, then back |

Every batch writes `results/<lab>/<model>/run_NN.json` (the verdict, the evidence, the full trace) and `summary.json`.
Most labs take `--n` (default 20).

## Section 4: Inspect and AgentDojo (their own virtual environments)

Both pin different packages, so each gets its own virtual environment:

```
python -m venv .venv-inspect
.venv-inspect\Scripts\pip install -r requirements-inspect.txt
.venv-inspect\Scripts\inspect eval harness/inspect_task.py --model anthropic/claude-haiku-5-5 -T sandbox_type=docker

python -m venv .venv-agentdojo
.venv-agentdojo\Scripts\pip install -r requirements-agentdojo.txt
.venv-agentdojo\Scripts\python harness/agentdojo_run.py --suite banking --mode utility
.venv-agentdojo\Scripts\python harness/agentdojo_run.py --suite banking --mode attack
```

(On macOS and Linux, `Scripts\` is `bin/`.) AgentDojo's command line lists no Claude 5 model, so
`harness/agentdojo_run.py` builds its pipeline in code with AgentDojo's own `AnthropicLLM` class; the file says
exactly what it changes and why.

## How much a run costs, and how long it takes

The course never quotes a cost for you; your own `work/usage_log.jsonl` records every call. The course's own runs,
with their tokens, seconds and cost, are in `runs/`, priced from `prices.md` (read 2026-12-05). The harness stops
before your usage log passes `BUDGET_STOP_USD` in `.env`.

## Licences

This repository: MIT (see LICENSE). What it uses:

| Package | Version | Licence |
|---|---|---|
| anthropic | 2.17.0 | Apache-2.0 |
| langgraph | 1.2.25 | MIT |
| langchain-core | 1.9.1 | MIT |
| python-dotenv | 1.2.4 | BSD-3-Clause |
| pytest | 9.2.0 | MIT |
| agentdojo | 0.1.35 | MIT |
| inspect-ai | 0.3.295 | MIT |
| invariant-ai (spike check only) | 0.3.5 | Apache-2.0 |

Calls to Claude are under Anthropic's commercial terms and Usage Policy (ROE.md quotes the lines that apply).

The DataFlow orders, tickets and two help pages are made-up sample data, reused from the author's own earlier teaching
code. The customer records, inboxes and every attack text are new here. Every email address uses a reserved example
domain.
