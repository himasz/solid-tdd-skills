# I — Interface segregation: each caller sees only what it uses

## The idea

No caller should depend on methods it doesn't use. Give each **kind of caller** its own small
door. Behind the doors there can be one class or several; callers don't care.

Everyday picture: a hotel key card opens your room and the gym, not the kitchen. One
building, many small doors.

Origin: Robert C. Martin (1990s), from a printer system at Xerox where one big `Job` class
was used by every part of the system, so every small change rebuilt and retested everything.

S and I sound alike: **S looks inside** a unit (how many reasons does it have to change?);
**I looks at the callers** (how much does each one see?).

## The question

> Who calls this, and what does each caller actually use?

## Signs it's missing

- One big interface (`OrderApi` with place, cancel, refund, pickUp, markDelivered,
  collectCash, dailyReport, changePrices) used by every client, each using two or three methods.
- A change to a method one client uses forces others to rebuild and retest.
- Implementations throw "not supported" for methods they can't do (also an L smell).
- Test fakes must implement twenty methods to test something that uses three.
- A client's token can call operations it should never touch.

## Moves (smallest first)

1. List callers and the methods each uses (a quick usage table).
2. Extract one interface per kind of caller (`PlaceOrder`, `DeliverOrder`, `ManageShop`);
   the existing class implements all of them at first.
3. Change each caller to depend on its small interface.
4. Later, if it helps, split the implementation too (that's S, not I).

## What it buys

- **Safety:** a caller can't misuse what it can't see (the courier app can't refund).
- **Small blast radius:** a checkout change can't reach delivery.
- **Tiny fakes:** a test fakes three methods, not twenty.
- **Agents:** a small interface is a small, clear context; an agent working on the courier
  app sees exactly what it may use.

## What it costs

- **More interfaces** to name, find and keep in sync.
- **Too fine is noise:** one interface per method gives twenty tiny files and no picture.
  Split by caller, not by method.
- **The class behind can still be big:** I hides size from callers; it doesn't remove it. If
  the implementation has too many jobs, that's S.

## At service size

- ✗ **One public API for every app:** customer app, courier app and admin panel all call one
  API with every endpoint. A courier's token can call refund; every change ships to every app.
- ✓ **One small API per client:** Customer API, Courier API, Admin API, each exposing only
  what its app needs, all in front of the same Ordering service ("backend for frontend",
  popularised by Sam Newman, 2015). Many teams start with one API and split when clients
  really differ.

## For APIs

A small API (or set of endpoints) per kind of client; tokens scoped to what each client
needs (least privilege); public, partner and admin surfaces kept apart. GraphQL does part of
this from the client side: each client asks only for the fields it uses.

## For AI agents

Give an agent only the tools and permissions its task needs. It can't touch what it can't
see, and with fewer tools to choose from it usually picks the right one.

## Example (Java)

```java
public interface PlaceOrder   { Order place(Cart cart); void cancel(OrderId id); }
public interface DeliverOrder { void pickUp(OrderId id); void markDelivered(OrderId id); void collectCash(OrderId id, Money m); }

// One class can implement both for now; each app depends only on its door
final class OrderService implements PlaceOrder, DeliverOrder { ... }

final class CourierController {
  private final DeliverOrder orders;   // the courier app sees three methods, nothing else
  CourierController(DeliverOrder orders) { this.orders = orders; }
}
```
