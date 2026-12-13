# Finding conditions, coverage and proof

## Conditions checklist

Walk the target top to bottom and ask each question. Every "yes" is at least one test in the plan.

| Look for | Ask | Typical tests |
|---|---|---|
| `if` / `else`, `switch`, `when`, ternaries | Is every branch reached by a test? | one test per branch |
| Loops and collections | What happens with 0, 1 and many items? | empty, single, several |
| Guard clauses, early returns | What input takes the early exit? | the rejected input and its message |
| Error handling (`try`, `catch`, `finally`) | What fails, what is caught, what is swallowed, what is cleaned up? | each failure, and what happens after it |
| Missing, null, unknown input | What does an unknown kind or a missing value do today? | null, empty string, unknown key |
| Boundaries and thresholds | Exactly at the limit, one below, one above? | 199, 200, 201 |
| Time and dates | Which day, hour, time zone or month end changes the result? | a Friday and a Monday; 23:59 and 00:00 |
| Randomness and ids | Can the test fix the seed or the id? | fixed seed; first id is 1 |
| Configuration, flags, environment | Which setting changes behaviour? | each setting that matters |
| Outside services | What if the payment is declined, the call times out, the row already exists? | each failure the code handles |
| Side effects | What is written, sent or charged, with which values, in which order? | exact rows, messages, amounts, order |
| Texts others read | Receipts, emails, CSVs, logs someone parses | the whole text, character for character |
| The same rule in two places | Do the copies agree? Does one use different inputs (the print day vs the order day)? | one test per copy, including where they disagree |
| Values recomputed instead of read | Is something calculated again later from changing inputs? | a test where the inputs changed in between |
| Rounding and units | Cents or pounds? Round, floor or truncate? | a value that rounds differently |

## Coverage: which lines run

Coverage says which lines ran, not which results are checked. Use it to find code that **no**
test reaches; then prove the rest with a sabotage.

| Stack | Command (report location) |
|---|---|
| Java, Maven | `mvn org.jacoco:jacoco-maven-plugin:prepare-agent test org.jacoco:jacoco-maven-plugin:report` (`target/site/jacoco/index.html`) |
| Java/Kotlin, Gradle | apply the `jacoco` plugin, then `./gradlew test jacocoTestReport`; Kotlin also has Kover |
| Python | `pytest --cov=<package> --cov-branch --cov-report=term-missing` (pytest-cov) |
| JavaScript/TypeScript | `npx vitest run --coverage`, `npx jest --coverage`, or `npx c8 npm test` |
| C# | `dotnet test --collect:"XPlat Code Coverage"` (coverlet) |
| Go | `go test -coverprofile=cover.out ./... && go tool cover -func=cover.out` |

Use branch coverage where the tool has it: a line with an `if` can run without both outcomes.

## Proof: does a test bite?

A test protects a behaviour only if it fails when that behaviour breaks. Check it by sabotage:
make the smallest wrong change, run, expect red, undo.

| Behaviour | Sabotage |
|---|---|
| A condition | negate it, or replace it with `true` / `false` |
| A boundary | `>=` → `>` |
| A number or rule | `90` → `91`, `* 90 / 100` → `* 91 / 100` |
| A call to the outside | comment it out |
| Order of effects | swap two calls |
| A text | change one character |
| An error | throw a different error, or don't throw |
| A default or fallback | change the default |
| A copied rule | change only one copy |

Always undo with the version control tool (`git checkout -- <file>` or `git stash`), never by
hand, and never commit a sabotage. Mutation tools do this automatically, which is worth it for
critical code: PIT for Java and Kotlin, mutmut for Python, Stryker for JavaScript, TypeScript
and C#.
