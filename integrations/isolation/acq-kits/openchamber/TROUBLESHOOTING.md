---
title: "OpenChamber authentication troubleshooting"
description: "Diagnose explicit-launch, version, installation and lifecycle failures without exposing credentials."
status: draft
tier: 2
---

# OpenChamber troubleshooting

Use the [explicit launch procedure](README.md#quick-start). Older automatic-start
and passwordless terminal instructions do not apply to this kit.

## Existing supervisor or competing launch

The launcher refuses an existing supervisor or a held guest-local launch lock.
Do not bypass the guard or kill all matching processes. Check whether a launch
terminal is already attached. An earlier acq sandbox may record both a remote
OpenChamber extra and a local kit; replaying the remote kit can start services
before the local files are applied. Use a fresh sandbox with a **nonempty local
extra selection** as shown in the README, not `ACQ_EXTRA_KITS=""`.

## Browser loads but OpenCode is unavailable

OpenChamber's own HTTP 200 does not prove its upstream connection works.
Run a private authenticated probe from the host repository root:

```bash
python3 integrations/isolation/acq-kits/openchamber/scripts/launch <sandbox> --health --apply
```

- `yes`: the server authenticates and satisfies the tested version minimum.
- HTTP 401: the supplied credential differs from the running server's credential.
- Incompatible server: OpenChamber 2.9.1 requires OpenCode 2.2.4+ within 2.x.
- Unavailable or invalid: inspect service state locally; do not assume a key error.

For a 401, stop the owning launch and restart both services with the same new
credential. Do not disable authentication or retrieve a generated password from
logs. A password printed or pasted into a diagnostic is exposed; replace it.

## OpenCode update prompt

acq 4.2.1's built-in OpenCode kit installs 2.0.30. Use the shell-sandbox route
with the local OpenCode kit (2.4.3) in the README, preserving checksum-verified
installation and avoiding a second implicit installer. The browser update button
is not the qualified kit installation route.

## Nothing starts after creation or restart

This is intentional: startup reports a prerequisite and does not start services.
Launch explicitly with `scripts/launch <sandbox> --apply`, enter the private
credential, and keep the terminal attached. Restart does not retain credentials.
If `flock` is absent, use a base image providing it; do not bypass serialization.

## Installation failure

First launch downloads the pinned installer and installs OpenChamber unprivileged
under the agent-owned npm prefix. An explicit launch fails if installation does
not produce a runnable UI. Inspect `/tmp/openchamber-install.log` locally.

On inspected networks, pair with the normal CA kit. Native-module prebuild
downloads need the declared GitHub asset hosts and trusted proxy/inspection CAs.
Do not disable TLS checks or add a compiler/download fallback to evade failure.
Node must be 22 or newer. A checksum mismatch must be investigated, not repaired
by blindly trusting the newly downloaded bytes.

## Port mapping or browser failure

```bash
acq ports <sandbox>
```

Use the host loopback port mapped to guest 3000. Guest 4096 is the authenticated
OpenCode server, not the OpenChamber UI. Never expose either mapped port on a
wider interface. A mapping does not imply a listening service.

## Shutdown and restart verification

Ctrl-C should return the attached launcher promptly and close both guest ports.
The hardened supervisors terminate their children before releasing launch
ownership. If shutdown hangs or a port remains open, stop testing and report
only sanitized process metadata; do not start a second launch over it.

Restart the test sandbox only after preserving work, check that no services
auto-started, and re-enter a new credential. The new health probe should pass;
the previous credential should fail with HTTP 401. Confirm browser reconnection
separately. SBX lifecycle is not qualified by the MSB observations.

## Logs and private input

Service logs are `/tmp/openchamber.log` and
`~/.local/state/openchamber/opencode-serve.log`. Inspect them locally, never dump
them into shared diagnostics without redaction. Old logs may contain generated
server passwords. Do not enable shell tracing or backend debug/trace levels
during credential handoff. The private prompt refuses echoed-input fallback.

The bounded MSB marker test observed stdout but not stdin in captured logs.
This does not establish that all backend storage or diagnostic levels omit stdin.

## Interactive TUI

Private interactive credential handoff is not implemented. The legacy wrapper
requires a matching credential already in its environment and is not the browser
launch entrypoint. Do not put credentials on command arguments to make it work.
