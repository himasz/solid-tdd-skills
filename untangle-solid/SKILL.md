---
name: untangle-solid
description: Step-by-step, test-protected refactoring of tangled code into SOLID parts without changing behaviour. Use when asked to untangle, refactor to SOLID, split a god class or long method, make code testable, or separate business logic from databases, HTTP clients and vendor SDKs it builds itself. Pins current behaviour with locked tests first, then moves in small green steps in the order S, D, O, L, I.
---

# Untangle: same behaviour, better structure, small safe steps

The goal is **the same behaviour with a better structure**, reached in small steps that are
each verified by tests. Design judgment comes from the `solid-design` skill if it is available;
this skill is the procedure.

## Ground rules

1. **Behaviour stays the same.** No new features and no bug fixes inside the untangle. If you
   find something that looks like a bug, pin it as it is, note it, and report it.
2. **Pin behaviour before moving anything.** The pinning tests are **locked**: never edit,
   skip, disable, delete or weaken them during the untangle. If a locked test looks wrong,
   stop and ask the user.
3. **One move per step.** After every step the build passes and all tests are green. If a step
   goes red and the fix isn't obvious, undo the step and take a smaller one.
4. **Don't change signatures that callers outside the scope use** unless the user agreed.
5. **Follow the project's conventions** (its DI style, package layout, test framework).
6. **Stop when the pain is gone.** Record further ideas as follow-ups instead of doing them.

## Workflow

### 0. Understand the scope

- Read the target, its callers, and the build and test setup. Run the tests and note the
  baseline (count, time, anything already failing).
- Write a **seam map**:

  | Job | Who asks for changes | Outside details it touches | Variation axis | Used by |
  |---|---|---|---|---|
  | add up prices, Friday discount | shop owner | clock | — | placeOrder, printReceipt |
  | take payment | bank | Stripe SDK | cash / card / … | placeOrder |

  Outside details are anything not in your control: database, network, file system, clock,
  randomness, environment, vendor SDKs.
- For a large or ambiguous target (many files, public API changes, unclear behaviour), show
  the seam map and the planned steps to the user before changing code. For a small, clear
  target, go ahead and report at the end.

### 1. Pin the behaviour (and lock it)

- If good tests already cover the behaviour, lock them and list them.
- Otherwise write **characterization tests** at the public entry points: realistic inputs,
  assertions on what the code does *today* (return values, exceptions, data written, calls to
  the outside world, messages sent), including odd behaviour.
- Tangled code often builds its own clients, so it can't be tested untouched. Make the
  **smallest mechanical seam** first (its own step), then test. Fake the outside world at the
  outermost boundary (the vendor client, the database client, the clock), so later steps don't
  disturb the pins. See `references/pinning-behaviour.md`.
- Keep **construction out of the locked tests**: build the object under test in one small
  fixture that may change with the wiring. Inputs and assertions are what get locked.
- Run the locked tests against the original code. They must pass before step 2. Write the
  list of locked files into the step log.

### 2. Untangle in the order S → D → O → L → I

Each step is one move from `references/moves.md`, followed by build + tests.

- **S — split by reason to change.** Per job in the seam map: extract a method, then a class.
  The original becomes a coordinator that calls the parts in order. A copied rule gets one
  home. Move code verbatim first; tidy only after green.
- **D — sockets for outside details.** For each outside detail the business code builds or
  calls directly: an interface in business words, owned by the business side; constructor
  injection; `new` moves to the composition root; a fake for tests. No sockets around pure
  in-house logic.
- **O — new cases as new classes, on a real axis.** Where a `switch`/`if` on a kind of thing
  has two or more cases (or the user says more are coming), move each case into its own class
  behind a socket, chosen by key at startup. Keep today's fallback exactly: if an unknown or
  missing key used to mean "cash", it still does (pinned, and reported if it looks risky).
- **L — prove the promises.** For each socket with more than one implementation (fakes count),
  write one shared contract test suite and run it against all of them. Fix any plug that asks
  for more, gives less, or surprises (for example "not supported"). These are new tests; the
  locked tests stay untouched.
- **I — split fat interfaces by caller.** If callers use different slices of one interface,
  give each kind of caller its own interface.
- **Composition.** Replace inheritance used for reuse or variation with delegation.

Skip any principle that has no real pain in this code, and say so in the report.

### 3. Verify

- Build and the full test suite are green.
- Locked tests are unchanged: their diff is empty, and none is skipped or disabled.
- Extracted parts have their own small unit tests using fakes.
- Re-read the whole diff for behaviour changes: outputs, messages, order of side effects,
  error handling, logging that someone may rely on.
- Look for over-engineering you introduced: one-implementation interfaces around pure logic,
  classes that only forward calls, sockets nobody needs. Inline them.

### 4. Report

Use `references/report-template.md`: what moved where, the steps, locked tests (unchanged),
new tests, behaviour notes (suspected bugs pinned, not fixed), what you deliberately didn't do
and why, and follow-ups.

## Commits

If the project uses git and the user wants commits, make one commit per green step, for
example `untangle(S): extract PriceCalculator from OrderService`. Never commit on red. Never
push unless asked. Without commits, keep a step log in the report.

## Working as an agent

- One move at a time, even when several look mechanical. Batched moves hide which one broke
  a test, and make each commit harder to review. Run the relevant tests after each move, and
  the full suite after each principle.
- Never make a test pass by editing a locked test, hard-coding an expected value, skipping a
  test, or swallowing an exception.
- If you want to change behaviour, write it down as a follow-up instead.
- If the tests are slow or flaky, say so; don't untangle on top of a red or flaky baseline.

## References

- `references/pinning-behaviour.md`: characterization tests, seams in untestable code, locking.
- `references/moves.md`: the mechanical moves per principle, with Java examples.
- `references/report-template.md`: the final report.
- `references/worked-example.md`: a tangled Java `OrderService`, untangled step by step.
