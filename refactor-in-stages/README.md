# refactor-in-stages

Carries out an approved refactor plan one stage at a time: tests and the values guard after every
change, every removed line accounted for, `solid-review` on each stage, one self-explaining
commit per stage, and one human review of the whole refactor at the end.

Part of Ebrahim's SOLID + TDD skill set for AI coding agents. `untangle-solid` takes tangled
code to clean code in reviewed stages: `plan-tests` → `review-plan` → `write-tests` →
`plan-refactor` → `review-plan` → `refactor-in-stages`, with `solid-design` and `solid-review` on
every stage, then `tests-first` for each new feature or fix.

Only `SKILL.md` is loaded up front; `references/` and `scripts/` are used when the skill needs them.

## Sources and credits

- Written for the lecture "Untangle the code" in Ebrahim Zidan's software architecture course,
  after a dry run in which an agent "simplified" a receipt during a refactor and changed what it
  printed.
- Martin Fowler, *Refactoring* (1999, 2018), and Kent Beck, *Tidy First?* (2023): small
  behaviour-preserving steps, structure and behaviour kept apart.
- Michael Feathers (2004): refactoring under a test harness.
- `scripts/removed_lines.py` and `scripts/values_guard.py` are part of this skill set (MIT).
