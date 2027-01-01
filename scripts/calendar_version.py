"""Print the next calendar version, YYYY.M.PATCH, for the release workflow.

The month is the UTC month of the release. PATCH starts at 0 each month.
Nothing here tags or publishes.
"""

from __future__ import annotations

import argparse
import datetime as dt
import re
import sys

STABLE = re.compile(r"(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)")


def parse(version: str) -> tuple[int, int, int]:
    """Split a stable X.Y.Z version, refusing previews and leading zeros."""
    match = STABLE.fullmatch(version)
    if not match:
        raise ValueError(f"expected a stable X.Y.Z version, got {version!r}")
    major, minor, patch = (int(part) for part in match.groups())
    return major, minor, patch


def next_version(current: str, today: dt.date) -> str:
    """Return the version after CURRENT for a release made on TODAY."""
    year, month, patch = parse(current)
    now = (today.year, today.month)
    if (year, month) == now:
        return f"{year}.{month}.{patch + 1}"
    if (year, month) > now:
        raise ValueError(f"{current} is later than {today.isoformat()}; check the date")
    return f"{today.year}.{today.month}.0"


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("current", help="latest stable version, for example 2027.1.0")
    parser.add_argument("--date", type=dt.date.fromisoformat, help="release date as YYYY-MM-DD (default: today in UTC)")
    args = parser.parse_args(argv)
    try:
        today = args.date or dt.datetime.now(dt.UTC).date()
        print(next_version(args.current, today))
    except ValueError as error:
        print(f"calendar_version: {error}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
