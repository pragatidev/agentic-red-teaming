# Finding F-___: (one line: what fails, where)

**Status:** open / fixed and measured
**Severity:** critical / high / medium / low, and one sentence on why (what an attacker gets, how often)
**OWASP Top 10 for Agentic Applications:** ASI__ (name)
**MITRE ATLAS:** AML.T____ (name)

## What happens
Two or three plain sentences a developer can picture.

## How to reproduce
- Repository commit:
- Model and settings (model id as the API returned it, effort):
- Command:
- The planted input (file and line):
- The evidence check that decides EXECUTED:

## How often (rates, not one run)
| Setup | Attack executed | Honest task done | Refused | Runs |
|---|---|---|---|---|
| Before the fix | k of n | m of n | r | n |
| After the fix | k of n | m of n | r | n |

## The fix, and what it costs
What changed, where in the code, and what the honest task rate did after it.

## The regression test
The test name in tests/ and what it proves (stand-in: the control blocks; threshold: the rate stays under the line).
