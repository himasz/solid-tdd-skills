# Stage summary template

Post this at every review gate. Plain words; the human should understand the stage without
opening the diff, and know exactly where to look if they do.

```markdown
## Stage <n> (<S|D|O|L|I>): <title>    commit <id>

**What moved:** <one or two sentences, by name>
**After this stage:** <who calls what now>
**Kept on purpose:** <the must-not-change facts this stage touched, and how they were kept>

**Checks**
- Tests after every change: <n> edits, <n> runs, all green (or: see Corrections)
- Full suite before the commit: <passed>/<total> green
- Values guard: OK, <n> locked tests unchanged, no new skips
- Removed lines: <k> lines exist nowhere now, all accounted for (table below)
- solid-review: plan match <OK: this stage only | what was off plan, and the fix>; <no Must fix |
  findings fixed in the stage>; planned later: <list or none>; follow-ups: <list or none>

| Removed line | Where it went |
|---|---|
| `for (Item item : request.items()) {` (OrderService) | moved to PriceCalculator.totalFor as `for (Item item : items)`: same loop, the items are now passed in |

**Corrections:** <none | what went red, the cause, the fix; the line added to lessons.md>
**Surprises:** <none | what, and what you did>
**Diff:** <files changed, lines added and removed>

Approve, ask for changes, or undo?
```

## Filled example

```markdown
## Stage 2 (S): receipt layout gets its own class    commit 4bd04c3

**What moved:** the body of OrderService.printReceipt moved to ReceiptPrinter.print(order).
**After this stage:** OrderService.printReceipt calls ReceiptPrinter; ReceiptPrinter calls PriceCalculator.
**Kept on purpose:** the receipt still recomputes the total with the day it is printed:
ReceiptPrinter receives PriceCalculator and calls totalFor(order.items()). It does not read
order.totalCents(), which would change reprints on a different day.

**Checks**
- Tests after every change: 3 edits (move the body, wire ReceiptPrinter, rename), 3 runs, all green
- Full suite before the commit: 12/12 green
- Values guard: OK, 12 locked tests unchanged, no new skips
- Removed lines: 7 removed, all still exist somewhere (moved verbatim); nothing to account for
- solid-review: plan match OK (stage 2 only); no Must fix; planned later: none; follow-ups: none

**Corrections:** none
**Surprises:** none
**Diff:** 2 files, +22 −8

Approve, ask for changes, or undo?
```
