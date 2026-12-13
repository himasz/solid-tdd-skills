---
name: untangle-solid
description: Take tangled code to clean SOLID code without changing behaviour, as a guided journey with human gates where they matter. Runs, in order, plan-tests, review-plan, write-tests, a human decision on each odd behaviour the tests pinned (keep, fix now test-first, or fix after the refactor), plan-refactor, review-plan again and refactor-in-stages (every stage designed with solid-design and checked with solid-review), then tests-first for each new feature or fix. Use when asked to untangle, clean up, refactor or modernise tangled or legacy code, split a god class, or make code testable and SOLID.
---

# Untangle: from tangled to clean, in reviewed stages

Tangled code becomes clean safely when two things happen in this order: **first tests hold
today's behaviour in place, then the structure changes in small, separate steps that can't change
that behaviour.** This skill runs the journey and keeps the human in charge at every gate.

## The journey

| Step | Skill | Produces | Gate |
|---|---|---|---|
| 1. Plan the tests | `plan-tests` | `untangle/<target>/test-plan.md` | |
| 2. Review the test plan | `review-plan` | fixes in the plan, `test-plan.review.md` | **human approves the test plan** |
| 3. Write the tests | `write-tests` | tests, stage by stage; `values.lock` | **human reviews each stage, approves the lock** |
| 4. Decide on the odd behaviours | this skill, and `tests-first` for each "fix now" | a decision per odd behaviour in the test plan; one commit per fix | **human decides each one** |
| 5. Plan the refactor | `plan-refactor` | `untangle/<target>/refactor-plan.md` | |
| 6. Review the refactor plan | `review-plan` | fixes in the plan, `refactor-plan.review.md` | **human approves the refactor plan** |
| 7. Refactor in stages | `refactor-in-stages`, with `solid-design` and `solid-review` (which runs the related tests) on every stage | one self-explaining commit per stage | none between stages |
| 8. Report | this skill | `untangle/<target>/report.md` | **human reviews the whole refactor**: report, then the stage commits |
| Then | `tests-first` | each new feature or fix, test first | human reviews the test list |

Use each skill when its step starts and follow it. These skills come as one set; if one is
missing, stop and ask the human to install the full set rather than improvising the step.

## Rules for every step

1. **Values never change.** From step 3 on, every expected value in the locked tests is fixed.
   Tests may move, be renamed or reach the code through new classes; their values may not
   change, and none may be skipped. A changed value means the business behaviour changed, which
   only happens through `tests-first` with the human's approval: a "fix now" decision in step 4,
   or a feature or fix after the report. The values guard
   (`untangle/<target>/values_guard.py check`) proves it.
2. **Tests run after every change.** Every edit to code or tests is followed by a test run (and
   the guard, once there is a lock). Run the full suite when it takes under about a minute;
   otherwise run the tests nearest the change after each edit, and the full suite before every
   commit and every gate.
3. **Stages stay separate.** One purpose, its own commit, its own checks, its own review. A
   stage never needs a later one. `review-plan` checks this before work starts.
4. **Gates wait for the human.** Show what the step produced, in plain words and with the file,
   and don't go on until the human approves. Record approvals in the plan files
   (`Status: approved by <name>, <date>`). The refactor stages have no gate between them: each one
   is a separate commit whose message explains it, and the human reviews them all at the end.
5. **Mistakes are corrected at the cause** (next section).

## When a real mistake happens

A real mistake is anything that breaks the rules above or proves an assumption wrong: a green test
turns red during the refactor, the guard fails, a removed line has no explanation, a review finds
a *Must fix* in finished work, a plan turns out wrong, or something was edited that shouldn't have
been (a locked test, vendor code). Every skill in the journey handles its own mistakes with the
same loop:

1. **Stop.** Don't build on it and don't fix forward.
2. **Undo** to the last good state (`git restore`, `git revert`, the plan's previous version).
3. **Name the cause** in one sentence: which assumption or rule failed.
4. **Fix the cause**, not the symptom: redo smaller, correct the plan, strengthen the test.
5. **Prove it:** rerun what failed, then the full suite and the guard.
6. **Record it** in `untangle/<target>/lessons.md`, one line:
   `date · step/stage · what happened · cause · fix · rule from now on`,
   and mention it at the next gate.
7. **The same mistake twice: stop and ask the human.**

Every skill reads `lessons.md` before it starts, so a lesson learned in one stage or session
protects all the later ones. If a mistake shows that an earlier step was wrong (a test the plan
missed, a stage that wasn't separate), go back to that step, correct it there, and pass its gate
again.

## Starting

- **Agree the target** with the human: which code, which entry points, which public signatures
  must stay, and a short name for `untangle/<target>/`.
- **Branch:** `untangle/<target>`, if the project uses git, starting from a clean working tree.
  Undo steps in the journey only ever touch the agent's own edits; changes that were already
  there belong to the human.
- **Baseline:** run the whole suite. Red or flaky: stop and report. Nothing safe can be built on it.

## Resuming

The work folder is the memory between sessions. Read `untangle/<target>/` first, `lessons.md`
included:

- no test plan → step 1; test plan not reviewed or not approved → step 2;
- test stages left → step 3, at the first unticked stage; tests done but no `values.lock` → finish step 3;
- an odd behaviour without a decision, or a "fix now" not done yet → step 4;
- no refactor plan → step 5; refactor plan not reviewed or not approved → step 6;
- refactor stages left → run the guard, then step 7 at the first unticked stage;
- everything ticked, no report → step 8.

Tell the human where you are resuming and why.

## Batch mode for the test stages

The refactor stages already run without waiting. The test stages (step 3) wait for a review after
each one; only when the human explicitly asks (for example in a live demo) keep going between
them, still posting every stage as you go. Either way, stop at anything red; the two plan
approvals (steps 2 and 6) and the decisions in step 4 always wait for the human.

## What tempts agents, and what catches it

| Temptation | What catches it |
|---|---|
| "Fixing" odd behaviour during the refactor (printing the stored total instead of recomputing it) | its own pinning test; the plan's *Must not change* list; `removed_lines.py`; solid-review's stage mode |
| "Fixing" a bug before it is pinned, or without anyone deciding | step 4: pinned first, decided by the human, fixed test-first |
| Turning a red test green by editing its expected value | the values guard |
| Skipping or disabling a test | the values guard counts skip markers |
| A stage that does two things, or needs a later stage | `review-plan`'s separation check |
| Several moves in one go | one move per stage, tests after every edit, one self-explaining commit per stage, the final review |
| Running only the tests that look related | the full suite before every commit and gate |
| Judging a stage in isolation (flagging what a later stage will do, missing work pulled in from another stage) | `solid-review` reads the plan first and checks the stage against it |
| Carrying on after red | the mistake loop: stop, undo, fix the cause; twice → ask |

## Step 4: decide on the odd behaviours

The tests now pin everything the code does, including what looked wrong: the test plan's "Looks
wrong" list and its questions for the business. Before the refactor is planned, the human decides
each one. Fixing before the tests would have been fixing blind; fixing now is safe, because every
other behaviour is held in place.

For each item, tell the human in plain words what it does today, who might rely on it (another
app, a report, a partner), and what fixing it costs now versus after the refactor (in tangled code
a fix may touch several places; afterwards it is often one class). Then the human picks:

| Decision | What happens |
|---|---|
| **Keep** | It stays pinned. `plan-refactor` lists it under *Must not change*. |
| **Fix now** | Before the refactor, one at a time, with `tests-first`: the human approves the new value; the locked test changes first and goes red; the smallest code change makes it green, with the full suite after every change; the lock is renewed; test, code and lock are committed together (`behaviour: reprints show the paid total (approved by Sara)`). No restructuring here: that's the refactor's job. |
| **Fix after the refactor** | It stays pinned for now, goes into the refactor plan's follow-ups, and is done with `tests-first` after the report, usually as a smaller change in cleaner code. |

Suggest "fix now" for things that hurt customers today and "after" for the rest, but the decision
is the human's. Record each one under its question in the test plan:
`Decision: fix now, by Sara, 2026-12-14 (commit 3f2a1c9)`. When nobody can decide yet: keep.

A security hole, or anything harming customers right now, doesn't wait for this step: fix it at
once as a normal hotfix with its own test, outside the journey, then start or resume the journey
from the fixed code.

## Step 8: the report

Fill `references/report-template.md`: before and after, the stages with their commits, the
locked tests and the guard result, the new tests, behaviour notes (pinned, not fixed), the
lessons recorded, what was deliberately not done, and follow-ups. Commit it.

Then the human reviews the whole refactor in one go: the report, `git log --reverse <start>..HEAD`
(each stage commit explains itself) and `git show <commit>` for any stage they want to see. A
change they ask for to one stage is a new commit with the same checks; a stage they reject is
reverted with `git revert`, newest first. Ask whether to keep `untangle/<target>/` (it documents
the work, and CI can keep running the guard) or remove it.

## After the untangle: new features and fixes

Every new feature or fix goes through `tests-first`: the test list is reviewed first, then one
red test at a time. If the change alters behaviour that a locked test pins (for example, fixing
the reprinted receipt), the human approves the new value, the locked test changes first (red),
then the code, then the lock is renewed with `values_guard.py lock`, and the commit says why.

## References

- `references/report-template.md`: the final report.
- `references/worked-example.md`: SnackOverflow's `OrderService` through every step, including
  the receipt trap, a corrected mistake, and the follow-up done test-first.
