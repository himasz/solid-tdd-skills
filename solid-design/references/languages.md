# Language and framework notes

Use the project's idioms. The principles are the same; the mechanics differ.

## Java

- **Sockets:** `interface`. Use `record` for values (`Money`, `OrderId`).
- **Injection:** constructor parameters, fields `final`. One composition root (`main`,
  or a Spring `@Configuration`).
- **Spring:** constructor injection (no field `@Autowired`); several implementations of one
  socket → inject `Map<String, PaymentGateway>` or use `@Qualifier`; profiles for test vs
  real adapters. Keep Spring annotations out of the business core where practical.
- **Closed sets:** a `sealed` interface plus pattern matching is the deliberate opposite of O:
  a fixed set the compiler checks exhaustively. Use it when the set is meant to be fixed.
- **Tests:** JUnit 5; shared contract suites as an abstract test class or `@TestFactory`;
  Testcontainers for the few real database tests.

## Kotlin

- `interface` or `fun interface` for one-method sockets; `data class` / `value class` for values.
- Constructor injection is the default style; `object` singletons hide dependencies, avoid
  them for anything with I/O.
- `sealed interface` + `when` for closed sets (same note as Java).

## TypeScript / NestJS

- TypeScript interfaces disappear at runtime, so DI needs a **token**:
  `export const PAYMENT_GATEWAY = Symbol('PaymentGateway')`, provide it with `useClass`, inject
  with `@Inject(PAYMENT_GATEWAY)`.
- Structural typing means any object with the right shape fits: contract tests matter even
  more (L), because the compiler accepts shapes, not promises.
- Keep framework decorators in adapters and controllers; business classes stay plain.

## Python

- Sockets: `typing.Protocol` (structural) or `abc.ABC` (nominal). Values: `@dataclass(frozen=True)`.
- Pass dependencies into `__init__`; build them in one place (`main`, an app factory).
- pytest fixtures make fakes easy; parametrize one contract test over every implementation.
- Avoid module-level clients (`client = Stripe(...)` at import time): they weld the module to
  the detail and make tests patch globals.

## Go

- Interfaces are satisfied implicitly, so **define small interfaces where they are used**
  (consumer side). That is D and I by default: "accept interfaces, return structs".
