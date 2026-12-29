# Step 4: independently verify the feature

Input: an approved spec, its plan, the current implementation, and a review number.
Output: `verification.md` beside the spec.

1. Select the feature using the Feature folder guidance in `.foundry/workflow/1-spec.md`. Use a fresh reviewer context, whether delegated or invoked directly. Read the spec before inspecting code. Read the plan for checks, baseline evidence, and relevant team skills. Identify the candidate using HEAD and enough detail about staged, unstaged, and untracked implementation files to detect changes since review. Treat edits to the review log and report as bookkeeping.
2. Use the plan's pending round. If a supplied round conflicts with it, pause and ask the developer to resolve the discrepancy. For an initial standalone review with no pending round, use round 1. Before replacing an existing report, confirm that its round and candidate have been logged and that the plan has a later pending round. If either is missing, share the existing report and ask the developer to resume the build.
3. Exercise each acceptance criterion and behaviour that must stay the same. Inspect the relevant tests to see whether they would catch a regression. Run the agreed suite and linters. Compare failures with the baseline.
4. Check the diff for regressions, out-of-scope changes, and departures from the applicable team conventions. Apply every explicit criterion as written. For other findings, use realistic project inputs and scenarios. Report speculative edge cases for the developer to consider, rather than sending them into the repair loop. Record findings with a location and evidence where possible.
5. Fill in `.foundry/templates/verification.md`. Record the review number, the candidate reviewed, and an observed `pass`, `fail`, or `not checked` for each criterion. Explain unavailable checks. Report failures and unchecked items first.
6. Write the report only. The builder handles the plan log and repairs.
