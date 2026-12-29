"""Print the Git candidate for a Foundry review from the project root."""

import argparse
import hashlib
import os
import subprocess
import sys
from pathlib import Path


def git(*args):
    return subprocess.run(["git", *args], check=True, stdout=subprocess.PIPE).stdout


def candidate(feature):
    if git("rev-parse", "--show-prefix").strip():
        raise ValueError("run this command from the project root")
    feature = feature.resolve().relative_to(Path.cwd().resolve())
    paths = [
        "--",
        ".",
        f":(exclude,literal){(feature / 'plan.md').as_posix()}",
        f":(exclude,literal){(feature / 'verification.md').as_posix()}",
    ]
    head = git("rev-parse", "--verify", "HEAD").strip().decode("ascii")
    diff = (
        "diff", "--binary", "--no-ext-diff", "--no-textconv", "--no-color",
        "--no-renames", "--src-prefix=a/", "--dst-prefix=b/", "--ignore-submodules=none",
    )
    staged = git(*diff, "--cached", head, *paths)
    unstaged = git(*diff, *paths)
    digest = hashlib.sha256()
    for patch in (staged, unstaged):
        digest.update(hashlib.sha256(patch).digest())

    untracked = git("ls-files", "--others", "--exclude-standard", "-z", *paths)
    for name in sorted(untracked.split(b"\0")[:-1]):
        path = Path(os.fsdecode(name))
        digest.update(name + b"\0")
        if path.is_symlink():
            digest.update(b"link\0" + hashlib.sha256(os.fsencode(os.readlink(path))).digest())
        else:
            mode = b"executable\0" if path.stat().st_mode & 0o100 else b"file\0"
            with path.open("rb") as stream:
                digest.update(mode + hashlib.file_digest(stream, "sha256").digest())

    return f"{head} {digest.hexdigest()}"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("feature", type=Path, help="feature folder")
    args = parser.parse_args()
    try:
        print(candidate(args.feature))
    except (OSError, ValueError, subprocess.CalledProcessError) as error:
        print(f"Could not identify the review candidate ({error})", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
