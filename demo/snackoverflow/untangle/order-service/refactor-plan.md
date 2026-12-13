# Refactor plan: order-service

Status: approved by ebrahimzidan, 2026-12-13 (I skipped, agreed)
Starts from: 5e3142e (tests locked, step 4 decisions recorded)    Branch: untangle/order-service
Safety net: the 25 locked tests in src/test/java/com/snackoverflow (PlacingOrdersTest, MoneyRulesTest,
ReceiptsTest, EdgesAndFailuresTest, OddBehaviourTest, SideEffectsTest, WebLayerDoorsTest) and
OrderServiceFixture's values; check with
`python3 untangle/order-service/values_guard.py check --lock untangle/order-service/values.lock`

## Today, in plain words
One class prices the cart, checks the payment method, charges Stripe, saves to MySQL, sends the
SMS, prints the receipt and handles the courier's status updates. The Friday discount is written
twice. It builds the Stripe, MySQL and SMS clients itself, with a live Stripe key inside, so the
business rules can't be read or changed without the vendor details in the way. A new payment
method means editing the class everyone depends on.

## Jobs tangled together
| Job | Who asks for changes | Outside details | Variation axis | Used by |
|---|---|---|---|---|
| prices, Friday discount | shop owner | clock | none | placeOrder, printReceipt (copied) |
| receipt text | shop owner | (price rule, clock) | none | printReceipt |
| payment methods: which exist, take payment | bank, shop owner | Stripe SDK | cash, card | placeOrder |
| save, change status | operations | MySQL client | none | placeOrder, pickUp, markDelivered |
| confirmation SMS | marketing | SMS SDK | none | placeOrder |
| wiring | developers | all of the above | none | CustomerApi, CourierApi |

## Must not change
Tempting ones first, each with the locked test that pins it.
- The receipt recomputes the total with the day it is **printed**, through the same price rule as
  checkout; it never reads `order.totalCents()` (pinned: `a_monday_order_reprinted_on_a_friday_shows_the_discounted_total`).
  Decision: fix after the refactor (question 2).
- A card order whose total is 0 is still charged "0 EGP" and is PAID; no `total > 0` guard sneaks
  into the payment code (pinned: `a_card_order_of_nothing_is_still_charged`). Decision: fix after (question 3).
- Payment methods: "card" in any case is card; "cash" in any case and a missing (null) method are
  cash; any other name throws `IllegalArgumentException("Unknown payment method: <name>")`, right
  after the empty-cart check and before pricing or any vendor call (pinned: `card_in_capitals_is_a_card_order`,
  `a_missing_payment_method_is_treated_as_cash`, `an_unknown_payment_method_is_rejected`).
- The Friday discount is `total * 90 / 100` in whole cents, cutting half-cents off; the day comes
  from the injected clock in the clock's zone (pinned: `the_friday_discount_cuts_half_cents_off`,
  `the_discount_follows_the_cairo_date`, `friday_orders_are_ten_percent_off`).
- The discounted total is the one that is charged, saved and texted, for cash too (pinned:
  `the_friday_discount_applies_to_cash_too_everywhere_the_total_goes`).
- Receipt lines show undiscounted prices; only the total is discounted (pinned:
  `a_friday_receipt_shows_undiscounted_lines_and_a_discounted_total`). Decision: keep (question 5).
- The saved row is {phone, items = number of lines as an `Integer`, total as a `Long`, status}
  in table "orders" (pinned: `the_order_is_saved_with_exact_values`,
  `the_saved_items_column_counts_lines_not_snacks`). Decision: keep (question 6).
- Couriers may set any status in any order (pinned: `couriers_can_deliver_an_order_that_was_never_picked_up`).
  Decision: keep (question 4).
- Charge, then save, then SMS; cash: save, then SMS (pinned: `a_card_order_charges_then_saves_then_texts`,
  `a_cash_order_saves_then_texts`).
- A declined card throws `CardDeclinedException` unwrapped, and nothing is saved or sent (pinned:
  `a_declined_card_saves_and_sends_nothing`).
- An empty cart throws "Cart is empty" before anything else; a null item list throws
  `NullPointerException` before anything else (pinned: `an_empty_cart_is_rejected`,
  `a_missing_item_list_fails_before_anything_happens`).
- The SMS text is exactly "SnackOverflow: order #<id> confirmed, total EGP x.xx" (pinned:
  `one_sms_with_the_exact_text`).
- Stripe is charged in "EGP" with the same key; the table is "orders" (vendor calls exactly as
  before).
- `CustomerApi` and `CourierApi` keep their public no-arg constructors and methods; in production
  the clock is `Clock.systemDefaultZone()` (house rule; pinned: `WebLayerDoorsTest`).
- Vendor code under `vendor/` is not edited (house rule).

## Target picture
```
CustomerApi ─┐                       ┌─ PriceCalculator(Clock)            concrete: pure rule
CourierApi ──┴─▶ OrderService ───────┼─ ReceiptPrinter(PriceCalculator)  concrete: pure text
   (both ask SnackOverflowApp)       ├─ Payments ──▶ PaymentGateway ◀── StripeGateway, CashOnDelivery
                                     ├─ OrderRepository ◀── MySqlOrderRepository
                                     └─ Notifier ◀── SmsNotifier
SnackOverflowApp: the composition root, the one place that builds the vendor clients.
```
- `OrderService.placeOrder` becomes: check cart, pick payment method, price, pay, save, notify.
- Interfaces are owned by the business side and named in its words; one per outside detail.
- PriceCalculator, ReceiptPrinter and Payments stay concrete: in-house logic, one implementation.

## How every stage is checked
- After every change: `mvn -q clean test` (about 3 s) and the values guard.
- Before the commit: full suite, guard, `removed_lines.py` with every removed line accounted for,
  solid-review in stage mode (with the plan and lessons.md).
- Done when: all checks pass and the stage is committed with a message that explains it.
  ebrahimzidan reviews all stages together at the end.

## Stages

### Stage 1 (S): one home for the price rule
- Why: the Friday discount is written twice; the copies must never drift.
- Moves: the sum loop and the Friday rule, from placeOrder and from printReceipt, → `PriceCalculator.totalFor(List<Item>)`.
  PriceCalculator receives the `Clock`; OrderService builds it from its own clock.
- After this stage: placeOrder and printReceipt both call `prices.totalFor(...)`.
- Must not change: the receipt still recomputes with the print day (its own service's clock);
  `* 90 / 100` in whole cents; the day in the clock's zone.
- Guarded by: MoneyRulesTest (4), ReceiptsTest (2), the reprint test.
- Needs: none
- New tests: none (the locked money and receipt tests cover the rule fully).
- Size and risk: 2 files; risk: the receipt reading `order.totalCents()` (the reprint test catches it).
- [x] done

### Stage 2 (S): the receipt layout gets its own class
- Why: the receipt changes for the shop owner's layout wishes, not for orders.
- Moves: printReceipt's body → `ReceiptPrinter.print(Order)`.
- After this stage: OrderService.printReceipt calls ReceiptPrinter; ReceiptPrinter calls PriceCalculator.
- Must not change: ReceiptPrinter receives PriceCalculator and recomputes with the print day. It
  does not read `order.totalCents()`, even though that looks simpler. Lines stay undiscounted.
- Guarded by: ReceiptsTest (2), the reprint test, `checkout_places_the_order_and_returns_its_receipt`.
- Needs: stage 1
- New tests: none.
- Size and risk: 2 files; the trap above.
- [x] done

### Stage 3 (S): taking payment gets its own class
- Why: payment changes when the bank or the methods change, not when orders do.
- Moves: the card/cash `if` with the Stripe charge → `Payments.pay(String method, long totalCents)`,
  returning the status (still an `if` inside, still `new StripeClient(<same key>)` per charge).
  The unknown-method check stays in placeOrder, where it is, in this stage.
- After this stage: placeOrder calls `payments.pay(method, total)` between pricing and saving.
- Must not change: "card" in any case charges; everything else that reaches Payments (cash in any
  case, null) is cash, because unknown names are already rejected in placeOrder (review); a declined card throws
  unwrapped before anything is saved; a 0 total is still charged.
- Guarded by: PlacingOrdersTest (3), `a_declined_card_saves_and_sends_nothing`, `a_card_order_of_nothing_is_still_charged`,
  `a_missing_payment_method_is_treated_as_cash`, order-of-effects tests.
- Needs: none
- New tests: none.
- Size and risk: 2 files; risk: reordering charge and save (order-of-effects test catches it).
- [x] done

### Stage 4 (S): storage gets its own class
- Why: what is stored and how changes for operations, not for orders.
- Moves: the row building and insert → `OrderStore.save(String phone, List<Item> items, long totalCents, String status)`
  returning the id; pickUp and markDelivered's updates → `OrderStore.updateStatus(long id, String status)`.
  OrderStore holds one `MySqlDatabase("orders")` (today a new one is built per call; it only holds
  the table name, so one instance behaves the same).
- After this stage: placeOrder, pickUp and markDelivered call OrderStore.
- Must not change: row keys, value types (`Integer` items = number of lines, `Long` total), table "orders";
  status texts "PICKED_UP" and "DELIVERED"; no status checks.
- Guarded by: `the_order_is_saved_with_exact_values`, `the_saved_items_column_counts_lines_not_snacks`,
  `couriers_mark_the_order_picked_up_then_delivered`, `couriers_can_deliver_an_order_that_was_never_picked_up`,
  `the_courier_app_updates_the_same_order`, order-of-effects tests.
- Needs: none
- New tests: none.
- Size and risk: 2 files; risk: `items` saved as a `long` (the saved-row test catches the type).
- [x] done

### Stage 5 (S): the confirmation SMS gets its own class; OrderService coordinates
- Why: the message changes for marketing, not for orders.
- Moves: the SMS text and the send → `CustomerMessages.orderConfirmed(Order)`.
- After this stage: placeOrder is a short sequence: check cart, check method, price, pay, save, text.
- Must not change: the exact text; one SMS, after the save; none on a declined card.
- Guarded by: `one_sms_with_the_exact_text`, the Friday cash test (SMS total), order-of-effects
  tests, `a_declined_card_saves_and_sends_nothing`.
- Needs: none
- New tests: none.
- Size and risk: 2 files; low.
- [x] done

### Stage 6 (D): one composition root
- Why: the vendor clients and the clock should be built in one place, not inside business code.
- Moves: new `SnackOverflowApp.orderService()` (production: system default clock) and
  `SnackOverflowApp.orderService(Clock)`; `CustomerApi` and `CourierApi` fields ask
  `SnackOverflowApp.orderService()`; OrderService's public no-arg constructor is removed (only those
  two classes used it; OrderService is not on the house list of public signatures to keep) (review); OrderServiceFixture calls `SnackOverflowApp.orderService(clock)`.
- After this stage: the web layer and the tests get an OrderService wired by SnackOverflowApp, so
  later stages change wiring in one place, and the tests exercise the real wiring.
- Must not change: `CustomerApi()` and `CourierApi()` keep working with no arguments; each still
  gets its own OrderService; production uses `Clock.systemDefaultZone()`.
- Guarded by: WebLayerDoorsTest (2), and the whole suite through the fixture.
- Needs: none
- New tests: none.
- Size and risk: 4 files (3 production, the fixture: wiring only, not locked); risk: low.
- [x] done

### Stage 7 (D): an interface for taking card payments
- Why: business code must not build or depend on the Stripe SDK, or hold its key.
- Moves: `PaymentGateway { String pay(long totalCents); }` owned by the business side;
  `StripeGateway(StripeClient)` implements it with `charge(total, "EGP")` and returns "PAID";
  Payments receives the card gateway by constructor; `new StripeClient(<same key>)` moves to
  SnackOverflowApp. Cash stays inline in Payments for now.
- After this stage: Payments calls PaymentGateway for card; only SnackOverflowApp knows Stripe.
- Must not change: same key, same currency, same call; a decline propagates unwrapped.
- Guarded by: PlacingOrdersTest, the decline test, the zero-total test, order-of-effects tests.
- Needs: stages 3 and 6
- New tests: none (contract tests come in stage 11).
- Size and risk: 4 files; risk: one StripeClient shared across orders instead of one per charge.
  It holds only the key, so it behaves the same; noted in the commit.
- [x] done

### Stage 8 (D): an interface for storing orders
- Why: business code must not depend on the MySQL client.
- Moves: `OrderRepository { long save(...); void updateStatus(...); }`; OrderStore becomes
  `MySqlOrderRepository(MySqlDatabase)` implementing it; `new MySqlDatabase("orders")` moves to
  SnackOverflowApp; OrderService receives the repository by constructor.
- After this stage: OrderService calls OrderRepository; only SnackOverflowApp and the adapter know MySQL.
- Must not change: everything listed for stage 4.
- Guarded by: as stage 4.
- Needs: stages 4 and 6
- New tests: none.
- Size and risk: 4 files; low.
- [x] done

### Stage 9 (D): an interface for telling the customer
- Why: business code must not depend on the SMS SDK.
- Moves: `Notifier { void orderConfirmed(Order order); }`; CustomerMessages becomes
  `SmsNotifier(SmsSender)` implementing it, keeping the exact text; `new SmsSender()` moves to
  SnackOverflowApp; OrderService receives the notifier by constructor.
- After this stage: OrderService calls Notifier; only SnackOverflowApp and the adapter know the SMS SDK.
- Must not change: as stage 5.
- Guarded by: as stage 5.
- Needs: stages 5 and 6
- New tests: none.
- Size and risk: 4 files; low.
- [ ] done

### Stage 10 (O): payment methods become plugs
- Why: payment methods are a real variation axis (cash and card today); a new one should be a new
  class plus one line of wiring, not an edit to Payments.
- Moves: `CashOnDelivery` implements PaymentGateway (returns "PAY_ON_DELIVERY", no vendor call);
  Payments holds the methods by name (`card` → StripeGateway, `cash` → CashOnDelivery) and gets
  `PaymentGateway forName(String method)`; the unknown-method check moves from placeOrder into
  `forName`, which placeOrder calls at the same place the check is today; the payment itself is
  `gateway.pay(total)` at the same place as before.
- After this stage: placeOrder picks the gateway right after the cart check and pays with it after pricing.
- Must not change: name matching ignores case; null → cash, explicitly; any other name throws
  "Unknown payment method: <name>" before pricing and before any vendor call; a 0 total is still charged.
- Guarded by: `card_in_capitals_is_a_card_order`, `a_missing_payment_method_is_treated_as_cash`,
  `an_unknown_payment_method_is_rejected`, PlacingOrdersTest, the zero-total and decline tests.
- Needs: stage 7
- New tests: none here.
- Size and risk: 3 files; risk: a fallback changing ("unknown → cash" again, or "null → throw"):
  the three method tests catch both.
- [ ] done

### Stage 11 (L): one contract for every payment gateway
- Why: PaymentGateway now has two implementations; any of them must be usable wherever Payments
  hands one out.
- Moves: none in production. New test `PaymentGatewayContractTest`, run against StripeGateway
  (with the vendor simulator) and CashOnDelivery: `pay(6500)` returns a non-blank status; it never
  saves or texts; it records at most one charge, of exactly "6500 EGP".
- After this stage: same production code; a third gateway must pass the same suite.
- Must not change: no locked test is touched.
- Guarded by: the full suite and the guard.
- Needs: stage 10
- New tests: PaymentGatewayContractTest (not locked; new tests for a new part).
- Size and risk: 1 test file; none in production.
- [ ] done

## Not doing
- **I (interface segregation): skipped.** CustomerApi calls only placeOrder and printReceipt;
  CourierApi only pickUp and markDelivered. Splitting OrderService into PlaceOrder and DeliverOrder
  interfaces would add two interfaces with one implementation each, around our own logic, for no
  test or caller that needs it. Revisit when a second client app needs a different slice.
- **Composition over inheritance: skipped.** There is no inheritance in this code.
- No interfaces for PriceCalculator, ReceiptPrinter or Payments: in-house logic, one implementation.
- No contract tests for OrderRepository and Notifier: one implementation each, and the locked
  tests already exercise them through the vendor simulator.
- The Stripe key stays as it is (moved to SnackOverflowApp in stage 7); reading it from the
  environment is a separate change (see follow-ups).
- No new unit tests for the extracted classes: the 25 locked tests already pin every path through
  them at the outer boundary; duplicates would only slow later changes.

## Follow-ups (later, test-first)
- Question 2: reprinted receipts show the paid total. Changes a locked value
  (`a_monday_order_reprinted_on_a_friday_shows_the_discounted_total`). After stage 2 this is one
  line in ReceiptPrinter.
- Question 3: reject an order whose quantity (or total) is 0; the rule still to be chosen. Changes
  a locked value (`a_card_order_of_nothing_is_still_charged`).
- Security: the live Stripe key in the source code. If it is real: rotate it in Stripe and read it
  from the environment in SnackOverflowApp. Doesn't change a locked value. Waiting for the owner's
  answer on whether it is real.
