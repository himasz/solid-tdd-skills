# Stage catalogue

Every stage is one move. Plan them in this order, and skip a principle when the code has no real
pain for it. The mechanics of each move are in `refactor-in-stages`
(`references/moves.md`).

## Order: S → D → O → L → I, then composition

1. **S first**, because the other principles need somewhere to put things: once each job has its
   own class, it's clear which ones touch the outside world (D), which ones vary (O) and who calls
   what (I).
2. **D next**: put an interface in front of each outside detail, so everything after it can be
   tested with fakes.
3. **O** once the variation sits behind an interface: the `if` on a kind of thing becomes plugs.
4. **L** once an interface has two or more implementations (fakes count): contract tests.
5. **I** last, once you can see which caller uses which methods.

## Stage types

| Principle | Stage | Use when | Typical "must not change" |
|---|---|---|---|
| S | Extract method | one long method does several jobs | nothing reorders |
| S | Extract class | a job has its own asker and its own data | dependencies travel with the code |
| S | One home for a copied rule | the same rule is written in two places | each caller keeps its own inputs (the print day vs the order day) |
| S | Coordinator | after the extractions | effects happen in the same order |
| D | Interface + adapter for one outside detail | business code builds or calls a vendor, a database, the clock | the adapter calls the vendor exactly as before |
| D | Composition root | after the first interface | old public constructors keep working |
| O | Conditional → plugs | an `if`/`switch` on a kind of thing, with a real variation axis | the old default or fallback stays exactly |
| L | Shared contract suite | an interface has 2+ implementations, fakes included | locked tests are not edited; these are new tests |
| I | Split by caller | callers use different slices of one interface | public API signatures |
| + | Inheritance → delegation | inheritance is used for reuse or variation | behaviour of every subclass |

One stage per outside detail and one stage per extracted class. A stage that touches five
classes for three reasons is three stages.

## Changes that look like moves but aren't

These change behaviour. They never go in a refactor stage; they become follow-ups, done later
with `tests-first` and the human's approval.

- **Reading a stored value instead of recomputing it** (or the other way round). A receipt that
  printed `prices.totalFor(items)` and now prints `order.total()` shows a different total on the
  day the inputs differ.
- **Dropping a dependency because it looks unnecessary.** If `ReceiptPrinter` used the price rule,
  removing it from the constructor changes what the receipt can compute.
- **Merging two rules that look alike** but use different inputs.
- **Changing a default or fallback** while turning an `if` into plugs ("unknown method: throw"
  instead of "unknown method: cash").
- **Reordering side effects** (save before charge) or **changing error handling** (catching what
  used to propagate).
- **Changing texts, rounding, units, time zones or the clock** used by a rule.
- **Changing public signatures** that callers outside the target use, unless the human agreed.
