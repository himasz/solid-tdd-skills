# SOLID review checklist

Questions to ask, with where to look for evidence. Use the sizes that apply to the change.

## Plan match (before anything else)

- Which plan or intent does this change belong to, and which stage or step is it? Is the plan
  approved?
- Does the change do this step's moves, all of them and nothing else? Is any work from another
  stage pulled in, or any of this stage's work missing?
- Does it keep every *Must not change* fact this stage lists?
- Does it respect the stage's dependencies (it needs only earlier stages)?
- Which suspected issues does a later stage already handle? List them as *Planned later*, not
  findings, unless this change makes that stage harder or riskier.
- Does the change match the plan's names, ownership and target picture? If not, is it a mistake
  in the change, or a question about the plan for the human?

## Behaviour-change hunt (refactor stages, first)

- Do the full suite and the values guard pass when you run them yourself?
- For every removed line: where did its effect go? Is anything computed differently, or no longer
  computed at all?
- Is any value now read from storage that used to be recomputed (or the other way round)?
- Did a class lose a dependency (a price rule, a clock, a client) that the moved code used?
- Did the order of side effects, a default or fallback, rounding, units, the clock or time zone,
  error handling, or a text change?
- Did any test change its values, lose an assertion, get skipped, or start computing its
  expected values from production code?
- Did a public signature change outside the agreed list?

## S — one reason to change

- **Class:** Can each changed class be described without "and"? Does one method mix business
  rules with SQL, HTTP, messaging or formatting? *Evidence: imports from unrelated areas; one
  method touching prices, payments, storage and notifications.*
- Is the same business rule copied into the change (bill and receipt, frontend and backend)?
- Was a new job added to a class that already changes for other askers? *Evidence: version
  history of the file: unrelated features keep landing here.*
- **Split too fine:** does one feature now touch many tiny classes that always change together?
- **Service:** does the change make one service the home of another team's job? Do several
  services have to deploy together for this feature (distributed monolith)?
- **API:** does an endpoint gain an action flag or mode parameter that turns it into several jobs?

## O — add, don't edit

- Does the change add another branch to an `if`/`switch` on a kind of thing that already has
  two or more branches, in more than one place?
- Did a working, tested component have to be opened for a variation on an axis that was
  expected? Would a socket have made it one new class?
- **Over-applied:** is there plugin machinery, a registry or a strategy for a variation that
  has happened once and isn't planned?
- **Service:** did the producer have to change (and redeploy) to add a new consumer? Would an
  event have avoided it?
- **API/data:** are changes additive? Is a schema change done as expand → migrate → contract?

## L — keep the promise

- Do callers check concrete types (`instanceof`, type switches) after this change?
- Does any implementation throw "not supported", do nothing silently, or need extra conditions?
- Does a new implementation of an existing socket pass the same tests as the others? Is there
  a shared contract suite? Do the fakes pass it too?
- Does a subclass narrow inputs, weaken outputs or change side effects compared to its parent?
- **Service/API:** can the new version replace the old one without any existing caller noticing?
  Run the breaking-change list below.

## I — each caller sees what it uses

- Was a method added to an interface that only one kind of caller needs?
- Do callers (or their fakes) depend on many methods they never use?
- **Service/API:** does a client get access (endpoints, token scopes) beyond what it needs?
  Are admin operations exposed on the public surface?

## D — the stable side owns the socket

- Does business code import a vendor SDK, an ORM, a web framework or an HTTP client?
- Does business code call `new` on outside details instead of receiving them?
- Is a new interface named and shaped in business words, or does it mirror one vendor?
- Does anything read the clock, randomness or environment directly inside business rules?
- **Service:** does any service read or write another service's database tables?
- **API:** is the contract defined first, or does the JSON mirror database columns?
- **Over-applied:** interfaces around value objects or pure in-house logic with one
  implementation and no test need.

## Composition over inheritance

- Is inheritance used to reuse code or to encode variations (subclass per combination)?
- Would a change to the base class affect subclasses the author didn't open?
- Is extending fine here (true, shallow is-a; exception types; a framework base class)?
- **Service:** does the change grow a shared base library every service must extend or upgrade?

## API breaking-change list

Any of these breaks existing callers unless the API is versioned and the old version stays:
- a new required field or parameter,
- a renamed or removed field, endpoint, enum value or event,
- a field that changes type, unit or meaning (pounds → piasters),
- stricter validation of input that used to be accepted,
- a new error or status code for a request that used to succeed,
- changed defaults, ordering, pagination or idempotency that callers relied on,
- a narrowed token scope or permission an existing client uses.

Usually safe: new optional fields with defaults, new endpoints, new response fields that
clients ignore (tolerant reader), new enum values only if clients handle unknowns.

## Service boundary checks

- Does it deploy alone? Does it own its data? Can one team own it?
- Do most features land in one service, or does every feature cross several?
- Are cross-service calls chatty (several calls per user action) where one API or event would do?

## Tests as design evidence

- Did you run the tests related to the change yourself (changed units, their callers, contract
  tests, the stage's guard tests), and then the full suite? What was the result?
- Could the new behaviour be unit-tested without network, database or real time? If not, why?
- Did any existing test get edited, skipped or weakened in the change? Why?
- Are there contract tests for new implementations of existing sockets?
