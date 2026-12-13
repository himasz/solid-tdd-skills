# Untangle report template

Keep it short and factual. Fill every section; write "none" where it applies.

```markdown
# Untangle: <target>

**Result:** <one or two sentences: what the code looks like now and that behaviour is unchanged>

## Before → after

| Job | Who asks | Before | After | Socket |
|---|---|---|---|---|
| prices + Friday discount | shop owner | OrderService.placeOrder, printReceipt | PriceCalculator | — (pure logic) |
| payment | bank | if/else inside placeOrder | CashOnDelivery, StripeGateway | PaymentGateway |

## Steps

1. Pin: <n> characterization tests (<files>) — green on the original code
2. S: extract PriceCalculator — <n> tests green — <commit, if any>
3. D: PaymentGateway + StripeGateway adapter, injected — green
...

## Locked tests

<files> — unchanged (diff empty), none skipped or disabled.

## New tests

- Unit: <classes tested with fakes>
- Contract: <socket> suite, run against <implementations>

## Behaviour notes

Things that look wrong but were pinned, not fixed:
- <e.g. receipt total ignores the Friday discount (pinned in ReceiptTest)>

## Deliberately not done

- <e.g. no interface for PriceCalculator: pure in-house logic, one implementation>
- <e.g. I skipped: OrderService has a single caller>

## Follow-ups

- <behaviour fixes to do separately, with a test first>
- <further structure ideas, if the pain appears>
```
