"""Native discovery, path isolation and service ownership regressions."""

import os
import subprocess
import tempfile
import time
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
KIT = ROOT / "integrations/isolation/acq-kits/openchamber"
HOME = KIT / "files/home"


def run(command, env=None):
    return subprocess.run(
        command,
        env={**os.environ, **(env or {})},
        stdin=subprocess.DEVNULL,
        capture_output=True,
        text=True,
        timeout=10,
        check=False,
    )


class OpenChamberAuthTests(unittest.TestCase):
    def test_discovery_context_preserves_provider_config_and_data(self):
        with tempfile.TemporaryDirectory(prefix="openchamber-paths-") as directory:
            root = Path(directory)
            binary = root / "node"
            binary.write_text("#!/bin/sh\nexit 0\n")
            binary.chmod(0o700)
            result = run(
                [
                    "sh",
                    "-c",
                    '. "$1"; openchamber_auth || exit 1; '
                    '[ "$OPENCHAMBER_SOURCE_CONFIG" = /provider-config/opencode ] && '
                    '[ "$OPENCODE_CONFIG_DIR" = "/dev/shm/acq-openchamber-$(id -u)/config/opencode" ] && '
                    '[ "$XDG_DATA_HOME" = /existing-data ] && '
                    '[ "$XDG_STATE_HOME" = "/dev/shm/acq-openchamber-$(id -u)/state" ] && '
                    '[ -z "${OPENCODE_PASSWORD:-}" ] && [ -z "${OPENCODE_SERVER_PASSWORD:-}" ]',
                    "context-test",
                    str(HOME / "openchamber-auth.sh"),
                ],
                {
                    "HOME": directory,
                    "PATH": f"{root}:{os.environ['PATH']}",
                    "XDG_CONFIG_HOME": "/provider-config",
                    "XDG_DATA_HOME": "/existing-data",
                    "OPENCODE_PASSWORD": "synthetic-only",
                    "OPENCODE_SERVER_PASSWORD": "synthetic-only",
                },
            )
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertEqual(result.stdout + result.stderr, "")

    def health(self, version="2.4.3", status=200, unsafe=False):
        source = (HOME / "openchamber-health.mjs").read_text()
        # Mock filesystem and transport; never create a live credential or listener.
        source = source.replace("import fs from 'node:fs';", "")
        prelude = (
            """
          const fs = {
            statfsSync: () => ({type: 0x01021994}),
            lstatSync: file => ({uid: process.getuid(), mode: file.endsWith('.json') ? MODE : 0o700,
              isDirectory: () => !file.endsWith('.json'), isFile: () => file.endsWith('.json')}),
            readFileSync: () => JSON.stringify({password: 'offline-credential-xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx'})
          };
          globalThis.fetch = async (url, options) => {
            if (url !== 'http://127.0.0.1:4096/api/info' || options.redirect !== 'error'
                || !options.signal || !options.headers.Authorization.startsWith('Basic ')) throw Error('Bad request');
            return {ok: STATUS === 200, status: STATUS, json: async () => ({version: VERSION})};
          };
        """.replace("MODE", "0o644" if unsafe else "0o600")
            .replace("STATUS", str(status))
            .replace("VERSION", repr(version))
        )
        return run(["node", "--input-type=module", "-e", prelude + source])

    def test_health_checks_native_registration_and_compatibility(self):
        for version in ("2.2.4", "2.4.3"):
            result = self.health(version)
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertEqual(result.stdout, "yes\n")
        for version in ("2.0.30", "2.2.3", "3.0.0", "invalid"):
            self.assertNotEqual(self.health(version).returncode, 0)

    def test_health_rejects_unsafe_registration_and_unauthorized(self):
        for result in (self.health(unsafe=True), self.health(status=401)):
            self.assertNotEqual(result.returncode, 0)
            self.assertEqual(result.stdout, "")
            self.assertNotIn("offline-credential", result.stderr)

    def test_automatic_startup_and_tui_share_native_service(self):
        spec = (KIT / "spec.yaml").read_text()
        startup = (HOME / "openchamber-start.sh").read_text()
        wrapper = (HOME / ".local/bin/opencode").read_text()
        self.assertIn("sh /home/agent/openchamber-start.sh &", spec)
        self.assertIn("opencode serve --service", startup)
        self.assertIn("--prepare-ui", startup)
        self.assertLess(startup.index("prerequisite_wait=0"), startup.index("openchamber_auth || exit 1"))
        self.assertIn('"$prerequisite_wait" -ge 120', startup)
        self.assertIn('"$source_config/opencode.jsonc"', startup)
        self.assertIn("openchamber_auth || exit 1", wrapper)
        self.assertNotIn("getpass", (KIT / "scripts/launch").read_text())
        self.assertNotIn("OPENCODE_SKIP_START=true", startup)
        for name in ("runtime.mjs", "auth.sh", "health.mjs", "supervise.sh"):
            self.assertIn(f"source: files/home/openchamber-{name}", spec)

    def test_runtime_requires_tmpfs_and_private_modes(self):
        source = (HOME / "openchamber-runtime.mjs").read_text()
        self.assertIn("0x01021994", source)
        self.assertIn("0o700", source)
        self.assertIn("useGlobalOpenCodeService: true", source)
        self.assertNotIn("password:", source)

    def test_projection_preserves_resources_and_excludes_service_metadata(self):
        with tempfile.TemporaryDirectory(prefix="openchamber-projection-") as directory:
            root = Path(directory)
            source = root / "source"
            target = root / "target"
            source.mkdir()
            target.mkdir(mode=0o700)
            (source / "opencode.jsonc").write_text('{"model":"fixture/model"}')
            (source / "agents").mkdir()
            (source / "agents/reviewer.md").write_text("Synthetic reviewer fixture")
            (source / "service.json").write_text("Excluded metadata fixture")
            (source / "service-beta.json").write_text("Excluded metadata fixture")
            script = (
                'import {projectConfiguration} from "' + (HOME / "openchamber-projection.mjs").as_uri() + '"; '
                "projectConfiguration(process.argv[1], process.argv[2]);"
            )
            result = run(["node", "--input-type=module", "-e", script, str(source), str(target)])
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertTrue((target / "opencode.jsonc").is_symlink())
            self.assertEqual((target / "agents/reviewer.md").read_text(), "Synthetic reviewer fixture")
            self.assertFalse((target / "service.json").exists())
            self.assertFalse((target / "service-beta.json").exists())
            # Native metadata remains a real private file, never a source link.
            metadata = target / "service.json"
            metadata.write_text("Native metadata fixture")
            metadata.chmod(0o600)
            result = run(["node", "--input-type=module", "-e", script, str(source), str(target)])
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertFalse(metadata.is_symlink())
            (source / "opencode.jsonc").unlink()
            result = run(["node", "--input-type=module", "-e", script, str(source), str(target)])
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertFalse((target / "opencode.jsonc").is_symlink())

    def test_projection_refuses_collisions_and_service_symlinks(self):
        with tempfile.TemporaryDirectory(prefix="openchamber-collision-") as directory:
            root = Path(directory)
            source = root / "source"
            target = root / "target"
            source.mkdir()
            target.mkdir()
            script = (
                'import {projectConfiguration} from "' + (HOME / "openchamber-projection.mjs").as_uri() + '"; '
                "projectConfiguration(process.argv[1], process.argv[2]);"
            )
            collision = target / "opencode.json"
            collision.write_text("Unexpected file")
            result = run(["node", "--input-type=module", "-e", script, str(source), str(target)])
            self.assertNotEqual(result.returncode, 0)
            self.assertEqual(collision.read_text(), "Unexpected file")
            collision.unlink()
            (target / "service.json").symlink_to(source / "service.json")
            result = run(["node", "--input-type=module", "-e", script, str(source), str(target)])
            self.assertNotEqual(result.returncode, 0)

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


if __name__ == "__main__":
    unittest.main()
