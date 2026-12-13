# solid-tdd-skills

Agent skills for SOLID design, safe refactoring, design review and test-first development.

Each skill is a folder with a `SKILL.md` in the open [Agent Skills](https://agentskills.io) format, so it works with
any agent that supports it: Claude Code, Codex, Cursor, GitHub Copilot, Gemini CLI, OpenCode and others.

| Skill | What it does |
|-------|--------------|
| [`solid-design`](solid-design/) | Decide where boundaries go in classes, modules, services and APIs, with costs as well as benefits. |
| [`untangle-solid`](untangle-solid/) | Refactor tangled code into SOLID parts in small, test-protected steps, without changing behaviour. |
| [`solid-review`](solid-review/) | Review a diff, PR or design through SOLID; flags over-engineering as well as tangling. |
| [`tests-first`](tests-first/) | TDD: tests as the requirements, written before the code, one red test at a time. |

## Install

With the [skills CLI](https://github.com/vercel-labs/skills), which detects your agents and copies to the right place:

```sh
npx skills add himasz/solid-tdd-skills
```

Or copy the folders by hand:

```sh
git clone https://github.com/himasz/solid-tdd-skills.git
cp -r solid-tdd-skills/{solid-design,untangle-solid,solid-review,tests-first} <skills-dir>/
```

| Agent | Project `<skills-dir>` | User `<skills-dir>` |
|-------|------------------------|---------------------|
| Claude Code | `.claude/skills/` | `~/.claude/skills/` |
| Codex | `.agents/skills/` | `~/.codex/skills/` |
| Cursor, Copilot, Gemini CLI, OpenCode, others | `.agents/skills/` | see your agent's docs |

Project folders can be committed to share the skills with the team.

**Agent without skill support?** Copy the folders anywhere in the repo and point at them from
`AGENTS.md` (or your agent's rules file), e.g.
"For design reviews, follow `skills/solid-review/SKILL.md`."

## Use

The agent picks a skill up automatically when the task matches its `description`, or ask for one
by name, e.g. "use solid-review on this diff" (`/solid-review` in agents with slash commands).

Only each `SKILL.md` loads up front; `references/` files are read when needed.

## Credits

See each skill's README for sources and credits.

## License

[MIT](LICENSE) © 2026 Ebrahim S. Zidan
