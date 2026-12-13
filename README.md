# solid-tdd-skills

Claude Code skills for SOLID design, safe refactoring, design review and test-first development.

| Skill | What it does |
|-------|--------------|
| [`solid-design`](solid-design/) | Decide where boundaries go in classes, modules, services and APIs, with costs as well as benefits. |
| [`untangle-solid`](untangle-solid/) | Refactor tangled code into SOLID parts in small, test-protected steps, without changing behaviour. |
| [`solid-review`](solid-review/) | Review a diff, PR or design through SOLID; flags over-engineering as well as tangling. |
| [`tests-first`](tests-first/) | TDD: tests as the requirements, written before the code, one red test at a time. |

## Install

Copy the skill folders into your Claude Code skills directory:

```sh
git clone https://github.com/himasz/solid-tdd-skills.git
cp -r solid-tdd-skills/{solid-design,untangle-solid,solid-review,tests-first} ~/.claude/skills/
```

Or into a project's `.claude/skills/` to share them with the team.

## Use

Claude picks a skill up automatically when the task matches its description, or invoke one directly, e.g. `/solid-review`.

Only each `SKILL.md` loads up front; `references/` files are read when needed.

## Credits

See each skill's README for sources and credits.

## License

[MIT](LICENSE) © 2026 Ebrahim S. Zidan
