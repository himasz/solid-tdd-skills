# untangle-solid

Part of Ebrahim's SOLID skill set for Claude Code: `solid-design` (where the lines go),
`untangle-solid` (refactor tangled code safely), `solid-review` (review through SOLID at
class, service and API size) and `tests-first` (tests as the requirements).

Only `SKILL.md` is loaded automatically; `references/` files are read when the skill needs them.

## Sources and credits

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
