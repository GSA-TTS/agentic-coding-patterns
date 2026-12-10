"""Native discovery, path isolation and service ownership regressions."""

import ast
import os
import shutil
import subprocess
import sys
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

    def health(self, version="2.4.3", status=200, unsafe=False, connect=False, owned=True, links=1):
        source = (HOME / "openchamber-health.mjs").read_text()
        # Mock filesystem and transport; never create a live credential or listener.
        source = source.replace("import fs from 'node:fs';", "")
        source = source.replace("import { spawn } from 'node:child_process';", "")
        prelude = (
            """
          const fs = {
            statfsSync: () => ({type: 0x01021994}),
            lstatSync: file => ({uid: process.getuid(), nlink: LINKS, mode: file.endsWith('.json') ? MODE : 0o700,
              isSymbolicLink: () => false,
              isDirectory: () => !file.endsWith('.json'), isFile: () => file.endsWith('.json')}),
            readFileSync: file => file.endsWith('/status') ? 'PPid: 42\\n'
              : file.endsWith('/cmdline') ? OWNER
              : JSON.stringify({pid: 99, password: 'offline-credential-xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx'})
          };
          globalThis.fetch = async (url, options) => {
            if (url !== 'http://127.0.0.1:4096/api/info' || options.redirect !== 'error'
                || !options.signal || !options.headers.Authorization.startsWith('Basic ')) throw Error('Bad request');
            return {ok: STATUS === 200, status: STATUS, json: async () => ({pid: 99, version: VERSION})};
          };
          function spawn(binary, args, options) {
            if (binary !== '/usr/local/bin/opencode' || args[0] !== '--server'
                || args[1] !== 'http://127.0.0.1:4096' || args.some(x=>x.includes('offline-credential'))
                || !options.env.OPENCODE_PASSWORD) throw Error('unsafe client launch');
            console.log('client launched explicitly');
            return {on:()=>{}};
          }
        """.replace("MODE", "0o644" if unsafe else "0o600")
            .replace("STATUS", str(status))
            .replace("VERSION", repr(version))
        )
        prelude = prelude.replace("OWNER", repr("supervisor:opencode-serve" if owned else "unrelated"))
        prelude = prelude.replace("LINKS", str(links))
        if connect:
            prelude += "process.argv[2]='--connect';\n"
        return run(["node", "--input-type=module", "-e", prelude + source])

    def test_client_connect_requires_owned_server_and_explicit_endpoint(self):
        result = self.health(connect=True)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stdout, "client launched explicitly\n")
        result = self.health(connect=True, owned=False)
        self.assertNotEqual(result.returncode, 0)
        self.assertEqual(result.stdout, "")

    def test_early_wrapper_waits_before_client_dispatch(self):
        # Real wrapper execution with a synthetic health transition. No listener
        # or credential is created; the client must not run on the failed probe.
        with tempfile.TemporaryDirectory(prefix="openchamber-early-tui-") as directory:
            root = Path(directory)
            (root / "openchamber-auth.sh").write_bytes((HOME / "openchamber-auth.sh").read_bytes())
            binary = root / "bin/node"
            binary.parent.mkdir()
            binary.write_text(
                "#!/bin/sh\n"
                'case "$1" in\n'
                "  *runtime.mjs) exit 0 ;;\n"
                "  *health.mjs)\n"
                '    if [ "${2:-}" = --connect ]; then\n'
                '      [ -f "$HOME/ready" ] || exit 99\n'
                '      echo client >> "$HOME/events"; exit 0\n'
                "    fi\n"
                '    if [ ! -f "$HOME/ready" ]; then\n'
                '      echo waiting >> "$HOME/events"; touch "$HOME/ready"; exit 1\n'
                "    fi\n"
                '    echo healthy >> "$HOME/events"; exit 0 ;;\n'
                "esac\nexit 98\n"
            )
            binary.chmod(0o700)
            # Host-only fixture supplies the pinned binary path; never depend on
            # a sandbox Linux installation being present on the macOS host.
            pinned = root / "pinned-opencode"
            pinned.write_text("#!/bin/sh\nexit 0\n")
            pinned.chmod(0o700)
            wrapper = root / "wrapper"
            wrapper.write_text(
                (HOME / ".local/bin/opencode")
                .read_text()
                .replace('real_opencode="/usr/local/bin/opencode"', f'real_opencode="{pinned}"')
            )
            result = run(
                ["sh", str(wrapper)],
                {"HOME": directory, "PATH": f"{binary.parent}:{os.environ['PATH']}"},
            )
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertEqual((root / "events").read_text().splitlines(), ["waiting", "healthy", "client"])

    def test_health_checks_native_registration_and_compatibility(self):
        for version in ("2.2.4", "2.4.3"):
            result = self.health(version)
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertEqual(result.stdout, "yes\n")
        for version in ("2.0.30", "2.2.3", "3.0.0", "invalid", "2.2.4-rc.1", "02.02.04", "2.2.4-.."):
            self.assertNotEqual(self.health(version).returncode, 0)

    def test_health_rejects_unsafe_registration_and_unauthorized(self):
        for result in (self.health(unsafe=True), self.health(status=401), self.health(links=2)):
            self.assertNotEqual(result.returncode, 0)
            self.assertEqual(result.stdout, "")
            self.assertNotIn("offline-credential", result.stderr)

    def test_automatic_startup_and_tui_share_native_service(self):
        spec = (KIT / "spec.yaml").read_text()
        startup = (HOME / "openchamber-start.sh").read_text()
        wrapper = (HOME / ".local/bin/opencode").read_text()
        self.assertIn("sh /home/agent/openchamber-start.sh &", spec)
        controller = (HOME / "openchamber-process.py").read_text()
        parsed = ast.parse(controller)
        commands = [node for node in ast.walk(parsed) if isinstance(node, ast.List)]
        self.assertTrue(
            any(
                [item.value for item in node.elts if isinstance(item, ast.Constant)][-7:]
                == ["/usr/local/bin/opencode", "serve", "--service", "--hostname", "0.0.0.0", "--port", "4096"]  # noqa: S104
                for node in commands
            )
        )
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
        module = (HOME / "openchamber-runtime.mjs").as_uri()
        script = """
          import {privateDirectory} from MODULE;
          const cases = [
            {mode: 0o700, uid: process.getuid(), type: 0x01021994, directory: true, link: false},
            {mode: 0o755, uid: process.getuid(), type: 0x01021994, directory: true, link: false},
            {mode: 0o700, uid: process.getuid()+1, type: 0x01021994, directory: true, link: false},
            {mode: 0o700, uid: process.getuid(), type: 0, directory: true, link: false},
            {mode: 0o700, uid: process.getuid(), type: 0x01021994, directory: true, link: true},
            {mode: 0o700, uid: process.getuid(), type: 0x01021994, directory: false, link: false}
          ];
          for (const [index, item] of cases.entries()) {
            const fs = {
              mkdirSync: () => { const error = Error(); error.code='EEXIST'; throw error; },
              lstatSync: () => ({...item, isDirectory:()=>item.directory, isSymbolicLink:()=>item.link}),
              statfsSync: () => ({type:item.type})
            };
            let accepted = false;
            try { privateDirectory('/scratch', fs); accepted=true; } catch {}
            if (accepted !== (index===0)) throw Error('storage case failed: '+index);
          }
        """.replace("MODULE", repr(module))
        result = run(["node", "--input-type=module", "-e", script])
        self.assertEqual(result.returncode, 0, result.stderr)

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

    @unittest.skipUnless(
        sys.platform == "linux" and shutil.which("setsid"),
        "real process-group cleanup requires Linux setsid; run in the guest",
    )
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

    @unittest.skipUnless(
        sys.platform == "linux" and shutil.which("setsid"),
        "real descendant cleanup requires Linux setsid and procfs; run in the guest",
    )
    def test_supervisor_bounds_term_ignoring_child_and_descendant(self):
        with tempfile.TemporaryDirectory(prefix="openchamber-stubborn-") as directory:
            pidfile = Path(directory) / "child.pid"
            descendant = Path(directory) / "descendant.pid"
            process = subprocess.Popen(
                [
                    "sh",
                    str(HOME / "openchamber-supervise.sh"),
                    "supervisor:test",
                    "5",
                    "sh",
                    "-c",
                    'trap "" TERM; echo "$$" > "$1"; setsid sleep 60 & echo "$!" > "$2"; wait',
                    "stubborn-test",
                    str(pidfile),
                    str(descendant),
                ],
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL,
            )
            try:
                deadline = time.monotonic() + 5
                while not descendant.exists() and time.monotonic() < deadline:
                    time.sleep(0.01)
                self.assertTrue(descendant.exists())
                process.terminate()
                process.wait(timeout=8)
                for file in (pidfile, descendant):
                    pid = int(file.read_text())
                    status = Path(f"/proc/{pid}/stat")
                    if status.exists():
                        self.assertEqual(status.read_text().split()[2], "Z")
            finally:
                if process.poll() is None:
                    process.kill()
                    process.wait(timeout=5)


if __name__ == "__main__":
    unittest.main()
