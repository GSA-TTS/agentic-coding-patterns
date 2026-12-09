---
title: "OpenChamber authenticated sandbox kit"
description: "Explicitly launch OpenChamber and OpenCode with one private runtime credential."
status: draft
tier: 2
---

# OpenChamber authenticated sandbox kit

This opt-in mixin runs one OpenCode server for the OpenChamber browser UI.
Authentication is enabled. **Services no longer auto-start at sandbox creation
or restart**: a host launcher prompts privately and sends the credential over
stdin. No credential is stored by the launcher in files or command arguments.
See the [authentication decision](docs/decisions/shared-server-authentication.md).

## Prerequisites

- Host Python 3.12+, acq, and a sandbox-capable backend.
- Guest Node 22+, `flock`, and the normal acq base-image tools.
- A private local credential: at least 32 letters, digits, underscores or hyphens.
- OpenCode 2.2.4 or newer within 2.x for the tested OpenChamber 2.9.1.

The tested local OpenCode kit pins checksum-verified 2.4.3. acq 4.2.1's built-in
kit installs 2.0.30, which OpenChamber rejects even when its API is healthy.
Do not use an unpinned browser update as a substitute for a compatible kit.

## Quick start

From this repository root on the host, create a **shell** sandbox with explicit
local kits to avoid implicit installation of acq's older OpenCode kit:

```bash
ACQ_BACKEND=msb \
ACQ_EXTRA_KITS="$PWD/integrations/isolation/acq-kits/openchamber" \
acq create --name openchamber-auth-local shell "$PWD" \
  --kit "$PWD/integrations/isolation/acq-kits/opencode"
acq exec openchamber-auth-local -- /usr/local/bin/opencode --version
```

Expected version: `opencode v2.4.3`. Use a **nonempty** local `ACQ_EXTRA_KITS`
selection: an empty value allowed a configured remote OpenChamber extra into
the tested acq sandbox record. That old kit started conflicting services.
Confirm the recorded extras contain only the intended kit before launching.

Preview the launch, then explicitly apply it:

```bash
python3 integrations/isolation/acq-kits/openchamber/scripts/launch openchamber-auth-local
python3 integrations/isolation/acq-kits/openchamber/scripts/launch openchamber-auth-local --apply
```

Enter the credential only at the hidden prompt. The prompt fails closed if echo
cannot be disabled. The guest serializes launches with `flock`; an existing
supervisor or competing launch causes refusal rather than credential adoption.
First launch installs OpenChamber before starting the services.

**Keep this terminal attached.** From a second terminal:

```bash
python3 integrations/isolation/acq-kits/openchamber/scripts/launch openchamber-auth-local --health --apply
acq ports openchamber-auth-local
```

Enter the same credential for health; expected output is `yes`. Open the host
loopback port mapped to guest **3000**, not a guessed host port.

## Shutdown, restart and rotation

Wait for active work to finish, then press Ctrl-C in the launch terminal. The
launcher stops its supervisors, which terminate their owned service children.
Verify both ports closed before assuming cleanup succeeded.

After `acq restart <sandbox>`, services remain stopped until another explicit
launch. Re-enter the credential; nothing persists it for automatic recovery.
To rotate, stop the old launch and relaunch with a new credential. The old value
must receive HTTP 401 when used in a subsequent health probe.

Do not put this local credential in a kit, shell argument, committed file, or
outbound proxy binding. Provider swap-on-the-wire secrets are not interchangeable
with authentication between local processes. Never parse passwords from logs.

## Terminal attachment

The legacy `opencode` wrapper can pass commands through and attach only when a
matching credential is already available in that process's environment. This
kit does **not** provide a private PTY-aware credential handoff for interactive
TUI attachment. Use the browser workflow above; do not treat bare `acq run
opencode` or `acq exec … opencode attach` as the authenticated launch procedure.

## Security and support

OpenCode requires authentication; OpenChamber's UI remains unauthenticated.
Both bind `0.0.0.0` in the guest for backend port publishing, with host loopback
ports. **Use only on a trusted single-tenant host; do not forward the UI to other
users or a wider network.** Server authentication does not protect the UI from
other local users.

The installer script is tag- and checksum-pinned in `openchamber-start.sh`.
The vendor installer resolves the OpenChamber package separately; the installer
pin is not a package-version pin. Compatibility is qualified for 2.9.1 only.
Package pinning remains a separately tracked qualification limitation in the ADR.

| Backend | Evidence |
|---------|----------|
| MSB 0.6.15 / acq 4.2.1 on macOS | Browser connection, prompt submission, shutdown and explicit restart/rotation observed before the final hardening pass; requalification required. |
| SBX | Neutral spec validation only; authenticated lifecycle not qualified. |

A non-secret marker test found stdout but not stdin in a bounded `msb logs`
query. This is not a guarantee about all storage or diagnostic levels. Do not
enable debug/trace logging during credential transfer.

## Verification

```bash
bash integrations/isolation/acq-kits/openchamber/scripts/verify
bash integrations/isolation/acq-kits/openchamber/scripts/verify --sandbox openchamber-auth-local
```

Default verification runs schema and regression checks. Live verification checks
an already-launched sandbox, prompts for an authenticated health probe, and
checks supervisor counts and the UI route. It does not create, restart, or remove
a sandbox, nor prove browser event-stream behavior. Inspect service logs locally
and redact credentials before sharing.

## Files and rationale

- `scripts/launch`: host private prompt and stdin handoff.
- `files/home/openchamber-launch.sh`: guest input validation and attached entrypoint.
- `files/home/openchamber-start.sh`: serialized install and supervisor ownership.
- `files/home/openchamber-supervise.sh`: child lifecycle and respawn.
- `files/home/openchamber-auth.sh`: credential normalization.
- `files/home/openchamber-health.mjs`: authenticated, bounded V2 health probe.
- `spec.yaml`: distributed files, published ports and launch-prerequisite notice.
- [Troubleshooting](TROUBLESHOOTING.md) and [design records](docs/decisions/).
