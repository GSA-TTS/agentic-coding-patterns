"""Linux service ownership: pidfd signalling and subreaper descendant cleanup."""

import ctypes
import os
import select
import signal
import subprocess
import sys
import time
from contextlib import suppress
from pathlib import Path

stopping = False
workers = []


def request_stop(_number, _frame):
    global stopping
    stopping = True


def initialize():
    if not hasattr(os, "pidfd_open") or not hasattr(signal, "pidfd_send_signal"):
        raise RuntimeError("pidfd support required")
    # PR_SET_CHILD_SUBREAPER: orphaned descendants become our direct children.
    if ctypes.CDLL(None, use_errno=True).prctl(36, 1, 0, 0, 0) != 0:
        raise RuntimeError("subreaper support required")
    for number in (signal.SIGINT, signal.SIGTERM, signal.SIGHUP):
        signal.signal(number, request_stop)


def direct_children():
    return [int(pid) for pid in Path(f"/proc/self/task/{os.getpid()}/children").read_text().split()]


def send(handle, number):
    # An exited held process is harmless; never fall back to a numeric PID.
    with suppress(ProcessLookupError):
        signal.pidfd_send_signal(handle, number)


def cleanup():
    handles = {}
    deadline = time.monotonic() + 5
    hard_deadline = deadline + 3
    try:
        while time.monotonic() < hard_deadline:
            # Only direct children are opened. Their PIDs cannot be reused before
            # this parent reaps them. Subreaper adoption also captures setsid escapees.
            for pid in direct_children():
                if pid not in handles:
                    handles[pid] = os.pidfd_open(pid)
                    send(handles[pid], signal.SIGTERM)
                if time.monotonic() >= deadline:
                    send(handles[pid], signal.SIGKILL)
            for pid, handle in list(handles.items()):
                if select.select([handle], [], [], 0)[0]:
                    os.waitpid(pid, 0)
                    os.close(handle)
                    del handles[pid]
            if not handles and not direct_children():
                return
            time.sleep(0.02)
        raise RuntimeError("owned child cleanup deadline exceeded")
    finally:
        for handle in handles.values():
            os.close(handle)


def service(command, delay):
    while not stopping:
        # Supervisor argv is provided by the kit, never interpreted by a shell.
        child = subprocess.Popen(command, start_new_session=True)  # noqa: S603
        handle = os.pidfd_open(child.pid)
        try:
            # Do not reap before cleanup has acquired handles for adopted children.
            while not stopping and not select.select([handle], [], [], 0.1)[0]:
                pass
        finally:
            os.close(handle)
            cleanup()
        until = time.monotonic() + delay
        while not stopping and time.monotonic() < until:
            time.sleep(0.05)


def pair():
    home = Path(os.environ["HOME"])
    helper = home / "openchamber-process.py"
    delay = os.environ.get("OPENCHAMBER_RESTART_DELAY", "5")
    if not 0 <= float(delay) <= 60:
        raise ValueError("invalid restart delay")
    log = home / ".local/state/openchamber/opencode-serve.log"
    log.parent.mkdir(parents=True, exist_ok=True)
    with log.open("a") as serve_log, (log.parent / "openchamber.log").open("a") as ui_log:
        # Retain Popen objects: their destructors must not reap children before
        # the pidfd controller has completed descendant adoption and cleanup.
        workers.append(
            subprocess.Popen(  # noqa: S603 — fixed kit-owned supervisor argv
                [
                    sys.executable,
                    str(helper),
                    "supervisor:opencode-serve",
                    delay,
                    "/usr/local/bin/opencode",
                    "serve",
                    "--service",
                    "--hostname",
                    "0.0.0.0",  # noqa: S104
                    "--port",
                    "4096",
                ],
                stdout=serve_log,
                stderr=serve_log,
            )
        )
        deadline = time.monotonic() + 120
        while not stopping:
            probe = subprocess.Popen(  # noqa: S603 — fixed health helper argv
                ["node", str(home / "openchamber-health.mjs")],  # noqa: S603, S607
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL,
            )
            try:
                ready = probe.wait(timeout=5) == 0
            except subprocess.TimeoutExpired:
                # Probe is still our unreaped child; acquire a pidfd before killing.
                with_pidfd = os.pidfd_open(probe.pid)
                send(with_pidfd, signal.SIGKILL)
                os.close(with_pidfd)
                probe.wait()
                ready = False
            if ready:
                break
            if time.monotonic() >= deadline:
                raise RuntimeError("service readiness timed out")
            time.sleep(0.2)
        if not stopping:
            env = {**os.environ, "OPENCHAMBER_ALLOW_UNAUTHENTICATED_LAN": "true"}
            workers.append(
                subprocess.Popen(  # noqa: S603 — fixed kit-owned UI supervisor argv
                    [
                        sys.executable,
                        str(helper),
                        "supervisor:openchamber",
                        delay,
                        "openchamber",  # noqa: S603
                        "--lan",
                        "--port",
                        os.environ.get("OPENCHAMBER_PORT", "3000"),
                        "--foreground",
                    ],
                    env=env,
                    stdout=ui_log,
                    stderr=ui_log,
                )
            )
        while not stopping:
            time.sleep(0.1)


def main():
    initialize()
    try:
        if sys.argv[1:] == ["--pair"]:
            pair()
        elif len(sys.argv) >= 4 and sys.argv[1].startswith("supervisor:"):
            delay = float(sys.argv[2])
            if not 0 <= delay <= 60:
                raise ValueError("invalid restart delay")
            service(sys.argv[3:], delay)
        else:
            raise ValueError("invalid process-controller arguments")
    finally:
        cleanup()


if __name__ == "__main__":
    try:
        main()
    except Exception:
        print("openchamber: process ownership or cleanup failed", file=sys.stderr)
        raise SystemExit(1) from None
