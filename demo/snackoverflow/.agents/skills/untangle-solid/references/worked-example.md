# Worked example: SnackOverflow's `OrderService` (Java)

A real run of this skill on a small tangled class. Read it to calibrate step size and order.

## Start: one method does everything

```java
public class OrderService {
  public Order placeOrder(OrderRequest request) {
    if (request.items().isEmpty()) throw new IllegalArgumentException("Cart is empty");
    long total = 0;                                                     // prices
    for (Item item : request.items()) total += item.priceCents() * item.quantity();
    if (LocalDate.now().getDayOfWeek() == DayOfWeek.FRIDAY) total = total * 90 / 100;
    String status;                                                      // payment
    if ("card".equals(request.paymentMethod())) {
      new StripeClient("sk_live_…").charge(total, "EGP");
      status = "PAID";
    } else status = "PAY_ON_DELIVERY";
    long id = new MySqlDatabase("orders").insert(Map.of(/* phone, items, total, status */));  // save
    Order order = new Order(id, request.phone(), request.items(), total, status);
    new SmsSender().send(request.phone(), "SnackOverflow: order #" + id + " confirmed, total " + Money.format(total));
    return order;
  }
  public String printReceipt(Order order) { /* adds up the prices again, same Friday rule */ }
  public void pickUp(long id)        { new MySqlDatabase("orders").update(id, "status", "PICKED_UP"); }
  public void markDelivered(long id) { new MySqlDatabase("orders").update(id, "status", "DELIVERED"); }
}
// CustomerApi uses placeOrder + printReceipt; CourierApi uses pickUp + markDelivered
```

## 0. Seam map

| Job | Who asks | Outside details | Variation axis | Used by |
|---|---|---|---|---|
| prices, Friday discount | shop owner | clock | — | placeOrder, printReceipt (copied) |
| take payment | bank | Stripe SDK | cash / card | placeOrder |
| save, change status | operations | MySQL | — | placeOrder, pickUp, markDelivered |
| confirmation SMS | marketing | SMS SDK | — | placeOrder |
| receipt text | shop owner | (price rule) | — | printReceipt |

## 1. Pin (12 locked tests)

- **Seam step:** parameterized constructor `OrderService(StripeClient, SmsSender, MySqlDatabase, Clock)`;
  the old no-arg constructor delegates to it; `LocalDate.now()` → `LocalDate.now(clock)`.
- **Fakes at the outermost boundary:** `FakeStripeClient`, `FakeSmsSender`, `InMemoryDatabase`
  (subclasses of the vendor clients), recording into one shared event list.
- **Fixture (not locked):** `OrderServiceFixture.service(clock)` builds the object.
- **Locked file `OrderServicePinTest`:** card on Monday charges "6500 EGP" and is PAID; cash isn't
  charged; Friday is 10% off; the saved row; the exact SMS text; effects happen in the order
  charge → save → sms; a declined card saves and sends nothing; an empty cart is rejected with
  no effects; the exact receipt; courier status updates.
- **Pinned, not fixed** (reported as suspected bugs):
  - an unknown or missing payment method silently becomes cash;
  - the receipt recomputes the total using the day it is *printed*, so a Monday order reprinted
    on a Friday shows a total nobody paid.

## 2. Steps (each green, each its own commit)

1. **S** `PriceCalculator(Clock)`: one home for the copied rule; `placeOrder` and the receipt use it.
2. **S** `ReceiptPrinter`, `Payments` (still the `if`), `OrderStore`, `CustomerMessages`; `OrderService`
   becomes a five-line coordinator. (Better as four separate steps.)
3. **D** sockets in business words: `PaymentGateway` (+ `StripeGateway` adapter, called from the
   card branch), `OrderRepository` (+ `MySqlOrderRepository`), `Notifier` (+ `SmsNotifier`).
   Constructor injection; `SnackOverflowApp` becomes the composition root. Only the fixture changed:
   it now calls `SnackOverflowApp.orderService(fakeStripe, fakeSms, inMemoryDb, clock)`.
4. **O** `CashOnDelivery` and `StripeGateway` as plugs; `Payments` picks by method name with cash
   as the explicit fallback (keeps the pinned behaviour):

   ```java
   PaymentGateway gateway = method == null ? fallback : byMethod.getOrDefault(method, fallback);
   return gateway.charge(totalCents);
   ```
5. **L** contract suites run against every implementation: `PaymentGateway` (cash, Stripe adapter
   with fake client, fake), `OrderRepository` (MySQL adapter on the in-memory database, in-memory
   fake; observed through a `statusOf(id)` hook), `Notifier` (SMS adapter, fake).
6. **I** `PlaceOrder` for the customer app, `DeliverOrder` for the courier app; `OrderService`
   implements both; each API class depends only on its door.
7. **Composition:** skipped, no inheritance in the target.

## 3. Verify

- 32 tests green: the 12 pins, 14 contract checks, and 6 new unit tests with socket fakes.
- `git diff --stat <lock commit> -- OrderServicePinTest.java` is empty; no `@Ignore`/`@Disabled`.
- Vendor code untouched; vendor imports appear only in the three adapters and the composition root.
- Diff re-read for behaviour: same effects, same order, same texts, same fallback. One public
  signature change: `CustomerApi`/`CourierApi` now receive their door through the constructor.

## End: the coordinator

```java
public class OrderService implements PlaceOrder, DeliverOrder {
  public Order placeOrder(OrderRequest request) {
    if (request.items().isEmpty()) throw new IllegalArgumentException("Cart is empty");
    long total = prices.totalFor(request.items());
    String status = payments.pay(request.paymentMethod(), total);
    Order order = orders.save(request, total, status);
    notifier.orderPlaced(order);
    return order;
  }
  public String printReceipt(Order order) { return receipts.print(order); }
  public void pickUp(long id)        { orders.updateStatus(id, "PICKED_UP"); }
  public void markDelivered(long id) { orders.updateStatus(id, "DELIVERED"); }
}
```

## Deliberately not done

- No interface for `PriceCalculator` or `ReceiptPrinter`: pure in-house logic with one implementation.
- The Stripe key stays where it was (now in the composition root); moving it to configuration is
  a behaviour/config change for a separate step.
- The two suspected bugs stay pinned; fixing them is a follow-up, each with a failing test first.
