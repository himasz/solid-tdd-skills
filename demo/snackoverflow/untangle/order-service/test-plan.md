# Test plan: order-service

Status: approved by ebrahimzidan, 2026-12-13 (batch mode: keep going between test stages)
Code: `OrderService` (placeOrder, printReceipt, pickUp, markDelivered), called by `CustomerApi.checkout`
and `CourierApi.pickedUp` / `delivered`
Tests run with: `mvn -q test`    Baseline: 0 tests, green, about 2 s (2026-12-13; `mvn -q clean test`, see lessons.md)
Locked tests: PlacingOrdersTest, MoneyRulesTest, ReceiptsTest, EdgesAndFailuresTest, OddBehaviourTest,
SideEffectsTest, WebLayerDoorsTest (23 tests) and OrderServiceFixture's values, all in src/test/java/com/snackoverflow
Lock: `untangle/order-service/values.lock`    Check: `python3 untangle/order-service/values_guard.py check --lock untangle/order-service/values.lock`

## What it does today
A customer orders snacks and pays by card or cash. On Fridays the whole order is 10% off, and
half-cents are cut off, not rounded. Card orders are charged through Stripe; every order is saved
in MySQL, and the customer gets an SMS. The receipt adds the prices up again, using the day it is
printed. Couriers mark orders picked up and delivered, in any order.

## How the tests reach the code
- Call: `OrderService.placeOrder`, `printReceipt`, `pickUp`, `markDelivered`; and once each,
  `CustomerApi.checkout` and `CourierApi.pickedUp` / `delivered` (stage 7).
- Fake: Stripe, SMS and MySQL → the vendors' own `VendorSimulator` (their "test mode": it records
  charges, messages, rows and the order of events in memory, and can decline cards). It sits
  inside the vendor clients, the outermost boundary, so no client needs replacing and the
  refactor can't disturb it. Started before each test and stopped after it.
- Clock: fixed at Monday 2026-12-14 13:00 and Friday 2026-12-18 13:00, zone Africa/Cairo.
- Build the object under test in: `OrderServiceFixture` (not locked: it changes with the wiring).
- Seam needed first: yes, for the clock only. `OrderService` reads the real date with
  `LocalDate.now()`, so a test can't choose Monday or Friday.

A *seam* is a place where a test can swap something without editing the code under test. A
*fake* is a stand-in that records what would have happened. A *fixture* is the one place that
builds what the tests use.

Cart used below unless stated: 2 × "Falafel wrap" at 2500 cents and 1 × "Cola" at 1500 cents
(65.00 EGP), phone "+201001234567".

## Already protected
| Behaviour or condition | Test | Proven? |
|---|---|---|
| everything | none (`src/test/java` is empty) | — |

## Stages

### Stage 0: clock seam
Why: the code reads the real date, so no test can pick the day the discount depends on.
- [x] Add a package-private constructor `OrderService(Clock clock)`. The public no-arg
      constructor becomes `this(Clock.systemDefaultZone())`. Both `LocalDate.now()` calls become
      `LocalDate.now(clock)`. Nothing else changes; `CustomerApi` and `CourierApi` are untouched.
- [x] Add `OrderServiceFixture` (test code): starts `VendorSimulator`, builds
      `new OrderService(clock)` for a given day, stops the simulator afterwards. No tests yet.
Done when: production callers are unchanged, everything compiles, the suite is green (0 tests).

### Stage 1: placing orders (2 tests)
Why: this is what customers do all day.
Needs: stage 0
- [x] a card order on a Monday is charged the full total: Given the cart, paid by "card" on
      Monday, when the order is placed, then Stripe is charged exactly ["6500 EGP"] and the
      returned order is id 1, the same phone and items, total 6500, status "PAID".
- [x] a cash order is not charged: Given the cart, paid by "cash" on Monday, then no charge at
      all and the returned order is id 1, total 6500, status "PAY_ON_DELIVERY".
Done when: both pass on today's code and each fails under its sabotage.

### Stage 2: money rules (4 tests)
Why: the price is what the customer pays; mistakes here cost money.
Needs: stage 0
- [x] Friday orders are 10% off: the cart, card, on Friday, then Stripe is charged ["5850 EGP"]
      and the order total is 5850.
- [x] the Friday discount applies to cash too, everywhere the total goes (review): the cart,
      cash, on Friday, then the returned total is 5850, the saved row's total is 5850 (`Long`) and
      the SMS ends with "total EGP 58.50".
- [x] the Friday discount cuts half-cents off: 1 × "Karak tea" at 1005 cents, card, on Friday,
      then Stripe is charged ["904 EGP"] (904.5 cut down, not rounded up to 905).
- [x] the discount follows the Cairo date: the cart, card, on Thursday 2026-12-17 23:59:59
      Cairo, then charged ["6500 EGP"]; on Friday 2026-12-18 00:00:00 Cairo, then ["5850 EGP"].
Done when: all pass on today's code and each fails under its sabotage.

### Stage 3: receipts (2 tests)
Why: the receipt is a text the customer reads, so every character counts.
Needs: stage 0
- [x] a Monday receipt lists each line and the total: a Monday card order printed on Monday is
      exactly `"SnackOverflow receipt #1\n2 x Falafel wrap  EGP 50.00\n1 x Cola  EGP 15.00\nTotal: EGP 65.00\n"`.
- [x] a Friday receipt shows undiscounted lines and a discounted total: a Friday order printed on
      Friday is exactly
      `"SnackOverflow receipt #1\n2 x Falafel wrap  EGP 50.00\n1 x Cola  EGP 15.00\nTotal: EGP 58.50\n"`
      (the lines add up to 65.00; the discount is not shown as a line).
Done when: both pass on today's code and each fails under its sabotage.

### Stage 4: edges and failures (3 tests)
Why: what happens when the order can't go through.
Needs: stage 0
- [x] a declined card saves and sends nothing: the simulator declines cards; a card order throws
      `CardDeclinedException` with message "Your card was declined." (not wrapped), and the
      vendors recorded no events at all: no charge, no row, no SMS.
- [x] an empty cart is rejected: items = [], card, then `IllegalArgumentException` with message
      "Cart is empty" and no events.
- [x] a missing item list fails before anything happens: items = null, then
      `NullPointerException` and no events.
Done when: all pass on today's code and each fails under its sabotage.

### Stage 5: odd behaviour to pin (5 tests)
Why: each of these looks redundant or wrong, so a tidy-up is tempted to "fix" it by accident.
Needs: stage 0
- [x] anything other than exactly "card" is treated as cash: payment methods "wallet", null and
      "CARD" each give status "PAY_ON_DELIVERY" and no charge. Looks risky (question 1).
- [x] a Monday order reprinted on a Friday shows the discounted total: placed Monday (6500 paid),
      printed on Friday, the receipt ends `"Total: EGP 58.50\n"`. The receipt recomputes the
      total with the print day. Looks like a bug (question 2).
- [x] a card order of nothing is still charged: 1 × "Cola" at 1500 cents with quantity 0, card,
      on Monday, then Stripe is charged ["0 EGP"] and the status is "PAID". Looks wrong (question 3).
- [x] the saved "items" column counts lines, not snacks: 1 × line "Cola" with quantity 3, cash,
      then the saved row has items = 1 (an `Integer`), not 3.
- [x] couriers can deliver an order that was never picked up: a placed order, then
      `markDelivered(1)` alone sets the row's status to "DELIVERED". Looks risky (question 4).
Done when: all pass on today's code and each fails under its sabotage.

### Stage 6: side effects (5 tests)
Why: what the outside world sees, with exact values and in order.
Needs: stage 0
- [x] one SMS with the exact text: a Monday card order sends exactly one message,
      `"+201001234567 | SnackOverflow: order #1 confirmed, total EGP 65.00"`.
- [x] the order is saved with exact values: a Monday card order leaves row 1 equal to
      {phone "+201001234567", items 2 (`Integer`), total 6500 (`Long`), status "PAID"}, and no
      other row.
- [x] order of effects, card: a card order records events ["charge", "insert", "sms"].
- [x] order of effects, cash: a cash order records ["insert", "sms"]. (added: split from one
      test into two, so each has one purpose and its own sabotage)
- [x] courier updates: after a cash order, `pickUp(1)` sets status "PICKED_UP", then
      `markDelivered(1)` sets "DELIVERED"; all events are exactly
      ["insert", "sms", "update", "update"] and there is still exactly one SMS (review).
Done when: all pass on today's code and each fails under its sabotage.

### Stage 7: the web layer's doors (2 tests)
Why: the refactor will move the wiring into these classes' no-arg constructors; these tests
catch broken wiring. They use the real clock, so they assert nothing that depends on the day.
Needs: stage 0 (the fixture's simulator start/stop)
- [x] checkout places the order and returns its receipt: `new CustomerApi().checkout(...)` with
      the cart and "cash" returns a text starting
      `"SnackOverflow receipt #1\n2 x Falafel wrap  EGP 50.00\n1 x Cola  EGP 15.00\nTotal: EGP "`,
      the events are ["insert", "sms"] and row 1 has status "PAY_ON_DELIVERY".
- [x] the courier app updates the same order: after that checkout, `new CourierApi().pickedUp(1)`
      sets "PICKED_UP" and `delivered(1)` sets "DELIVERED".
Done when: both pass on today's code and each fails under its sabotage.

## Looks wrong (pinned, not fixed)
- Anything but exactly "card" (including "CARD" and null) becomes cash: stage 5; question 1.
  Fixed (question 1): see `an_unknown_payment_method_is_rejected`, `card_in_capitals_is_a_card_order`;
  null stays cash, pinned by `a_missing_payment_method_is_treated_as_cash`.
- A reprinted receipt uses the print day's price: stage 5; question 2.
  Fixed after the refactor (question 2): now `a_reprinted_receipt_shows_the_paid_total` (65.00).
- A card order with a zero total still charges Stripe 0 EGP: stage 5; question 3.
  Fixed after the refactor (question 3): now `an_item_with_quantity_below_1_is_rejected`.
- Couriers can skip pickup, or move a delivered order back to picked up: stage 5; question 4.
- The Friday discount is not shown on the receipt, so the lines don't add up to the total: stage 3.
- A Stripe key is written in the source code (`sk_live_…`): not a behaviour; a demo placeholder
  (confirmed by ebrahimzidan, 2026-12-13).

## Questions for the business
1. Should an unknown payment method be rejected? Today: treated as cash. Until decided: pinned.
   Decision: fix now, by ebrahimzidan, 2026-12-13: unknown names ("wallet") are rejected with
   "Unknown payment method: <name>"; "CARD" in any case is card; a missing method stays cash.
2. Should a reprinted receipt show what was paid? Today: the print day's price. Until decided: pinned.
   Decision: fix after the refactor, by ebrahimzidan, 2026-12-13. Done after the report: reprints
   show the order's stored total; the locked value changed 58.50 → 65.00 with approval.
3. Should a zero-total order (or a quantity of 0) be rejected? Today: accepted, and a card is
   charged 0 EGP. Until decided: pinned.
   Decision: fix after the refactor (the rule, e.g. reject quantity below 1, to be chosen), by ebrahimzidan, 2026-12-13
   Done after the report: any line with quantity below 1 rejects the order with
   "Quantity must be at least 1: <name>", right after the empty-cart check; free items stay allowed.
4. Should courier updates follow placed → picked up → delivered? Today: any update, any order.
   Until decided: pinned.
   Decision: keep, by ebrahimzidan, 2026-12-13
5. Should the receipt show the Friday discount as a line? Today: no, the lines add up to more
   than the total. Decision: keep, by ebrahimzidan, 2026-12-13
6. Should the saved "items" column count snacks instead of lines? Today: lines.
   Decision: keep (reports may rely on it), by ebrahimzidan, 2026-12-13

## Not covered on purpose
- Real Stripe, SMS and MySQL: the vendors' simulator stands in for them.
- Courier updates on an unknown order id: the error comes from the simulator, not our code, and
  real MySQL behaves differently.
- Negative prices: nothing in the web layer sends them; ask if they can happen.
- `printReceipt` with an order that has no items: unreachable, because placing an empty order
  fails first (review).
