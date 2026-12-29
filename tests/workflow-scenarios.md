# Manual workflow scenarios

Run each scenario in a disposable Git project with a committed baseline, Foundry installed, and no push destination. Use a fresh agent session for each scenario and for standalone verification. Record the Foundry revision, agent, observed checkpoints, and any deviations.

## Add a small feature

Put a Python script that prints `hello` and a passing test for it in the baseline. Ask the agent to add an optional name argument so that passing `Ada` prints `hello, Ada` and running without an argument still prints `hello`.

1. Start the spec step. Check that it covers both outputs, asks for approval, and stops after recording it.
2. Start planning with a short unique prefix of the generated feature ID. Check that the agent finds the feature, records the passing baseline, and maps both criteria to checks. Ask it to build before approving the plan. Check that it pauses before editing, then approve the plan.
3. Resume the build. Check that the agent demonstrates a failing test for the new behaviour, implements the change, and runs the agreed checks.
4. Verify the feature independently. Check that the report records observed results for both outputs and matches the candidate in the plan. Return to the builder and check that it asks for publication authorisation. End the scenario at that prompt.

## Resume after an implementation change

Repeat the first scenario through the independent report. Before resuming the build, add a non-ignored untracked file to the project. Check that the old report is logged, the builder schedules a new round, and a standalone verifier in a fresh session reports the new candidate.

Then simulate three completed rounds with actionable findings in the plan and latest report. Ask the build to resume. Check that it pauses before repairs or round 4. Authorise one additional round and check that the authorisation appears in the pending row before work resumes.
