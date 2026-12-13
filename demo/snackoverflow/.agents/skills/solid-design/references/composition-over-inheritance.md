# Composition over inheritance: plug parts in, don't inherit them

## The idea

Behaviour can arrive two ways:
- **Inheritance (is a kind of):** `CardOrderService extends OrderService`.
- **Composition (has a part):** `OrderService` *has* a `PaymentGateway`, a `Notifier`, an
  `OrderRepository`, plugged in at startup.

All of D and O are composition: sockets with parts plugged in. Gang of Four (1994): "favor
object composition over class inheritance."

## Why inheritance hurts when used for reuse or variation

- **Class explosion:** cash or card × SMS or push × Postgres or MySQL as subclasses means
  2 × 2 × 2 = 8 classes, and a wallet makes it 12. Composed: 2 + 2 + 2 = 6 small classes,
  any mix chosen at startup, and a wallet adds one.
- **Fragile base class:** changing one method in the parent can break any child, including
  children you never opened.
- **Promises you never meant to make:** every subclass inherits the parent's whole contract
  (L). The penguin is a bird but can't fly.
- **Hard to read:** behaviour is spread over the chain; to change a subclass safely you (or an
  agent) must read every parent above it.

## When `extends` is fine

- A true *is-a* whose shared behaviour won't vary, kept shallow (one or two levels).
- Exception hierarchies.
- A framework base class the framework asks you to extend.
- An intentional template method with a small, stable skeleton.

The rule is "prefer composition", not "never inherit".

## Moves

1. Replace inheritance-for-reuse with delegation: the former subclass holds the former parent
   (or the shared part) as a field and calls it.
2. Turn each axis of variation that subclasses were encoding into a socket with plugs.
3. Pick the combination at the composition root, not with a subclass per combination.

## Beyond classes

The same trap exists between services: a shared "base service" library that every service
must extend ties them all together. One change to the base, and every team must upgrade and
redeploy. Small shared contracts age better than big shared parents.

## In AI-assisted work

A composed part can be read, replaced and tested alone, with fakes in its sockets. Small
parts fit in a context window; deep family trees don't.
