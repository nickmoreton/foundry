# Working on Foundry 2

This repo holds the workflow that gets installed in other projects. Read `README.md` for the layout.

- Define each step once, in `workflow/`. Adapters only point to it.
- Keep `workflow/` and `templates/` free of anything specific to one agent, operating system or Git host.
- Use only Python's standard library in `scripts/`.
- Run `python3 -m unittest discover tests` after any change.
