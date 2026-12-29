# Foundry 2

A small spec-driven workflow for coding agents. You agree a spec, agree a plan, have the agent build it, then check the result against the spec. The workflow is plain Markdown, so any agent that can read files can follow it.

## Install it in a project

You need Python 3 and Git. From this folder, run:

```sh
python3 scripts/install.py /path/to/project
```

That installs the skills for Claude Code and Codex. To install them for one agent, add `--agent claude` or `--agent codex`:

```sh
python3 scripts/install.py /path/to/project --agent claude
```

To add the other agent later, run it again with that agent's name. The first agent's skills stay in place.

To update a project, run the script without `--agent`. It updates the agents that are already installed and doesn't add any others. The script won't overwrite files with uncommitted changes unless you add `--force`.

It adds:

- `.foundry/`: the workflow, templates and version number
- `.claude/skills/foundry-*`: the Claude Code commands
- `.agents/skills/foundry-*`: the Codex skills
- `AGENTS.md`: a section for other agents. If the project already has this file, the script prints the section for you to add.

## Use it

| Step | Claude Code | Codex | Other agents | Result |
| --- | --- | --- | --- | --- |
| Spec | `/foundry-spec what you want` | `$foundry-spec what you want` | "Do the Foundry spec step for..." | `spec.md` |
| Plan | `/foundry-plan 001` | `$foundry-plan 001` | "Do the Foundry plan step for 001" | `plan.md` |
| Build | `/foundry-build 001` | `$foundry-build 001` | "Do the Foundry build step for 001" | Code and tests |
| Verify | `/foundry-verify 001` | `$foundry-verify 001` | "Do the Foundry verify step for 001" | `verification.md` |

Each feature has its own folder, such as `specs/001-export-donors/`. You approve the spec and the plan before the agent moves on. Run the verify step in a new session, so the agent checks the code without having just written it.

In the build step, the agent works test first. If a check fails, it keeps fixing the cause until the check passes, and stops to ask you after three failed fixes.

Skip the workflow for small fixes, where writing a spec would take longer than the change.

## Change it

- `workflow/` holds the instructions for each step. Change how a step works here.
- `templates/` holds the layouts for the spec, plan and verification report.
- `adapters/` tells each agent where to find the workflow. Claude Code and Codex share the files in `adapters/skills/`. Keep instructions about the steps out of here.
- `scripts/install.py` copies everything into a project.

After a change, run the tests and install it again in each project:

```sh
python3 -m unittest discover tests
```

The approval steps are instructions, and nothing yet stops an agent from ignoring them.
