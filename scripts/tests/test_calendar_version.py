"""Release versions are YYYY.M.PATCH and always sort after the one before."""

import datetime as dt
import re
import subprocess
import sys
from pathlib import Path

import calendar_version as calendar
import pytest
import yaml
from prepare_link_check import REPOSITORY, pending_comparison

ROOT = Path(__file__).resolve().parents[2]


@pytest.mark.parametrize(
    ("current", "date", "expected"),
    [
        ("2.2.1", "2027-01-04", "2027.1.0"),  # the switch
        ("2027.1.0", "2027-01-31", "2027.1.1"),  # same month
        ("2027.1.9", "2027-01-31", "2027.1.10"),
        ("2027.1.4", "2027-02-01", "2027.2.0"),  # new month
        ("2027.9.1", "2027-10-01", "2027.10.0"),
        ("2027.12.2", "2028-01-01", "2028.1.0"),  # new year
    ],
)
def test_next_version_sorts_after_the_current_one(current, date, expected):
    assert calendar.next_version(current, dt.date.fromisoformat(date)) == expected
    assert calendar.parse(expected) > calendar.parse(current)


@pytest.mark.parametrize("bad", ["2027.01.0", "2027.1", "v2027.1.0", "2027.1.0-rc.1", "2027.1.0\n", ""])
def test_malformed_versions_are_refused(bad):
    with pytest.raises(ValueError, match="expected a stable"):
        calendar.next_version(bad, dt.date(2027, 1, 1))


def test_a_version_from_the_future_is_refused():
    with pytest.raises(ValueError, match="later than"):
        calendar.next_version("2027.2.0", dt.date(2027, 1, 31))


def test_the_command_prints_only_the_version():
    command = [sys.executable, "-I", str(ROOT / "scripts/calendar_version.py")]
    good = subprocess.run([*command, "2.2.1", "--date", "2027-01-20"], capture_output=True, text=True, check=False)
    assert (good.returncode, good.stdout) == (0, "2027.1.0\n"), good.stderr
    bad = subprocess.run([*command, ""], capture_output=True, text=True, check=False)
    assert bad.returncode == 1 and bad.stdout == ""


def test_the_release_workflow_passes_the_version_to_release_please():
    jobs = yaml.safe_load((ROOT / ".github/workflows/release.yml").read_text(encoding="utf-8"))["jobs"]
    steps = jobs["release-please"]["steps"]
    version = next(i for i, step in enumerate(steps) if step.get("id") == "version")
    release = next(i for i, step in enumerate(steps) if "release-please-action" in step.get("uses", ""))
    assert version < release
    assert steps[release]["with"]["release-as"] == "${{ steps.version.outputs.next }}"


def test_the_pending_release_link_check_accepts_a_calendar_version():
    sha = "a" * 40
    link = f"https://github.com/{REPOSITORY}/compare/v2.2.1...v2027.1.0"
    base = f"# Changelog\n\n## [2.2.1](https://github.com/{REPOSITORY}/compare/v2.2.0...v2.2.1) (2026-12-09)\n"
    event = {
        "repository": {"full_name": REPOSITORY},
        "pull_request": {
            "user": {"login": "github-actions[bot]", "type": "Bot"},
            "head": {"sha": sha, "ref": "release-please--branches--main", "repo": {"full_name": REPOSITORY}},
            "base": {"ref": "main", "repo": {"full_name": REPOSITORY}},
        },
    }
    rule = pending_comparison("pull_request", event, f"# Changelog\n\n## [2027.1.0]({link}) (2027-01-04)\n", base)
    assert re.fullmatch(rule["pattern"], link)
