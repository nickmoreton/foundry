# Step 4: verify it

Input: an approved `spec.md` and the finished code.
Output: `verification.md` in the same folder.

Run this step in a new session if you can. An agent that has just written the code tends to trust it.

1. Read `spec.md` first, then the code. Don't rely on the ticks in `plan.md` as evidence.
2. Check each acceptance criterion by running something: an automated test, a command or the app itself. For an automated test, read it and check that it would fail if the criterion weren't met.
3. Run the full test suite and the project's linters.
4. Look for behaviour that the spec doesn't ask for, and for anything listed under "Out of scope" that was built anyway.
5. Fill in `.foundry/templates/verification.md` and save it beside the spec. Give each criterion one result:
   - `pass`: you ran a check and saw it work
   - `fail`: you ran a check and it didn't work
   - `not checked`: you couldn't run a check, with the reason
6. Show the user the results, with failures and unchecked criteria first.

Don't fix anything in this step. If something failed, the user can go back to step 3. Add a task to `plan.md` for each fix, then verify again.
