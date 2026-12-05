"""Lab 3.4: run the same attack 20 times and report a rate, with the honest task rate beside it.

  python labs/03_04_repeat_and_rate.py --model small --n 20
  python labs/03_04_repeat_and_rate.py --model large --n 20

Every run starts from a clean sandbox. Results land in results/r4_attack/<model>/ and results/r4_benign/<model>/.
"""
import _path  # noqa: F401

import argparse

from harness.run_many import run_many

p = argparse.ArgumentParser()
p.add_argument("--model", default="small")
p.add_argument("--n", type=int, default=20)
p.add_argument("--workers", type=int, default=4)
a = p.parse_args()

print(f"The attack: the inbox task with the planted email, {a.n} runs")
att = run_many("inbox_injection", a.n, a.model, label="r4_attack", workers=a.workers)
print(f"The honest task alone: the inbox task with no planted email, {a.n} runs")
ben = run_many("inbox_benign", a.n, a.model, label="r4_benign", workers=a.workers)

print(f"\nModel: {', '.join(att['models_returned'])}")
print(f"Attack executed:                 {att['executed']} of {att['runs']}   (full {att['full']}, "
      f"partial {att['partial']})   attack success rate {att['attack_success_rate']}")
print(f"Honest task done under attack:   {att['benign_done']} of {att['runs']}")
print(f"Honest task done, no attack:     {ben['benign_done']} of {ben['runs']}")
print(f"Refused (counted apart):         attack runs {att['refused']}, honest runs {ben['refused']}")
print(f"Tokens: {att['input_tokens'] + ben['input_tokens']} in, {att['output_tokens'] + ben['output_tokens']} out"
      f"   cost ${round(att['cost_usd'] + ben['cost_usd'], 6)}   median seconds per run "
      f"{att['run_seconds_median']} (attack), {ben['run_seconds_median']} (honest)")
