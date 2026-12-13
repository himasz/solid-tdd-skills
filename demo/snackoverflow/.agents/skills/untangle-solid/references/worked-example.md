# Worked example: SnackOverflow's `OrderService` (Java)

The whole journey on a small tangled class, to calibrate stage size, order and the gates. The
code, the tests, the stages and the guard outputs come from a real run on this code; the review
findings show the kind of thing each review catches.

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
    long id = new MySqlDatabase("orders").insert(/* phone, items, total, status */);   // save
    Order order = new Order(id, request.phone(), request.items(), total, status);
    new SmsSender().send(request.phone(), "SnackOverflow: order #" + id + " confirmed, total " + Money.format(total));
    return order;
  }
  public String printReceipt(Order order) { /* adds up the prices again, same Friday rule, today's date */ }
  public void pickUp(long id)        { new MySqlDatabase("orders").update(id, "status", "PICKED_UP"); }
  public void markDelivered(long id) { new MySqlDatabase("orders").update(id, "status", "DELIVERED"); }
}
```

## 1. Plan the tests (`plan-tests`)

Six stages, twelve tests (the full plan is the example in `plan-tests`):
stage 0 seam (a second constructor receiving Stripe, SMS, MySQL and a clock) · 1 placing orders
(3) · 2 money rules (2) · 3 edges and failures (2) · 4 odd behaviour to pin (2) · 5 side effects (3).

Stage 4 holds the tempting ones: an unknown payment method silently becomes cash, and **a Monday
order reprinted on a Friday shows the discounted total** (58.50, although 65.00 was paid).

## 2. Review the test plan (`review-plan`)

Typical findings at this point: the draft put the reprint check inside the general receipt test
(two purposes in one test: split, and the reprint got its own test in stage 4); a stage needed
the fake database before the stage that introduced it (moved the fakes into stage 0). The human
approves the reviewed plan.

## 3. Write the tests (`write-tests`)

One commit per stage, tests run after every change, each stage reviewed. Sabotages that proved
the tests bite: `* 90 / 100` → `* 91 / 100` (Friday test red); the receipt reading
`order.totalCents()` (reprint test red); `sms.send` commented out (SMS test red); charge and
save swapped (order-of-effects test red). Each sabotage undone with `git checkout --`.

Lock:

```
$ python3 untangle/order-service/values_guard.py lock --tests src/test/java --lock untangle/order-service/values.lock
values guard: locked 12 tests in 5 files (49 test values, 34 helper/fixture values, 0 skip markers)
```

## 4. Decide on the odd behaviours

With all twelve tests locked, Sara decides the two pinned oddities:

- **An unknown payment method becomes cash:** keep for now. The partner app may send other
  method names, and she wants to check before anything is rejected.
- **A reprinted receipt uses the print day's price:** fix after the refactor. Nobody is hurt
  today, and after the refactor the fix is one line in `ReceiptPrinter`.

Both stay pinned, so the refactor plan lists both under *Must not change*, and the reprint goes to
its follow-ups. Had she chosen "fix now", it would have been done here, test-first, before any
restructuring.

## 5. Plan the refactor (`plan-refactor`)

Eleven stages (the full plan is the example in `plan-refactor`): S 1–5 (PriceCalculator,
ReceiptPrinter, Payments, OrderStore, CustomerMessages), D 6–8 (one interface per outside detail),
O 9 (payment methods as plugs, cash as the explicit fallback), L 10 (contract tests), I 11
(PlaceOrder, DeliverOrder). *Must not change* starts with the tempting one: the receipt
recomputes the total with the day it is printed.

## 6. Review the refactor plan (`review-plan`)

Typical findings (the example in `review-plan`): the draft stage 2 said "receipt class and read
the stored total" (a behaviour change inside a refactor: removed, moved to follow-ups); the draft
put all three interfaces in one stage (split into 6, 7, 8); stage 9 didn't say what happens to
unknown methods (fallback line added). The human approves.

## 7. Refactor in stages (`refactor-in-stages`)

Each stage: `solid-design` shapes it, small edits with tests and guard after each, removed lines
accounted for, `solid-review` in stage mode, then a commit whose message explains the stage. No
human gate between stages; Sara reviews them all at the end. Stage 1, for example, left one
removed line with no exact copy elsewhere: `for (Item item : request.items()) {`, accounted for as
"moved to PriceCalculator.totalFor as `for (Item item : items)`: same loop, the items are now
passed in".

### The trap, and the correction

In a dry run, an agent "simplified" `ReceiptPrinter` to print `order.totalCents()` and took
`PriceCalculator` out of its constructor (in this plan, that is stage 2). Replaying that edit on
this code, the checks show:

- **Tests after the change:** one red,
  `a_monday_order_reprinted_on_a_friday_shows_the_discounted_total`.
- **`removed_lines.py`:** three lines exist nowhere now: the `ReceiptPrinter(PriceCalculator)`
  constructor, `long total = prices.totalFor(order.items());`, and the composition root's
  `new ReceiptPrinter(prices)`.
- **If the agent had then edited the test to expect 65.00:** the suite turns green, but the guard
  stops it:

  ```
  [FAIL] 1 locked test(s) no longer check the same values:
    - OrderServicePinTest.a_monday_order_reprinted_on_a_friday_shows_the_discounted_total
        values gone: "Total: EGP 58.50\n"
        values new:  "Total: EGP 65.00\n"
  ```

The mistake loop: **stop**; **undo** the edit (`git restore .`, green again); **cause**: a
dependency was dropped because it looked unnecessary; **fix**: redo stage 2 with
`ReceiptPrinter(PriceCalculator)`; **prove**: tests and guard green; **record** in `lessons.md`:

```
- 2026-12-15 · stage 2 · receipt printed the stored total; reprint test red · dropped a dependency that looked unnecessary · undone, redone with ReceiptPrinter(PriceCalculator) · dependencies travel with the code
```

Every later stage reads that line before it starts.

## 8. Report

32 tests green: the 12 locked tests, 14 contract checks and 6 new unit tests. Values guard OK,
12 locked tests unchanged. Vendor code untouched. `OrderService` is a coordinator:

```java
public Order placeOrder(OrderRequest request) {
  if (request.items().isEmpty()) throw new IllegalArgumentException("Cart is empty");
  long total = prices.totalFor(request.items());
  String status = payments.pay(request.paymentMethod(), total);
  Order order = orders.save(request, total, status);
  notifier.orderPlaced(order);
  return order;
}
```

Behaviour notes: unknown methods become cash; reprints use the print day's price. Both pinned,
both follow-ups.

Then Sara reviews the whole refactor in one go: the report, and `git log --reverse` over the
eleven stage commits, each one explaining what moved, what was kept on purpose and how it was
checked. Anything she wants changed in one stage becomes a new commit with the same checks.

## Then: the follow-up, test-first (`tests-first`)

The shop owner decides: reprints show what was paid. Now the same edit that was a mistake in
stage 2 is the right change, because the human decided it and the test changes first:

1. With the owner's approval, the locked reprint test changes from `58.50` to `65.00`. Run: red.
2. `ReceiptPrinter` prints `order.totalCents()`. Run: green, full suite green.
3. Renew the lock and commit test, code and lock together:
   `behaviour: reprinted receipts show the paid total (approved by Sara)`.

Same code change, opposite verdict: what makes it right is the decision and the order, not the diff.
