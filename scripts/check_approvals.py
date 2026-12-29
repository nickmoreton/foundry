"""Check the approval metadata for a Foundry feature before building."""

import argparse
import re
import sys
from pathlib import Path

METADATA_LINE = re.compile(r"([A-Za-z][A-Za-z ()_-]*):\s*(.*)")


def approval_error(document):
    """Return a diagnostic if the document header does not record approval."""
    try:
        lines = document.read_text(encoding="utf-8-sig").splitlines()
    except (OSError, UnicodeError) as error:
        return f"could not read the document ({error})"

    header = [line.rstrip() for line in lines if line.strip()]
    if header and header[0].startswith("# "):
        header = header[1:]

    statuses = []
    for line in header:
        field = METADATA_LINE.fullmatch(line)
        if field is None:
            break
        if field[1] == "Status":
            statuses.append(field[2])

    if len(statuses) != 1:
        return "expected exactly one Status field in the opening metadata"
    if statuses[0] != "approved":
        return f"expected Status: approved, found {statuses[0]!r}"
    return None


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("feature", type=Path, help="folder containing spec.md and plan.md")
    args = parser.parse_args(argv)

    failed = False
    for name in ("spec.md", "plan.md"):
        document = args.feature / name
        error = approval_error(document)
        if error:
            print(f"{document}: {error}", file=sys.stderr)
            failed = True
    if failed:
        return 1
    print(f"Spec and plan are approved in {args.feature}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
