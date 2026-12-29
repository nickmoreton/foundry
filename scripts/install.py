#!/usr/bin/env python3
"""Install or update the Foundry workflow in a project.

Usage: python3 scripts/install.py /path/to/project [--agent claude|codex] [--force]
"""

import argparse
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

# Where Claude Code and Codex look for skills in a project.
SKILL_FOLDERS = {"claude": Path(".claude/skills"), "codex": Path(".agents/skills")}


def installed_agents(project):
    """Return the agents that already have Foundry skills in the project."""
    return {
        agent
        for agent, folder in SKILL_FOLDERS.items()
        if any((project / folder).glob("foundry-*/SKILL.md"))
    }


def files_to_install(agents):
    """Return {path in the project: source path} for the workflow and these agents."""
    files = {Path(".foundry/VERSION"): ROOT / "VERSION"}
    for folder in ("workflow", "templates"):
        for source in sorted((ROOT / folder).glob("*.md")):
            files[Path(".foundry") / folder / source.name] = source
    for source in sorted((ROOT / "adapters/skills").glob("*/SKILL.md")):
        name = source.parent.name
        for agent in agents:
            files[SKILL_FOLDERS[agent] / name / "SKILL.md"] = source
        if "codex" in agents:
            # Stops Codex starting a step by itself.
            settings = SKILL_FOLDERS["codex"] / name / "agents/openai.yaml"
            files[settings] = ROOT / "adapters/codex-openai.yaml"
    return files


def is_committed(project, path):
    """True if git holds the current contents of path, so overwriting is safe."""
    tracked = subprocess.run(
        ["git", "-C", project, "ls-files", "--error-unmatch", "--", path],
        capture_output=True,
    )
    unchanged = subprocess.run(
        ["git", "-C", project, "diff", "--quiet", "HEAD", "--", path],
        capture_output=True,
    )
    return tracked.returncode == 0 and unchanged.returncode == 0


def main(argv=None):
    parser = argparse.ArgumentParser(description="Install or update Foundry in a project.")
    parser.add_argument("project", type=Path)
    parser.add_argument(
        "--agent",
        action="append",
        choices=sorted(SKILL_FOLDERS),
        help="agent to install skills for; repeat it for more than one "
        "(default: the agents already installed, or all of them in a new project)",
    )
    parser.add_argument(
        "--force", action="store_true", help="overwrite files that have uncommitted changes"
    )
    args = parser.parse_args(argv)
    project = args.project.resolve()
    if not project.is_dir():
        parser.error(f"{project} is not a folder")

    # Agents that are already installed are always updated, so they stay in step.
    agents = installed_agents(project) | set(args.agent or [])
    agents = sorted(agents or SKILL_FOLDERS)

    changed = {
        path: source
        for path, source in files_to_install(agents).items()
        if not (project / path).exists()
        or (project / path).read_bytes() != source.read_bytes()
    }
    at_risk = [
        path for path in changed if (project / path).exists() and not is_committed(project, path)
    ]
    if at_risk and not args.force:
        print("These files differ from Foundry's and aren't committed:", file=sys.stderr)
        for path in at_risk:
            print(f"  {path.as_posix()}", file=sys.stderr)
        print("Commit them first, or use --force to overwrite them.", file=sys.stderr)
        return 1

    for path, source in changed.items():
        target = project / path
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(source.read_bytes())
        print(f"wrote {path.as_posix()}")

    version = (ROOT / "VERSION").read_text(encoding="utf-8").strip()
    print(f"Foundry {version} is installed in {project} for {' and '.join(agents)}")

    section = (ROOT / "adapters/AGENTS.md").read_text(encoding="utf-8")
    agents_file = project / "AGENTS.md"
    if not agents_file.exists():
        agents_file.write_text(section, encoding="utf-8")
        print("wrote AGENTS.md")
    elif ".foundry/workflow/" not in agents_file.read_text(encoding="utf-8"):
        print("\nAGENTS.md already exists. Add this section to it:\n")
        print(section)
    return 0


if __name__ == "__main__":
    sys.exit(main())
