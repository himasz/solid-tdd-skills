# Checks for a refactor plan

Use with the separation check in `SKILL.md`. Each "no" is a finding.

## Safe to start

- Is there an approved test plan and a values lock, and does
  `python3 untangle/<target>/values_guard.py check --lock untangle/<target>/values.lock` pass?
- Is the suite green at the plan's starting commit?

## Moves, not changes

- Is every stage one move from the stage catalogue (extract, one home for a rule, interface and
  adapter, conditional to plugs, contract tests, split by caller, delegation)?
- **Does any stage change what the code computes?** Look for words that hide behaviour changes:
  *simplify, fix, clean up, improve, handle, validate, optimise, use the stored, remove unused,
  default to, fail fast, rename the field*. Each one is a *Must fix* until the stage says plainly
  that behaviour stays the same and why. Behaviour changes go to follow-ups, test-first.
- **Do dependencies travel with the code?** When a stage extracts a class, does it say what the
  class receives (the price rule, the clock), rather than switching to a stored value?
- When a stage turns an `if` into plugs, does it keep today's fallback exactly?
- Are public signatures that callers outside the target use kept, unless the human agreed?

## Guarded

- Does the *Must not change* list contain every tempting behaviour from the test plan, each with
  the locked test that pins it?
- Does every odd behaviour have a decision in the test plan? Is every *keep* and *fix after* under
  *Must not change*, every *fix after* also in the follow-ups, and every *fix now* already done
  with its new value locked?
- Does every stage name the locked tests that would go red if it changed behaviour, and do those
  tests exist in the lock (`values_guard.py show --lock ...`)?
- Does every stage list the checks: tests after every change, the values guard, removed lines
  accounted for, `solid-review`?
- Do new tests only cover new parts (unit tests, contract tests)? No stage edits a locked test.

## Order and size

- Is the order S → D → O → L → I, then composition, with skipped principles explained?
- Does each D stage handle one outside detail?
- Does an O stage come after the interface it needs exists (from a D stage)?
- Does an L stage come once the interface has two or more implementations (fakes count)?
- Is each stage one move, a diff a human can review in about five minutes?

## Design sense (with solid-design)

- Are interfaces named in business words and owned by the business side?
- Is there no interface around pure in-house logic with one implementation and no test need?
- Is anything abstracted before it repeats or varies for real?

## Complete

- Is every job from the job map handled by a stage, or skipped with a reason?
- Are "Not doing" and "Follow-ups" filled in, with each follow-up marked "test-first" and
  whether it would change a locked value?

## Plain words

- Could the human read each stage and say what will move where, and what must not change, without
  opening the code?
