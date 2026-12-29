# Step 2: write the plan

Input: an approved `spec.md`.
Output: an approved `plan.md` beside it.

1. Select the feature using the Feature folder guidance in `.foundry/workflow/1-spec.md`. Check that the spec status is `approved`. If approval is missing, pause for it.
2. Confirm the feature and target branches using the Feature branch guidance in `.foundry/workflow/1-spec.md`. Continue on the feature branch. Inspect the affected code and project instructions. Identify installed team skills that apply and list their paths and applicable conventions in the plan.
3. Run the relevant existing tests and linters before proposing the plan. Record commands and results. Distinguish existing failures, missing setup, and checks that could not run. Surface these limitations before approval.
4. Fill in `.foundry/templates/plan.md` and record both branch names. Order testable tasks and map each criterion and preserved behaviour to a task and a check. Prefer automated checks and explain when a manual check fits. Record the commands and any setup needed. If the project has no test setup, make it the first task.
5. Consider applicable risks such as conflicting edits, lost filters or navigation state, and behaviour that needs the real database or search backend. Use the relevant team skills for domain-specific checks.
6. Present the approach, checks, baseline, and risks. Only after explicit approval, set the plan status to `approved` and record the date as `YYYY-MM-DD`. Stop at plan approval.

## Changes after approval

Propose exact changes that affect a criterion or materially change the approved approach. Before editing any affected approved document, set its status to `draft` and clear its approval date. When revising an approved spec, mark the plan as draft too and review it against the revised spec. Restore each approval and date only when the developer explicitly approves it, starting with the spec. Pause affected work until then. Record spec changes with the date and reason, and log in-scope repairs in the plan.
