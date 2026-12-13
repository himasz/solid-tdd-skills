# Stage commit template

Each stage is one commit, and its message is the stage summary. The human reviews the whole
refactor at the end by reading `git log --reverse <start>..HEAD`, so every message must make sense
on its own: plain words, what moved, what was kept on purpose, and how it was checked.

```
refactor(stage <n>, <S|D|O|L|I>): <title from the plan>

What moved: <one or two sentences, by name>
After this stage: <who calls what now>
Kept on purpose: <the must-not-change facts this stage touched, and how they were kept>

Checks: <n> edits, tests and values guard after each, all green; full suite <passed>/<total>;
values guard OK (<n> locked tests unchanged, no new skips); solid-review: plan match OK,
related tests <n>/<n> green, <no Must fix | what was fixed in the stage>.
Removed lines: <none | each line that exists nowhere now, and where it went>
Planned later: <none | what a later stage handles>
Corrections: <none | what went red, the cause, the fix (also in lessons.md)>
```

Keep the subject under about 72 characters. Write "none" rather than leaving a line out, so the
reviewer knows it was checked.

## Filled example

```
refactor(stage 2, S): receipt layout gets its own class

What moved: the body of OrderService.printReceipt moved to ReceiptPrinter.print(order).
After this stage: OrderService.printReceipt calls ReceiptPrinter; ReceiptPrinter calls
PriceCalculator.
Kept on purpose: the receipt still recomputes the total with the day it is printed.
ReceiptPrinter receives PriceCalculator and calls totalFor(order.items()); it does not read
order.totalCents(), which would change reprints made on another day.

Checks: 3 edits (move the body, wire ReceiptPrinter, rename), tests and values guard after each,
all green; full suite 12/12; values guard OK (12 locked tests unchanged, no new skips);
solid-review: plan match OK, related tests green (receipt and reprint tests), no Must fix.
Removed lines: none (7 removed, all moved verbatim)
Planned later: none
Corrections: none
```

A stage with a removed line to account for, from stage 1 of the same run:

```
Removed lines: `for (Item item : request.items()) {` (OrderService) moved to
PriceCalculator.totalFor as `for (Item item : items)`: same loop, the items are now passed in
```
