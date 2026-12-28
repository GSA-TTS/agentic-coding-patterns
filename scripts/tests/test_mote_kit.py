"""Offline tests for the mote kit: its installer, and how it reads acq's provider input."""

from __future__ import annotations

import base64
import json
import os
import runpy
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

KITS = Path(__file__).resolve().parents[2] / "integrations/isolation/acq-kits"
INSTALL = KITS / "mote/files/home/mote-install.sh"
LAUNCHER = KITS / "mote/files/home/.local/bin/mote"
UPSTREAM = "https://github.com/slavingia/mote.git"

# Stands in for mote: a home whose defaults the launcher fills, and a command that prints them.
FAKE_HOME = """
import os
from pathlib import Path
HOME = Path(os.environ["HOME"]) / ".mote"
DEFAULTS = {"provider": "anthropic", "model": "x"}
"""
FAKE_CLI = """
import json, os, sys
from . import home
def main():
    print(json.dumps({"defaults": home.DEFAULTS, "argv": sys.argv[1:], "ca": os.environ.get("SSL_CERT_FILE")}))
"""


@pytest.fixture
def provider_root(tmp_path):
    """The shipped USAi input, laid out the way acq mounts it."""
    folder = tmp_path / "input/models/providers/usai"
    folder.mkdir(parents=True)
    shutil.copy(KITS / "usai-provider/provider-input/facts.json", folder / "facts.json")
    shutil.copy(KITS / "usai-provider/files/home/usai-config/model-catalog-snapshot.json", folder / "snapshot.json")
    return tmp_path / "input"


@pytest.fixture
def upstream(tmp_path):
    """A local git repo in place of the real one, and its commit id."""
    repo = tmp_path / "upstream"
    (repo / "mote").mkdir(parents=True)
    (repo / "mote/__init__.py").write_text("")
    (repo / "mote/home.py").write_text(FAKE_HOME)
    (repo / "mote/cli.py").write_text(FAKE_CLI)

    def git(*args):
        identity = ["-c", "user.name=t", "-c", "user.email=t@example.com", "-c", "commit.gpgSign=false"]
        return subprocess.run(
            ["git", "-C", str(repo), *identity, *args], check=True, capture_output=True, text=True
        ).stdout.strip()

    git("init", "-q")
    git("add", ".")
    git("commit", "-qm", "one")
    return repo, git("rev-parse", "HEAD")


def install(home, upstream, **env):
    repo, commit = upstream
    home.mkdir(exist_ok=True)
    redirect = {
        "GIT_CONFIG_COUNT": "1",
        "GIT_CONFIG_KEY_0": f"url.{repo.as_uri()}.insteadOf",
        "GIT_CONFIG_VALUE_0": UPSTREAM,
    }
    return subprocess.run(
        ["sh", str(INSTALL)],
        env={"PATH": os.environ["PATH"], "HOME": str(home), "MOTE_KIT_REF": commit, **redirect, **env},
        capture_output=True,
        text=True,
        check=False,
    )


def launch(home, *args, cwd=None, **env):
    return subprocess.run(
        [sys.executable, "-I", str(LAUNCHER), *args],
        env={"PATH": os.environ["PATH"], "HOME": str(home), **env},
        cwd=cwd,
        capture_output=True,
        text=True,
        check=False,
    )


def edit(provider_root, name, **changes):
    path = provider_root / "models/providers/usai" / name
    path.write_text(json.dumps({**json.loads(path.read_text()), **changes}))


def defaults(root):
    return runpy.run_path(str(LAUNCHER))["provider_defaults"](root)


def test_usai_input_becomes_mote_settings(provider_root):
    got = defaults(provider_root)
    assert got["provider"] == "openai"
    assert got["base_url"] == "https://api.gsa.usai.gov/api/v1"
    assert got["key"] == "USAI_API_KEY"
    catalog = json.loads((provider_root / "models/providers/usai/snapshot.json").read_text())
    assert got["model"] == catalog["recommendations"]["primary"]
    assert {got["model"], *got["models"]} == {m["id"] for m in catalog["models"]}


def test_no_provider_input_changes_nothing(tmp_path):
    assert defaults(None) == {}
    assert defaults(tmp_path) == {}


@pytest.mark.parametrize(
    ("name", "changes"),
    [
        ("facts.json", {"apiProtocol": "anthropic"}),
        ("facts.json", {"baseUrl": "http://api.gsa.usai.gov/api/v1"}),
        ("facts.json", {"baseUrl": "https://elsewhere.example/api/v1"}),
        ("facts.json", {"baseUrl": "https://user@api.gsa.usai.gov/api/v1"}),
        ("facts.json", {"keyEnv": "USAI_API_KEY\n"}),
        ("facts.json", {"providerId": "other"}),
        ("facts.json", {"schemaVersion": "acq-provider-facts/v9"}),
        ("snapshot.json", {"models": []}),
        ("snapshot.json", {"recommendations": {"primary": "not-in-the-catalog"}}),
    ],
)
def test_bad_provider_input_is_refused(provider_root, name, changes):
    edit(provider_root, name, **changes)
    with pytest.raises(ValueError):
        defaults(provider_root)


def test_two_providers_are_refused(provider_root):
    providers = provider_root / "models/providers"
    shutil.copytree(providers / "usai", providers / "other")
    with pytest.raises(ValueError, match="more than one provider"):
        defaults(provider_root)


def test_install_then_first_run(tmp_path, upstream, provider_root):
    home, project = tmp_path / "home", tmp_path / "project"
    result = install(home, upstream)
    assert (result.returncode, result.stderr) == (0, "")
    project.mkdir()
    (project / "json.py").write_text("raise SystemExit('the project was imported')")

    result = launch(home, "do", "this", cwd=project, ACQ_PROVIDER_INPUT_ROOT=str(provider_root))
    assert result.returncode == 0, result.stderr
    out = json.loads(result.stdout)
    assert out["argv"] == ["do", "this"]
    assert out["defaults"]["key"] == "USAI_API_KEY"


def test_an_existing_config_is_not_read_over(tmp_path, upstream, provider_root):
    home = tmp_path / "home"
    install(home, upstream)
    (home / ".mote").mkdir()
    (home / ".mote/config.json").write_text("{}")
    edit(provider_root, "facts.json", apiProtocol="anthropic")  # would be refused if it were read
    result = launch(home, ACQ_PROVIDER_INPUT_ROOT=str(provider_root))
    assert json.loads(result.stdout)["defaults"]["provider"] == "anthropic"


def test_bad_input_stops_the_first_run_with_a_message(tmp_path, upstream, provider_root):
    home = tmp_path / "home"
    install(home, upstream)
    (provider_root / "models/providers/usai/facts.json").write_text("[]")
    result = launch(home, ACQ_PROVIDER_INPUT_ROOT=str(provider_root))
    assert result.returncode == 1
    assert "cannot use acq's provider input" in result.stderr
    assert "Traceback" not in result.stderr


def test_a_second_start_keeps_local_work(tmp_path, upstream):
    home = tmp_path / "home"
    install(home, upstream)
    changed = home / ".local/share/mote/src/mote/cli.py"
    changed.write_text("# a fix")
    assert install(home, upstream, MOTE_KIT_REF="0" * 40).returncode == 0
    assert changed.read_text() == "# a fix"


@pytest.mark.parametrize("ref", ["main", "abc123", "0" * 40, "--upload-pack=x"])
def test_a_ref_that_cannot_be_fetched_does_not_stop_the_sandbox(tmp_path, upstream, ref):
    home = tmp_path / "home"
    result = install(home, upstream, MOTE_KIT_REF=ref)
    assert result.returncode == 0
    assert "mote is not available" in result.stderr
    assert not (home / ".local/share/mote/src").exists()
    assert "not installed" in launch(home).stderr


def test_proxy_ca_reaches_mote_and_a_bad_one_is_reported(tmp_path, upstream):
    home = tmp_path / "home"
    install(home, upstream, PROXY_CA_CERT_B64=base64.b64encode(b"PROXY CA\n").decode())
    bundle = home / ".local/state/mote-kit/ca-bundle.pem"
    assert bundle.read_text().startswith("PROXY CA\n")
    assert json.loads(launch(home).stdout)["ca"] == str(bundle)

    assert "not valid base64" in install(home, upstream, PROXY_CA_CERT_B64="!!!").stderr
    assert not bundle.exists()


def test_pin_is_a_full_commit_id():
    line = next(x for x in INSTALL.read_text().splitlines() if x.startswith("ref="))
    pin = line.split(":-")[1].rstrip('}"')
    assert len(pin) == 40
    assert set(pin) <= set("0123456789abcdef")
