---
name: review-plan
description: Review a test plan or a refactor plan before any work starts, ideally with fresh eyes. Checks that every stage is separate (one purpose; finished, tested, committed and reviewed on its own; never needing a later stage), small, in the right order, complete and in plain words with real values. Fixes what it safely can, lists every change and open question, and hands the plan to a human for approval. Use after plan-tests and after plan-refactor, when asked to review or check a plan, or inside untangle-solid.
---

# Review a plan: separate stages a human can check one by one

A plan is only as safe as its stages. When stages are separate, each one can be done, tested,
committed and reviewed on its own, and a mistake stays inside one stage instead of spreading.
This skill reviews `untangle/<target>/test-plan.md` or `untangle/<target>/refactor-plan.md`
before anyone acts on it.

**Fresh eyes.** If your agent can start a separate helper (a subagent or a new session), let it
review with only the plan, the code, `lessons.md` and this skill, not the conversation that wrote
the plan. A reviewer who didn't write the plan finds more.

**Output:** the plan with the safe fixes applied and marked `(review)`, and
`untangle/<target>/<plan>.review.md` (for example `test-plan.review.md`) from
`references/review-template.md`.

## 1. Read

The plan, the code it is about, `untangle/<target>/lessons.md` if it exists, and for a refactor
plan also the approved test plan and the locked values
(`python3 untangle/<target>/values_guard.py show --lock untangle/<target>/values.lock`).

## 2. Separation check, stage by stage

Answer each question for every stage, in the table of the review file:

| Check | Question |
|---|---|
| One purpose | Can the title be said without an "and" joining two reasons? |
| Finishes alone | Can it be done, run green and committed without any later stage? |
| Own changes | Does it change things no other stage changes for a different reason? |
| Order stated | If it needs an earlier stage, does it say so? It never needs a later one. |
| Small | Tests: about 8 or fewer. Refactor: one move, a diff a human can review in about five minutes (as a rough guide, 5 files and 200 changed lines). |
| Own proof | Does it say when it is done, and which tests and checks prove it? |
| Revertible | Could its commit be reverted on its own (newest first) and leave everything green? |
| Reviewable | Will its commit make sense on its own when the human reviews all stages at the end? |

Every "no" is a finding. The usual fixes: split a stage that has two purposes; move a change into
the stage whose purpose it serves; merge two tiny stages that always change together; add the
missing "after stage n", done-when or checks; reorder so nothing needs a later stage. Draw the
dependency map (`1 → 2 → 3`, `6 needs 5`) in the review file; a stage with arrows to many others
is usually two stages.

## 3. Plan-specific checks

- Test plan: `references/test-plan-checks.md` (coverage of behaviours and conditions, tempting
  behaviours pinned on their own, exact values, seams, determinism).
- Refactor plan: `references/refactor-plan-checks.md` (every stage a real move with no behaviour
  change, guarded by named locked tests, the *Must not change* list, S → D → O → L → I order).

## 4. Fix, then report

- **Fix in the plan** what is clearly a fix: splitting or reordering stages, adding missing
  done-when lines, checks, "after stage n", must-not-change facts, or exact values read from the
  code. Mark each change `(review)` and list it in the review file.
- **Don't decide for the human.** Scope, what to pin or leave out, and design choices become
  questions, not edits.
- Severity: **Must fix** (unsafe or not reviewable: a stage that changes behaviour, a tempting
  behaviour without its own test, a stage that needs a later one, a missing guard test);
  **Should fix** (too big, vague, values missing); **Note**.
- Verdict: **ready for approval** when no Must fix is left, otherwise **needs another round**
  (fix, then review the changed stages again).

## 5. Human gate

Present the verdict, the separation table, the changes you made and the questions. The human
approves the plan (the status line at the top of the plan) or asks for changes; after changes,
review the changed stages again before work starts.

## When you make a real mistake

Real mistakes here: a problem you passed that shows up later during the work (a stage that turns
out to need a later one, a behaviour the plan missed, a stage that changes behaviour), or a fix
you applied that changed the plan's intent.

1. **Stop** the work that depends on it; don't let later stages build on a wrong plan.
2. **Undo** an edit that changed the plan's intent, and put it to the human as a question instead.
3. **Name the cause:** which check didn't catch it, or why its answer was wrong.
4. **Fix the cause:** correct the plan, and review the affected stages and every stage after them again.
5. **Prove it:** the separation table and the plan-specific checks pass for the corrected stages.
6. **Record it** in `untangle/<target>/lessons.md` (`date · review-plan · what happened · cause ·
   fix · rule from now on`), add the missed question to the review file's checks for this
   project, and tell the human at the next gate.
7. **The same miss twice: stop and ask the human** to review the plan with you.

## References

- `references/review-template.md`: the review file, with an example.
- `references/test-plan-checks.md`: checks for a test plan.
- `references/refactor-plan-checks.md`: checks for a refactor plan.
