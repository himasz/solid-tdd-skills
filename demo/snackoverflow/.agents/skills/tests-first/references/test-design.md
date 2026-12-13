# Test design notes

## A test list

Example request: "Delivery fee: orders under 200 pay 20; 200 or more ship free; between
midnight and 6:00 Cairo time, add 10."

```
[ ] 150 at noon            → 20
[ ] 200 at noon            → 0     (exactly 200 is free: confirmed with the product owner)
[ ] 250 at noon            → 0
[ ] 150 at 00:30 Cairo     → 30
[ ] 250 at 00:30 Cairo     → 10
[ ] 150 at 23:59 Cairo     → 20    (night starts at midnight Cairo time, not server UTC)
[ ] empty cart             → rejected
```

Questions surface while writing the list ("exactly 200?", "which midnight?"). Ask them then,
not after a customer finds out.

## Naming

Name by behaviour with a concrete example, in domain words:
`orders_of_exactly_200_ship_free`, `night_orders_pay_10_extra`. Not `testCalculate2` or
`should_set_flag`. One example per test makes failures easy to read.

## Arrange–act–assert

```java
@Test void orders_of_exactly_200_ship_free() {
  var fees = new DeliveryFees(clockAt("2026-12-14T12:00:00+02:00"));   // arrange
  Money fee = fees.feeFor(Money.of(200));                              // act
  assertEquals(Money.ZERO, fee);                                       // assert
}
```

If a test is hard to arrange, write the assert first, then the act, then the arrange.

## Fake it, then triangulate

First example: return a constant. The second example (different input, different output) makes
the constant impossible, which forces the real rule. Prefer simple transformations (constant →
variable → condition → collection) before clever ones.

## Test doubles

| Double | What it does | Use for |
|---|---|---|
| Dummy | Fills a parameter, never used | Required arguments |
| Stub | Returns canned answers | Inputs from the outside (rates, the clock) |
| Fake | A working light implementation (in-memory repository) | Most sockets |
| Spy | Records calls for later asserts | Outputs to the outside (SMS sent, amount charged) |
| Mock | Pre-programmed expectations, verified | Interaction protocols at a boundary, sparingly |

Prefer fakes and spies at your own sockets. Don't mock what you don't own (vendor SDKs): put
your own socket in front and fake that.

## Test levels

- **Many unit tests** on business rules, with fakes. Milliseconds each.
- **Some integration tests** for adapters against the real thing (a real Postgres via
  Testcontainers, the payment vendor's test mode).
- **Few end-to-end tests** for the critical paths only.
- **Contract tests** at sockets (one suite, every implementation) and between services
  (consumer-driven contracts, e.g. Pact).

## Determinism

Inject the clock (`java.time.Clock`), randomness and id generation. No `sleep`; wait on
conditions. Each test builds its own data; no order dependence between tests.

## Shared contract suite (JUnit 5)

```java
abstract class OrderRepositoryContract {
  protected abstract OrderRepository repository();

  @Test void a_saved_order_can_be_found_again() {
    Order saved = repository().save(OrderFixtures.twoItems());
    assertEquals(saved, repository().find(saved.id()).orElseThrow());
  }
  @Test void an_unknown_id_is_not_found() {
    assertTrue(repository().find(OrderId.of(999)).isEmpty());
  }
}
class InMemoryOrderRepositoryTest extends OrderRepositoryContract { ... }
class PostgresOrderRepositoryTest extends OrderRepositoryContract { ... }  // Testcontainers
```
