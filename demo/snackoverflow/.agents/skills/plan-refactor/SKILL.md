---
name: plan-refactor
description: Plan a refactoring of tested code as small stages in plain language. Maps the jobs tangled together, sketches the target with solid-design, lists what must not change, and orders one-move stages (S, D, O, L, I) that each say what moves where, which locked tests guard it and how it will be checked. Use before restructuring or untangling code, before splitting a class, module or service, or inside untangle-solid once the tests are locked.
---

# Plan the refactor: small stages anyone can follow

**Before you start:** today's behaviour is pinned and the test values are locked (`write-tests`),
every odd behaviour the tests pinned has a decision (keep, fix now, fix after; `untangle-solid`),
and the suite is green. If not, stop: run `plan-tests` and `write-tests` first, or have the human
accept the risk in writing.

**Output:** `untangle/<target>/refactor-plan.md`, from `references/refactor-plan-template.md`.

## Ground rules

1. **Plan only.** No code changes in this step.
2. **A stage moves code; it never changes what the code computes.** Every value, call,
   condition, message, default, error and the order of side effects stays the same. Bug fixes,
   features and "simplifications" that change a result go to Follow-ups, to be done later,
   test-first.
3. **One move per stage, and stages kept separate.** Each stage has one purpose, can be done,
   tested, committed and reviewed on its own, and never needs a later stage. Small enough to
   review in about five minutes, and the suite is green after it.
4. **Plain words.** Real names, a one-sentence reason, and "after this stage, X calls Y".
5. **Design with `solid-design`:** names in business words, who owns each interface, what stays
   concrete. No interfaces around pure in-house logic; wait for the third copy before
   abstracting.

## Workflow

### 1. Read

`untangle/<target>/lessons.md` if it exists (apply its rules), the code, the approved test plan,
the lock summary (`values_guard.py show --lock ...`), and the callers of the target.

### 2. Map the jobs

| Job | Who asks for changes | Outside details it touches | Variation axis | Used by |
|---|---|---|---|---|
| add up prices, Friday discount | shop owner | clock | none | placeOrder, printReceipt |
| take payment | bank | Stripe SDK | cash, card, more coming | placeOrder |

Outside details are anything not in your control: database, network, file system, clock,
randomness, environment, vendor SDKs.

### 3. Must not change

Write down, in plain words, the facts that every stage keeps, each with the locked test that pins
it. Put the **tempting** ones first: behaviour a tidy-up is likely to "fix" by accident. Read the
decisions in the test plan: every *keep* and every *fix after the refactor* goes here (a fix after
also goes to the follow-ups); a *fix now* is already done and its new value is locked.

- "The receipt recomputes the total with the day it is printed, using the same price rule as
  checkout." (pinned by *a Monday order reprinted on a Friday shows the discounted total*)
- "An unknown or missing payment method is treated as cash."
- "Charge, then save, then SMS. A declined card saves and sends nothing."

### 4. Target picture

Use `solid-design` to sketch the end state: the parts, who uses whom, the interfaces and their
implementations, the composition root (the one place that wires real objects). Mark what stays
concrete and why. A small table or a few lines of text is enough.

### 5. Stages

Order them **S → D → O → L → I**, then composition, using `references/stage-catalogue.md`.
Skip a principle where the code has no real pain, and say why. Each stage states:

- **Why:** one sentence.
- **Moves:** what code moves where, by name.
- **After this stage:** who calls what.
- **Must not change:** the facts from step 3 that this stage could break, and **the dependencies
  that travel with the code** ("ReceiptPrinter keeps using PriceCalculator, with the print day").
- **Guarded by:** the locked tests that would go red if the stage broke behaviour.
- **New tests:** only for new parts (unit tests, contract tests). Locked tests are never edited.
- **Check:** tests after every change, values guard, removed lines accounted for, `solid-review`.
- **Size and risk:** files touched; what could go wrong and how we'd notice.

### 6. Not doing, and follow-ups

What you deliberately won't do (and why), and the behaviour changes found along the way:
suspected bugs, questions for the business, features. Each follow-up is done later with
`tests-first`.

### 7. Review, then the human gate

1. Hand the draft to `review-plan` (best as a fresh helper that didn't write the plan). It checks
   that every stage is separate, is a real move, is guarded by locked tests, and that nothing is
   missing; it applies the safe fixes and lists questions.
2. Present the plan and the review file, and wait for the human. Record the answer at the top
   (`Status: approved by <name>, <date>`).
3. **Don't change code before the plan is approved.**

## When you make a real mistake

Real mistakes here: a stage that turns out to change behaviour, to need a later stage, or to do
two things; a *Must not change* fact that was missing; a job left out; a design that doesn't fit
the code. You usually hear about them from `review-plan`, or from `refactor-in-stages` when a
stage goes red.

1. **Stop:** no more stages run from the wrong part of the plan.
2. **Undo:** set the affected stages back to draft (`Status: draft, being corrected`); if a stage
   was already done wrongly, it is reverted in `refactor-in-stages`.
3. **Name the cause** in one sentence (for example "planned ReceiptPrinter without saying it keeps
   PriceCalculator").
4. **Fix the cause:** correct the *Must not change* list or the job map first, then split, reorder
   or rewrite the affected stages and every stage that depends on them; mark changes `(corrected)`.
5. **Prove it:** the corrected stages go through `review-plan` and the human's approval again.
6. **Record it** in `untangle/<target>/lessons.md`: `date · plan-refactor · what happened · cause ·
   fix · rule from now on`.
7. **The same kind of mistake twice: stop and ask the human** to plan the next stages with you.

## References

- `references/refactor-plan-template.md`: the plan file, with the SnackOverflow example.
- `references/stage-catalogue.md`: the stage types per principle, their order, and the changes
  that look like moves but aren't.
