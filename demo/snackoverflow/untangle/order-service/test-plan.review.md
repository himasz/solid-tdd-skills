# Review: test plan for order-service

Reviewed: 2026-12-13, by the agent that wrote the plan (not a fresh helper: none was started)
Verdict: ready for approval (after the changes below)

## Separation
| Stage | One purpose | Finishes alone | Own changes | Order stated | Small | Own proof | Revertible | Reviewable |
|---|---|---|---|---|---|---|---|---|
| 0 clock seam | yes | yes | yes | yes | yes | yes | yes | yes |
| 1 placing orders (2) | yes | yes | yes | yes | yes | yes | yes | yes |
| 2 money rules (4) | yes | yes | yes | yes | yes | yes | yes | yes |
| 3 receipts (2) | yes | yes | yes | yes | yes | yes | yes | yes |
| 4 edges and failures (3) | yes | yes | yes | yes | yes | yes | yes | yes |
| 5 odd behaviour (5) | yes | yes | yes | yes | yes | yes | yes | yes |
| 6 side effects (4) | yes | yes | yes | yes | yes | yes | yes | yes |
| 7 web-layer doors (2) | yes | yes | yes | yes | yes | yes | yes | yes |

Dependency map: 0 → 1, 2, 3, 4, 5, 6, 7 (each test stage needs only the seam and fixture; no
stage needs a later one)

## Findings
| # | Severity | Stage | What | Why it matters | Fix |
|---|---|---|---|---|---|
| 1 | Should fix | 2 | The Friday discount was pinned only for a card order and only on the charge and the returned order. | A refactor that moves the discount into the card path, or recomputes the saved or texted total, would stay green. | Added "the Friday discount applies to cash too, everywhere the total goes" (review). |
| 2 | Should fix | 6 | The courier test said "events after the order", which is not an exact value. | A vague assertion can be written loosely. | Now the full list ["insert", "sms", "update", "update"] and exactly one SMS (review). |
| 3 | Note | 0 | The clients are not replaced: the vendors' `VendorSimulator` is the fake. | It is the outermost boundary and vendor code we may not change, so the refactor can't disturb it. The seam is only the clock. | none |
| 4 | Note | 7 | The door tests use the real clock. | They must not assert anything that depends on the day. | Already written that way (receipt prefix up to "Total: EGP "). |

## Changes made to the plan (marked "(review)" in the plan)
- Stage 2: new test for the Friday discount on cash, row and SMS.
- Stage 6: courier test asserts the exact event list and one SMS.
- Not covered on purpose: `printReceipt` of an empty order.

## Questions for the human
1. In production the discount day uses the server's default time zone. The tests fix Cairo. Is
   the server's zone Cairo? (No change either way; it only tells us whether the midnight test
   matches real life.)
2. The four business questions in the plan (unknown method, reprint, zero total, courier order):
   all pinned as today until decided.

## Lessons applied
- none yet (`lessons.md` doesn't exist)
