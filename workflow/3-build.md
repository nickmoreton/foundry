# Step 3: build it

Input: an approved `spec.md` and `plan.md`.
Output: working code and tests, with every task in the plan ticked.

1. Check that both files have the `Status` `approved`. If either doesn't, stop and tell the user.
2. Run the project's existing tests before changing anything, and tell the user about any that already fail.
3. Work through the unticked tasks in order, using test-driven development (TDD). For each behaviour in the task:
   - **Red:** write one test for it and run it. Check that it fails because the behaviour is missing, and not because of a typo or a broken setup. If it passes straight away, find out why before going on.
   - **Green:** write the least code that makes the test pass, then run it with the related tests. If anything fails, follow "When a check fails" below.
   - **Refactor:** tidy the code without changing what it does, and run the tests again.

   When the task's tests and any manual checks in the plan pass, tick it in `plan.md`. Don't start the next task until then.

   Skip the test only where the plan gives a manual check instead. Do that check before you tick the task.
4. Build what the spec asks for and nothing more. If you notice something else worth doing, tell the user at the end.
5. If the plan turns out to be wrong, update it and tell the user what changed. If the spec is wrong, stop and follow "Changing the spec" in `.foundry/workflow/2-plan.md`.
6. Run the full test suite and the project's linters. If anything fails, follow "When a check fails" until they pass.
7. Tell the user what you built, the test results, and anything you left unfinished.

## When a check fails

This covers tests, linters and manual checks.

1. Read the whole error and work out the cause before changing anything.
2. Fix the cause, then run the failing check again.
3. When it passes, run the related tests again in case the fix broke something else.
4. Repeat until everything passes, then carry on.

Never get a check to pass by deleting, skipping or weakening it, or by writing code that only satisfies the test's own values. If the test itself is wrong, correct it to match the spec and tell the user.

If the same check still fails after three different fixes, stop. Tell the user what fails, what you tried and what you think the cause is, and leave the task unticked.

Failures you found in step 2, before you changed anything, don't count. Leave them alone unless the plan covers them, and don't add to them.

## Commits

Don't commit or push unless the user or the project's instructions say to.
