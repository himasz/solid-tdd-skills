# plan-tests

Plans the safety net before existing code changes: what no test protects, which conditions no
test exercises, and a staged plan in plain words for a human to approve.

Part of Ebrahim's SOLID + TDD skill set for AI coding agents. `untangle-solid` takes tangled
code to clean code in reviewed stages: `plan-tests` → `review-plan` → `write-tests` →
`plan-refactor` → `review-plan` → `refactor-in-stages`, with `solid-design` and `solid-review` on
every stage, then `tests-first` for each new feature or fix.

Only `SKILL.md` is loaded up front; `references/` and `scripts/` are used when the skill needs them.

## Sources and credits

- Written for the lecture "Untangle the code" in Ebrahim Zidan's software architecture course,
  after a dry run in which an agent "simplified" a receipt during a refactor and changed what it
  printed.
- Michael Feathers, *Working Effectively with Legacy Code* (2004): characterization tests and seams.
- Glenford Myers, *The Art of Software Testing* (1979): boundary values and equivalence classes.
- Brian Marick, "How to Misuse Code Coverage" (1999): coverage shows what ran, not what is checked.
- Mutation testing, from Richard Lipton's idea and DeMillo, Lipton and Sayward, "Hints on Test Data
  Selection" (1978): proving a test bites by breaking the code on purpose.
