---
name: refactor-in-stages
description: Carry out a reviewed and approved refactor plan one stage at a time. Each stage is shaped with solid-design, runs the tests and the values guard after every change, accounts for every removed line, is checked with solid-review, and is committed with a self-explaining message; the stages run one after another and the human reviews the whole refactor at the end. A real mistake is undone and corrected at its cause. Use when executing a refactor plan, continuing an untangle, or inside untangle-solid.
---

# Refactor in stages: one move, every check, one clear commit

**Before you start:** an approved `untangle/<target>/refactor-plan.md` (reviewed with
`review-plan`), a values lock, a green suite, and a passing guard. Work on a branch
(`untangle/<target>`). Read `untangle/<target>/lessons.md` if it exists. If anything is missing,
stop and say which step is missing.

**Start every stage from a clean working tree** (`git status` shows nothing to commit). Then an
undo can only ever touch this stage's own edits. If the tree isn't clean, stop and ask the human:
those changes are not yours to commit or discard.

## After every change: tests and guard

Every edit, however small (moving a method, changing a constructor, renaming), is followed by:

1. **the tests:** the full suite when it takes under about a minute; otherwise the tests nearest
   the change, with the full suite before the commit;
2. **the values guard:**
   `python3 untangle/<target>/values_guard.py check --lock untangle/<target>/values.lock`
   (if the copy is missing, use `scripts/values_guard.py` from this skill).

Red after an edit means that edit changed behaviour: see "When you make a real mistake".

## The stage loop

For the next unticked stage in the plan:

1. **Read the stage** and its *Must not change* lines. Run the locked tests that guard it: green.
2. **Shape it with `solid-design`:** names in business words, who owns the interface, what stays
   concrete. If the design you'd like needs a behaviour change, don't make it: add it to the
   plan's follow-ups and keep the planned move.
3. **Make the move in small edits** (`references/moves.md`), with tests and guard after each one:
   move the code as it is; then wire it; then tidy names.
   - Keep every computation, call, condition, constant, message, default, error and the order of
     side effects.
   - **Dependencies travel with the code.** If the moved code used the price rule, the new class
     gets the price rule (`ReceiptPrinter(PriceCalculator)`). It doesn't switch to a stored value
     because that looks simpler.
   - In tests, change only wiring (the fixture, construction), never a locked test's values.
4. **Account for removed lines:** `python3 <this skill's folder>/scripts/removed_lines.py` lists the
   removed lines that now exist nowhere. Write one line for each: "moved to X, same result because
   …" or "dead, proved by …". A line with no answer is a behaviour change.
5. **Review with `solid-review` in stage mode** on this stage's diff (best as a fresh helper). Give
   it the plan, the stage number and `lessons.md` with the diff: it reads the plan first, so it
   checks that the stage did exactly its planned move and doesn't flag what a later stage will do.
   It runs the related tests itself, then the behaviour-change hunt, then SOLID at the sizes that
   apply. Fix *Must fix* and *Off plan* findings inside the stage, with tests and guard after each
   fix; write the rest into the plan's follow-ups, and plan questions go to the human.
6. **Before committing:** full suite, guard, removed lines again.
7. **Commit the stage** with a message that explains it on its own
   (`references/stage-commit-template.md`): the subject names the stage
   (`refactor(stage 6, D): PaymentGateway interface with StripeGateway adapter`), the body says
   what moved, what was kept on purpose, how it was checked, where every removed line went, and
   any correction. Tick the stage in the plan with the commit id.
8. **Go on to the next stage.** There is no human gate between stages: the human reviews the whole
   refactor at the end, commit by commit. Never start the next stage with anything red or
   unexplained in the current one.

## When to stop and ask during the run

The stages run on their own, but stop and ask the human when:

- the same stage goes red twice, or the same mistake happens in another stage;
- `solid-review` raises a plan question that blocks the stage (it would need a behaviour change,
  or another stage first);
- a public signature outside the agreed list would have to change;
- the working tree isn't clean at the start of a stage.

Anything that doesn't block the stage (a *Should consider* finding, a follow-up, a question for
the business) goes into the plan's follow-ups for the final review.

## When you make a real mistake

In a refactor every red is a real mistake: a test that was green fails, the guard fails, a
removed line has no answer, solid-review finds a *Must fix*, or something off limits was edited
(a locked test, vendor code, a public signature).

1. **Stop.** Don't fix forward: don't edit a locked test, don't adjust a value, don't add a
   special case to get green.
2. **Undo your own edits only**, back to the last green state: `git restore <the files you just
   changed>`. If you can't tell which edit did it, set the whole attempt aside with
   `git stash push --include-untracked -m "stage <n>: failed attempt"` (it stays recoverable; drop
   it once the stage is green). A committed stage is undone with `git revert <commit>`, which
   keeps the history. Never discard changes you didn't make, and never use `git reset --hard` or
   `git clean`. Run the tests: green again.
3. **Name the cause** in one sentence. `removed_lines.py` and the failing test's name usually
   point at it ("ReceiptPrinter read the stored total instead of recomputing it").
4. **Fix the cause:** redo the stage in smaller edits, keeping what the cause shows must stay. If
   the plan itself was wrong (the stage needs a behaviour change, or another stage first), stop and
   send it back to `plan-refactor`: the corrected stage goes through `review-plan` and the human.
5. **Prove it:** the failing test and the guard pass, then the full suite.
6. **Record it** in `untangle/<target>/lessons.md`: `date · stage n · what happened · cause · fix ·
   rule from now on`, and in the stage's commit message under *Corrections*.
7. **Red again on the same stage, or the same mistake in another stage: stop and ask the human**,
   with what failed and your best explanation.

### A real example

In a dry run, an agent tidied `ReceiptPrinter` so that it printed the order's stored total
instead of recomputing it through `PriceCalculator`, and took `PriceCalculator` out of its
constructor, because that looked simpler. The locked test *a Monday order reprinted on a Friday
shows the discounted total* went red: reprints no longer recomputed with the day they were
printed, so the receipt's behaviour had changed. The loop: stop; undo the edit (green again); the
cause is "a dependency was dropped because it looked unnecessary"; redo the stage with
`ReceiptPrinter(PriceCalculator)`; tests and guard pass; record the rule *dependencies travel with
the code* in `lessons.md`, so later stages and sessions follow it too. Whether reprints *should*
show the paid total is a business question for later, test-first. Editing the test's expected text
to `65.00` would turn the suite green and hide the change: the values guard catches that, and
`removed_lines.py` points straight at the lost `prices.totalFor(...)` line.

## Finish: the human reviews everything at once

1. Run the full suite and the guard, then `solid-review` over the whole diff since the plan's
   starting commit, against the plan's target picture.
2. Write the report (`untangle-solid`'s template), including the list of stage commits.
3. Hand it to the human for **one review of the whole refactor**: the report, then
   `git log --reverse <start>..HEAD` (each commit message explains its stage), and `git show
   <commit>` for any stage they want to look into.
4. Their answer decides the rest: approved; a change to one stage (a new commit that fixes it,
   with the same checks); or undoing stages with `git revert`, newest first, once they say so.
   Because every stage is separate and one commit, any of these touches only what they point at.

## References

- `references/moves.md`: the mechanics of each move, with examples.
- `references/stage-commit-template.md`: the commit message that explains each stage.
- `scripts/removed_lines.py`: removed lines that now exist nowhere.
- `scripts/values_guard.py`: the same guard as in `write-tests`, for projects without a copy.
