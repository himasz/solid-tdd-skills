# D — Dependency inversion: depend on the socket, not the wire

## The idea

Every program has **policy** (what the business decides: how an order is placed) and
**details** (the database, the SMS gateway, the bank's API). Policy changes rarely; details
change often and for outside reasons. If policy depends on details, the most important code
depends on the least stable code.

Invert it: **the stable side owns the socket** (an interface written in the business's
words), and details **plug in** by implementing it. Both depend on the socket; the arrow from
the details now points *up*, toward the business. That flip is the "inversion".

Everyday picture: a lamp and a wall socket. The lamp doesn't know which power plant you use;
you can test it on a battery.

Origins: Robert C. Martin (1996); "program to an interface, not an implementation" (Gang of
Four, 1994); ports and adapters / hexagonal architecture (Alistair Cockburn, 2005).

## The question

> Which side changes least? That side owns the socket. Does my business code import the
> database, the vendor SDK or the framework directly?

## Signs it's missing

- Business code calls `new StripeClient(...)`, `new MySqlDatabase(...)`, `new SmsSender()`.
- Tests need a network, keys and a running database, so there are few or no tests.
- A red test may be the vendor's fault, not ours (the test exercises their code too).
- Changing the database or vendor means editing business code.
- Service A reads service B's tables directly.

## Moves (smallest first)

1. Name the socket in business words, owned by the business side: `PaymentGateway.charge(Money)`,
   `OrderRepository.save(Order)`, `Clock.now()`. Not `StripePaymentIntentWrapper`.
2. Pass implementations in through the constructor (constructor injection). Keep `new` for
   details only at the **composition root** (main, DI configuration, test setup).
3. Write the adapter: `StripeGateway implements PaymentGateway`.
4. Add a fake for tests: `FakeGateway` that remembers what it was charged.
5. At app size, group sockets as **ports** of the business core; adapters for the database,
   HTTP and messaging plug in from outside.

## What it buys

- **Tests:** fakes plug in; no real database or bank; milliseconds; deterministic. The test
  checks only our rules.
- **Swaps:** a new vendor is one new class (MySQL → Postgres, Stripe → a local provider).
- **Later decisions:** start in memory; choose the real database when you know more.
- **Parallel work:** one team builds against the socket while another writes the adapter.
- **Agents:** a socket plus tests is a safe box: "implement `PaymobGateway`; these tests must pass".

## What it costs

- **Indirection:** "go to definition" lands on an interface; you must look at the wiring to
  see which class runs.
- **Sockets for everything:** an interface with one implementation forever, around your own
  pure logic, is noise. Don't put a socket on `PriceCalculator`.
- **Leaky sockets:** an interface shaped like the vendor (`charge(StripePaymentIntent)`) still
  welds you to the vendor, with extra steps. The socket must speak the business's language.
- **Fakes can drift** from the real thing: keep a few slow tests against the real database
  and the vendor's test mode.

## At service size

- ✗ **Welded:** Dispatch reads the Kitchen service's `tickets` table. Kitchen can't change its
  own tables without breaking Dispatch.
- ✓ **Contract:** Kitchen publishes `KitchenStatus.isReady(orderId)` (an HTTP API, a client
  library or an event). Dispatch depends on the contract; Kitchen implements it and can change
  its tables, language and database freely. Only the contract is a promise.
- **Vendors:** put your own interface in front of third-party APIs (anti-corruption layer,
  Eric Evans, 2003) so their model doesn't leak into yours.

## Beyond classes (the same socket everywhere)

| Size | Stable side owns | Plugs in |
|---|---|---|
| Class | `PaymentGateway` | Stripe, fake |
| App (ports and adapters) | the business core's ports | Postgres, REST, Kafka adapters |
| Service | a published contract (`KitchenStatus`) | the Kitchen service |
| Vendor | `PaymentProvider` in your words | Stripe, Paymob adapters |
| Platform | the OS's driver interface | printer drivers |
| AI agents | a protocol such as MCP | GitHub, Slack, your own tools |
| AI models | your own `Summarizer` interface | any model, or a fake in tests |

Test for any design: **can you swap the plug without editing the other side?** If not, it's welded.

## For APIs

Write the contract first (OpenAPI or a schema) and build behind it; clients depend on the
contract, not on your code. Don't let database tables become the API's shape: if the JSON
mirrors your columns, every schema change becomes an API change.

## Example (Java)

```java
// The business owns the socket, in its own words
public interface PaymentGateway { void charge(Money total); }

// Details plug in
final class StripeGateway implements PaymentGateway {
  private final StripeClient stripe;
  StripeGateway(StripeClient stripe) { this.stripe = stripe; }
  public void charge(Money total) { stripe.charge(total.cents()); }
}

// Tests plug in a fake
final class FakeGateway implements PaymentGateway {
  Money charged = Money.ZERO;
  public void charge(Money total) { charged = total; }
}

// Composition root (or Spring @Configuration): the only place that knows the details
var service = new OrderService(new PriceCalculator(), new StripeGateway(stripeClient),
                               new PostgresOrderRepository(dataSource), new SmsNotifier(sms));
```

## Don't

- Don't add interfaces around value objects or pure in-house logic.
- Don't let the interface mirror one vendor's API.
- Don't hide `new` behind a service locator or global registry; pass dependencies in.
