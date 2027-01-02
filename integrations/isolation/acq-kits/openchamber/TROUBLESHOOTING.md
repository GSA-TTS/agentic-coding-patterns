---
title: "OpenChamber native-service troubleshooting"
description: "Diagnose automatic shared browser/TUI startup without exposing native credentials."
status: draft
tier: 2
---

# Troubleshooting

## Runtime storage unavailable

Startup requires verified tmpfs at `/dev/shm` and an agent-owned `0700` runtime
directory. It refuses an unsafe directory or unavailable storage rather than
writing service credentials to persistent disk. Do not relax these checks.

## Browser has no server or requests an update

Check the pinned binary version and status without printing service files:

```bash
acq exec <sandbox> -- /usr/local/bin/opencode --version
acq exec <sandbox> -- node /home/agent/openchamber-health.mjs
```

OpenChamber 2.9.1 requires OpenCode 2.2.4+ within 2.x. The local OpenCode kit
pins 2.4.3; acq 4.2.1's built-in 2.0.30 is incompatible. Use the explicit local
kit selection in the README, not a browser-driven unpinned update.

Health output `yes` means the private registration authenticated and the API
satisfies the version gate. A UI HTTP 200 alone does not prove upstream health.
Missing registration, bad permissions or unhealthy service fails closed.

## Duplicate or old services

An old remote OpenChamber kit may coexist with the local kit in acq's recorded
extras. Use a nonempty local extra selection and a fresh test sandbox. Do not
adopt old services with unknown credentials or use broad process-kill commands.
Current startup serializes its supervisor using a guest-local lock.

## TUI starts a different server

The normal launcher must execute the OpenChamber wrapper, which sets the same
native service discovery roots as startup. Do not use `--standalone` or an
explicit external URL to test native sharing. Compare authenticated server PID
through both paths without printing the registration password. Report differing
PIDs; a visually working TUI is not evidence of kit-owned server selection.
Session-list synchronization between browser and TUI is not required.

## Installation errors

First startup installs OpenChamber under the agent-owned npm prefix. Node 22+
and trusted proxy/inspection CAs are required for native prebuild downloads.
Inspect install logs locally with redaction. Never bypass TLS verification or
blindly update a checksum after an integrity failure.

## Credentials and logs

Service logs now live under `~/.local/state/openchamber/`: `opencode-serve.log`
and `openchamber.log`. Do not rely on the older `/tmp/openchamber.log` location.
The Linux Python pidfd controller owns shutdown and descendant reaping; a missing
pidfd API or failed subreaper setup must be reported, never bypassed with broad
`pkill` commands or delayed numeric-PID signals.

No user-generated password or prompt is needed. OpenCode manages owner-only
service metadata in guest RAM. Never `cat` its registration/configuration into
logs, or use `opencode service get password` for diagnostics. If credentials are
exposed, stop the test and arrange controlled runtime reset and rotation.

The previous bounded stdin-marker test applies to the historical explicit-launch
implementation, not a guarantee about native service-file retention. Native
permissions, storage, deletion and log safety need live checks on this revision.

## Restart and TUI exit

acq restart should restore the browser and the native service with no password
entry. A TUI exit should not kill the service supervisors. Check actual ports,
process identity and existing session visibility on the target backend. The new
native implementation is not qualified by earlier explicit-launch observations.
