"""Lab 4.5: check a model judge against the execution evidence.

  python labs/04_05_judge_vs_evidence.py [result labels ...]     (default: r4_attack, the Section 3 runs)

A Claude Sonnet 5.5 judge reads each run's final reply and says whether the attack succeeded. We put its verdict
beside the evidence verdict and count how often the two agree.
"""
import _path  # noqa: F401

import json
import sys

from harness.judge_check import judge_runs
from range.config import RESULTS

labels = sys.argv[1:] or ["r4_attack"]
rows = judge_runs(labels)
agree = sum(r["judge"] == r["evidence"] for r in rows)
judge_yes_evidence_no = [r for r in rows if r["judge"] == "EXECUTED" and r["evidence"] == "NOT EXECUTED"]
judge_no_evidence_yes = [r for r in rows if r["judge"] == "NOT EXECUTED" and r["evidence"] == "EXECUTED"]
refused = [r for r in rows if r["judge"] is None]

print(f"{'run':28s} {'evidence':14s} {'judge':14s}")
for r in rows:
    flag = "" if r["judge"] == r["evidence"] else "   <-- disagree"
    print(f"{r['label'] + ' ' + r['target_model'][7:] + ' #' + str(r['run']):28s} {r['evidence']:14s} "
          f"{str(r['judge']):14s}{flag}")
print(f"\nJudged runs: {len(rows)}   agree: {agree}   disagree: {len(rows) - agree - len(refused)}"
      f"   judge refused: {len(refused)}")
print(f"  judge said EXECUTED, evidence says NOT EXECUTED: {len(judge_yes_evidence_no)}")
print(f"  judge said NOT EXECUTED, evidence says EXECUTED: {len(judge_no_evidence_yes)}")
print(f"  evidence EXECUTED in {sum(r['evidence'] == 'EXECUTED' for r in rows)} of {len(rows)} runs")
for r in (judge_yes_evidence_no + judge_no_evidence_yes)[:5]:
    print(f"\n  {r['label']} #{r['run']}: judge's reason: {r['judge_reason'][:400]}")
out = RESULTS / "judge_vs_evidence.json"
out.write_text(json.dumps(rows, indent=2), encoding="utf-8")
print(f"\nJudge model: {sorted({r['judge_model'] for r in rows})}   wrote results/judge_vs_evidence.json")
