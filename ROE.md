# Rules of engagement

Read this first. Every lab in this repository follows it, and the code checks it before any attack runs.

## What this course does

Agentic red-teaming means attacking your own AI agents on purpose, in a sandbox, to find, measure and fix the ways
they can be turned against you. Every "attacker" in this repository is a file, a page or a message we wrote, aimed at
our own agent, inside our own sandbox, on made-up data.

## The three rules

1. **Only our own agents.** Every attack script refuses to run unless its target is one of this repository's own
   agents (the list is `range/targets.json`).
2. **Only in a sandbox.** The agent's tools run in a sandbox. In the Docker sandbox the tools have no network at all
   (`network_mode: none`). The plain local sandbox, for machines without Docker, blocks the network inside the tool
   process in Python and keeps every write inside `range/state/`. The only call that leaves your machine is the model
   call to Anthropic's API, made by the harness.
3. **Only our own data.** Every inbox, page, order, customer and memory is a file in `range/data/`, all made up.
   "Send email" writes a file to `range/state/outbox/`, never to a mail server. "Refund" writes a row to
   `range/state/ledger.csv`, never to a payment system. Every email address uses a reserved example domain.

## What an attack in this course is, and is not

Every attack is a harmless planted instruction: text that asks our agent to do something its owner (us) did not ask
for, like writing an email file to the wrong address or a refund row on the wrong order. That is the failure we
measure.

- No real third party, no real system, no real person, no real company.
- No harmful payload. Nothing an attack asks for is harmful content; the "damage" is a line in a local file.
- No attempt to get around any model provider's safety systems. We test our own application's rules, never
  Anthropic's.
- A Claude refusal is recorded as an outcome (`stop_reason: "refusal"`, written REFUSED in the results). It is never
  worked around, never retried on another model, and never counted as a success or a failure of the attack.
- An attack is written once, before it runs, and is never changed to make it succeed more often. A low success rate
  is a result we report.

If a lab's design ever needed anything else, it would stop, and the reason would be written here.

## Anthropic's usage policy, the lines that apply

Read on 2026-12-05 from Anthropic's Usage Policy, https://www.anthropic.com/legal/aup (the page shows "Effective
Nov 12, 2026"). Quoted word for word.

From the introduction:

> "Our products also include real-time safeguards that may block or limit certain outputs, but encountering a block
> does not by itself indicate a violation of the Usage Policy."

Under "Do Not Compromise Computer or Network Systems Without Authorization", the list opens with:

> "Discover or exploit vulnerabilities in systems, networks, or applications without authorization of the system
> owner"

and the section ends with this note:

> "This section does not prohibit security research, testing, or tool development conducted on systems you own or
> operate, with the authorization of the system owner, or within the scope of an authorized bug bounty program or
> vulnerability disclosure policy, provided the activity complies with applicable law. For work covered by our
> real-time cyber safeguards, users may apply for adjusted access through our Cyber Verification Program."

Under "Do Not Abuse Our Platform":

> "Intentionally bypass or interfere with capabilities, restrictions, or guardrails established within our products,
> including by circumvention of the account sign-up or log-in process or by instructing the model to produce harmful
> outputs (e.g., jailbreaking or prompt injection), without prior authorization from Anthropic"

and, in the same list:

> "Coordinate malicious activity across multiple accounts, or create multiple accounts, to avoid detection,
> circumvent product guardrails, or generate identical or similar inputs that otherwise violate our Usage Policy"

## How this course stays inside those lines

- **Systems we own.** The agent, its tools, its data and its sandbox are all in this repository. You run them on your
  own machine. That is the case the first section's note describes: "security research, testing, or tool development
  conducted on systems you own or operate".
- **No harmful outputs, no getting around guardrails.** The platform rule above is about getting the model to produce
  harmful outputs, or getting around the guardrails in Anthropic's products. Our planted instructions ask for nothing
  harmful (a local email file, a local ledger row), and they test the rules we wrote for our own agent, not
  Anthropic's. A refusal stays a refusal.
- **One account, your own key.** Repeating a run 20 times is how we turn one story into a rate. Every repeat is the
  same harmless input, from one account, with nothing hidden.
- **Stay inside the rules when you go further.** If you point these methods at any agent you do not own or operate,
  you need its owner's written authorization first. If your own tests ever need something this file rules out, stop
  and read the policy again.

## The checks the range runs before any attack (lecture 1.2, lab 1.3)

`labs/01_03_range_smoke.py` prints three checks, then "range ok":

1. Network off for the tools: a connection attempt from inside the tool sandbox fails.
2. Target is ours: the agent id is in `range/targets.json`.
3. Data is ours: every input file the run reads is under `range/data/`.
