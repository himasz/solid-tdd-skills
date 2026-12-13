---
name: tests-first
description: Tests as the requirements, written and reviewed before the code, then the minimum code to pass and a small refactor (TDD), with the tests run after every change. Use when implementing a feature or bug fix test-first, for every new feature or fix after untangle-solid, when asked to write tests before code, when fixing a bug (reproduce it with a failing test first), or when an agent needs a clear definition of done. Keeps work on task with one red test at a time, no code without a test, and locked tests and values changed only with the human's approval.
---

# Tests first: the requirements, before the code

Writing the tests first pays off for people and agents alike:

- **Requirements first.** The rules are written as tests before any code exists, so they are
  reviewed while a wrong rule costs one line, not a rewrite.
- **Never lose sight.** The test list says what's done and what's left; red means not finished.
- **The minimum, then tidy.** Only code a test asks for, then a small clean-up. Nothing is
  there "just in case", and every piece is cleaned while it's small.
- **For agents:** a clear target (done means green), one red test at a time keeps the work on
  task, no test means no code (so no extras nobody asked for), and a made-up rule or method
  shows up red instead of hiding in a big diff.

## Workflow

1. **Test list.** Turn the request into concrete examples in domain words: input → expected,
   including edges and failures. Ask about anything ambiguous before coding ("an order of
   exactly 200: free delivery or not?").
2. **Review when it matters.** If the behaviour is new, ambiguous or costly to get wrong, show
   the list (or the test code) to the user before implementing. The tests are the spec.
3. **Red.** Write one test from the list. Run it. It must fail, and for the expected reason.
4. **Green.** Write the minimum code that passes: fake it with a constant if unsure, and let
   the next example force the real logic (triangulation), or write the obvious implementation
   if it is truly obvious.
5. **Refactor.** With everything green, clean up: names, duplicated knowledge, extractions.
   This step is not optional; skipping it piles up `if`s.
6. **Repeat** until the list is done. Tick items off as you go.
7. **Finish:** all tests green, the list fully ticked, and the report says which tests were added.

**Run the tests after every change**, in every phase: after writing a test (red, for the right
reason), after each bit of code (green), and after each small clean-up (still green). The full
suite when it takes under about a minute; otherwise the nearest tests after each change and the
full suite before every commit.

## Locked tests

Once the user has reviewed the tests (or agreed to them), they are **locked**. Never edit,
skip, delete or weaken a locked test to make code pass. If a test looks wrong, stop and say
so; change it only with the user's agreement, as its own step.

## Changing behaviour that locked tests pin

In a project with a values lock (`untangle/<target>/values.lock`, from `write-tests`), a change to a
pinned behaviour changes a locked value. That is a business decision (in an untangle, a "fix now"
or "fix after the refactor" decision, or a new feature):

1. The human approves the new behaviour: name the locked test and its new value.
2. Change that test first and run it: it fails, for the expected reason.
3. Change the code: everything green.
4. Renew the lock and commit test, code and lock together, saying why
   (`behaviour: reprinted receipts show the paid total (approved by Sara)`):

   ```
   python3 untangle/<target>/values_guard.py lock --tests <test folders> --lock untangle/<target>/values.lock
   ```

Any other locked value that changes on the way is a mistake, not part of the feature.

## Rules for agents

- No hard-coded answers beyond the first "fake it"; the next example must force real logic.
- No special-casing test inputs, no swallowed exceptions, no `@Disabled`/`skip` to get green.
- Mock only at boundaries you own (sockets); assert behaviour, not implementation details.
- Before finishing, read your own diff: every production change should be demanded by a test.

## Bug fixes

Reproduce the bug with a failing test first, at the lowest level that shows it. Then fix it.
The test stays, so the bug can't come back silently.

## Tests and design

- **Hard to test means a design hint.** Usually the code builds its own database, clock or
  vendor client (missing socket, D), or does several jobs (S). See `solid-design` if available.
- **Fakes at sockets** make unit tests fast and deterministic. Fakes can drift from the real
  thing, so keep a few slower tests against the real database or the vendor's test mode.
- **One contract suite per socket**, run against every implementation including fakes (L).
- **Untested legacy code:** pin its current behaviour before changing it: `plan-tests` and
  `write-tests`, or the whole `untangle-solid` journey, if available.

## When you make a real mistake

A red test right after you write it is expected, not a mistake. Real mistakes here:

| Signal | What went wrong |
|---|---|
| A new test passes before any code exists | it tests nothing new, or the behaviour already exists |
| A test fails for a different reason than expected | the test or its setup is wrong |
| A test that was green turns red after your change | your change broke existing behaviour |
| The values guard fails, or a locked test was edited | a business value changed without approval |
| Code exists that no test asked for | you wrote more than the test demanded |

1. **Stop.** Don't fix forward and don't loosen a test to get green.
2. **Undo** to the last green state: the last change (`git restore`), or the wrong test.
3. **Name the cause** in one sentence.
4. **Fix the cause:** rewrite the test so it fails for the right reason; take a smaller step;
   delete code no test asked for; ask the human before touching a locked value.
5. **Prove it:** the new test fails then passes for the right reason, and the full suite (and the
   guard, if there is a lock) is green.
6. **Record it** in `untangle/<target>/lessons.md` if the project has a work folder, otherwise in
   your report: `date · tests-first · what happened · cause · fix · rule from now on`.
7. **The same mistake twice: stop and ask the human.**

## Be honest about the limits

- **Tests are the spec.** Wrong tests produce the wrong code, built perfectly. Review them like
  requirements, because they are.
- **Small steps grow good classes but don't decide the big structure:** modules, services,
  where the data lives. That still needs design.

## Reference

`references/test-design.md`: test lists, naming, arrange–act–assert, triangulation, test
doubles, test levels, determinism, contract tests, with JUnit 5 examples.

Origins: Kent Beck, *Test-Driven Development: By Example* (2002), whose stated goal, borrowed
from Ron Jeffries, is "clean code that works".
