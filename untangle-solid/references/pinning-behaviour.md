# Pinning behaviour before an untangle

Michael Feathers (*Working Effectively with Legacy Code*, 2004) names the dilemma: to change
code safely you need tests, and to test tangled code you often need to change it. The way out
is a few small, mechanical, behaviour-preserving seams, then tests, then the real untangle.

## What to pin

Observable behaviour at the public boundary of the target:
- return values and thrown exceptions,
- data written (rows saved, files written),
- calls to the outside world and their arguments (amount charged, SMS text and number),
- the order of side effects when someone could rely on it (charge before save before notify),
- output text that others read (receipts, reports): pin it whole.

Not pinned: private methods, internal call order between pure functions, log lines nobody
reads (ask if unsure).

## Characterization test recipe

1. Call the entry point with a realistic input.
2. Assert something you know is wrong (`assertEquals("?", receipt)`), run, and read the
   actual value from the failure.
3. Paste the actual value as the expectation. The test now describes what the code does.
4. Repeat for each branch: each kind (cash, card), edge values (empty cart, zero, boundaries),
   time-dependent cases (a Friday and a Monday), failures (a declined payment).
5. Name tests by behaviour: `friday_orders_are_charged_ten_percent_less`.
6. If today's behaviour looks wrong, pin it anyway and add a comment:
   `// pins current behaviour; looks like a bug: receipt ignores the Friday discount`.

## Making seams in untestable code

Do each seam as its own step, mechanically, without changing behaviour.

**Parameterize constructor.** Keep the old constructor; let it delegate to a new one that
receives the outside clients. Production callers are unchanged; tests pass fakes.

```java
public OrderService() {                                        // production: unchanged
  this(new StripeClient(System.getenv("STRIPE_KEY")), new SmsSender(),
       new MySqlDatabase("orders"), Clock.systemDefaultZone());
}
OrderService(StripeClient stripe, SmsSender sms, MySqlDatabase db, Clock clock) { ... }  // seam
```

**Replace inline `new` with fields.** `new SmsSender().send(...)` inside a method becomes
`this.sms.send(...)` with the field set by the constructor above.

**Pass a clock.** `LocalDate.now()` → `LocalDate.now(clock)`, with `Clock` injected
(`java.time.Clock`; `Clock.fixed(...)` in tests). Same for randomness and ids.

**Extract and override (last resort).** Move `new StripeClient(...)` into a
`protected StripeClient createStripe()` and override it in a test subclass. Remove this seam
once the D step introduces a proper socket.

**Wrap statics and globals.** A static vendor call or a global singleton gets a thin instance
wrapper first, so it can be replaced in tests.

## Fakes that sense

Fake the outside world at the outermost boundary (vendor client, database client), and make
the fakes remember what happened:

```java
class FakeStripeClient extends StripeClient {            // or implements, if it's an interface
  final List<Long> charges = new ArrayList<>();
  FakeStripeClient() { super("test-key"); }
  @Override public void charge(long cents) { charges.add(cents); }
}
```

Because the pins sit at the outer boundary, later steps (new classes, new sockets) don't
disturb them: the locked tests keep asserting "Stripe was charged 9000 cents".

## Keep wiring out of the locked tests

Build the object under test in one small fixture:

```java
final class OrderServiceFixture {           // NOT locked: may change as the wiring changes
  final FakeStripeClient stripe = new FakeStripeClient();
  final FakeSmsSender sms = new FakeSmsSender();
  final InMemoryDatabase db = new InMemoryDatabase();
  final Clock clock;
  OrderServiceFixture(Clock clock) { this.clock = clock; }
  OrderService create() { return new OrderService(stripe, sms, db, clock); }
}
```

The locked test files contain inputs and assertions only. When the D step changes the
constructor, only the fixture changes.

Once a composition root exists (D step), let the fixture **call the production composition
root**, passing fakes only for the outermost clients
(`SnackOverflowApp.orderService(fakeStripe, fakeSms, inMemoryDb, clock)`). The pins then also
exercise the real wiring, and the fixture stops duplicating it.

## Locking

- List the locked files in the step log.
- At the end, check they're unchanged: `git diff --stat <base> -- <locked files>` is empty
  (without git: compare checksums taken at lock time).
- Search for new `@Disabled`, `@Ignore`, `assumeTrue(false)`, `.skip`, `xit` in the test tree.
