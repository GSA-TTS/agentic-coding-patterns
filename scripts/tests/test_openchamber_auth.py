"""Offline regressions for OpenChamber's shared-server authentication contract."""

import base64
import json
import os
import runpy
import shutil
import subprocess
import tempfile
import unittest
import warnings
from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[2]
KIT = ROOT / "integrations/isolation/acq-kits/openchamber"
HOME = KIT / "files/home"
# Synthetic credential only, never a live service credential.
PASSWORD = "offline-test-credential-" + "x" * 32


def run(command, env=None):
    environment = dict(os.environ)
    environment.pop("OPENCODE_PASSWORD", None)
    environment.pop("OPENCODE_SERVER_PASSWORD", None)
    environment.update(env or {})
    return subprocess.run(
        command, env=environment, stdin=subprocess.DEVNULL, capture_output=True, text=True, timeout=10, check=False
    )


class OpenChamberAuthTests(unittest.TestCase):
    def normalize(self, env):
        return run(
            [
                "sh",
                "-c",
                '. "$1"; openchamber_auth || exit 1; test "$OPENCODE_PASSWORD" = "$OPENCODE_SERVER_PASSWORD"',
                "auth-test",
                str(HOME / "openchamber-auth.sh"),
            ],
            env,
        )

    def test_primary_and_legacy_credentials_normalize_without_output(self):
        for name in ("OPENCODE_PASSWORD", "OPENCODE_SERVER_PASSWORD"):
            with self.subTest(name=name):
                result = self.normalize({name: PASSWORD})
                self.assertEqual(result.returncode, 0, result.stderr)
                self.assertEqual(result.stdout + result.stderr, "")

    def test_invalid_or_conflicting_credentials_fail_without_disclosure(self):
        cases = [
            {},
            {"OPENCODE_PASSWORD": "short"},
            {"OPENCODE_PASSWORD": PASSWORD + " "},
            {"OPENCODE_PASSWORD": PASSWORD + "\n"},
            {"OPENCODE_PASSWORD": PASSWORD, "OPENCODE_SERVER_PASSWORD": PASSWORD + "y"},
        ]
        for env in cases:
            with self.subTest(env_names=list(env)):
                result = self.normalize(env)
                self.assertNotEqual(result.returncode, 0)
                self.assertNotIn(PASSWORD, result.stdout + result.stderr)

    def test_missing_credential_stops_startup_before_install(self):
        with tempfile.TemporaryDirectory(prefix="openchamber-auth-") as directory:
            root = Path(directory)
            (root / "openchamber-auth.sh").write_bytes((HOME / "openchamber-auth.sh").read_bytes())
            result = run(["sh", str(HOME / "openchamber-start.sh")], {"HOME": directory})
            self.assertNotEqual(result.returncode, 0)
            self.assertIn("runtime server credential required", result.stderr)
            self.assertFalse((root / ".local").exists())

    def test_terminal_attach_inherits_normalized_credential(self):
        with tempfile.TemporaryDirectory(prefix="openchamber-wrapper-") as directory:
            root = Path(directory)
            wrapper = root / ".local/bin/opencode"
            wrapper.parent.mkdir(parents=True)
            wrapper.write_bytes((HOME / ".local/bin/opencode").read_bytes())
            (root / "openchamber-auth.sh").write_bytes((HOME / "openchamber-auth.sh").read_bytes())
            binary = root / "bin/opencode"
            binary.parent.mkdir()
            binary.write_text(
                '#!/bin/sh\n[ "$1" = attach ] && '
                '[ -n "$OPENCODE_PASSWORD" ] && '
                '[ "$OPENCODE_PASSWORD" = "$OPENCODE_SERVER_PASSWORD" ]\n'
            )
            binary.chmod(0o700)
            env = {
                "HOME": directory,
                "PATH": f"{binary.parent}:{os.environ['PATH']}",
                "OPENCODE_SERVER_PASSWORD": PASSWORD,
            }
            result = run(["sh", str(wrapper), "attach", "http://127.0.0.1:4096"], env)
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertEqual(result.stdout + result.stderr, "")

    def health(self, status=200, body=None, env=None, throws=False):
        source = (HOME / "openchamber-health.mjs").read_text()
        expected = "Basic " + base64.b64encode(f"opencode:{PASSWORD}".encode()).decode()
        stub = (
            "globalThis.fetch = async (url, options) => {"
            "if (url !== 'http://127.0.0.1:4096/api/info') throw Error('wrong route');"
            f"if (options.headers.Authorization !== {json.dumps(expected)}) throw Error('wrong auth');"
            "if (!options.signal) throw Error('unbounded request');"
            "if (options.redirect !== 'error') throw Error('redirects permitted');"
            + ("throw Error('synthetic failure');" if throws else "")
            + f"return {{ok: {str(status == 200).lower()}, status: {status}, "
            + f"json: async () => ({json.dumps(body or {'version': '2.4.3'})})}}; }};\n"
        )
        return run(
            ["node", "--input-type=module", "-e", stub + source],
            {"OPENCODE_PASSWORD": PASSWORD} if env is None else env,
        )

    def test_health_authenticates_v2(self):
        for env in ({"OPENCODE_PASSWORD": PASSWORD}, {"OPENCODE_SERVER_PASSWORD": PASSWORD}):
            result = self.health(env=env)
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertEqual(result.stdout, "yes\n")
            self.assertEqual(result.stderr, "")

    def test_health_rejects_unauthorized_invalid_and_unavailable(self):
        for options in ({"status": 401}, {"body": {"version": "1.0.0"}}, {"throws": True}, {"env": {}}):
            with self.subTest(options=list(options)):
                result = self.health(**options)
                self.assertNotEqual(result.returncode, 0)
                self.assertEqual(result.stdout, "")
                self.assertNotIn(PASSWORD, result.stderr)
        self.assertIn("HTTP 401", self.health(status=401).stderr)

    def test_health_enforces_openchamber_minimum_version(self):
        for version in ("2.0.30", "2.2.3", "1.99.0", "3.0.0", "invalid"):
            with self.subTest(version=version):
                result = self.health(body={"version": version})
                self.assertNotEqual(result.returncode, 0)
                self.assertEqual(result.stdout, "")
        for version in ("2.2.4", "2.3.0", "2.4.3"):
            with self.subTest(version=version):
                result = self.health(body={"version": version})
                self.assertEqual(result.returncode, 0, result.stderr)
                self.assertEqual(result.stdout, "yes\n")
        self.assertIn("2.2.4", self.health(body={"version": "2.0.30"}).stderr)

    def test_helpers_are_distributed_and_v2_probe_is_wired(self):
        spec = (KIT / "spec.yaml").read_text()
        for name in ("openchamber-auth.sh", "openchamber-health.mjs"):
            self.assertIn(f"source: files/home/{name}", spec)
        wrapper = (HOME / ".local/bin/opencode").read_text()
        verify = (KIT / "scripts/verify").read_text()
        self.assertNotIn("/global/health", wrapper + verify)
        self.assertIn('node "$HOME/openchamber-health.mjs"', wrapper + verify)
        startup = (HOME / "openchamber-start.sh").read_text()
        self.assertLess(startup.index("openchamber_auth || exit 1"), startup.index("NPM_BIN="))
        self.assertIn("OPENCODE_SKIP_START=true", startup)

    def test_host_launcher_defaults_to_preview(self):
        result = run(["python3", str(KIT / "scripts/launch"), "test-sandbox"])
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("Preview:", result.stdout)
        self.assertIn("--apply", result.stdout)

    def test_private_prompt_refuses_echo_fallback(self):
        module = runpy.run_path(str(KIT / "scripts/launch"))
        getpass = module["getpass"]

        def fallback(_prompt):
            warnings.warn("No echo control", getpass.GetPassWarning, stacklevel=2)
            self.fail("echoed-input fallback was reached")

        with patch.object(getpass, "getpass", fallback), self.assertRaises(getpass.GetPassWarning):
            module["private_password"]("Test prompt")

    @unittest.skipUnless(shutil.which("flock"), "real flock integration requires flock on the test host")
    def test_competing_launch_refused_before_install(self):
        with tempfile.TemporaryDirectory(prefix="openchamber-lock-") as directory:
            root = Path(directory)
            (root / "openchamber-auth.sh").write_bytes((HOME / "openchamber-auth.sh").read_bytes())
            with (root / ".openchamber-launch.lock").open("w") as lock:
                import fcntl

                fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
                result = run(
                    ["sh", str(HOME / "openchamber-start.sh")],
                    {"HOME": directory, "OPENCODE_PASSWORD": PASSWORD, "OPENCHAMBER_ATTACHED_LAUNCH": "1"},
                )
            self.assertNotEqual(result.returncode, 0)
            self.assertIn("another launch owns the lock", result.stderr)
            self.assertFalse((root / ".local").exists())

    def test_launch_reports_lock_refusal_on_every_host(self):
        # Portable control-flow test, distinct from the real flock integration.
        with tempfile.TemporaryDirectory(prefix="openchamber-lock-refusal-") as directory:
            root = Path(directory)
            (root / "openchamber-auth.sh").write_bytes((HOME / "openchamber-auth.sh").read_bytes())
            binary = root / "bin/flock"
            binary.parent.mkdir()
            binary.write_text("#!/bin/sh\nexit 1\n")
            binary.chmod(0o700)
            result = run(
                ["sh", str(HOME / "openchamber-start.sh")],
                {
                    "HOME": directory,
                    "PATH": f"{binary.parent}:{os.environ['PATH']}",
                    "OPENCODE_PASSWORD": PASSWORD,
                    "OPENCHAMBER_ATTACHED_LAUNCH": "1",
                },
            )
            self.assertNotEqual(result.returncode, 0)
            self.assertIn("another launch owns the lock", result.stderr)
            self.assertFalse((root / ".local").exists())

    def test_supervisor_terminates_owned_child(self):
        with tempfile.TemporaryDirectory(prefix="openchamber-child-") as directory:
            pidfile = Path(directory) / "child.pid"
            process = subprocess.Popen(
                [
                    "sh",
                    str(HOME / "openchamber-supervise.sh"),
                    "supervisor:test",
                    "5",
                    "sh",
                    "-c",
                    'echo "$$" > "$1"; exec sleep 60',
                    "child-test",
                    str(pidfile),
                ],
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL,
            )
            try:
                import time

                deadline = time.monotonic() + 5
                while not pidfile.exists() and time.monotonic() < deadline:
                    time.sleep(0.01)
                self.assertTrue(pidfile.exists())
                child_pid = int(pidfile.read_text())
                process.terminate()
                process.wait(timeout=5)
                with self.assertRaises(ProcessLookupError):
                    os.kill(child_pid, 0)
            finally:
                if process.poll() is None:
                    process.terminate()
                    process.wait(timeout=5)

    def test_guest_handoff_rejects_eof_without_starting(self):
        result = run(["sh", str(HOME / "openchamber-launch.sh"), "--health"])
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("handoff ended", result.stderr)

    def test_automatic_startup_only_reports_prerequisite(self):
        spec = (KIT / "spec.yaml").read_text()
        self.assertNotIn("sh /home/agent/openchamber-start.sh &", spec)
        self.assertIn("services are not auto-started", spec)
        self.assertIn("source: files/home/openchamber-launch.sh", spec)


if __name__ == "__main__":
    unittest.main()
