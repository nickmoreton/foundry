"""Install or update the Foundry workflow in a project.

Usage: python3 scripts/install.py /path/to/project [--agent claude|codex] [--force]
"""

import argparse
import hashlib
import json
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
MANIFEST = Path(".foundry/manifest.json")
# The paths and contents shipped by the pre-manifest Foundry snapshots.
LEGACY_INSTALLS = ROOT / "scripts/legacy-installs.json"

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


def is_managed_path(path):
    """Check that a manifest entry names a file the installer can own."""
    parts = path.parts
    if ".." in parts:
        return False
    if path == Path(".foundry/VERSION"):
        return True
    if parts[:2] in {(".foundry", "workflow"), (".foundry", "templates")}:
        return len(parts) == 3 and path.name.endswith(".md")
    if len(parts) < 4 or not parts[2].startswith("foundry-"):
        return False
    if parts[:2] in {folder.parts for folder in SKILL_FOLDERS.values()}:
        return parts[3:] == ("SKILL.md",) or (
            parts[:2] == SKILL_FOLDERS["codex"].parts
            and parts[3:] == ("agents", "openai.yaml")
        )
    return False


def read_manifest(project):
    target = project / MANIFEST
    if target.resolve() != target:
        raise ValueError(f"{MANIFEST} traverses a symbolic link")
    try:
        entries = json.loads(target.read_text(encoding="utf-8"))
    except FileNotFoundError:
        return None
    if not isinstance(entries, list):
        raise TypeError("expected a list of installed paths")

    paths = set()
    for entry in entries:
        if not isinstance(entry, str):
            raise TypeError("expected an installed path as a string")
        path = Path(entry)
        if "\x00" in entry or entry != path.as_posix() or not is_managed_path(path):
            raise ValueError(f"invalid installed path {entry!r}")
        paths.add(entry)
    return paths


def legacy_obsolete_paths(project, current):
    """Identify obsolete files from an installation that predates the manifest."""
    try:
        version = (project / ".foundry/VERSION").read_text(encoding="utf-8", errors="replace")
    except FileNotFoundError:
        return set()
    catalog = json.loads(LEGACY_INSTALLS.read_text(encoding="utf-8"))
    entries = catalog.get(version.strip(), {})

    obsolete = set()
    for entry in entries.keys() - current:
        target = project / entry
        if target.resolve() != target or not target.is_file():
            continue
        # Git checkouts may convert line endings in these text files.
        contents = target.read_bytes().replace(b"\r\n", b"\n")
        if hashlib.sha256(contents).hexdigest() in entries[entry]:
            obsolete.add(entry)
    return obsolete


def write_manifest(project, paths):
    target = project / MANIFEST
    contents = json.dumps(sorted(paths), indent=2) + "\n"
    with tempfile.TemporaryDirectory(dir=target.parent) as folder:
        temporary = Path(folder) / target.name
        temporary.write_text(contents, encoding="utf-8", newline="\n")
        temporary.replace(target)


def is_committed(project, path):
    """True if git holds the current contents of path."""
    tracked = subprocess.run(
        ["git", "--literal-pathspecs", "-C", project, "ls-files", "--error-unmatch", "--", path],
        capture_output=True,
        check=False,
    )
    unchanged = subprocess.run(
        ["git", "--literal-pathspecs", "-C", project, "diff", "--quiet", "HEAD", "--", path],
        capture_output=True,
        check=False,
    )
    return tracked.returncode == 0 and unchanged.returncode == 0


def install_agents_section(project):
    """Add the Foundry section while preserving the project's existing rules."""
    section = (ROOT / "adapters/AGENTS.md").read_text(encoding="utf-8").encode("utf-8")
    target = project / "AGENTS.md"
    try:
        existing = target.read_bytes()
    except FileNotFoundError:
        with target.open("xb") as stream:
            stream.write(section)
        print("wrote AGENTS.md")
        return

    if any(line.rstrip() == b"## Foundry workflow" for line in existing.splitlines()):
        return

    first_line = existing.partition(b"\n")[0]
    newline = b"\r\n" if first_line.endswith(b"\r") else b"\n"
    separator = b""
    if existing and not existing.endswith(newline * 2):
        separator = newline if existing.endswith(newline) else newline * 2

    with target.open("ab") as stream:
        stream.write(separator + section.replace(b"\n", newline))
    print("appended Foundry section to AGENTS.md")


def install_specs_ignore(project):
    """Ignore local Foundry documents while preserving existing ignore rules."""
    target = project / ".gitignore"
    rule = b"/specs/"
    try:
        existing = target.read_bytes()
    except FileNotFoundError:
        with target.open("xb") as stream:
            stream.write(rule + b"\n")
        print("wrote .gitignore")
        return

    if any(line.rstrip(b" ") == rule for line in existing.splitlines()):
        return

    first_line = existing.partition(b"\n")[0]
    newline = b"\r\n" if first_line.endswith(b"\r") else b"\n"
    separator = newline if existing and not existing.endswith(newline) else b""
    with target.open("ab") as stream:
        stream.write(separator + rule + newline)
    print("appended /specs/ to .gitignore")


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
        "--force", action="store_true", help="overwrite or remove files with uncommitted changes"
    )
    args = parser.parse_args(argv)
    project = args.project.resolve()
    if not project.is_dir():
        parser.error(f"{project} is not a folder")

    # Agents that are already installed are always updated, so they stay in step.
    agents = installed_agents(project) | set(args.agent or [])
    agents = sorted(agents or SKILL_FOLDERS)

    files = files_to_install(agents)
    current = {path.as_posix() for path in files}
    try:
        previous = read_manifest(project)
        obsolete = (
            legacy_obsolete_paths(project, current) if previous is None else previous - current
        )
        stale = []
        for entry in sorted(obsolete):
            path = Path(entry)
            target = project / path
            if target.resolve() != target:
                raise ValueError(f"{path} traverses a symbolic link")
            if target.is_file():
                stale.append(path)
    except (OSError, ValueError, TypeError, RuntimeError) as error:
        print(f"Could not determine which Foundry files are obsolete ({error})", file=sys.stderr)
        return 1

    changed = {
        path: source
        for path, source in files.items()
        if not (project / path).exists()
        or (project / path).read_bytes() != source.read_bytes()
    }
    at_risk = [
        path
        for path in [*changed, *stale]
        if (project / path).exists() and not is_committed(project, path)
    ]
    if at_risk and not args.force:
        print("These files would be overwritten or removed and aren't committed:", file=sys.stderr)
        for path in at_risk:
            print(f"  {path.as_posix()}", file=sys.stderr)
        print("Commit them first, or use --force to overwrite or remove them.", file=sys.stderr)
        return 1

    try:
        install_agents_section(project)
    except OSError as error:
        print(
            f"Could not install the Foundry section in {project / 'AGENTS.md'} ({error})",
            file=sys.stderr,
        )
        return 1

    try:
        install_specs_ignore(project)
    except OSError as error:
        print(
            f"Could not add the /specs/ rule to {project / '.gitignore'} ({error})",
            file=sys.stderr,
        )
        return 1

    try:
        for path in stale:
            (project / path).unlink(missing_ok=True)
            print(f"removed {path.as_posix()}")
        # A case-only rename can remove the new path on a case-insensitive filesystem.
        for path, source in files.items():
            target = project / path
            if path in changed or not target.exists():
                target.parent.mkdir(parents=True, exist_ok=True)
                target.write_bytes(source.read_bytes())
                print(f"wrote {path.as_posix()}")
        if previous != current:
            write_manifest(project, current)
            print(f"wrote {MANIFEST.as_posix()}")
    except OSError as error:
        print(f"Could not update Foundry files ({error})", file=sys.stderr)
        return 1

    version = (ROOT / "VERSION").read_text(encoding="utf-8").strip()
    print(f"Foundry {version} is installed in {project} for {' and '.join(agents)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
