# plan-refactor

Plans a refactoring of tested code as small, separate stages in plain words: what moves where,
what must not change, and which locked tests guard each stage.

Part of Ebrahim's SOLID + TDD skill set for AI coding agents. `untangle-solid` takes tangled
code to clean code in reviewed stages: `plan-tests` → `review-plan` → `write-tests` →
`plan-refactor` → `review-plan` → `refactor-in-stages`, with `solid-design` and `solid-review` on
every stage, then `tests-first` for each new feature or fix.

Only `SKILL.md` is loaded up front; `references/` and `scripts/` are used when the skill needs them.

## Sources and credits

- Written for the lecture "Untangle the code" in Ebrahim Zidan's software architecture course,
  after a dry run in which an agent "simplified" a receipt during a refactor and changed what it
  printed.
- Martin Fowler, *Refactoring* (1999, 2018): the catalogue of behaviour-preserving moves.
- Kent Beck: "make the change easy, then make the easy change", and *Tidy First?* (2023).
- Ola Ellnestam and Daniel Brolund, *The Mikado Method* (2014): ordering dependent changes.
- Michael Feathers (2004): seams, and refactoring under a test harness.
