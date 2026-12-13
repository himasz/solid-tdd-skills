# Refactor plan template

Copy the template into `untangle/<target>/refactor-plan.md` and fill every section; write "none"
where it applies. A filled example follows.

```markdown
# Refactor plan: <target>

Status: draft | approved by <name>, <date>
Starts from: <commit>    Branch: untangle/<target>
Safety net: <locked test files>; check with
`python3 untangle/<target>/values_guard.py check --lock untangle/<target>/values.lock`

## Today, in plain words
<what the code does, and why it hurts: which changes are slow or risky today>

## Jobs tangled together
| Job | Who asks for changes | Outside details | Variation axis | Used by |
|---|---|---|---|---|

## Must not change
- <fact, in plain words> (pinned by <test>)        ← tempting ones first

## Target picture
<parts, who uses whom, interfaces and their implementations, composition root; what stays concrete and why>

## How every stage is checked
- After every change: the tests (full suite if under about a minute) and the values guard.
- Before the commit: full suite, guard, removed lines accounted for, solid-review in stage mode.
- Done when: all checks pass and the stage is committed with a message that explains it.
  The human reviews all stages together at the end.

## Stages

### Stage <n> (<S|D|O|L|I>): <title>
- Why: <one sentence>
- Moves: <what moves where, by name>
- After this stage: <who calls what>
- Must not change: <facts this stage could break; dependencies that travel with the code>
- Guarded by: <locked tests>
- Needs: <none | stage n>   (never a later stage)
- New tests: <none | unit or contract tests for new parts>
- Size and risk: <files>; <what could go wrong, how we'd notice>
- [ ] done (<commit>)

## Not doing
- <thing>, because <reason>

## Follow-ups (later, test-first)
- <behaviour change or question>
```

## Filled example: SnackOverflow's `OrderService`

```markdown
# Refactor plan: order-service

Status: approved by Sara, 2026-12-15
Starts from: d9edcc3 (tests locked)    Branch: untangle/order-service
Safety net: OrderServicePinTest.java (12 tests); check with
`python3 untangle/order-service/values_guard.py check --lock untangle/order-service/values.lock`

## Today, in plain words
One class prices the cart, charges Stripe, saves to MySQL, sends the SMS and prints the
receipt. The Friday discount is written twice. A new payment method means editing the class
everyone depends on, and nothing can be tested without real Stripe, MySQL and SMS.

## Jobs tangled together
| Job | Who asks for changes | Outside details | Variation axis | Used by |
|---|---|---|---|---|
| prices, Friday discount | shop owner | clock | none | placeOrder, printReceipt (copied) |
| receipt text | shop owner | (price rule) | none | printReceipt |
| take payment | bank | Stripe SDK | cash, card, wallet next year | placeOrder |
| save, change status | operations | MySQL | none | placeOrder, pickUp, markDelivered |
| confirmation SMS | marketing | SMS SDK | none | placeOrder |

## Must not change
- The receipt recomputes the total with the day it is printed, using the same price rule as
  checkout (pinned: a Monday order reprinted on a Friday shows the discounted total).
- An unknown or missing payment method is treated as cash (pinned).
- Charge, then save, then SMS; a declined card saves and sends nothing (pinned).
- CustomerApi and CourierApi keep their public no-arg constructors and methods (house rule).
- Vendor code under vendor/ is not edited (house rule).

## Target picture
OrderService coordinates: PriceCalculator → Payments → OrderRepository → Notifier, and
ReceiptPrinter (which uses PriceCalculator). Interfaces, owned by the business side:
PaymentGateway (CashOnDelivery, StripeGateway), OrderRepository (MySqlOrderRepository),
Notifier (SmsNotifier). SnackOverflowApp is the composition root. The customer app sees
PlaceOrder, the courier app sees DeliverOrder. PriceCalculator and ReceiptPrinter stay concrete:
pure in-house logic with one implementation.

## How every stage is checked
- After every change: `mvn -q test` and the values guard.
- Before the commit: full suite, guard, removed lines accounted for, solid-review in stage mode.
- Done when: all checks pass and the stage is committed with a message that explains it.
  Sara reviews all stages together at the end.

## Stages

### Stage 1 (S): one home for the price rule
- Needs: none
- Why: the Friday discount is written twice; the copies must never drift.
- Moves: the sum and the Friday rule from placeOrder and printReceipt → PriceCalculator.totalFor(items),
  using the injected clock.
- After this stage: placeOrder and printReceipt both call PriceCalculator.
- Must not change: the receipt still recomputes, with the day it is printed.
- Guarded by: friday orders are 10% off; the receipt lists each line and the total; the reprint test.
- New tests: none yet.
- Size and risk: 2 files; risk: the receipt reading the order's total instead (the reprint test catches it).
- [ ] done

### Stage 2 (S): receipt layout gets its own class
- Needs: stage 1
- Why: the receipt changes for the shop owner's layout wishes, not for orders.
- Moves: printReceipt's body → ReceiptPrinter.print(order).
- After this stage: OrderService.printReceipt calls ReceiptPrinter.
- Must not change: ReceiptPrinter receives PriceCalculator and recomputes with the print day.
  It does not read order.totalCents(), even though that looks simpler.
- Guarded by: the receipt test; the reprint test.
- New tests: none.
- Size and risk: 2 files; the trap above.
- [ ] done

### Stage 3 (S): payment gets its own class
- Needs: none
- Why: payment changes when the bank or the methods change.
- Moves: the card/cash `if` → Payments.pay(method, total) (still an `if` inside).
- Must not change: unknown or missing method → cash; a declined card throws before anything is saved.
- Guarded by: card, cash, unknown method, declined card, order of effects.
- [ ] done

### Stage 4 (S): storage gets its own class
- Needs: none
- Moves: insert and status updates → OrderStore (still MySqlDatabase inside).
- Guarded by: saved row, courier updates, order of effects.
- [ ] done

### Stage 5 (S): the SMS gets its own class; OrderService coordinates
- Needs: none
- Moves: the SMS text and sending → CustomerMessages.
- After this stage: placeOrder is a short sequence: price, pay, save, notify.
- Guarded by: SMS text, order of effects, declined card.
- [ ] done

### Stage 6 (D): an interface for payment
- Needs: stage 3
- Why: business code must not build or depend on the Stripe SDK.
- Moves: PaymentGateway (business words) + StripeGateway adapter called from the card branch;
  constructor injection; SnackOverflowApp becomes the composition root; the fixture calls it.
- Must not change: CustomerApi() still works with no arguments (it asks SnackOverflowApp).
- Guarded by: all payment tests. New tests: none (contract tests come in stage 10).
- [ ] done

### Stage 7 (D): an interface for storage
- Needs: stage 4
- Moves: OrderRepository + MySqlOrderRepository, injected; the composition root wires it.
- [ ] done

### Stage 8 (D): an interface for notifications
- Needs: stage 5
- Moves: Notifier + SmsNotifier, injected.
- [ ] done

### Stage 9 (O): payment methods become plugs
- Needs: stage 6
- Why: the wallet is coming; adding it should be a new class, not an edit.
- Moves: CashOnDelivery and StripeGateway implement PaymentGateway; Payments picks by method name.
- Must not change: an unknown or missing method falls back to cash, explicitly.
- Guarded by: card, cash, unknown method.
- [ ] done

### Stage 10 (L): contract tests for every interface
- Needs: stages 7, 8, 9
- Moves: none in production. New tests: one shared suite per interface, run against every
  implementation including the fakes.
- [ ] done

### Stage 11 (I): each app sees only its door
- Needs: stage 5
- Moves: PlaceOrder (customer app) and DeliverOrder (courier app); OrderService implements both;
  each API class depends on its door.
- [ ] done

Composition: skipped, there is no inheritance in the target.

## Not doing
- No interfaces for PriceCalculator or ReceiptPrinter: pure in-house logic, one implementation.
- The Stripe key stays where it is (now in the composition root); moving it to configuration is a separate change.

## Follow-ups (later, test-first)
- Question 1: reject unknown payment methods? (changes a locked value if yes)
- Question 2: should reprinted receipts show the paid total? (changes a locked value if yes)
- Read the Stripe key from the environment.
```
