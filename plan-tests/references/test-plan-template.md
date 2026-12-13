# Test plan template

Copy the template into `untangle/<target>/test-plan.md` and fill every section; write "none" where
it applies. A filled example follows.

```markdown
# Test plan: <target>

Status: draft | approved by <name>, <date>
Code: <files, classes, entry points>
Tests run with: `<command>`    Baseline: <N tests, green, time>
Locked tests (filled in by write-tests): <files>    Lock: `untangle/<target>/values.lock`

## What it does today
<2 to 4 plain sentences that someone outside the team understands>

## How the tests reach the code
- Call: <entry points>
- Fake: <each outside thing, and its fake>; clock fixed at <date, time, zone>
- Build the object under test in: <fixture> (not locked: it changes with the wiring)
- Seam needed first: <none | what, in one sentence>

## Already protected
| Behaviour or condition | Test | Proven? |
|---|---|---|

## Stages

### Stage 0: <seam> (only if needed)
Why: <one sentence>
- [ ] <the mechanical change, and what stays exactly the same>
Done when: production callers are unchanged and the suite is green.

### Stage 1: <name> (<n> tests)
Why: <one sentence>
Needs: <none | stage n>   (never a later stage)
- [ ] <test name in behaviour words>: Given <situation with values>, when <action>, then <result with exact values>.
Done when: every test passes on today's code and fails under its sabotage.

## Looks wrong (pinned, not fixed)
- <behaviour>: pinned by <test>; see question <n>.

## Questions for the business
1. <question>? Today: <what the code does>. Until decided: pinned as today.
   Decision (after the tests are locked): <keep | fix now | fix after the refactor>, by <name>, <date>

## Not covered on purpose
- <thing>, because <reason>.
```

## Filled example: SnackOverflow's `OrderService`

```markdown
# Test plan: order-service

Status: approved by Sara, 2026-12-14
Code: OrderService (placeOrder, printReceipt, pickUp, markDelivered), called by CustomerApi and CourierApi
Tests run with: `mvn -q test`    Baseline: 0 tests, green
Locked tests: OrderServicePinTest.java    Lock: `untangle/order-service/values.lock`

## What it does today
A customer orders snacks and pays by card or cash. On Fridays everything is 10% off. Card
orders are charged through Stripe, every order is saved in MySQL, and the customer gets an
SMS. The receipt adds the prices up again. Couriers mark orders picked up and delivered.

## How the tests reach the code
- Call: OrderService.placeOrder, printReceipt, pickUp, markDelivered
- Fake: Stripe → FakeStripeClient (records charges, can decline); SMS → FakeSmsSender (records
  messages); MySQL → InMemoryDatabase (keeps rows); all three write to one shared event list.
  Clock fixed at Monday 2026-12-14 13:00 and Friday 2026-12-18 13:00, Africa/Cairo.
- Build the object under test in: OrderServiceFixture (not locked)
- Seam needed first: yes. OrderService builds Stripe, SMS and MySQL clients itself and reads
  the real date.

## Already protected
| Behaviour or condition | Test | Proven? |
|---|---|---|
| everything | none | — |

## Stages

### Stage 0: seam
Why: the code builds its own clients, so no test can reach it without a real Stripe key.
- [ ] Add a second constructor OrderService(StripeClient, SmsSender, MySqlDatabase, Clock). The
      old constructor passes the real clients and the system clock. Inline `new` calls become
      fields; `LocalDate.now()` becomes `LocalDate.now(clock)`. Nothing else changes.
- [ ] Add the fakes (FakeStripeClient, FakeSmsSender, InMemoryDatabase) and OrderServiceFixture.
      No tests yet.
Done when: production callers are unchanged, the code compiles with the fakes, the suite is green.

### Stage 1: placing orders (3 tests)
Why: this is what customers do all day.
Needs: stage 0 (the seam and the fakes)
- [ ] a card order on a Monday is charged the full total: Given 2 Falafel wraps at 25.00 and
      1 Cola at 15.00, paid by card on Monday, when the order is placed, then Stripe is charged
      "6500 EGP", the order total is 6500 and the status is PAID.
- [ ] a cash order is not charged: same cart, cash, then Stripe is never called and the status
      is PAY_ON_DELIVERY.
- [ ] the order is saved: then row 1 is {phone +201001234567, items 2, total 6500, status PAID}.

### Stage 2: money rules (2 tests)
Needs: stage 0 (the seam and the fakes)
- [ ] Friday orders are 10% off: same cart, card, on Friday, then Stripe is charged "5850 EGP"
      and the total is 5850.
- [ ] the receipt lists each line and the total: exactly
      "SnackOverflow receipt #1 / 2 x Falafel wrap  EGP 50.00 / 1 x Cola  EGP 15.00 / Total: EGP 65.00".

### Stage 3: edges and failures (2 tests)
Needs: stage 0 (the seam and the fakes)
- [ ] a declined card saves and sends nothing: Stripe declines, then CardDeclinedException,
      no row, no SMS.
- [ ] an empty cart is rejected: the error says "Cart is empty" and nothing happens.

### Stage 4: odd behaviour to pin (2 tests)
Needs: stage 0 (the seam and the fakes)
- [ ] an unknown or missing payment method is treated as cash: "wallet" and no method both
      give PAY_ON_DELIVERY and no charge. Looks risky (question 1).
- [ ] a Monday order reprinted on a Friday shows the discounted total: the receipt ends
      "Total: EGP 58.50" although 65.00 was paid. The receipt recomputes the total with the day
      it is printed. Looks like a bug (question 2), and a refactor is very tempted to "fix" it.

### Stage 5: side effects (3 tests)
Needs: stage 0 (the seam and the fakes)
- [ ] one SMS: "+201001234567 | SnackOverflow: order #1 confirmed, total EGP 65.00".
- [ ] order of effects: charge, then save, then SMS.
- [ ] courier updates: pickUp sets PICKED_UP, markDelivered sets DELIVERED.

## Looks wrong (pinned, not fixed)
- Unknown payment method becomes cash: pinned by stage 4; question 1.
- Reprinted receipt uses the print day's price: pinned by stage 4; question 2.

## Questions for the business
1. Should an unknown payment method be rejected? Today: treated as cash. Until decided: pinned.
   Decision: keep for now (the partner app may send other names; Sara will check), by Sara, 2026-12-14
2. Should a reprinted receipt show what was paid? Today: today's price. Until decided: pinned.
   Decision: fix after the refactor, by Sara, 2026-12-14

## Not covered on purpose
- Real Stripe, SMS and MySQL: the fakes stand in; a few adapter tests come later.
```
