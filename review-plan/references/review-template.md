# Review file template

Write it to `untangle/<target>/<plan>.review.md` (for example `refactor-plan.review.md`). Fill every
section; write "none" where it applies.

```markdown
# Review: <test plan | refactor plan> for <target>

Reviewed: <date>, by <reviewer, and whether it was a fresh helper>
Verdict: ready for approval | needs another round

## Separation
| Stage | One purpose | Finishes alone | Own changes | Order stated | Small | Own proof | Revertible | Reviewable |
|---|---|---|---|---|---|---|---|---|
| 1 | yes | yes | yes | yes | yes | yes | yes | yes |

Dependency map: <1 → 2 → 3 → 5; 4 needs 1; ...>

## Findings
| # | Severity | Stage | What | Why it matters | Fix |
|---|---|---|---|---|---|

## Changes made to the plan (marked "(review)" in the plan)
- <change>

## Questions for the human
1. <question>

## Lessons applied
- <entries from lessons.md that this review checked for>
```

## Example: reviewing a refactor plan

```markdown
# Review: refactor plan for order-service

Reviewed: 2026-12-15, by a fresh helper with only the plan, the code and the lock
Verdict: ready for approval (after the changes below)

## Separation
| Stage | One purpose | Finishes alone | Own changes | Order stated | Small | Own proof | Revertible | Reviewable |
|---|---|---|---|---|---|---|---|---|
| 1 PriceCalculator | yes | yes | yes | yes | yes | yes | yes | yes |
| 2 ReceiptPrinter (draft: "receipt class and read the stored total") | no → fixed | yes | yes | yes | yes | yes | yes | yes |
| 6 interfaces for payment, storage and SMS (draft) | no → split into 6, 7, 8 | yes | no → fixed | yes | no → fixed | yes | yes | yes |

Dependency map: 1 → 2; 3 → 6 → 9; 4 → 7; 5 → 8; 7, 8, 9 → 10; 5 → 11 (no stage needs a later one)

## Findings
| # | Severity | Stage | What | Why it matters | Fix |
|---|---|---|---|---|---|
| 1 | Must fix | 2 | The draft said "receipt class and read the stored total". Reading the stored total changes reprints made on another day. | Behaviour change inside a refactor; the reprint test would go red. | Removed from the stage (review); added to follow-ups as question 2. Stage 2 now says ReceiptPrinter keeps PriceCalculator. |
| 2 | Should fix | 6 | One stage put three interfaces in place. | Three reasons in one diff; hard to review, hard to revert one. | Split into stages 6, 7, 8 (review). |
| 3 | Should fix | 9 | Didn't say what happens to unknown methods. | The fallback to cash is pinned; a "fail loudly" version would break it. | Added "unknown or missing → cash, explicitly" (review). |

## Changes made to the plan (marked "(review)" in the plan)
- Stage 2: removed "read the stored total"; added the must-not-change line.
- Stage 6 split into 6 (payment), 7 (storage), 8 (notifications).
- Stage 9: fallback line added.

## Questions for the human
1. Should reprinted receipts show what was paid? (a follow-up, test-first; it changes a locked value)

## Lessons applied
- none yet
```
