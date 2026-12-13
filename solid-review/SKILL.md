---
name: solid-review
description: Review a diff, pull request, class, module, service design or API change through SOLID and composition, at class, service and API size. Use when asked to review design quality, coupling and cohesion, testability, service boundaries or API compatibility, or to check a change against SOLID. Reports evidence-backed findings ranked by the cost of leaving them, and flags over-engineering as well as tangling.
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

## Severity

- **Must fix:** hurts now or on the very next change. Examples: a breaking API change for
  existing clients; business code welded to a vendor or database so the change can't be
  tested; a new service reading another service's tables; tests weakened or skipped to pass.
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
