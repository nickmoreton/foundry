# Step 3: build and obtain independent verification

Input: approved `spec.md` and `plan.md` for the same feature.
Output: code, tests, and the latest independent `verification.md`.

## Build

1. Before application edits, confirm both documents are approved. Pause if approval is missing. Read the project instructions and the team skills listed in the plan. Use those for implementation conventions. This workflow governs approval, review and handoff. Commits require the developer's explicit authorization.
2. Read the plan's baseline and refresh relevant checks if the workspace changed or the result no longer applies. Keep existing failures visible.
3. Work through unticked tasks in order. For new behavior or fixes, run a test that fails for the expected reason, make the change, and rerun the test and related checks. Where the plan calls for a manual check, run it and record the result. Tick a task when its checks pass. Run the agreed suite and linters before review.
4. Diagnose failures before making fixes and keep checks aligned with the spec. After three distinct fixes for the same failing check, stop and report the failure and attempted fixes. Report baseline failures separately. Apply the plan step's approval rules if requirements or the approved approach materially change.

## Review and repair

Independent verification is part of the approved build. The standalone verify command is also available for a developer-initiated review.

1. Start an independent agent in a fresh context. Give it the workspace, the spec path, the review number (starting at 1), and `.foundry/workflow/4-verify.md`. The reviewer reads the plan for skills and baseline evidence. Keep builder verdicts out of the handoff.
2. If delegation is unavailable, pause and give the developer the feature path, review number, and the standalone verify command for a fresh session. Resume after that session produces a report for the current implementation. An existing report covers only the candidate it describes.
3. For an in-scope actionable finding, add a repair task to the plan, fix it test-first where applicable, and get a fresh review. Preserve the round and repair outcome in the plan before the report is replaced. A baseline failure or unavailable check needs a clear disposition. Never mark an unchecked criterion as passed.
4. Count the initial review and follow-ups together, including standalone reviews in the same build. Stop after a clean review, when no actionable fix remains, or after review three. Report any outstanding issues at that point.

## Handoff

Lead with failures and unchecked items, then summarize the result and evidence. Suggest logical commits with the spec folder included. Commit only after the developer authorizes it.
