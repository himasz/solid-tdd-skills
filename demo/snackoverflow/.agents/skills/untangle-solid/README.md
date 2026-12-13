# untangle-solid

Part of Ebrahim's SOLID + TDD skill set for AI coding agents. `untangle-solid` takes tangled
code to clean code in reviewed stages: `plan-tests` → `review-plan` → `write-tests` →
`plan-refactor` → `review-plan` → `refactor-in-stages`, with `solid-design` and `solid-review` on
every stage, then `tests-first` for each new feature or fix.

Only `SKILL.md` is loaded up front; `references/` and `scripts/` are used when the skill needs them.

## Sources and credits

- The staged journey (plans reviewed before work, human gates, the values guard, the removed-lines
  check, the mistake loop with `lessons.md`) was added after a dry run in which an agent
  "simplified" a receipt during a refactor and changed what it printed.
- Kent Beck, *Tidy First?* (2023): structure and behaviour changes kept apart, in small steps.
- The concept-first approach (one question per principle, costs as well as benefits, the same
  idea at class, service and API size, guidance for AI-assisted work) comes from the lecture
  "Untangle the code" in Ebrahim Zidan's software architecture course.
- Several ideas were adapted, in new wording, from
  [ramziddin/solid-skills](https://github.com/ramziddin/solid-skills) (MIT License): the
  smell-to-refactoring map, complexity signals, simple design, the Rule of Three, shared
  contract tests and the TDD loop. That skill applies rules such as size limits strictly; these
  skills treat them as heuristics and weigh costs.
- Original authors of the ideas: Robert C. Martin (SOLID), Bertrand Meyer (open–closed, design
  by contract), Barbara Liskov and Jeannette Wing (substitution), the Gang of Four (interfaces,
  composition), Larry Constantine and David Parnas (cohesion, information hiding), Alistair
  Cockburn (ports and adapters), Eric Evans (bounded contexts, anti-corruption layer), Melvin
  Conway, Sam Newman (backend for frontend), Martin Fowler and Kent Beck (refactoring, smells),
  Kent Beck (TDD, simple design), Michael Feathers (seams, characterization tests), John
  Ousterhout (complexity), Sandi Metz (the wrong abstraction), Rebecca Wirfs-Brock (role stereotypes).
