# Step 4: independently verify the feature

Input: an approved spec, its plan, the current implementation, and a review number.
Output: `verification.md` beside the spec.

1. Select the feature using the Feature folder guidance in `.foundry/workflow/1-spec.md`. Use a fresh reviewer context, whether delegated or invoked directly. Read the spec before inspecting code. Read the plan for checks, baseline evidence, and relevant team skills. Run the candidate command below before exercising the implementation.
2. Use the plan's pending round. If a supplied round conflicts with it, pause and ask the developer to resolve the discrepancy. For an initial standalone review with no pending round, use round 1. Before replacing an existing report, confirm that its round and candidate have been logged and that the plan has a later pending round. If either is missing, share the existing report and ask the developer to resume the build.
3. Exercise each acceptance criterion and behaviour that must stay the same. Inspect the relevant tests to see whether they would catch a regression. Run the agreed suite and linters. Compare failures with the baseline.
4. Check the diff for regressions, out-of-scope changes, and departures from the applicable team conventions. Apply every explicit criterion as written. For other findings, use realistic project inputs and scenarios. Report speculative edge cases for the developer to consider, rather than sending them into the repair loop. Record findings with a location and evidence where possible.
5. Run the candidate command again. If the value changed during verification, report the change and pause the round. Otherwise, fill in `.foundry/templates/verification.md`. Copy the candidate output exactly and record the review number and an observed `pass`, `fail`, or `not checked` for each criterion. Explain unavailable checks. Report failures and unchecked items first.
6. Write the report only. The builder handles the plan log and repairs.

## Candidate command

From the project root, run `python .foundry/candidate.py "<feature-folder>"` with Python 3.11 or later. Use the Python command available in the project. The output contains the HEAD commit and a hash of the staged and unstaged diffs and non-ignored untracked files. The command excludes this feature's `plan.md` and `verification.md` so that recording review evidence leaves the candidate stable. If the command fails, report the error and pause.

On a pending round, compare the output with the candidate already recorded in the plan, if any. If the values differ, tell the builder to refresh the pending row before continuing.
