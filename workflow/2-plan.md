# Step 2: write the plan

Input: an approved `spec.md`.
Output: `plan.md` in the same folder, approved by the user.

1. Check that the spec's `Status` is `approved`. If it isn't, stop and ask the user to approve it.
2. Read the code the feature will touch. Follow the patterns, tools and libraries the project already uses.
3. Fill in `.foundry/templates/plan.md` and save it beside the spec as `plan.md`.
   - Split the work into tasks that can each be built and tested separately, in the order they should be done.
   - List the acceptance criteria each task covers. Every criterion needs at least one task.
   - Say how each criterion will be checked. Use an automated test unless there's a good reason not to, and give that reason beside the manual check.
   - Say which command runs the tests. If the project has no test setup, make that the first task.
4. If planning shows that the spec is wrong or incomplete, stop and tell the user. Follow "Changing the spec" below.
5. Show the user the approach, the task list and any risks, and ask them to approve the plan or change it.
6. When the user approves it, change `Status` to `approved` and add today's date. Never approve a plan yourself.

Stop here. Don't write code in this step.

## Changing the spec

This applies in every later step too. Propose the exact change to the user. If they agree, edit `spec.md`, add a line to its "Changes" section, and update any part of the plan the change affects. Never change a criterion to match code that has already been written unless the user agrees.
