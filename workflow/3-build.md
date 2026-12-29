# Step 3: build and obtain independent verification

Input: approved `spec.md` and `plan.md` for the same feature.
Output: code, tests, and the latest independent `verification.md`.

## Build

1. Select the feature using the Feature folder guidance in `.foundry/workflow/1-spec.md`. Before application edits, confirm both documents are approved. Pause if approval is missing. Read the project instructions and the team skills listed in the plan. Use those for implementation conventions. Confirm the feature and target branches from the plan and work on the feature branch. Use the Feature branch guidance in `.foundry/workflow/1-spec.md` to check any switch and to establish missing branch details in an older plan. Pause and ask if the branches cannot be safely established. This workflow governs approval, review and handoff.
2. Read the plan's baseline and refresh relevant checks if the workspace changed or the result no longer applies. Keep existing failures visible.
3. Work through unticked implementation tasks in order. Leave review repair tasks for **Review and repair**, where the review limit is checked first. For new behaviour or fixes, run a test that fails for the expected reason, make the change, and rerun the test and related checks. Where the plan calls for a manual check, run it and record the result. Tick a task when its checks pass. Run the agreed suite and linters before review.
4. Diagnose failures before making fixes. Never delete, skip, or weaken a check just to make it pass. If a check is wrong, correct it against the spec and explain the change. After three distinct fixes for the same failing check, stop and report the failure and attempted fixes. Report baseline failures separately. Apply the plan step's approval rules if requirements or the approved approach materially change.

## Review and repair

Independent verification is part of the approved build. Use the plan's **Review and repairs** table to resume the review loop and track delegated and standalone reviews together.

### Resume and check the limit

1. Read the table and `verification.md` before continuing review or repair work. If an older plan has no table, add one using the template and transfer recorded rounds and approvals from its existing notes. Preserve those notes. Log any newer report by its recorded round and candidate, even if it no longer covers the current implementation. If the records disagree or the next round cannot be established, ask the developer before proceeding.
2. Use the latest completed round to determine the next round. Start at 1 if there are no completed rounds. If the table already has a pending round, resume that round. A report completes its round once. Use its findings and result for the current candidate only if the report covers that candidate.
3. End the review loop when a report covers the current candidate and no actionable finding remains. Give baseline failures and unavailable checks a clear disposition. Never mark an unchecked criterion as passed.
4. Before doing repairs for another round or requesting it, check the limit. After round 3, report outstanding findings and pause unless the developer explicitly authorises that next round. Record the authorisation in the pending round's **Extension authorised** cell before starting repairs or requesting review. Each extension covers one round.

### Repair and request review

1. Add a row for the next round if one is missing. Set **Result** to `pending` and use a dash in **Extension authorised** for rounds 1 to 3. Add a repair task for each in-scope actionable finding. Resume any unfinished repairs and fix them test-first where applicable. Record repair outcomes against the round that raised the findings.
2. Record the candidate using the guidance in `.foundry/workflow/4-verify.md`. Start an independent agent in a fresh context. Give it the workspace, spec path, pending round number, and the verify step. The reviewer reads the plan for skills and baseline evidence. Keep builder verdicts out of the handoff.
3. If delegation is unavailable, pause and give the developer the feature path, pending round number, and the standalone verify command for a fresh session. Use the same pending round when resuming that handoff.
4. When the report arrives, update that round's row with the reported candidate, a summary of the result, and its findings. Record the report before it can be replaced. Return to **Resume and check the limit** to decide whether work can proceed.

## Handoff

1. Lead with failures and unchecked items, then summarise the result and evidence. Proceed to publication once independent verification is complete and actionable findings are resolved.
2. Present the proposed logical commits, target branch, and verification results. Keep the feature's `specs/` files in the local workspace. Check that changes to them are absent from the proposed commits and pull request diff, including any changes staged or committed earlier. If they are already part of the branch diff, flag this before publication and resolve it under the project's Git rules. Ask once for explicit authorisation to commit, push the feature branch, and open a pull request. Wait for that authorisation before taking any of those actions.
3. Follow the project's tooling and conventions for pushing and opening the pull request against the target branch. In the pull request body, summarise the changes, checks, and any disclosed limitations. Include the contents of the approved `spec.md`, approved `plan.md`, and latest independent `verification.md` for the current candidate under separate Markdown headings. Point links between the documents to the corresponding sections in the body. Share the pull request link and stop for review. If publication is blocked, report which steps succeeded, what remains, and the prepared pull request title and body.
