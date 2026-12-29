# Step 3: build and obtain independent verification

Input: approved `spec.md` and `plan.md` for the same feature.
Output: code, tests, and the latest independent `verification.md`.

This workflow governs approval, review and handoff. Use project instructions and team skills for implementation conventions.

## Before editing

- Confirm that both documents are approved. **Pause if either approval is missing.**
- Read the project instructions and the team skills listed in the plan.
- Confirm the feature and target branches from the plan. Work on the feature branch. Use the Feature branch guidance in `.foundry/workflow/1-spec.md` to check any switch or establish missing branch details in an older plan. Pause and ask if the branches cannot be safely established.
- Read the plan's baseline. Refresh relevant checks if the workspace changed or the results no longer apply. Keep existing failures visible.

## Implement and test

1. Work through unticked tasks in order. For new behaviour or fixes, run a test that fails for the expected reason, make the change, and rerun the test and related checks.
2. Run any planned manual check and record its result. Tick each task when its checks pass.
3. Run the agreed suite and linters before review.

### When checks fail

- Diagnose the failure before making a fix. Never delete, skip, or weaken a check just to make it pass. If a check is wrong, correct it against the spec and explain the change.
- **After three distinct fixes for the same failing check, stop.** Report the failure and the fixes you tried. Report baseline failures separately.
- If requirements or the approved approach materially change, follow the plan step's approval rules.

## Review and repair

Independent verification is part of the approved build. Count the initial review and all follow-ups, including standalone reviews in the same build.

### Resume and check the review limit

- On resume, use the latest round recorded in the plan or report. Reuse a report only if it covers the current candidate.
- After reviewing the current candidate, end the loop if the report is clean or no actionable fix remains. Record a disposition for each baseline failure or unavailable check. Never mark an unchecked criterion as passed.
- **After review three, pause before further repairs or reviews.** Report any remaining findings. The developer can explicitly authorise one more repair and review round at a time. Record each extension in the plan.

### Request an independent review

1. Check the review limit before requesting another review. Start an independent agent in a fresh context. Give it the workspace, spec path, next review number (1 for a new build), and `.foundry/workflow/4-verify.md`.
2. The reviewer reads the plan for skills and baseline evidence. Keep builder verdicts out of the handoff.

### If delegation is unavailable

**Pause for standalone verification.** Give the developer the feature path, review number, and standalone verify command for a fresh session. Resume after that session produces a report for the current implementation. The developer can also invoke standalone verification directly.

### Repair findings

1. Check the review limit before making repairs. Add a repair task to the plan for each in-scope actionable finding.
2. Fix the findings test-first where applicable. Preserve the round and repair outcome in the plan before the report is replaced.
3. Request a fresh review of the repaired candidate.

## Handoff

Lead with failures and unchecked items, then summarise the result and evidence. Proceed to publication once independent verification is complete and actionable findings are resolved.

### Get authorisation

- Present the proposed logical commits, target branch, and verification results.
- Keep the feature's `specs/` files in the local workspace. Check that they are absent from the proposed commits and pull request diff, including any changes staged or committed earlier. If they are already part of the branch diff, flag this and resolve it under the project's Git rules before publication.
- **Ask once for explicit authorisation to commit, push, and open a pull request.** Wait for that authorisation before taking any of those actions.

### Publish

1. Use the project's tooling and conventions to commit, push the feature branch, and open a pull request against the target branch.
2. Summarise changes, checks, and disclosed limitations in the pull request body. Include the approved `spec.md`, approved `plan.md`, and latest independent `verification.md` for the current candidate under separate Markdown headings. Point links between those documents to the corresponding sections in the body.
3. Share the pull request link and stop for review. If publication is blocked, report which steps succeeded, what remains, and the prepared pull request title and body.
