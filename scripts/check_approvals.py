"""Check the approval metadata for a Foundry feature before building."""

import argparse
import re
import sys
from datetime import date
from pathlib import Path

METADATA_LINE = re.compile(r"([A-Za-z][A-Za-z ()_-]*):\s*(.*)")


def approval(document):
    """Return the recorded approval date and any diagnostic."""
    try:
        lines = document.read_text(encoding="utf-8-sig").splitlines()
    except (OSError, UnicodeError) as error:
        return None, f"could not read the document ({error})"

    header = [line.rstrip() for line in lines if line.strip()]
    if header and header[0].startswith("# "):
        header = header[1:]

    statuses = []
    dates = []
    for line in header:
        field = METADATA_LINE.fullmatch(line)
        if field is None:
            break
        if field[1] == "Status":
            statuses.append(field[2])
        if field[1] == "Approval date":
            dates.append(field[2])

    if len(statuses) != 1:
        return None, "expected exactly one Status field in the opening metadata"
    if statuses[0] != "approved":
        return None, f"expected Status: approved, found {statuses[0]!r}"
    if len(dates) > 1:
        return None, "expected at most one Approval date field in the opening metadata"
    if not dates or not dates[0]:
        return None, None
    try:
        approved_on = date.fromisoformat(dates[0])
        if approved_on.isoformat() == dates[0]:
            return approved_on, None
    except ValueError:
        pass
    return None, f"expected Approval date in YYYY-MM-DD format, found {dates[0]!r}"


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("feature", type=Path, help="folder containing spec.md and plan.md")
    args = parser.parse_args(argv)

    failed = False
    dates = []
    for name in ("spec.md", "plan.md"):
        document = args.feature / name
        approved_on, error = approval(document)
        dates.append(approved_on)
        if error:
            print(f"{document}: {error}", file=sys.stderr)
            failed = True
    if failed:
        return 1
    spec_date, plan_date = dates
    if spec_date and plan_date and spec_date > plan_date:
        print(
            f"{args.feature / 'plan.md'}: the spec was approved on {spec_date}, "
            f"after the plan on {plan_date}. Review the plan against the approved spec "
            "and obtain plan approval again.",
            file=sys.stderr,
        )
        return 1
    print(f"Spec and plan are approved in {args.feature}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
