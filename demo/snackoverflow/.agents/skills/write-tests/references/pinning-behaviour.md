# Pinning behaviour

Michael Feathers (*Working Effectively with Legacy Code*, 2004) names the dilemma: to change code
safely you need tests, and to test tangled code you often need to change it. The way out is a few
small, mechanical, behaviour-preserving seams, then tests that describe what the code does today
(characterization tests), and only then the real change.

## What to pin

Observable behaviour at the public boundary of the target:
- return values, and thrown errors with their messages,
- data written (rows saved, files written),
- calls to the outside world and their arguments (amount charged, SMS text and number),
- the order of side effects when someone could rely on it (charge, then save, then notify),
- texts that people or other programs read (receipts, reports, CSV): pin them whole.

Not pinned: private methods, internal call order between pure functions, log lines nobody reads
(ask if unsure).

## Characterization test recipe

1. Call the entry point with a realistic input.
2. Assert a value you know is wrong (`assertEquals("?", receipt)`), run, and read the actual
   value from the failure.
3. Paste the actual value as the expected value. The test now describes what the code does.
4. Repeat for each branch and condition in the plan: each kind (cash, card), edge values (empty
   cart, boundaries), time (a Friday and a Monday), failures (a declined payment).
5. Name tests by behaviour: `friday_orders_are_charged_ten_percent_less`.
6. If today's behaviour looks wrong, pin it anyway, with a comment:
   `// pins current behaviour; looks like a bug: the receipt recomputes with the print day`.

## Seams in untestable code

Each seam is its own step: mechanical, no behaviour change.

**Parameterize the constructor.** Keep the old constructor; it delegates to a new one that
receives the outside clients. Production callers don't change; tests pass fakes.

```java
public OrderService() {                                              // production: unchanged
  this(new StripeClient(System.getenv("STRIPE_KEY")), new SmsSender(),
       new MySqlDatabase("orders"), Clock.systemDefaultZone());
}
OrderService(StripeClient stripe, SmsSender sms, MySqlDatabase db, Clock clock) { ... }  // seam
```

**Replace inline `new` with fields.** `new SmsSender().send(...)` inside a method becomes
`this.sms.send(...)`, with the field set by the constructor above.

**Pass a clock.** `LocalDate.now()` → `LocalDate.now(clock)`, with a `java.time.Clock` injected
(`Clock.fixed(...)` in tests). Same for randomness and ids.

**Extract and override (last resort).** Move `new StripeClient(...)` into a
`protected StripeClient createStripe()` and override it in a test subclass. Remove it once the
refactor gives the code a proper interface.

**Wrap statics and globals.** A static vendor call or a global singleton gets a thin instance
wrapper first, so it can be replaced in tests.

In Python the same seams are default arguments and injected callables:

```python
class OrderService:
    def __init__(self, stripe=None, sms=None, db=None, today=date.today):   # old callers unchanged
        self.stripe = stripe or StripeClient(os.environ["STRIPE_KEY"])
        self.sms = sms or SmsSender()
        self.db = db or MySqlDatabase("orders")
        self.today = today
```

## Fakes that record

Fake the outside world at the outermost boundary (the vendor client, the database client), and
let the fakes remember what happened:

```java
class FakeStripeClient extends StripeClient {        // or implements, if it's an interface
  final List<String> charges = new ArrayList<>();
  boolean decline;
  FakeStripeClient() { super("test-key"); }
  @Override public void charge(long cents, String currency) {
    if (decline) throw new CardDeclinedException("Your card was declined.");
    charges.add(cents + " " + currency);
  }
}
```

Because the tests sit at the outer boundary, later refactoring (new classes, new interfaces)
doesn't disturb them: they keep asserting "Stripe was charged 6500 EGP".

## The fixture: wiring outside the tests

Build the object under test in one small fixture:

```java
final class OrderServiceFixture {             // NOT locked: it changes with the wiring
  final FakeStripeClient stripe = new FakeStripeClient();
  final FakeSmsSender sms = new FakeSmsSender();
  final InMemoryDatabase db = new InMemoryDatabase();
  OrderService service(Clock clock) { return new OrderService(stripe, sms, db, clock); }
}
```

The test files contain inputs and assertions only. When the refactor changes constructors, only
the fixture changes. Once the code has a composition root (the one place that wires the real
objects), let the fixture call it with fakes for the outermost clients
(`SnackOverflowApp.orderService(fakeStripe, fakeSms, inMemoryDb, clock)`): the tests then also
exercise the real wiring.

Scenario data that the tests depend on (the cart, the Monday and Friday dates) is business data:
the values guard locks it wherever it lives, in the test file or in the fixture.

## Locking

When all stages are done and reviewed, lock the values with `scripts/values_guard.py lock` (see
`SKILL.md`). The guard remembers each test as the bag of values it checks, plus the values in
fixtures and helpers, plus the number of skipped tests. From then on, tests may move and be
renamed, but `check` fails if a value changes, a locked test disappears, or a test is switched off.
