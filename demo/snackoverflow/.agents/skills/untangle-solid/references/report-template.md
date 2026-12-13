# Untangle report template

Write it to `untangle/<target>/report.md`. Keep it short and factual; fill every section and
write "none" where it applies.

```markdown
# Untangle report: <target>

**Result:** <one or two sentences: what the code looks like now, and that behaviour is unchanged>

## Before → after
| Job | Who asks | Before | After | Interface |
|---|---|---|---|---|
| prices, Friday discount | shop owner | copied in placeOrder and printReceipt | PriceCalculator | none (pure logic) |
| payment | bank | if/else inside placeOrder | CashOnDelivery, StripeGateway | PaymentGateway |

## The journey
| Step | Output | Approved |
|---|---|---|
| Test plan | test-plan.md: <n> stages, <m> tests | <name, date> |
| Test plan review | test-plan.review.md: <k> findings, all resolved | |
| Tests | <m> tests in <files>, each proven by a sabotage | each stage by <name> |
| Lock | values.lock: <m> tests, <v> values | <name, date> |
| Refactor plan | refactor-plan.md: <n> stages | <name, date> |
| Refactor plan review | refactor-plan.review.md: <k> findings, all resolved | |
| Refactor | <n> stage commits, each message explains its stage | all stages, at the end, by <name> |

## Stages
| # | Principle | What moved | Commit |
|---|---|---|---|

## Safety net
- Locked tests: <files>. Values guard: OK, <m> locked tests unchanged, no new skips.
- Full suite: <N> green (<m> locked, <x> new).
- Tests ran after every change in every stage.

## New tests
- Unit: <classes tested with fakes>
- Contract: <interface> suite, run against <implementations>

## Decisions on odd behaviours
| Behaviour | Decision | Done |
|---|---|---|
| <e.g. reprints use the print day's price> | <keep, fix now, fix after> | <commit, follow-up, or pinned> |

## Behaviour notes (pinned, not fixed)
- <e.g. a reprinted receipt uses the print day's price (pinned by ...)>

## Lessons recorded
- <the lines from lessons.md, or "none">

## Deliberately not done
- <e.g. no interface for PriceCalculator: pure in-house logic, one implementation>

## Follow-ups (each one test-first)
- <behaviour fixes and questions; say which would change a locked value>
```
