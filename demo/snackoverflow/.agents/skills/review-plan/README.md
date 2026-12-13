# review-plan

Reviews a test plan or a refactor plan before work starts, so that every stage is separate,
small, guarded and reviewable on its own by a human.

Part of Ebrahim's SOLID + TDD skill set for AI coding agents. `untangle-solid` takes tangled
code to clean code in reviewed stages: `plan-tests` → `review-plan` → `write-tests` →
`plan-refactor` → `review-plan` → `refactor-in-stages`, with `solid-design` and `solid-review` on
every stage, then `tests-first` for each new feature or fix.

Only `SKILL.md` is loaded up front; `references/` and `scripts/` are used when the skill needs them.

## Sources and credits

- Written for the lecture "Untangle the code" in Ebrahim Zidan's software architecture course,
  after a dry run in which an agent "simplified" a receipt during a refactor and changed what it
  printed.
- Kent Beck, *Tidy First?* (2023): keep structure changes and behaviour changes apart, in small
  separate steps.
- Ola Ellnestam and Daniel Brolund, *The Mikado Method* (2014): mapping which change needs which
  before making any of them.
- Martin Fowler, *Refactoring* (1999, 2018): small, behaviour-preserving steps.
