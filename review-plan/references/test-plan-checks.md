# Checks for a test plan

Use with the separation check in `SKILL.md`. Each "no" is a finding.

## Complete

- Is every public entry point of the target in the plan?
- Is every behaviour from the plan's inventory either tested by a stage or listed under
  "Not covered on purpose", with a reason?
- Is every condition there: each branch, 0 / 1 / many items, boundaries, missing and unknown
  input, time and dates, failures of outside services, error paths?
- Are the side effects pinned with their exact values: data written, amounts charged, messages
  sent, texts produced, and the order of effects where someone relies on it?
- **Is every tempting behaviour pinned by its own named test?** Values recomputed instead of read,
  rules copied in two places (including where the copies disagree), silent fallbacks, swallowed
  errors. These are the tests that catch a refactor that quietly changes results. Missing one is
  a *Must fix*.
- Are questions for the business listed, each with today's answer?

## Exact and checkable

- Does every test line say the input and the expected result with real values ("Stripe is charged
  6500 EGP"), not "works correctly" or "returns the right total"?
- Are expected values written out, never computed with production code or read from production
  constants?
- Does every stage say when it is done (all pass on today's code, each fails under its sabotage)?

## Reachable and stable

- If the code builds its own clients or reads the real clock, is there a seam stage first, with
  no behaviour change and nothing else in it?
- Are fakes planned at the outermost boundary (the vendor client, the database client), so later
  refactoring doesn't disturb the tests?
- Is construction kept in one fixture, out of the tests?
- Is everything deterministic: fixed clock and zone, seeded randomness, fixed ids, no network?

## Separate stages, test plan flavour

- Does each stage cover one area (placing orders, money rules, failures, odd behaviour, side
  effects), not a mix?
- Is the seam stage only the seam: no tests mixed in, no other production change?
- Are the odd behaviours in their own stage, so the human can look at them together?
- Can each stage's tests be written and committed without the next stage's fixtures or fakes?
  If a stage needs a fake that a later stage introduces, move the fake earlier.
- Are there 8 tests or fewer per stage?

## Plain words

- Could someone outside the team read each line and know what is tested?
- Are technical words (seam, fake, fixture) explained the first time?
