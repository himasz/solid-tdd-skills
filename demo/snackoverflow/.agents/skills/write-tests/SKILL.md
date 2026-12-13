---
name: write-tests
description: Write the tests from a reviewed and approved test plan, stage by stage. Pins what the code does today with exact values, runs the tests after every change, proves each test can fail, stops for human review after every stage, then locks the expected values with a values guard so no later change can quietly edit them. Use after plan-tests and review-plan, when adding characterization or pinning tests to existing code, or inside untangle-solid.
---

# Write the tests, stage by stage, then lock the values

**Before you start:** an approved test plan (`untangle/<target>/test-plan.md`, reviewed with
`review-plan`), a green suite, and a clean working tree (`git status` shows nothing to commit), so
that undoing a sabotage only ever touches the sabotage. Read `untangle/<target>/lessons.md` if it
exists.

## Ground rules

1. **Follow the approved plan.** If you find behaviour the plan missed, add it to the plan marked
   *(added)* and mention it at the review.
2. **Tests describe today.** No production change, except the plan's stage 0 seam: mechanical,
   behaviour-preserving, and committed on its own.
3. **Expected values are written out**: `6500`, `"Cart is empty"`, the whole receipt text. Never
   compute an expected value with production code or read it from a production constant. A test
   like that follows a business change instead of catching it.
4. **Tests run after every change:** after each test you add, each sabotage and each undo. Run the
   full suite when it takes under about a minute; otherwise the test file you're working on after
   each change, and the full suite before every commit.
5. **Every test passes on today's code and fails when its behaviour breaks** (sabotage check).
6. **Keep wiring out of the tests.** One fixture builds the object under test and may change
   later; the tests hold inputs and assertions only.
7. **Deterministic.** Fixed clock, seeded randomness and ids, in-memory fakes. No sleeps, no network.
8. **One stage at a time.** A stage's tests are written, run, committed and reviewed before the
   next stage starts.

## Each stage

1. **Write the stage's tests, one at a time**, and run the tests after each one. Arrange, act,
   assert, and a name that says the behaviour (`friday_orders_are_charged_ten_percent_less`). Not
   sure of today's exact value? Assert a placeholder (`"?"`), run, and copy the actual value from
   the failure. If it differs from the plan, the code surprised the plan: keep today's value,
   note the surprise for the review, and leave the code alone.
2. **Sabotage check, for each test:** make the smallest break in the production code that this
   test should notice (`references/sabotage-checks.md`), run, see this test fail, undo the break
   with version control (`git checkout -- <file>`), and run again: green. A test that stays green
   under its sabotage is too weak: strengthen it, or tell the human what it can't see.
3. **Before committing,** run the full suite and check the diff: production code is unchanged
   (`git diff --stat -- <production folder>` is empty, except in stage 0), so no sabotage was left
   behind.
4. **Tick the stage in the plan** and commit it on its own: `tests(stage 2): money rules`.
5. **Review gate.** Show the stage in plain words: each test as Given / When / Then with its
   values, its sabotage and the result, and any surprise. Wait for approval before the next stage.

## Lock the values (after the last stage)

1. Copy `scripts/values_guard.py` from this skill to `untangle/<target>/values_guard.py`, so the
   human, CI and later steps can run it without this skill.
2. From the project root, lock the folder(s) that hold the tests and their fixtures:

   ```
   python3 untangle/<target>/values_guard.py lock --tests src/test/java --lock untangle/<target>/values.lock
   ```

   `python3 untangle/<target>/values_guard.py show --lock untangle/<target>/values.lock` prints
   exactly what was locked, test by test.
3. Run `check` once to see it pass, show the human the summary, and when they approve commit
   `tests: lock values for <target>`.
4. Write the locked test files and the check command at the top of the test plan.

## What "locked" means from now on

**Allowed** (the guard stays green): moving a test to another file or class; renaming tests and
classes; changing the fixture and wiring; reaching the code through new class names.

**Not allowed without the human:** changing, adding or removing a value in a locked test;
deleting, skipping or disabling a locked test; loosening an assertion (`assertEquals` →
`assertNotNull`); catching an error the test expected. Each of these means the business
behaviour changed.

After every later change:

```
python3 untangle/<target>/values_guard.py check --lock untangle/<target>/values.lock
```

A new value is a business decision: the human approves it, it is made test-first (`tests-first`),
and only then is the lock renewed, with the reason in the commit message.

The guard compares values, not meaning: swapping two values inside one test keeps the same bag.
That's why the human still reads the diff of the test files at every review.

## When you make a real mistake

Real mistakes here, and what each one means:

| Signal | What went wrong |
|---|---|
| A new test fails on the unchanged code | its expectation is wrong, not the code: characterize again |
| A test stays green under its sabotage | the test is too weak, or the sabotage hit the wrong line |
| A test passes alone but fails in the suite, or fails sometimes | shared state, real time or order dependence |
| Production code differs before a commit (outside stage 0) | a sabotage or an accidental edit was left behind |
| Something locked or off limits was edited (vendor code, a locked test) | a rule was broken |
| The lock is missing tests or files | the wrong `--tests` folder |

The loop:

1. **Stop:** don't move to the next test or stage.
2. **Undo** to the last good state: `git checkout -- <file>` for the production code, or remove
   the wrong test.
3. **Name the cause** in one sentence.
4. **Fix the cause:** rewrite the test from today's real value; strengthen the assertion or the
   fake; fix the determinism; redo the lock with the right folders.
5. **Prove it:** the test passes on today's code, fails under its sabotage, and the full suite is
   green twice in a row.
6. **Record it** in `untangle/<target>/lessons.md`: `date · write-tests stage n · what happened ·
   cause · fix · rule from now on`. Mention it at the stage review.
7. **The same mistake twice: stop and ask the human.**

## References

- `references/pinning-behaviour.md`: characterization tests, seams in untestable code, fakes that
  record, the fixture.
- `references/sabotage-checks.md`: how to prove that a test bites; mutation tools.
- `scripts/values_guard.py`: `lock`, `check`, `show` for Java, Kotlin, Python, JavaScript/TypeScript,
  C# and Go. Python 3.8+, standard library only.
