# Working on Foundry 2

This repo holds the workflow that gets installed in other projects. Read `README.md` for the layout.

- Define each step once, in `workflow/`. Adapters only point to it.
- Keep `workflow/` and `templates/` free of anything specific to one agent, operating system or Git host.
- Use only Python's standard library in `scripts/`.
- Use uv for the development environment. Run `uv run --locked python -m unittest discover tests` after any change.

## Contributing workflow

1. Start each Foundry change on a new branch from `main`.
2. Run the test suite, review the diff, and commit the related changes.
3. Push the branch to `origin` and open a pull request against `main`. In the pull request, describe what changed and report the checks you ran.
4. Share the pull request for review and wait for approval before merging.
