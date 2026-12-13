# solid-tdd-skills

Agent skills for SOLID design, safe refactoring, design review and test-first development.

Each skill is a folder with a `SKILL.md` in the open [Agent Skills](https://agentskills.io) format, so it works with
any agent that supports it: Claude Code, Codex, Cursor, GitHub Copilot, Gemini CLI, OpenCode and others.

## The journey: from tangled to clean, in reviewed stages

`untangle-solid` runs the other skills in order and stops for a human at every gate:

```
plan-tests ─▶ review-plan ─▶ [human approves] ─▶ write-tests (stage by stage, each reviewed) ─▶ lock values
                                                                                                   │
   [human decides each odd behaviour the tests pinned: keep · fix now, test-first · fix after] ◀───┘
   │
   ▼
plan-refactor ─▶ review-plan ─▶ [human approves] ─▶ refactor-in-stages ─▶ report ─▶ [human reviews it all] ─▶ tests-first
                                                    (each stage: solid-design → small edits, tests      for every new feature
                                                     after every change → solid-review → commit)
```

| Skill | What it does |
|-------|--------------|
| [`untangle-solid`](untangle-solid/) | The parent: runs the journey in order, with human gates, resuming from the `untangle/<target>/` work folder. |
| [`plan-tests`](plan-tests/) | Finds untested behaviour and missing conditions; writes a staged test plan in plain words. |
| [`review-plan`](review-plan/) | Reviews a test plan or a refactor plan: every stage separate, small, guarded and reviewable on its own. |
| [`write-tests`](write-tests/) | Writes the planned tests stage by stage, proves each one can fail, locks their values. |
| [`plan-refactor`](plan-refactor/) | Plans the refactor as one-move stages (S → D → O → L → I), each with what must not change. |
| [`refactor-in-stages`](refactor-in-stages/) | Carries out the plan stage by stage: tests and values guard after every change, removed lines accounted for, one self-explaining commit per stage, one human review at the end. |
| [`solid-design`](solid-design/) | Decide where boundaries go in classes, modules, services and APIs, with costs as well as benefits. |
| [`solid-review`](solid-review/) | Review a diff, PR or design through SOLID. Reads the plan first, so a stage is never judged in isolation; in stage mode, hunts hidden behaviour changes. |
| [`tests-first`](tests-first/) | TDD: tests as the requirements, written before the code, one red test at a time. |

Every skill can also be used on its own: "use plan-tests on PaymentService", "review this diff with
solid-review", "add the delivery fee test-first".

## Three rules that make it safe

1. **Values never change.** Once the tests are written they are locked with
   `values_guard.py`: tests may move or be renamed, but their expected values may not change and
   none may be skipped. A changed value means business behaviour changed, which only happens
   through `tests-first` with a human's approval.
2. **Tests run after every change.** Every edit is followed by the tests (and the guard, once
   there is a lock). Red means the edit is undone, not patched over.
3. **Mistakes are corrected at the cause.** Every skill follows the same loop: stop, undo, name
   the cause, fix the cause, prove it, record it in `untangle/<target>/lessons.md`. The same
   mistake twice means asking the human.

## Install

With the [skills CLI](https://github.com/vercel-labs/skills), which detects your agents and copies to the right place:

```sh
npx skills add himasz/solid-tdd-skills
```

Or copy the folders by hand:

```sh
git clone https://github.com/himasz/solid-tdd-skills.git
cp -r solid-tdd-skills/{untangle-solid,plan-tests,review-plan,write-tests,plan-refactor,refactor-in-stages,solid-design,solid-review,tests-first} <skills-dir>/
```

| Agent | Project `<skills-dir>` | User `<skills-dir>` |
|-------|------------------------|---------------------|
| Claude Code | `.claude/skills/` | `~/.claude/skills/` |
| Codex | `.agents/skills/` | `~/.codex/skills/` |
| Cursor, Copilot, Gemini CLI, OpenCode, others | `.agents/skills/` | see your agent's docs |

Install the whole set: `untangle-solid` calls the others by name.
Project folders can be committed to share the skills with the team.

**Agent without skill support?** Copy the folders anywhere in the repo and point at them from
`AGENTS.md` (or your agent's rules file), e.g.
"For design reviews, follow `skills/solid-review/SKILL.md`."

**Requirements:** the scripts (`values_guard.py`, `removed_lines.py`) need Python 3.8 or newer and
nothing else. The guard reads Java, Kotlin, Python, JavaScript/TypeScript, C# and Go tests.

## Use

The agent picks a skill up automatically when the task matches its `description`, or ask for one
by name, e.g. "untangle OrderService with untangle-solid" or "use solid-review on this diff"
(`/solid-review` in agents with slash commands).

Only each `SKILL.md` loads up front; `references/` and `scripts/` are used when needed.

A run of the journey leaves a work folder in the project, for the humans and for the next session:

```
untangle/order-service/
  test-plan.md            test-plan.review.md
  refactor-plan.md        refactor-plan.review.md
  values.lock             values_guard.py
  lessons.md              report.md
```

## Demo

[`demo/snackoverflow`](demo/snackoverflow/) is the tangled `OrderService` from the lecture, ready to
untangle live.

## Maintaining this repo

```sh
python3 tools/check_skills.py          # frontmatter, references, duplicated scripts, demo copies
python3 tools/check_skills.py --sync-demo   # copy the skills into demo/snackoverflow/.agents/skills
python3 -m unittest discover -s tools/tests # tests for values_guard.py and removed_lines.py
```

## Credits

See each skill's README for sources and credits.

## License

[MIT](LICENSE) © 2026 Ebrahim S. Zidan
