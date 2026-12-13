# Sabotage checks: proving a test bites

A test protects a behaviour only if it fails when that behaviour breaks. Line coverage can't tell
you that: a line can run in a test that never looks at its result. So break the code on purpose,
watch the test fail, and undo.

## How

1. Pick the line that produces the behaviour the test is about.
2. Make the smallest wrong change (table below).
3. Run the test, or the whole suite if it's fast. **This** test must fail, for the expected reason.
4. Undo with version control: `git checkout -- <file>` (or `git stash` / `git stash drop`).
   Never undo by hand, never commit a sabotage.
5. Note the result in the review: "sabotage: 90 → 91, test fails as expected".

If the test stays green, it's too weak. Common causes: the assertion checks something else
(`assertNotNull` instead of the value), the fake doesn't record the call, or the test never
reaches the branch. Fix the test, not the code.

## Sabotage menu

| Behaviour | Sabotage |
|---|---|
| A condition | negate it, or hard-code `true` / `false` |
| A boundary | `>=` → `>`, `<` → `<=` |
| A rule or number | `90` → `91`; `* 90 / 100` → `* 91 / 100` |
| A call to the outside (charge, save, send) | comment it out |
| The order of effects | swap two calls |
| A text someone reads | change one character |
| An error path | throw a different error, or remove the throw |
| A default or fallback | change the default |
| A copied rule | change only one of the copies |
| A value recomputed later | make the later code read the stored value instead |

The last row matters most before a refactor: "read the stored value instead" is exactly the
tidy-up an agent may try later, and the test that pins it must catch it now.

## Mutation tools

They make many small sabotages automatically and report the ones no test notices. Slow on big
code, so point them at the target only:

| Stack | Tool |
|---|---|
| Java, Kotlin | PIT (`pitest-maven`, `gradle-pitest-plugin`), with `targetClasses` set to the target |
| Python | mutmut |
| JavaScript, TypeScript | Stryker |
| C# | Stryker.NET |
