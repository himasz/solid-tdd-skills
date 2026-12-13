---
name: solid-design
description: Concept-first SOLID and composition for deciding where boundaries go in classes, modules, services and APIs. Use when designing or restructuring code, splitting a class or a monolith, choosing interfaces or service boundaries, designing an API contract, choosing inheritance vs composition, or explaining a SOLID principle. Gives the question behind each principle, what it buys and costs at each size, and guardrails against over-engineering.
---

# SOLID design, concept first

SOLID is five questions about **where lines go**. The same questions work for a class, a
module, a service and an API. In AI-assisted work, code is cheap to write; choosing the
lines is the expensive decision, and it stays a human-level judgment. Use this skill to
make that judgment explicit, with costs as well as benefits.

## How to use it

1. **Name the size** you are working at: class, module/package, service, API/contract,
   or vendor/platform boundary. Most mistakes come from using the rules of one size at another.
2. **Ask the five questions** below for the parts that matter to the task.
3. For every "this hurts", say **what a change buys and what it costs at this size**.
   Change the structure only if it buys something real now:
   - a test you cannot write today,
   - a place that keeps changing for unrelated reasons,
   - a second implementation that exists or is concretely planned,
   - callers that break, or will, when a part changes.
4. Make the **smallest move** that removes today's pain (see `references/smells-and-moves.md`).
5. For boundaries other people will live with (modules, services, APIs), write the decision
   down in two or three sentences: the line, why it is there, what it costs.

## The five questions

| | The question | The cost to watch |
|---|---|---|
| **S** Single responsibility | Who asks for this to change? One asker (one reason) per unit. | Split too fine and one change touches five places. |
| **O** Open–closed | When the expected change comes, can it arrive as new code instead of edits to working code? | You can't be open to everything. Sockets where change never comes are noise. |
| **L** Liskov substitution | Can any implementation replace another without the caller noticing? | Promises are rarely written down. Write them as contract tests. |
| **I** Interface segregation | Does each caller see only what it uses? | Too fine is noise. Split by caller, not by method. |
| **D** Dependency inversion | Does the stable side own the socket, with details plugging in? | Indirection. One-implementation interfaces for your own pure logic are noise. |
| **+** Composition over inheritance | Is behaviour plugged in (*has a part*) rather than inherited (*is a kind*)? | Inheritance is fine for a true, shallow *is-a* whose shared behaviour won't vary. |

Read the principle's reference file before applying it in depth:
- `references/single-responsibility.md`
- `references/open-closed.md`
- `references/liskov-substitution.md`
- `references/interface-segregation.md`
- `references/dependency-inversion.md`
- `references/composition-over-inheritance.md`

## The same idea at every size

| | Class | Service | API |
|---|---|---|---|
| **S** | One asker per class. | One business capability, one owning team, its own data, deploys alone. Cut by business, not by tech layer. | One endpoint, one job: `POST /refunds`, not `POST /orders?action=refund`. |
| **O** | New behaviour is a new class behind a socket. | A new consumer subscribes to an event; the publisher is not edited or redeployed. | Add fields and endpoints. Never change or remove what clients use. |
| **L** | Every implementation passes the same contract tests. | A new version of a service keeps the old contract; consumer-driven contract tests guard it. | No new required fields, no renamed or removed fields, no new meaning, no stricter validation, no new errors for requests that used to work. |
| **I** | One small interface per kind of caller. | One small API per client app (backend for frontend). | Separate public, partner and admin surfaces; tokens scoped to what each client needs. |
| **D** | The business owns the interface; database and vendors plug in; fakes plug in for tests. | Depend on a published contract, never on another service's tables. Wrap vendors in your own interface (anti-corruption layer). | Contract first (OpenAPI or schema). Don't let database tables become the API's shape. |
| **+** | Plug parts in; avoid subclass-per-combination and fragile base classes. | Small shared contracts, not a shared "base service" library every service must extend. | — |

Bigger sizes make the same mistake more expensive. A wrong class boundary is a refactoring;
a wrong service boundary means network calls, partial failures, copied data and coordinated
deploys. Find seams as **modules inside the monolith first**; promote a module to a service
when it needs to deploy, scale or fail on its own.

## Guardrails

- **No size laws.** Line counts and "max two fields" are hints for spotting smells, not
  rules. Split by reason to change, not by size.
- **Interfaces only at real seams:** outside details (database, network, file system, clock,
  randomness, vendor SDKs), a second implementation that exists or is planned now, or a fake
  a test genuinely needs. Not for your own pure business logic.
- **Rule of three** before extracting a shared abstraction. Duplication is far cheaper than
  the wrong abstraction.
- **Don't fight the framework.** Use its dependency injection and conventions (Spring
  constructor injection, NestJS providers, and so on). See `references/languages.md`.
- **Structure changes and behaviour changes are separate steps.** Never both in one move.
  Design decides where code lives, never what it computes: if a cleaner design would change a
  result (a receipt printing the stored total instead of recomputing it), that's a behaviour
  change, to be done separately and test-first.
- **Code changed from this advice runs the tests after every edit.**
- **Patterns are recipes, not goals.** Use one when a principle asks for it: Strategy for O,
  Adapter for D around a vendor, events/Observer for O between parts, Decorator to add
  behaviour without editing, a factory or DI config at the composition root.
- **Stop when the pain is gone.** A design that is "SOLID enough" for today's changes beats
  a perfect one nobody can follow.

## In AI-assisted work

- **Code is cheap; boundaries aren't.** Decide the seams with the user; let agents fill them.
- **A socket plus tests is a safe box.** Brief agents as "implement `X` behind `PaymentGateway`;
  the shared contract tests must pass". The diff stays small and reviewable.
- **Without a socket, the easiest change is one more `if`** inside working code, for people
  and agents alike. Where a variation axis is real, leave a socket and ask for a new class.
- **Small parts fit in context.** Small interfaces and composed parts can be read, replaced
  and tested alone; deep inheritance chains must be read whole.
- **Least privilege for agents is I.** Give an agent only the tools and access its task needs.

## When asked to design something, answer with

1. The seams you propose, as a table: part · reason to change (who asks) · socket and its
   owner · what plugs in.
2. What each seam buys and costs, at its size.
3. What you deliberately did **not** abstract, and why.
4. Open questions that change the answer (usually: which changes are actually expected?).

Keep it short. If the user wants code, follow up with `untangle-solid` (existing code, in
reviewed stages) or `tests-first` (new behaviour) if those skills are available.

**Inside `refactor-in-stages`,** answer for the current stage only: the shape of this one move,
the names in business words, who owns the interface, what stays concrete, and which dependencies
the moved code takes with it. Leave later stages to their turn.

## When you make a real mistake

Real mistakes here: advice that would change behaviour; a boundary that doesn't remove the pain
(every change now touches more places than before); an interface with no second implementation
and no test need; rules of one size applied at another; a design that fights the framework.

1. **Stop:** say so before anyone builds more on it.
2. **Undo:** withdraw the advice; if code was already built on it, it is reverted in the step that
   built it.
3. **Name the cause** in one sentence (which question was skipped, which size was confused).
4. **Fix the cause:** give the smallest design that removes today's pain, with its costs.
5. **Prove it:** the test that couldn't be written before can be written now, the change that was
   painful now touches one place, and the tests are green.
6. **Record it** in `untangle/<target>/lessons.md` when there is a work folder, otherwise in the
   design note: `date · solid-design · what happened · cause · fix · rule from now on`.
7. **The same mistake twice: stop and ask the human** which changes they actually expect.
