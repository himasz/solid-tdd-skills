# S — Single responsibility: what changes together, lives together

## The idea

A unit should have **one reason to change**. "Reason" means *who asks for the change*: the
owner who sets prices, the bank that changes its API, marketing who rewrites the SMS text.
Three askers, three units. Code that changes together for the same asker belongs together
(cohesion); code that changes for different askers should be apart (low coupling).

It is older than SOLID: Larry Constantine's coupling and cohesion (structured design,
1970s) and David Parnas' information hiding (1972: split modules by the decisions likely to
change). Robert C. Martin named it in the early 2000s and later restated it as "a module
should be responsible to one, and only one, actor" (*Clean Architecture*, 2017).

## The question

> Who would ask me to change this? If the answer is a list, the unit has several jobs.

Helpful checks:
- Describe the unit in one sentence without "and".
- List the reasons it changed in version control history. Unrelated reasons = tangled.
- Name its role (Rebecca Wirfs-Brock's stereotypes): *information holder, structurer,
  service provider, coordinator, controller, interfacer*. One or two roles is healthy;
  four is a god class.

## Signs it's missing

- **Class:** one method computes prices, charges cards, saves rows, sends SMS and prints
  receipts. A change to one job risks the others. Tests need the whole world to run.
- **Divergent change:** the same file is edited for unrelated features.
- **The same rule copied** in two places (because it had no home of its own).
- **Service:** four teams queue to release one service; one shared database for everything.
- **API:** one endpoint driven by flags (`?action=cancel&refund=true&notify=false`).

## Moves (smallest first)

1. Extract a method per job inside the class (names reveal the jobs).
2. Extract a class per job; the original becomes a coordinator that calls them in order.
3. Give each copied rule one home (a `PriceCalculator`), and make callers use it.
4. At module size: move the classes of one job into one package; make the rest of the code
   use its public entry point only.
5. At service size: only after the module boundary has proven stable (see below).

## What it buys

- **Tests:** each job can be tested alone, with small fakes.
- **Reading:** a small unit is understood in one sitting (and fits in an agent's context).
- **Change:** a change lands in one place; the blast radius is small.
- **Teams:** different people change different units without conflicts.
- **Agents:** a small file is a small, reviewable diff.

## What it costs

- **More pieces** to name, find and wire together.
- **Split too fine:** one change touches five classes; you trade a god class for shotgun
  surgery. Cohesion matters as much as separation.
- **Split by guess:** cutting along imagined reasons creates seams in the wrong place. If
  you can't name who asks, wait.

## At service size

One service = one business capability, owned by one team, keeping its own data, deploying
alone. The question is the same; the answer is bigger.

- **Too big (god service):** every team changes it; one release queue; one shared database.
- **Too fine (distributed monolith):** "add a delivery fee" changes Cart, Checkout and
  Pricing services, which deploy together. They were one responsibility split in three.
- **Cohesive:** Ordering holds cart, checkout and pricing as separate *classes* inside one
  *service*, because they change together for most features. Micro or macro is not the goal;
  cohesion is.

Signs a cut is right: it deploys alone; it owns its data (others use its API or events);
most features land in one service; one team can own it (Conway, 1968: systems copy the
shape of the teams that build them). Cut by business capability, never by technical layer
(`DatabaseService`, `ValidationService` and `CommonService` change for every feature).

## For APIs

One endpoint, one job. `POST /orders/{id}/cancel` and `POST /refunds`, not one endpoint with
an action flag. Each API has one owning team. The opposite risk: endpoints so small that one
screen needs ten calls; that is what an aggregating per-client API is for (see I).

## Example (Java)

```java
// Before: one method, five askers
class OrderService {
  void placeOrder(OrderRequest r) {
    long total = r.items().stream().mapToLong(Item::price).sum();
    if (LocalDate.now().getDayOfWeek() == DayOfWeek.FRIDAY) total = total * 90 / 100;
    new StripeClient(KEY).charge(total);
    new MySqlDatabase("orders").save(new Order(r.items(), total));
    new SmsSender().send(r.phone(), "Order placed");
    // ...and printReceipt() adds up the prices again
  }
}

// After: OrderService coordinates; each job has one home
class OrderService {
  private final PriceCalculator prices;   // owner's rules
  private final PaymentGateway payments;  // bank
  private final OrderRepository orders;   // storage
  private final Notifier notifier;        // marketing's messages
  OrderService(PriceCalculator p, PaymentGateway pay, OrderRepository o, Notifier n) { ... }

  Order placeOrder(OrderRequest r) {
    Money total = prices.totalFor(r.cart());
    payments.charge(total);
    Order order = orders.save(r.cart(), total);
    notifier.orderPlaced(order);
    return order;
  }
}
```

## Don't

- Don't split by line count or by layer alone.
- Don't create a class per method ("one job" ≠ "one function").
- Don't extract a service before the module boundary has held up under real changes.
