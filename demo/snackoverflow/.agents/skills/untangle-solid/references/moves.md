# Mechanical moves, one per step

Each move keeps behaviour identical. Do one, build, run tests, then the next. Examples are
Java; the moves are the same in any language (see `solid-design/references/languages.md`).

## S — split by reason to change

**Extract method.** Give each job inside a long method a named method. No logic changes.

**Extract class.** Move one job's methods and fields to a new class, unchanged. The old class
holds an instance and delegates. Then tidy names.

```java
// step: extract PriceCalculator (verbatim move, then delegate)
final class PriceCalculator {
  private final Clock clock;
  PriceCalculator(Clock clock) { this.clock = clock; }
  long totalFor(List<Item> items) {
    long total = items.stream().mapToLong(Item::priceCents).sum();
    if (LocalDate.now(clock).getDayOfWeek() == DayOfWeek.FRIDAY) total = total * 90 / 100;
    return total;
  }
}
```

**One home for a copied rule.** If the same rule lives in two places that must agree (bill
and receipt), extract it once and make both callers use it. If the copies currently disagree,
that is a behaviour difference: pin it, report it, and keep it as is during the untangle.

**Coordinator.** The original method ends as a short sequence of calls to the parts.

## D — sockets for outside details

**Introduce an interface in business words**, owned by the business package:
`PaymentGateway.charge(...)`, `OrderRepository.save(...)`, `Notifier.orderPlaced(...)`.

**Adapter.** The existing vendor code moves behind it: `StripeGateway implements PaymentGateway`
wrapping the `StripeClient`.

**Constructor injection + composition root.** The business class receives the interface; the
only `new StripeGateway(...)` is in `main`, the DI configuration, or the test fixture.

**Fake.** `FakeGateway implements PaymentGateway` remembers calls; used in new unit tests.

Order inside the step: interface → adapter → inject → move `new` to the root → delete the
temporary seam from pinning (for example the parameterized constructor's defaults) if the
callers allow it.

**Detail inside a branch.** When the outside call sits in one branch of an `if`
(card → Stripe, else cash), give the detail its socket first (`PaymentGateway` +
`StripeGateway`, called from the card branch) and leave the `if` alone. The O step then
turns the branches into plugs. Doing both at once mixes two moves.

## O — new cases as new classes

**Replace conditional with plugs.** For an `if`/`switch` on a kind of thing:

```java
// before (inside OrderService)
if (method.equals("card")) stripe.charge(total); else markPayOnDelivery(order);

// after
interface PaymentGateway { void charge(Order order); }
final class CashOnDelivery implements PaymentGateway { public void charge(Order o) { /* mark pay on delivery */ } }
final class StripeGateway  implements PaymentGateway { public void charge(Order o) { stripe.charge(o.totalCents()); } }

// OrderService chooses by key; unknown keys fail loudly
PaymentGateway gateway = gateways.get(method);
if (gateway == null) throw new IllegalArgumentException("Unknown payment method: " + method);
gateway.charge(order);
```

Keep the old default behaviour exactly (if missing input used to mean cash, it still does).

## L — contract tests

**Shared contract suite.** An abstract test class (or parametrized test) with the promises of
the socket; one small subclass per implementation, fakes included.

```java
abstract class NotifierContract {
  protected abstract Notifier notifier();
  protected abstract List<String> sentTo(String phone);

  @Test void sends_one_message_per_placed_order() {
    notifier().orderPlaced(new Order(OrderId.of(7), "+201000000000"));
    assertEquals(1, sentTo("+201000000000").size());
  }
}
```

**Observe through a hook, not a new production method.** If the socket's promise can't be
seen through its own methods (a repository with `save` and `updateStatus` but no read), give
each contract subclass a small hook to look inside (`statusOf(id)` reading the fake database
or the in-memory map). Don't add read methods to the production interface just for tests.

**Fix the odd plug** (it asks for more, gives less, or throws "not supported"), or move it to
a socket whose promise it can keep (I).

## I — split by caller

1. Table of callers × methods used.
2. Extract one interface per kind of caller; the existing class implements all of them.
3. Change each caller's field type to its small interface.

## Composition

**Replace inheritance with delegation.** The subclass gets a field holding the former parent
(or just the reused part) and calls it explicitly; then each axis the subclasses encoded
becomes a socket with plugs chosen at the composition root.

## Undo over-engineering

**Inline interface** (one implementation, pure logic, no test need), **inline class** (only
forwards calls), **merge** parts that always change together.
