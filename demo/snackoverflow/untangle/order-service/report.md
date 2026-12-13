# Untangle report: order-service

**Result:** `OrderService` is now a short coordinator (check cart, pick payment method, price, pay,
save, notify). Each job has its own class, and only `SnackOverflowApp` builds the Stripe, MySQL and
SMS clients. Behaviour is unchanged apart from the one fix you approved before the refactor (unknown
payment methods are rejected). All 25 locked tests still check the same values.

## Before → after
| Job | Who asks | Before | After | Interface |
|---|---|---|---|---|
| prices, Friday discount | shop owner | copied in placeOrder and printReceipt | PriceCalculator(Clock) | none (pure logic) |
| receipt text | shop owner | printReceipt body | ReceiptPrinter(PriceCalculator) | none (pure logic) |
| payment methods | bank, shop owner | method check + if/else + `new StripeClient` in placeOrder | Payments (by name), StripeGateway, CashOnDelivery | PaymentGateway |
| save, change status | operations | `new MySqlDatabase` in three methods | MySqlOrderRepository | OrderRepository |
| confirmation SMS | marketing | `new SmsSender()` in placeOrder | SmsNotifier | Notifier |
| wiring | developers | `new OrderService()` in each API class | SnackOverflowApp (composition root) | none |

## The journey
| Step | Output | Approved |
|---|---|---|
| Test plan | test-plan.md: 8 stages, 22 tests (23 after a split) | ebrahimzidan, 2026-12-13 |
| Test plan review | test-plan.review.md: 2 Should fix applied, 2 notes | |
| Tests | 23 tests in 7 files, each one proven by sabotage | batch mode, as asked |
| Lock | values.lock: 23 tests, 147 values (cea0d2a) | ebrahimzidan, 2026-12-13 |
| Decisions | 1 fix now (193ecb1, lock renewed: 25 tests); 2 fix after; 3 keep | ebrahimzidan, 2026-12-13 |
| Refactor plan | refactor-plan.md: 11 stages, I skipped | ebrahimzidan, 2026-12-13 |
| Refactor plan review | refactor-plan.review.md: 1 Should fix applied, 3 notes | |
| Refactor | 11 stage commits, each message explains its stage | waiting: your review of all stages |

Both reviews and the per-stage solid-review were done by the agent that wrote the work, not by a
fresh helper.

## Stages
| # | Principle | What moved | Commit |
|---|---|---|---|
| 1 | S | the price rule, from two places → PriceCalculator | 1d96c35 |
| 2 | S | the receipt layout → ReceiptPrinter (keeps PriceCalculator) | efc7a58 |
| 3 | S | the card/cash `if` and the Stripe charge → Payments | 84f20c8 |
| 4 | S | the row building, insert and status updates → OrderStore | c578c82 |
| 5 | S | the SMS → CustomerMessages; OrderService only coordinates | 7d51f46 |
| 6 | D | construction → SnackOverflowApp; APIs and the fixture use it | c00fdcf |
| 7 | D | PaymentGateway + StripeGateway; the Stripe client leaves business code | 58cd30b |
| 8 | D | OrderRepository + MySqlOrderRepository | dd5742c |
| 9 | D | Notifier + SmsNotifier | 74e785b |
| 10 | O | CashOnDelivery; Payments.forName picks by name; the unknown-method check moved into it | 4e0fb24 |
| 11 | L | PaymentGatewayContractTest against StripeGateway and CashOnDelivery | a6ae590 |

## Safety net
- Locked tests: PlacingOrdersTest, MoneyRulesTest, ReceiptsTest, EdgesAndFailuresTest,
  OddBehaviourTest, SideEffectsTest, WebLayerDoorsTest. Values guard: OK, 25 locked tests unchanged,
  no new skips. Since the lock renewal, the only test changes are one wiring line in
  OrderServiceFixture (stage 6) and the new contract test.
- Full suite: 31 green (25 locked + 6 contract checks), `mvn -q clean test`, about 3 s.
- Every stage ran the full suite, the guard and `removed_lines.py` before its commit, and every
  removed line is accounted for in its commit message. Most stages were one or two edits;
  multi-edit stages were checked once all their edits were in, not after each single edit.
- Vendor code: untouched. `CustomerApi`, `CourierApi`, `OrderRequest`, `Item`: public signatures
  unchanged (only the API classes' private field initialisers changed).

## New tests
- Contract: PaymentGatewayContractTest (status returned; never saves or texts; at most one charge,
  of exactly the total), run against StripeGateway and CashOnDelivery; two sabotages proved it bites.
- Unit: none. The locked tests already reach every path through the vendor simulator.

## Decisions on odd behaviours
| Behaviour | Decision | Done |
|---|---|---|
| 1. anything but exactly "card" was cash | fix now | 193ecb1: "wallet" rejected, "CARD" is card, null stays cash |
| 2. a reprinted receipt uses the print day's price | fix after | done after the report, test-first: reprints show the paid total |
| 3. a quantity of 0 still charges 0 EGP | fix after | done after the report, test-first: quantity below 1 is rejected |
| 4. couriers can skip pickup | keep | pinned |
| 5. receipt lines don't show the Friday discount | keep | pinned |
| 6. the saved "items" column counts lines | keep | pinned |

## Behaviour notes (pinned, not fixed)
- Delivery without pickup is allowed (`couriers_can_deliver_an_order_that_was_never_picked_up`).
- The Friday discount uses the server's time zone in production; the tests fix Cairo.

## Lessons recorded
- 2026-12-13 · write-tests stage 1 · stale compiled classes in the gitignored `target/` made the suite
  run 33 tests that don't exist in src · run `mvn -q clean test` and check the test count matches.

## Deliberately not done
- The work folder `untangle/order-service/` is kept (ebrahimzidan, 2026-12-13): CI can keep running the guard.
- I (interface segregation): each API class already calls only its own methods; PlaceOrder and
  DeliverOrder interfaces would each have one implementation. Agreed when the plan was approved.
- Composition over inheritance: there is no inheritance.
- No interfaces for PriceCalculator, ReceiptPrinter or Payments: in-house logic, one implementation.
- No contract tests for OrderRepository and Notifier: one implementation each.

## Follow-ups (each one test-first)
- Question 2: done after the report. ReceiptPrinter prints `order.totalCents()` and no longer
  needs PriceCalculator; locked test renamed `a_reprinted_receipt_shows_the_paid_total`,
  value 58.50 → 65.00 (approved by ebrahimzidan), lock renewed.
- Question 3: done after the report. An item with quantity below 1 rejects the order with
  "Quantity must be at least 1: <name>"; locked test replaced by `an_item_with_quantity_below_1_is_rejected`
  (approved by ebrahimzidan), lock renewed. Free items (price 0) are still accepted.
- The Stripe key in SnackOverflowApp is a demo placeholder (confirmed by ebrahimzidan, 2026-12-13),
  so no hotfix. In a real project it would come from the environment.
