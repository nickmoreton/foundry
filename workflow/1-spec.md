# Step 1: write the spec

Input: a description of the feature from the user.
Output: `specs/NNN-feature-name/spec.md`, approved by the user.

1. Read the project's own instructions and enough of the code to understand what exists today. In a new project there may be nothing to read.
2. Ask the user about anything that would change what gets built. Ask only what the code can't tell you, and suggest an answer to each question.
3. Create the folder. `NNN` is the next free number in `specs/`, starting at `001`. The name is two to four words in lower case, joined by hyphens.
4. Fill in `.foundry/templates/spec.md` and save it there as `spec.md`.
   - Describe what the user will see, and leave how to build it for the plan. Include a technical choice only if the user has made it a requirement.
   - Number the acceptance criteria `AC1`, `AC2` and so on. Someone should be able to answer yes or no to each one by testing the software.
   - Put anything you assumed under "Assumptions", so the user can correct it.
5. Show the user the acceptance criteria, the assumptions and any open questions, and ask them to approve the spec or change it.
6. When the user approves it, change `Status` to `approved` and add today's date. Never approve a spec yourself.

Stop here. Don't plan or write code in this step.
