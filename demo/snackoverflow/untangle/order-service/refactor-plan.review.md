# Review: refactor plan for order-service

Reviewed: 2026-12-13, by the agent that wrote the plan (not a fresh helper: none was started)
Verdict: ready for approval (after the changes below)

Safe to start: test plan approved; lock at 25 tests; guard OK; suite green (25/25) at 5e3142e.

## Separation
| Stage | One purpose | Finishes alone | Own changes | Order stated | Small | Own proof | Revertible | Reviewable |
|---|---|---|---|---|---|---|---|---|
| 1 S PriceCalculator | yes | yes | yes | yes | yes | yes | yes | yes |
| 2 S ReceiptPrinter | yes | yes | yes | yes | yes | yes | yes | yes |
| 3 S Payments | yes | yes | yes | yes | yes | yes | yes | yes |
| 4 S OrderStore | yes | yes | yes | yes | yes | yes | yes | yes |
| 5 S CustomerMessages | yes | yes | yes | yes | yes | yes | yes | yes |
| 6 D composition root | yes | yes | yes | yes | yes | yes | yes | yes |
| 7 D PaymentGateway | yes | yes | yes | yes | yes | yes | yes | yes |
| 8 D OrderRepository | yes | yes | yes | yes | yes | yes | yes | yes |
| 9 D Notifier | yes | yes | yes | yes | yes | yes | yes | yes |
| 10 O payment plugs | yes | yes | yes | yes | yes | yes | yes | yes |
| 11 L gateway contract | yes | yes | yes | yes | yes | yes | yes | yes |

Dependency map: 1 → 2; 3 → 7 → 10 → 11; 4 → 8; 5 → 9; 6 → 7, 8, 9 (no stage needs a later one)

## Findings
| # | Severity | Stage | What | Why it matters | Fix |
|---|---|---|---|---|---|
| 1 | Should fix | 3 | "everything else is cash" read as if unknown names became cash again inside Payments. | That would be the old, now fixed, fallback; an implementer could reintroduce it. | Reworded: only cash and null reach Payments, unknown names are rejected earlier (review). |
| 2 | Note | 6 | Removes OrderService's public no-arg constructor. | A public signature; allowed because AGENTS.md lists only CustomerApi, CourierApi, OrderRequest and Item, and only those two API classes call it. | Reason written into the stage (review). |
| 3 | Note | 10 | The unknown-method check moves into Payments.forName. | Words like "validate" hide behaviour changes; here the stage keeps the same place in placeOrder (before pricing), the same message and the null → cash rule, each pinned. | none |
| 4 | Note | all | No new unit tests for extracted classes. | Every path is pinned by locked tests at the vendor boundary; the plan says so under Not doing. | none |

## Changes made to the plan (marked "(review)" in the plan)
- Stage 3: Must-not-change line on what reaches Payments.
- Stage 6: why removing OrderService() is allowed.

## Questions for the human
1. I is skipped (no PlaceOrder / DeliverOrder interfaces): agree?
2. The Stripe key: real (follow-up hotfix) or a demo placeholder?

## Lessons applied
- `mvn -q clean test` for every run (stale classes in target/).
