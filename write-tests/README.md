# write-tests

Writes the planned tests stage by stage, proves each one can fail, and locks their values with
`scripts/values_guard.py` so no later change can quietly edit them.

Part of Ebrahim's SOLID + TDD skill set for AI coding agents. `untangle-solid` takes tangled
code to clean code in reviewed stages: `plan-tests` → `review-plan` → `write-tests` →
`plan-refactor` → `review-plan` → `refactor-in-stages`, with `solid-design` and `solid-review` on
every stage, then `tests-first` for each new feature or fix.

Only `SKILL.md` is loaded up front; `references/` and `scripts/` are used when the skill needs them.

## Sources and credits

- Written for the lecture "Untangle the code" in Ebrahim Zidan's software architecture course,
  after a dry run in which an agent "simplified" a receipt during a refactor and changed what it
  printed.
- Michael Feathers, *Working Effectively with Legacy Code* (2004): characterization tests, seams,
  fakes that sense.
- Llewellyn Falco's approval tests and the golden-master idea: pin the whole output.
- Mutation testing (DeMillo, Lipton and Sayward, 1978) and PIT (Henry Coles) for the sabotage checks.
- The values guard (`scripts/values_guard.py`) is part of this skill set (MIT).
