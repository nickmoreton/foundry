# Foundry 2

A small spec-driven workflow for coding agents. You approve the spec and plan, then the agent builds and obtains an independent check against the spec. The workflow is plain Markdown, so any agent that can read files can follow it.

## Install it in a project

You need Python 3.11 or later and Git. From this folder, run:

```sh
python3 scripts/install.py /path/to/project
```

That installs the skills for Claude Code and Codex. To install them for one agent, add `--agent claude` or `--agent codex`:

```sh
python3 scripts/install.py /path/to/project --agent claude
```

To add the other agent later, run it again with that agent's name. The first agent's skills stay in place.

To update a project, run the script without `--agent`. It updates the agents that are already installed and doesn't add any others. On update, Foundry removes obsolete files listed in its install manifest. Commit files before an update that would overwrite or remove them, or use `--force` to discard local changes.

On the first update from a pre-release install without a manifest, Foundry checks `.foundry/VERSION` and compares obsolete files with the paths and contents shipped by known snapshots. It preserves project-added files and files whose contents differ from the shipped copies. Unknown versions receive a manifest for future updates.

Keep this migration path while projects still need to upgrade directly from pre-manifest snapshots. Before scheduling its removal, confirm which projects still use those snapshots and identify a version they can install as an intermediate upgrade.

It adds:

- `.foundry/`: the workflow, templates, build approval check, review candidate command, version number and `manifest.json`
- `.claude/skills/foundry-*`: the Claude Code commands
- `.agents/skills/foundry-*`: the Codex skills
- `AGENTS.md`: a section for other agents. The installer updates the text between the Foundry markers and preserves project rules outside them. It adds markers automatically when an older section matches the original template. If you edited an unmarked section, the installer leaves it in place and prints instructions for migrating it.
- `.gitignore`: a `/specs/` rule for local Foundry documents. The installer adds it on install or update and preserves existing rules. Git continues to track any specs already committed.

If Git hides the installed Claude skills, check the rule with `git check-ignore -v -- .claude/skills/foundry-build/SKILL.md`. To include the installed skill files despite that rule, inspect them and explicitly stage just those directories with `git add -f -- .claude/skills/foundry-*`.

## Use it

| Step | Claude Code | Codex | Other agents | Result |
| --- | --- | --- | --- | --- |
| Spec | `/foundry-spec what you want` | `$foundry-spec what you want` | "Do the Foundry spec step for..." | `spec.md` |
| Plan | `/foundry-plan <feature-id>` | `$foundry-plan <feature-id>` | "Do the Foundry plan step for this feature" | `plan.md` |
| Build and review | `/foundry-build <feature-id>` | `$foundry-build <feature-id>` | "Do the Foundry build step for this feature" | Code, tests and `verification.md` |
| Standalone verification | `/foundry-verify <feature-id>` | `$foundry-verify <feature-id>` | "Do the Foundry verify step for this feature" | `verification.md` |

Each feature starts on its own branch and has its own local folder, such as `specs/a4f8c2e95b71d603-export-donors/`. Pass its ID, a unique ID prefix such as `a4f8`, its folder name, or its folder path to later steps. Existing numbered folders still work with IDs such as `001`. Foundry follows the project's branching rules. By default it branches from the repository's default branch and names the feature branch after the spec folder. Approve the spec and then the plan before starting the build.

Foundry keeps drafts and working notes in the local `specs/` folder so the feature branch stays focused on project changes. Keep the folder until the pull request is published. Share a copy for early feedback, and copy the whole feature folder to resume from another checkout.

The build step checks that both documents record `Status: approved`. When both approval dates are present, it also rejects a spec date later than the plan date. This check reads editable files. The developer's explicit approval is still required, and the check cannot verify who gave it or distinguish approvals on the same day.

The build uses the plan's baseline, works test-first, and asks an independent agent to verify the result. The builder and reviewer use `.foundry/candidate.py` to identify the Git state under review. The build repairs in-scope findings and requests a fresh review, up to three reviews by default. You can authorise further rounds one at a time. The plan's **Review and repairs** table records each round and any extension so the build can resume. If the host cannot delegate, run standalone verification in a fresh session for the pending round, then return to the build with the report. Standalone verification also lets Codex review Claude's work or the reverse.

After verification and repairs, the builder presents the proposed commits, target branch, and checks. With your explicit authorisation, it commits the project changes, pushes the feature branch, opens a pull request, and shares the link for review. The pull request description contains the approved spec and plan and the latest independent verification report.

Skip the workflow for small fixes, where writing a spec would take longer than the change.

## Change it

Use the [contributing workflow](AGENTS.md#contributing-workflow) to submit Foundry changes for review.

- `workflow/` holds the instructions for each step. Change how a step works here.
- `templates/` holds the layouts for the spec, plan and verification report.
- `adapters/` tells each agent where to find the workflow. Claude Code and Codex share the files in `adapters/skills/`. Keep instructions about the steps out of here.
- `scripts/install.py` copies everything into a project.

Projects can install optional team skills using their agent's conventions. For example, the [CMS editor workflow skill](team-skills/cms-editor-workflow/SKILL.md) describes create, preview, and publish checks for editor-facing changes.

Use [uv](https://docs.astral.sh/uv/getting-started/installation/) to manage the development environment. Run `uv sync --locked` from this folder to set up `.venv` with Python 3.11.

Run Ruff and the unit tests from this folder before reinstalling Foundry in a project.

```sh
uv run --locked ruff check .
uv run --locked python -m unittest discover tests
```

Before a release that changes the workflow, run the [manual agent scenarios](tests/workflow-scenarios.md) and record the observed behaviour in the release checks.

To run Ruff on staged Python files before each commit, opt in to the Git hook from this folder.

```sh
uv tool install prek
prek install
```
