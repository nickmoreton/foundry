# Step 3: build and obtain independent verification

Input: approved `spec.md` and `plan.md` for the same feature.
Output: code, tests, and the latest independent `verification.md`.

This workflow governs approval, review and handoff. Use project instructions and team skills for implementation conventions.

## Before editing

- Select the feature using the Feature folder guidance in `.foundry/workflow/1-spec.md`.
- From the project root, run `.foundry/check_approvals.py` with Python, passing the selected feature folder as its argument. **Proceed only if the command exits successfully.** If it fails or cannot run, report the problem and pause. Missing approvals require explicit developer approval before the build can resume.
- Read the project instructions and the team skills listed in the plan.
- Confirm the feature and target branches from the plan. Work on the feature branch. Use the Feature branch guidance in `.foundry/workflow/1-spec.md` to check any switch or establish missing branch details in an older plan. Pause and ask if the branches cannot be safely established.
- Read the plan's baseline. Refresh relevant checks if the workspace changed or the results no longer apply. Keep existing failures visible.

## Implement and test

1. Work through unticked implementation tasks in order. For new behaviour or fixes, run a test that fails for the expected reason, make the change, and rerun the test and related checks. Take up review repairs under **Review and repair** after checking the review limit.
2. Run any planned manual check and record its result. Tick each task when its checks pass.
3. Run the agreed suite and linters before review.

### When checks fail

- Diagnose the failure before making a fix. Never delete, skip, or weaken a check just to make it pass. If a check is wrong, correct it against the spec and explain the change.
- **After three distinct fixes for the same failing check, stop.** Report the failure and the fixes you tried. Report baseline failures separately.
- If requirements or the approved approach materially change, follow the plan step's approval rules.

## Review and repair

Independent verification is part of the approved build. Track delegated and standalone reviews in the same **Review and repairs** table in the plan.

### Resume a review

1. Read the table and `verification.md` before continuing review or repair work. If an older plan has no table, add one from the template, transfer any recorded rounds and approvals, and keep the original notes.
2. Log any newer report under its recorded round and candidate, even if the candidate has changed. Count each completed round once. If the records disagree or the next round is unclear, ask the developer before proceeding.
3. Run the candidate command from the verify step and compare its output with the report's **Candidate**. Use the report for the current candidate only when the values match exactly. End the review loop if that report has no actionable findings. Record a disposition for each baseline failure or unavailable check. Never mark an unchecked criterion as passed.
4. Resume an existing pending round. Otherwise, choose the round after the last completed one, or round 1 for the first review.

### Check the review limit

- For rounds 1 to 3, add a row if needed, set **Result** to `pending`, and use a dash in **Extension authorised**.
- **Beyond round 3, pause unless the next round has explicit authorisation.** Report outstanding findings. The developer can authorise one more repair and review round at a time. Fill in the pending row's **Extension authorised** cell before starting repairs or requesting review.

### Repair findings

1. Add a repair task in the plan for each in-scope actionable finding and resume any unfinished repair tasks.
2. Apply fixes test-first where applicable. Record repair outcomes against the round that raised the findings.

### Request an independent review

1. Run the candidate command in `.foundry/workflow/4-verify.md` and copy its output into the pending row.
2. Start an independent agent in a fresh context. Give it the workspace, spec path, pending round number, and the verify step. The reviewer reads the pending candidate, skills, and baseline evidence from the plan. Keep builder verdicts out of the handoff.

### If delegation is unavailable

**Pause for standalone verification.** Give the developer the feature path, pending round number, and standalone verify command for a fresh session. Resume the same pending round when the report arrives.

### Record the report

Update the round's row with the reported candidate, result summary, and findings before the report can be replaced. Return to **Resume a review** to decide whether another round is needed.

## Handoff

Lead with failures and unchecked items, then summarise the result and evidence. Proceed to publication once independent verification is complete and actionable findings are resolved.

### Get authorisation

- Present the proposed logical commits, target branch, and verification results.
- Keep the feature's `specs/` files in the local workspace. Check that they are absent from the proposed commits and pull request diff, including any changes staged or committed earlier. If they are already part of the branch diff, flag this and resolve it under the project's Git rules before publication.
- **Ask once for explicit authorisation to commit, push, and open a pull request.** Wait for that authorisation before taking any of those actions.

### Publish

1. Re-run the candidate command after authorisation and before committing. If it differs from the reviewed candidate, return to **Review and repair**. Otherwise, use the project's tooling and conventions to commit, push the feature branch, and open a pull request against the target branch.
2. Summarise changes, checks, and disclosed limitations in the pull request body. Include the approved `spec.md`, approved `plan.md`, and latest independent `verification.md` for the current candidate under separate Markdown headings. Point links between those documents to the corresponding sections in the body.
3. Share the pull request link and stop for review. If publication is blocked, report which steps succeeded, what remains, and the prepared pull request title and body.
