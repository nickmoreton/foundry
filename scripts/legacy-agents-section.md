## Foundry workflow

Features are built in four steps. Each step has instructions in `.foundry/workflow/`:

1. `1-spec.md`: agree what to build
2. `2-plan.md`: agree how to build it
3. `3-build.md`: write the code and tests
4. `4-verify.md`: check the result against the spec

When the user asks for one of these steps, read its file and follow it exactly. Do one step at a time, and wait for the user to ask for the next one. Specs and plans are in `specs/`.

Small fixes don't need the workflow unless the user asks for it.
