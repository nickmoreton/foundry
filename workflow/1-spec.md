# Step 1: write the spec

Input: the developer's feature brief.
Output: `specs/<feature-id>-<feature-name>/spec.md`, approved by the developer.

1. Read the project's instructions and inspect the feature as it works today. If the developer supplied a ticket, read it with the project's available tooling and link it in the spec. If you cannot read it and it affects the scope, ask for the relevant details.
2. Ask about decisions that would change what gets built and that the project cannot answer. Suggest a default where useful.
3. Choose the feature folder and set up the feature branch using the guidance below. Create the folder if needed and fill in `.foundry/templates/spec.md`.
4. Describe observable outcomes and behaviour that must still work. Leave implementation choices for the plan unless the developer requires them. Give each acceptance criterion a stable ID such as `AC1` and make it testable. Record assumptions and anything out of scope.
5. Present the criteria, existing behaviour to preserve, assumptions, and open questions. Only after explicit approval, set the spec status to `approved` and record the date as `YYYY-MM-DD`. Stop at spec approval. Planning and coding are separate steps.

## Feature folder

Reuse the existing folder when resuming a feature, including folders with a numbered prefix. For a new feature, generate a random 16-character lowercase hexadecimal ID and append a short lowercase, hyphenated feature name, such as `specs/a4f8c2e95b71d603-export-donors/`. If the ID already appears in a local spec folder or the feature branch name derived from it is already taken, generate another ID.

For plan, build, and verify, accept the spec path, folder path, folder name, or full ID, including legacy numbers such as `001`. Try exact matches first. A shorter ID prefix such as `a4f8` works if it matches exactly one feature. Use the only feature folder if no identifier was given. Ask which feature to use if the selection is missing or ambiguous.

## Feature branch

Follow the project's rules for branch naming and the target branch. Otherwise, use the repository's default branch as the target and the spec folder name as the feature branch name. Reuse a branch already dedicated to the feature, or create the feature branch from the target. Check the current branch and working tree before switching or creating a branch. Pause and ask if the target is unclear, branch ownership is ambiguous, or switching would carry unrelated changes.
