# Mechanical moves, one per stage

Each move keeps behaviour identical. Do one, run the full suite and the values guard, account for
removed lines, then the next. Examples are Java; the moves are the same in any language (see
`solid-design/references/languages.md`).

## S: split by reason to change

**Extract method.** Give each job inside a long method a named method. No logic changes.

**Extract class.** Move one job's methods and fields to a new class, unchanged. The old class holds
an instance and delegates. Then tidy names.

```java
// stage: one home for the price rule (verbatim move, then delegate)
final class PriceCalculator {
  private final Clock clock;
  PriceCalculator(Clock clock) { this.clock = clock; }
  long totalFor(List<Item> items) {
    long total = 0;
    for (Item item : items) total += item.priceCents() * item.quantity();
    if (LocalDate.now(clock).getDayOfWeek() == DayOfWeek.FRIDAY) total = total * 90 / 100;
    return total;
  }
}
```

**One home for a copied rule.** If the same rule lives in two places that must agree (bill and
receipt), extract it once and make both callers use it, **each with the inputs it used before**.
If the copies disagree today, that's a behaviour difference: keep it, and list it as a follow-up.

**Dependencies travel with the code.** When you extract a class, it receives everything the moved
code used, even when a shortcut looks simpler:

```java
// right: the receipt keeps recomputing with the price rule, as it did before
final class ReceiptPrinter {
  private final PriceCalculator prices;
  ReceiptPrinter(PriceCalculator prices) { this.prices = prices; }
  String print(Order order) {
    long total = prices.totalFor(order.items());     // recomputed with the print day, as today
    ...
  }
}

// wrong in a refactor: looks simpler, changes reprints on another day
String print(Order order) {
  long total = order.totalCents();                    // a behaviour change: follow-up, test-first
  ...
}
```

**Coordinator.** The original method ends as a short sequence of calls to the parts, in the same
order as before.

## D: interfaces for outside details

**Introduce an interface in business words**, owned by the business side:
`PaymentGateway.charge(...)`, `OrderRepository.save(...)`, `Notifier.orderPlaced(...)`.

**Adapter.** The existing vendor code moves behind it: `StripeGateway implements PaymentGateway`,
wrapping the `StripeClient` and calling it exactly as before (same amount, same currency).

**Constructor injection and a composition root.** The business class receives the interface; the
only `new StripeGateway(...)` is in `main`, the DI configuration, or the test fixture. Public
no-argument constructors that outside callers use keep working by asking the composition root.

**Fixture.** Once the composition root exists, the test fixture calls it with fakes for the
outermost clients (`SnackOverflowApp.orderService(fakeStripe, fakeSms, inMemoryDb, clock)`).
Only the fixture changes; the locked tests don't.

**Fake.** `FakeGateway implements PaymentGateway` remembers calls; used in new unit tests.

Order inside the stage: interface → adapter → inject → move `new` to the root → remove the
temporary seam from the pinning step, if callers allow.

**An outside call inside a branch.** When the call sits in one branch of an `if` (card → Stripe,
else cash), give the outside detail its interface first (`PaymentGateway` + `StripeGateway`,
called from the card branch) and leave the `if` alone. A later O stage turns the branches into
plugs. Doing both at once mixes two moves.

## O: new cases as new classes

**Replace the conditional with plugs.** For an `if`/`switch` on a kind of thing:

```java
// before (inside Payments)
if ("card".equals(method)) { stripe.charge(total, "EGP"); return "PAID"; }
return "PAY_ON_DELIVERY";

// after: each method is a plug, chosen by name
interface PaymentGateway { String charge(long totalCents); }
final class CashOnDelivery implements PaymentGateway { public String charge(long t) { return "PAY_ON_DELIVERY"; } }
final class StripeGateway  implements PaymentGateway { public String charge(long t) { stripe.charge(t, "EGP"); return "PAID"; } }

PaymentGateway gateway = method == null ? fallback : byMethod.getOrDefault(method, fallback);
return gateway.charge(totalCents);
```

**Keep today's default exactly.** If an unknown or missing method meant cash, the fallback is
cash. Failing loudly on unknown methods may be better, but it is a behaviour change: a follow-up.

## L: contract tests

**Shared contract suite.** An abstract test class (or a parametrized test) with the promises of
the interface, and one small subclass per implementation, fakes included. These are new tests;
locked tests stay as they are.

```java
abstract class NotifierContract {
  protected abstract Notifier notifier();
  protected abstract List<String> sentTo(String phone);

  @Test void sends_one_message_per_placed_order() {
    notifier().orderPlaced(new Order(7, "+201000000000", List.of(), 6500, "PAID"));
    assertEquals(1, sentTo("+201000000000").size());
  }
}
```

**Observe through a hook, not a new production method.** If the promise can't be seen through
the interface's own methods (a repository with `save` and `updateStatus` but no read), give each
contract subclass a small hook (`statusOf(id)` reading the fake database or the in-memory map).
Don't add read methods to the production interface just for tests.

**Fix the odd plug** (it asks for more, gives less, or throws "not supported"), or move it to an
interface whose promise it can keep (I).

## I: split by caller

1. Table of callers × methods used.
2. Extract one interface per kind of caller; the existing class implements all of them.
3. Change each caller's field type to its small interface.

## Composition

**Replace inheritance with delegation.** The subclass gets a field holding the former parent (or
just the reused part) and calls it explicitly; then each axis the subclasses encoded becomes an
interface with plugs chosen at the composition root.

## Undo over-engineering

**Inline interface** (one implementation, pure logic, no test need), **inline class** (only
forwards calls), **merge** parts that always change together.

## Not moves

These change behaviour and never belong in a stage: reading a stored value instead of
recomputing it (or the reverse), dropping a dependency because it looks unnecessary, merging two
rules that look alike but use different inputs, changing a default or fallback, reordering side
effects, catching what used to propagate, changing texts, rounding, units, time zones or the
clock, and changing public signatures callers outside the target use. Write them down as
follow-ups for `tests-first`.
