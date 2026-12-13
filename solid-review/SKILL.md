---
name: solid-review
description: Review a diff, pull request, class, module, service design or API change through SOLID and composition, at class, service and API size, and review each refactor stage for hidden behaviour changes first. Use when asked to review design quality, coupling and cohesion, testability, service boundaries or API compatibility, to check a change against SOLID, or to review a stage inside refactor-in-stages. Reports evidence-backed findings ranked by the cost of leaving them, and flags over-engineering as well as tangling.
---

# SOLID review

Find the design problems that will make the **next** changes expensive, and the abstractions
that cost more than they buy. This is not a style or formatting review.

## Process

1. **Understand the intent.** What is the change for, and which changes are expected next?
   Read the ticket or PR description; ask if it's missing. Without this, S and O can't be
   judged fairly.
2. **Map the change.** Units touched; new dependencies (imports, constructor parameters,
   `new` of outside things); new interfaces, classes, services or endpoints; changed public
   contracts (method signatures, API schemas, events, database schemas).
3. **Check the principles at the sizes that apply**, with `references/checklist.md`. For each
   suspected issue, collect evidence: file and line, the dependency, the caller, the test that
   can't be written, the client that will break.
4. **Check over-engineering just as hard:** sockets with no second implementation and no test
   need, forwarding-only classes, plugin machinery for a variation that happened once,
   services that always deploy together, patterns with nothing to vary.
5. **Weigh each finding.** What does leaving it cost (now, on the next expected change,
   maybe never)? What does fixing it cost? Drop findings without a concrete cost.
6. **Report** in the format below.

## Stage mode: a refactor must not change behaviour

When the change is meant to keep behaviour (a refactor stage, an "untangle", a "clean-up"), hunt
for behaviour changes **before** judging the design. Any behaviour change in such a change is
**Must fix**: undo it, or split it out as a separate, approved, test-first change.

1. **Run the checks yourself** rather than trusting a summary: the full suite, the values guard
   (`python3 untangle/<target>/values_guard.py check --lock untangle/<target>/values.lock`) and the
   removed lines (`removed_lines.py` from `refactor-in-stages`, or read the diff's removed lines).
2. **Read every removed line** and find where its effect went. Look hardest at:
   - a value that used to be computed and is now read from storage, or the other way round (a
     receipt that recomputed the total now prints the stored one);
   - a dependency dropped from a class because it looked unnecessary (`ReceiptPrinter` no longer
     receives `PriceCalculator`);
   - reordered side effects; a changed default or fallback; different rounding, units, clock or
     time zone; a catch that now swallows what used to propagate; changed texts;
   - public signatures outside the agreed list.
3. **Read the diff of the test files:** changed, removed or loosened assertions, new skips, tests
   that now compute their expected values. Moves and renames are fine; changed values are not.
4. Then review the stage's design with the rest of this skill, at the sizes it touches.

## Severity

- **Must fix:** hurts now or on the very next change. Examples: a breaking API change for
  existing clients; business code welded to a vendor or database so the change can't be
  tested; a new service reading another service's tables; tests weakened or skipped to pass;
  a refactor stage that changes behaviour.
- **Should consider:** likely pain on the next expected change.
- **Over-engineering:** an abstraction that costs more than it buys; suggest inlining.
- **Note:** small or speculative. Mention briefly, or leave it out.

## Output

Most severe first, at most about ten findings, duplicates merged:

```
[Must fix] D · class — OrderService builds StripeClient itself
  Evidence: OrderService.java:42  new StripeClient(System.getenv("STRIPE_KEY"))
  Cost of leaving it: the new refund rule can't be unit-tested without a real Stripe key;
                      a red test may be Stripe's fault, not ours
  Smallest fix: PaymentGateway interface in business words, constructor injection,
                StripeGateway adapter, FakeGateway in tests
```

Then two short lists:
- **Good:** at most three real strengths worth keeping.
- **Not flagged on purpose:** things that look like violations but are fine here, and why
  (for example "no interface for `PriceCalculator`: pure in-house logic, one implementation").

## Rules

- **Evidence or it isn't a finding:** a concrete location and a concrete failure scenario.
- **No size laws:** method length, class length or field counts are not findings on their own.
  They can point you at a real S or I problem, which is then the finding.
- **Respect the framework's idioms** (Spring, NestJS, and so on).
- **Don't ask for interfaces** around pure in-house logic or single implementations with no
  test need.
- **For every changed contract** (API, event, schema, public interface), run the
  breaking-change list in the checklist. If the project has a compatibility tool (OpenAPI diff,
  `japicmp`, `buf breaking`, Pact), recommend running it rather than eyeballing.
- If the right answer depends on which changes are expected, say so and ask instead of guessing.

## When you make a real mistake

Real mistakes here: a finding that turns out wrong (the evidence doesn't hold), a problem you
passed that shows up later (a behaviour change found in a later stage or in production), or a
suggested fix that would itself change behaviour.

1. **Stop:** say so before anyone acts on the wrong finding or builds on the missed one.
2. **Undo:** withdraw the wrong finding with the reason; for a missed one, reopen the review of
   the stage that introduced it.
3. **Name the cause:** which check you skipped, or which evidence you misread.
4. **Fix the cause:** redo that check on the affected stage and on every stage reviewed since.
5. **Prove it:** the corrected finding has concrete evidence (file, line, failing scenario), and
   the stage passes the stage-mode checks.
6. **Record it** in `untangle/<target>/lessons.md` when there is a work folder, otherwise in the
   review: `date · solid-review · what happened · cause · fix · rule from now on`, and add the
   question that would have caught it to your checks for this project.
7. **The same miss twice: stop and ask the human** to review that kind of change with you.
