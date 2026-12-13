---
name: plan-tests
description: Plan the safety net before existing code changes. Finds the behaviour no test protects and the conditions no test exercises (branches, edge values, failures, time, side effects, odd behaviour), then writes a staged test plan in plain language for a human to approve. Use before refactoring or untangling code, before changing code with few or weak tests, when asked what is untested or which tests are missing, or as the first step of untangle-solid.
---

# Plan the tests: find what isn't protected, in plain words

Before code changes shape, tests have to hold today's behaviour in place. This skill finds the
gaps and writes a plan that a person can read and approve in a few minutes. It writes no test
code and changes no production code.

**Output:** `untangle/<target>/test-plan.md` (or wherever the project prefers), from
`references/test-plan-template.md`. `<target>` is a short name such as `order-service`.

## Ground rules

1. **Plan only.** No tests and no code changes in this step.
2. **Today's behaviour is the spec.** Plan to pin what the code does now, odd parts included.
   Anything that looks wrong goes under "Looks wrong" and "Questions", and is pinned as it is.
3. **Plain words, real values.** Short sentences in business language, with concrete numbers and
   texts: "2 Falafel wraps at 25.00 and 1 Cola at 15.00, paid by card on a Monday: Stripe is
   charged 6500 and the order is PAID". Explain a technical word the first time you use it.
4. **Separate, small stages.** Each stage has one purpose and can be written, run, committed and
   reviewed on its own; it may need an earlier stage, never a later one. 3 to 8 tests per stage,
   riskiest first.

## Workflow

### 1. Scope and baseline

- Read `untangle/<target>/lessons.md` if it exists, and apply its rules.
- Name the target (files, classes, entry points) and who calls it.
- Find how the tests run. Run the whole suite; note the count, the time and any failures.
  **Red or flaky: stop and report.** A safety net on a red baseline catches nothing.

### 2. What it does (behaviours)

For each public entry point, list what someone outside can observe:
return values; errors and their messages; data written; calls to the outside world and their
arguments (amount charged, SMS text and number); texts produced (receipts, emails, reports);
and the order of side effects when someone could rely on it (charge, then save, then notify).

### 3. When it does something different (conditions)

Walk the code and list every decision point, using `references/finding-conditions.md`:
branches; loops with 0, 1 and many items; guard clauses and early returns; error handling;
missing, null and unknown input; boundaries (exactly 200); time and dates (Friday, midnight,
time zone); randomness and ids; configuration and flags; failures of outside services; and
**the same rule written in two places** (do the copies agree?).

### 4. What is already protected

Find the existing tests that reach the target. Mark each behaviour and condition:

- **proven:** a test fails when this behaviour breaks,
- **touched:** a test runs this code but might not notice a change,
- **none.**

Coverage tools show which lines run (commands in `references/finding-conditions.md`), but a line
that runs is not a line that is checked. To prove a test bites, break the code on purpose in a
scratch edit (flip the Friday check, change 90 to 91), run, see red, undo, run again: green.
Sample a few now;
`write-tests` does it for every new test.

### 5. How the tests will reach the code (seams)

- The entry points to call, and what to fake: database, vendor clients, clock, randomness.
- If the code builds its own clients (`new StripeClient(...)` inside a method), it can't be
  tested as it is. Plan the **smallest mechanical seam** as **stage 0**: for example a second
  constructor that receives the clients, with the old constructor passing the real ones. No
  behaviour change.
- Fakes sit at the outermost boundary (the vendor client, the database client), so that later
  refactoring doesn't disturb the tests.
- One fixture builds the object under test; the tests hold only inputs and assertions.

### 6. Stages

Group the missing tests (and weak tests to strengthen) into stages, riskiest first:

0. seam (only if needed),
1. main happy paths (what customers do every day),
2. business rules and money (prices, discounts, rounding),
3. edges and failures (empty, boundaries, declined, timeouts),
4. **odd behaviour to pin** (see below),
5. side effects: exact texts, saved data, order of effects.

For each stage: the goal in one sentence; each test as a checklist line in Given / When / Then
with real values; what is faked; done when.

**Pin the tempting ones on purpose.** Some behaviour looks redundant or wrong, and that is exactly
what a later tidy-up removes by accident: a value recomputed instead of read (a receipt that
recomputes the total with the day it is *printed*), a rule copied in two places, a silent
fallback (an unknown payment method becomes cash), a swallowed error. Give each one its own
named test and write "looks wrong: pinned, not fixed". These tests are the ones that catch a
refactor that quietly changes results.

### 7. Questions for the business

List behaviour that looks wrong or undecided, each with today's answer. Until someone decides,
the plan pins today's answer. Fixes come later, test-first.

### 8. Review, then the human gate

1. Hand the draft to `review-plan` (best as a fresh helper that didn't write the plan). It checks
   that the stages are separate and that nothing is missing, applies the safe fixes and lists
   questions. Answer what you can from the code; leave the rest for the human.
2. Present a short summary (behaviours, conditions, already proven, stages, questions), the plan
   and the review file. The human approves or asks for changes; record the answer at the top of
   the plan (`Status: approved by <name>, <date>`).
3. **Don't write tests before the plan is approved.**

## When you make a real mistake

Real mistakes here: a behaviour or condition the plan missed, an expected value that doesn't
match the code, a stage with two purposes or one that needs a later stage, an assumption about
the code that turns out wrong. You usually hear about them from `review-plan` or from
`write-tests` surprises.

1. **Stop:** don't let tests be written from a wrong plan line.
2. **Undo:** set the wrong stage back to draft (`Status: draft, being corrected`).
3. **Name the cause** in one sentence (for example "read placeOrder but not printReceipt's copy
   of the price rule").
4. **Fix the cause:** correct the inventory of behaviours and conditions first, then the stages
   that depend on it, and mark each change `(corrected)`.
5. **Prove it:** the corrected stages go through `review-plan` and the human's approval again.
6. **Record it** in `untangle/<target>/lessons.md`: `date · plan-tests · what happened · cause ·
   fix · rule from now on`.
7. **The same kind of miss twice: stop and ask the human** to walk through the code with you.

## References

- `references/test-plan-template.md`: the plan file, with a filled example.
- `references/finding-conditions.md`: the conditions checklist, coverage commands per language,
  and quick sabotages that prove a test bites.
