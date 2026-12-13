# O — Open–closed: add new code, leave working code alone

## The idea

When something new arrives, **add new code** instead of opening code that already works.
Working code is tested and used every day; every edit can break it and forces retesting.
"Open for extension, closed for modification."

Everyday picture: you install an app on your phone without opening the phone. The phone is
closed, and open for new apps, because it has a socket (the app store and its rules).

Origins: Bertrand Meyer (1988); Robert C. Martin restated it with interfaces (1996).

## The question

> When the change I expect arrives, can it come in as a new class (or service, or field)
> instead of an edit to working code?

The honest part: **you can't be open to everything.** Pick the direction you expect to grow
(payment methods, notification channels, report formats) and leave a socket there.
Everywhere else, plain code is fine. Often you learn the direction the second time a change
comes: the first time, just write it; the second time, add the socket.

## Signs it's missing

- A `switch`/`if` chain on a type (`if method == "cash" … else if "card" … else if "wallet"`)
  that grows with every feature.
- The same file is edited for almost every new feature.
- A new consumer of an event or process requires editing and redeploying the producer.

## Moves (smallest first)

1. Leave the first variation as plain code.
2. On the second, introduce the socket (an interface named for the variation axis) and move
   each branch into its own class. Choose the implementation by a key at the composition
   root (a map, DI qualifiers, a registry built at startup).
3. New variations are new classes registered at startup; the caller is not edited again.
4. Between parts: publish an event; new behaviour subscribes.

## What it buys

- **Safety:** tested code stays untouched, so it can't break.
- **Small reviews:** a new feature is a new file.
- **Parallel work:** two features, two classes, no merge conflicts.
- **Agents:** a separate, small diff; the old tests prove nothing else moved.

## What it costs

- **A guess:** you must know where change comes. Sockets where it never comes are noise.
- **Indirection:** behaviour is spread across classes and startup wiring.
- **Not a ban on edits:** bug fixes and changed business rules still edit code. Sometimes a
  one-line edit is honestly simpler than a new class.

## At service size

- ✗ **Ordering calls everyone:** Ordering calls Kitchen and Analytics directly; adding Loyalty
  means editing, retesting and redeploying Ordering.
- ✓ **Ordering publishes `OrderPlaced`:** Kitchen and Analytics listen; Loyalty starts
  listening and Ordering isn't touched, not even redeployed.
- Cost: events are harder to follow. No single place shows everything that happens after an
  order; you need clear event names, an event catalogue and tracing.

## For APIs and data

- **APIs grow by adding:** new fields and endpoints. Clients ignore fields they don't know
  (the tolerant reader), so adding never breaks them. Never change or remove what clients use;
  a new version is the last resort. Many teams diff the old and new API spec in CI and fail the
  build on a breaking change.
- **Database schemas:** expand, migrate, contract (parallel change): add the new column, move
  the data and the readers, remove the old column later.

## Example (Java)

```java
// Before: every new way to pay reopens tested code
if (method.equals("cash"))      markPayOnDelivery(order);
else if (method.equals("card")) stripe.charge(total);
// else if wallet ...

// After: a socket on the axis that really varies
public interface PaymentGateway { void charge(Money total); }
final class CashOnDelivery implements PaymentGateway { ... }   // untouched
final class StripeGateway  implements PaymentGateway { ... }   // untouched
final class WalletGateway  implements PaymentGateway { ... }   // the new feature: one new class

// OrderService is opened once: it picks by the name the app sends
PaymentGateway gateway = gateways.get(request.paymentMethod());
if (gateway == null) throw new UnknownPaymentMethod(request.paymentMethod());
gateway.charge(total);
```

Java note: a `sealed` interface is the opposite, deliberate choice: a closed set of variants
the compiler checks exhaustively. Use it when the set is meant to be fixed and edits in one
place are what you want.

## Don't

- Don't add plugin machinery for a variation that has happened once.
- Don't treat "never edit" as a rule; treat "don't reopen working code for new variations
  on an axis you expected" as the goal.
