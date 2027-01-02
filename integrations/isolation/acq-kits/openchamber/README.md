---
title: "OpenChamber automatic authenticated sandbox kit"
description: "Browser and TUI share one native OpenCode service using private guest-RAM discovery."
status: draft
tier: 2
---

# OpenChamber: automatic browser and TUI startup

Select this opt-in mixin alongside the OpenCode kit. Startup automatically
supervises one authenticated OpenCode managed service and OpenChamber. Both the
browser and normal TUI connect to the kit-owned server without credential entry.

## Quick start for the local fix branch

acq 4.2.1's built-in OpenCode kit installs 2.0.30, below OpenChamber 2.9.1's
minimum 2.2.4. Use both local kits for qualification; the local OpenCode kit
installs checksum-pinned 2.4.3. Do not use the unpinned browser update route.

```bash
ACQ_BACKEND=msb \
ACQ_EXTRA_KITS="$PWD/integrations/isolation/acq-kits/openchamber" \
acq create --name openchamber-native-test shell "$PWD" \
  --kit "$PWD/integrations/isolation/acq-kits/opencode"
acq ports openchamber-native-test
```

Use a **nonempty** extra selection to prevent a configured old remote kit from
also starting services. Open the host loopback port mapped to guest 3000. First
boot installs OpenChamber; allow time for download and startup.

Attach the TUI through the same wrapper used by an OpenCode agent sandbox:

```bash
acq exec openchamber-native-test -- node /home/agent/openchamber-health.mjs
msb exec openchamber-native-test --tty --user agent --workdir /workspace -- /home/agent/.local/bin/opencode
```

The manual MSB TUI example requires using the actual mounted guest workspace
instead of `/workspace` when it differs. Normal `acq run` on an OpenCode-agent
sandbox dispatches the wrapper itself; that path must be qualified separately
with a compatible built-in kit before claiming installed-release support.

## Native discovery and data isolation

The kit checks `/dev/shm` is tmpfs and prepares an owner-only `0700` directory
named `acq-openchamber-<uid>`. OpenCode writes its upstream-managed password
configuration and registration there with `0600` permissions. The proposed
RAM-backed exception and unresolved upstream exposure are documented in the
[authentication decision](docs/decisions/shared-server-authentication.md).

`XDG_CONFIG_HOME` and `XDG_STATE_HOME` point into that runtime directory.
`OPENCODE_CONFIG_DIR` points to a RAM-backed projection of the existing
provider/rules configuration. Non-service entries, including directory-based
resources, are symlinked without copying or rewriting their contents. Native
service metadata is excluded from source links and stays local to tmpfs.
Unexpected entries or service-file symlinks are rejected. Stale owned projection
links are removed on refresh. Database, data and log roots are unchanged. The kit never prints the native
registration or password, and no credential enters a kit spec or host record.

OpenChamber uses its native `useGlobalOpenCodeService` setting; the startup helper
preserves unrelated UI preferences and disables old external-server environment
overrides. The TUI wrapper waits for authenticated readiness and checks server
ancestry, then uses a fixed explicit URL to prevent native implicit autostart.

## Lifecycle

Creation and acq start/restart replay kit startup. A held launch lock prevents
duplicate supervisors. The native credential survives service-child respawn in
guest RAM, and disappears when that RAM-backed filesystem is discarded. Do not
claim rotation on every host-level resume until the actual backend is tested.

Quitting a TUI is not a request to stop the shared server. On the SBX PID-1
entrypoint path the wrapper keeps PID 1 alive after its TUI exits; MSB uses its
normal VM lifecycle. One Python controller uses pidfds for identity-safe signals
and subreaper adoption for orphaned descendants. TERM cleanup has a five-second
grace period followed by bounded KILL/reaping. Guest Python and kernel pidfd and
subreaper support are required.

Targeted MSB tests passed for restart, TUI/browser continuity, early-TUI ancestry
and PID continuity, controller termination, and TERM-ignoring escaped-descendant
cleanup in 5.16 seconds. These are not exhaustive process-failure tests.

## Security and limitations

**Active PR review blocker:** OpenChamber 2.9.1 copies its discovered credential
into its process environment, and unrelated terminal/Git children can inherit it.
The private service files are therefore not an exclusively file-based transfer
mechanism. Upstream child-environment sanitization is not qualified, and broader
credential propagation has not been accepted. Do not treat the current branch
as approved for release merely because browser/TUI connectivity works.

The UI remains unauthenticated. Guest wildcard binds are needed for MSB port
publishing, but host ports must remain loopback-only. Use a trusted single-tenant
host and never forward the UI to a wider network. Native credential files must
not be copied into diagnostics, mounted projects, or persistent storage.

The vendor installer script is checksum-pinned; its OpenChamber package selection
is not a package-version pin. Tested compatibility target is OpenChamber 2.9.1.
SBX, in-place upgrade, rotation, and host-port isolation remain unqualified.

## Verification

```bash
bash integrations/isolation/acq-kits/openchamber/scripts/verify
bash integrations/isolation/acq-kits/openchamber/scripts/verify --sandbox openchamber-native-test
```

The live verifier reads private guest registration internally and emits status
only. Session-list synchronization is not required; ownership and quit/restart behavior require separate live
checks. See [troubleshooting](TROUBLESHOOTING.md). Playbook-fetch remediation is
outside this change.
