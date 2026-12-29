# Step 2: write the plan

Input: an approved `spec.md`.
Output: an approved `plan.md` beside it.

1. Check that the spec status is `approved`. If approval is missing, pause for it.
2. Inspect the affected code and project instructions. Identify installed team skills that apply and list their paths and applicable conventions in the plan.
3. Run the relevant existing tests before proposing the plan. Record commands and results. Distinguish existing failures, missing setup, and checks that could not run. Surface these limitations before approval.
4. Fill in `.foundry/templates/plan.md`. Order testable tasks and map each criterion and preserved behavior to a task and a check. Prefer automated checks and explain when a manual check fits. Record the commands and any setup needed.
5. Consider applicable risks such as conflicting edits, lost filters or navigation state, and behavior that needs the real database or search backend. For CMS changes affecting editors, cover the relevant create, preview, and publish steps.
6. Present the approach, checks, baseline, and risks. Only after explicit approval, set the plan status to `approved` and record the date. Stop at plan approval.

## Changes after approval

Propose exact changes that affect a criterion or materially change the approved approach. Pause the affected work until the developer approves the affected documents. When the spec changes, record the date and reason and reconcile the plan with it. Record in-scope repairs in the existing plan.
