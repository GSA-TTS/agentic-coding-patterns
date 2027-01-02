"""The playbook kit fetches a public repo, so a bad GitHub token must not block it."""

from __future__ import annotations

import hashlib
import os
import subprocess
import tarfile
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
SCRIPT = ROOT / "integrations/isolation/acq-kits/agentic-coding-playbook/files/home/playbook-clone.sh"
TOKEN = "fixture-not-a-real-token"  # noqa: S105

# Stands in for curl. Logs "auth" or "anon" for each request, then answers with
# AUTH_STATUS or ANON_STATUS the way `curl -f -w '%{http_code}'` does.
FAKE_CURL = """#!/bin/sh
config=$(cat)
while [ $# -gt 0 ]; do
  case "$1" in -o) out=$2; shift ;; esac
  shift
done
case "$config" in
  *Authorization*) echo auth >> "$CURL_LOG"; status=$AUTH_STATUS ;;
  *) echo anon >> "$CURL_LOG"; status=$ANON_STATUS ;;
esac
printf '%s' "$status"
case "$status" in
  200) cp "$TARBALL" "$out" ;;
  000) echo "curl: (6) Could not resolve host" >&2; exit 6 ;;
  *) echo "curl: (22) The requested URL returned error: $status" >&2; exit 22 ;;
esac
"""


@pytest.fixture
def run_fetch(tmp_path):
    def run(*, token: str, auth: str, anon: str, tamper: bool = False):
        fake_bin = tmp_path / "bin"
        fake_bin.mkdir()
        curl = fake_bin / "curl"
        curl.write_text(FAKE_CURL, encoding="utf-8")
        curl.chmod(0o755)

        source = tmp_path / "source"
        source.mkdir()
        (source / "AGENTS.md").write_text("# rules\n", encoding="utf-8")
        tarball = tmp_path / "playbook.tgz"
        with tarfile.open(tarball, "w:gz") as archive:
            archive.add(source, arcname="owner-repo-sha")
        # With no skills, the kit's digest is a sha256 over the one digest line.
        file_digest = hashlib.sha256((source / "AGENTS.md").read_bytes()).hexdigest()
        pin = hashlib.sha256(f"{file_digest}\n".encode()).hexdigest()

        home = tmp_path / "home"
        home.mkdir()
        log = tmp_path / "curl.log"
        env = {k: v for k, v in os.environ.items() if k not in ("GITHUB_TOKEN", "GH_TOKEN")}
        env.update(
            HOME=str(home),
            TMPDIR=str(tmp_path),
            PATH=f"{fake_bin}{os.pathsep}{os.environ['PATH']}",
            GITHUB_TOKEN=token,
            PLAYBOOK_AGENTS_SHA256="0" * 64 if tamper else pin,
            CURL_LOG=str(log),
            TARBALL=str(tarball),
            AUTH_STATUS=auth,
            ANON_STATUS=anon,
        )
        result = subprocess.run(["/bin/sh", str(SCRIPT)], env=env, text=True, capture_output=True, check=False)
        assert result.returncode == 0, "the kit must never stop a sandbox from starting"
        assert TOKEN not in result.stdout + result.stderr
        linked = (home / ".config/opencode/AGENTS.md").exists()
        return log.read_text(encoding="utf-8").split(), linked, result.stderr

    return run


@pytest.mark.parametrize("status", ["401", "403"])
def test_refused_token_is_retried_without_it(run_fetch, status):
    requests, linked, stderr = run_fetch(token=TOKEN, auth=status, anon="200")
    assert requests == ["auth", "anon"]
    assert linked
    assert f"HTTP {status}" in stderr


def test_valid_token_is_used_once(run_fetch):
    requests, linked, stderr = run_fetch(token=TOKEN, auth="200", anon="200")
    assert (requests, linked, stderr) == (["auth"], True, "")


def test_no_token_fetches_anonymously(run_fetch):
    requests, linked, stderr = run_fetch(token="", auth="200", anon="200")
    assert (requests, linked, stderr) == (["anon"], True, "")


@pytest.mark.parametrize("status", ["000", "404"])
def test_other_failures_are_not_retried(run_fetch, status):
    requests, linked, stderr = run_fetch(token=TOKEN, auth=status, anon="200")
    assert requests == ["auth"]
    assert not linked
    assert "WITHOUT playbook" in stderr


def test_second_refusal_still_starts_without_the_playbook(run_fetch):
    requests, linked, stderr = run_fetch(token=TOKEN, auth="403", anon="403")
    assert requests == ["auth", "anon"]
    assert not linked
    assert "WITHOUT playbook" in stderr


def test_retried_download_is_still_checked_against_the_pin(run_fetch):
    requests, linked, stderr = run_fetch(token=TOKEN, auth="401", anon="200", tamper=True)
    assert requests == ["auth", "anon"]
    assert not linked
    assert "SECURITY" in stderr
