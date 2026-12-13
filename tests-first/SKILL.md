---
name: tests-first
description: Tests as the requirements, written and reviewed before the code, then the minimum code to pass and a small refactor (TDD). Use when implementing a feature or bug fix test-first, when asked to write tests before code, when fixing a bug (reproduce it with a failing test first), or when an agent needs a clear definition of done. Keeps work on task with one red test at a time, no code without a test, and tests locked against edits.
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

## Locked tests

Once the user has reviewed the tests (or agreed to them), they are **locked**. Never edit,
skip, delete or weaken a locked test to make code pass. If a test looks wrong, stop and say
so; change it only with the user's agreement, as its own step.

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
- **Untested legacy code:** pin its current behaviour with characterization tests before
  changing it (see `untangle-solid` if available).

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
