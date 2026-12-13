# Symptoms → question → smallest move

Smells are hints that something *may* be wrong, not verdicts. Confirm the pain (a test you
can't write, a change that keeps landing in the same place, a caller that keeps breaking)
before moving anything. Names follow Martin Fowler and Kent Beck's catalogue (*Refactoring*).

## Map

| Symptom | Question it fails | Smallest move |
|---|---|---|
| One unit changes for unrelated reasons (divergent change) | S | Extract class per reason to change |
| One change touches many units (shotgun surgery) | S (split too fine) | Move the scattered pieces together |
| The same rule copied in two places | S | Give the rule one home; callers use it |
| Long method mixing levels (prices, SQL, SMS) | S | Extract method per job, then extract class |
| `new Vendor()` / `new Database()` inside business code | D | Interface in business words + constructor injection |
| Tests need network, keys or a real database | D | Socket + fake; a few real integration tests |
| Interface shaped like a vendor's API | D (leaky socket) | Rename and reshape in business words; adapter translates |
| Growing `switch`/`if` on a type or kind | O | Socket on that axis; one class per case; pick by key at startup |
| Producer edited for every new consumer | O | Publish an event; consumers subscribe |
| `instanceof` / type checks in callers | L | Contract tests; fix or move the odd implementation |
| "Not supported" exceptions, empty methods | L and I | Split the socket by caller |
| One fat interface, clients use slices | I | One interface per kind of caller |
| Fakes must implement many unused methods | I | Split by caller |
| Subclass per combination; deep hierarchies | Composition | Delegate; one socket per axis |
| Subclass doesn't want what it inherits (refused bequest) | L / Composition | Replace inheritance with delegation |
| Interface with one implementation around pure logic (speculative generality) | Over-applied D/O | Inline it |
| Class that only forwards calls (middle man, lazy class) | Over-applied S | Inline it |
| Service that always deploys with another | Over-applied S | Merge, or move the boundary |
| Service reads another service's tables | D at service size | Published contract (API or event) |

## Complexity signals (John Ousterhout, *A Philosophy of Software Design*)

- **Change amplification:** a small change touches many places.
- **Cognitive load:** you must hold many other parts in your head to change this one.
- **Unknown unknowns:** a change breaks something that looked unrelated.

If none of these is present, the design is probably fine, whatever a checklist says.

## Simple design (Kent Beck), in priority order

1. Passes the tests.
2. Reveals intention.
3. No duplication of knowledge.
4. Fewest elements.

Rule 4 is the counterweight to SOLID: don't add a class, interface or service that doesn't pay
for itself.

## Rule of three

Wait for the third occurrence before extracting a shared abstraction. "Duplication is far
cheaper than the wrong abstraction" (Sandi Metz). Exception: copies of the *same business
rule* that must always agree (a price rule in the bill and the receipt) get one home at once.

## Heuristics, not laws

Object calisthenics (one level of indentation, no `else`, wrap primitives, two fields per
class…) are **training exercises** (Jeff Bay). They are useful for spotting smells and for
practice, but applying them as laws to production code creates noise. Value objects are worth
it for domain concepts with rules or units (`Money`, `Email`, `OrderId` when ids get mixed up);
they are not mandatory for every string.
