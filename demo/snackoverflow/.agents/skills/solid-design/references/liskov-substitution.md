# L — Liskov substitution: fitting the shape isn't keeping the promise

## The idea

Any implementation behind a socket must keep the socket's **promise**, so callers never
need to know which one they got. The compiler checks the shape (names and types); only
people and tests check the promise (behaviour).

A replacement may **ask for no more and give no less**:
- it can't demand more from the caller (stronger preconditions: "only totals above 50"),
- it can't deliver less (weaker postconditions: charging piasters instead of pounds),
- it can't surprise (new exceptions like "not supported", side effects nobody expects,
  breaking invariants the caller relies on).

Origins: Barbara Liskov's keynote (1987); Liskov and Jeannette Wing's behavioural subtyping
(1994); Bertrand Meyer's design by contract is the same idea from the other side.

## The question

> If I swap this implementation for another, does any caller notice?

## Signs it's missing

- Callers check the concrete type (`instanceof`, `if (gateway is CashOnDelivery)`).
- An implementation throws `UnsupportedOperationException` / "not supported".
- Empty method bodies that silently do nothing.
- Tests exist for one implementation but not the others.
- A subclass that "is a" parent in the domain but can't do what the parent promises
  (the penguin that is a bird but can't fly).

## Moves (smallest first)

1. Write the promise down: a short comment on the interface, then a **shared contract test
   suite** that every implementation (including fakes) must pass.
2. Fix implementations that break it, or admit they don't belong behind this socket.
3. If a plug can't keep a promise, **don't bend it**: split the socket (that's I), or model
   the difference explicitly in the contract (e.g. a result type the caller handles).
4. Prefer composition over inheritance for reuse; inheritance is where L breaks most often.

## What it buys

- **Swaps with no `if`s:** callers never check which plug they got.
- **Shared tests:** one suite, written once, proves every implementation.
- **Safe replacements:** new parts, written by people or agents, prove they really fit.
- **Agents:** "make it pass the contract tests" is a clear definition of done. Compiling is not.

## What it costs

- **Unwritten promises:** interfaces show types, not behaviour; someone must write the
  behaviour down.
- **Forcing a fit is tempting:** throwing "not supported" makes it compile and breaks callers.
- **Inheritance traps:** reuse by inheritance couples you to promises you never meant to make.

## At service size

The new version of a service replaces the old one, so it must keep the old one's promise.
The test is not "does something new work?" but **"does the caller that was already there
notice the swap?"**

- ✗ Ordering v2 makes `deliverySlot` required. Every old app on customers' phones still sends
  only `{ items }` and gets `400 Bad Request` at once. You can't update apps on people's phones.
- ✓ v2 makes the slot optional with a default (`"asap"`). The same old request gets the same
  `201 Created`. Accepting extra optional input is allowed; it's a new feature, not a broken promise.

Teams catch this with **consumer-driven contract tests** (e.g. Pact): consumers record what
they send and expect; every new provider version must pass them before release.

## For APIs: the list of broken promises

A new required field · a renamed or removed field · a field that changes meaning or unit
(pounds → piasters) · stricter validation · a new error for a request that used to work ·
a changed status code or ordering guarantee callers relied on.

## Example (Java): one contract suite for every plug

A promise you can't observe can't be tested, so here the socket returns a receipt.

```java
// The promise, written down: takes any positive total, arranges exactly that amount, no surprises
public interface PaymentGateway { PaymentReceipt charge(Money total); }

abstract class PaymentGatewayContract {
  protected abstract PaymentGateway gateway();

  @Test void small_totals_are_accepted() {            // asks for no more
    assertEquals(Money.of(30), gateway().charge(Money.of(30)).amount());
  }
  @Test void the_full_amount_is_arranged() {          // gives no less
    assertEquals(Money.of(250), gateway().charge(Money.of(250)).amount());
  }
}

class StripeGatewayContractTest  extends PaymentGatewayContract { /* Stripe test-mode client */ }
class CashOnDeliveryContractTest extends PaymentGatewayContract { ... }
class FakeGatewayContractTest    extends PaymentGatewayContract { ... } // fakes must keep it too
```

## Don't

- Don't "fix" L by adding `instanceof` checks in callers.
- Don't throw "not supported" to satisfy an interface; split it.
- Don't skip contract tests for fakes; a lying fake makes every test that uses it lie.
