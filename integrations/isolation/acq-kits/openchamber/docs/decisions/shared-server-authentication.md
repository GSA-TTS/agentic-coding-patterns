---
title: "Use native authentication for automatic OpenChamber and TUI startup"
description: "Proposed native discovery with private guest-RAM credentials, ownership checks, and unresolved review gates."
status: proposed
tier: 2
date: "2026-12-10"
nist_controls: ["IA-5", "AC-3", "AU-9"]
risk_treatment: mitigate
ato_relevance: "no"
---

# Use native authentication for automatic OpenChamber and TUI startup

## Context

The old kit assumed that omitting a password disabled server authentication.
OpenCode instead generated a password, and OpenChamber received HTTP 401.
OpenChamber 2.9.1 also requires OpenCode 2.2.4 or newer within 2.x, whereas
acq 4.2.1's built-in OpenCode kit installs 2.0.30. The local OpenCode kit installs
checksum-verified 2.4.3.

The required user experience is automatic browser and TUI startup without local
credential entry. Matching session lists between the interfaces is not an
acceptance requirement; authenticated server ownership and browser continuity
after TUI exit remain requirements.

## Options considered

1. Disable authentication: rejected because it weakens access control.
2. Parse generated passwords from logs: rejected because logs are not a secret store.
3. Prompt on the host and transfer a password over stdin: a tested intermediate
   branch implementation, superseded because it adds manual startup and rotation.
4. Use native OpenCode managed-service discovery: proposed, subject to the review
   gates below. No custom credential broker or new dependency is introduced.

## Proposed outcome

Startup prepares native service configuration and registration beneath an
agent-owned `0700` directory on verified guest tmpfs. OpenCode manages ordinary
owner-only `0600` credential files there. The human authorized investigation and
implementation of this narrow RAM-backed-file exception; this proposed record
does not represent independent security approval or acceptance of broader exposure.

The config/state XDG roots and `OPENCODE_CONFIG_DIR` use the runtime directory.
Existing non-service provider configuration and directory resources are linked
into it. Service metadata is never projected from the original directory.
Projection roots are canonicalized; unexpected entries, service-file symlinks,
and multi-link metadata are refused. Existing resource symlinks may resolve
outside the source configuration (for example playbook rules); those resources
are explicitly outside the credential-storage guarantee. Database, data, cache
and log roots are not redirected.

Startup waits for the pinned CLI and rendered configuration, holds a launch lock,
sets non-secret bind configuration, supervises the pinned server directly, and
waits for authenticated readiness before starting the UI. The TUI wrapper waits
for readiness and then uses a fixed explicit loopback server URL, with the
credential supplied only to that CLI client's environment. It checks registration
PID, API PID and supervisor ancestry rather than permitting native implicit
autostart. An authenticated response is not by itself proof of kit ownership.

The child supervisor uses a dedicated process group, TERM grace period and KILL
escalation. It signals only its saved owned group, not a name-based `pkill` sweep.
The parent cleanup also has a deadline. Full PID-reuse and escaped-descendant
guarantees are not established by the current implementation.

### Identity-safe shutdown revision (pending live qualification)

The shell signal timers are replaced by a Linux Python controller. It opens
pidfds only for unreaped direct children and signals through those kernel handles,
never through numeric-PID fallback or process-name sweeps. Each service supervisor
is a child subreaper: orphaned descendants, including children that change session
or group, are adopted and opened as direct children before reaping. Cleanup uses
a five-second TERM deadline and a further three-second KILL/reap deadline, and
fails explicitly if owned children remain. The pair controller uses the same
mechanism for its two supervisors; it retains Popen objects to avoid destructor
reaping before cleanup. Python pidfd APIs and kernel support were confirmed by
the user in the MSB guest. A Linux regression now exercises a TERM-ignoring child
with a descendant that leaves its original session.

This supersedes the saved-PID shell-timer implementation discussed in historical
review evidence. Full live shutdown, early child exit, nested forks and partial
startup failure require fresh qualification; this is not a claim that the upstream
credential-propagation blocker has been resolved.

Additional user-observed guest qualification passed: a synthetic TERM-ignoring
child and an escaped-session descendant both exited, and controller cleanup
completed in 5.16 seconds. The test signalled only kernel-held test-process
identities and did not terminate the real OpenCode/OpenChamber services.

The early-TUI ownership check was repeated against the pidfd revision. The user
confirmed TUI launch during configuration refresh. Registered server PID 577
had parent 575, identified both as the kit supervisor and as the pidfd controller.
The verifier passed with two explicitly reported Linux-only host-test skips.
After TUI exit, server PID and parent were unchanged and both ownership checks
remained true. Browser continuity after this particular run was not separately
reported. These are targeted observations, not exhaustive concurrent-startup,
partial-failure or process-adoption coverage.

User-observed MSB qualification of this revision passed: the installed pidfd
controller started both services, the verifier passed, and TUI use left the
browser connected. Targeted SIGTERM through a pidfd caused the pair controller
to exit within 15 seconds; both supervisor counts became zero and bounded TCP
probes reported guest ports 3000 and 4096 CLOSED. This establishes the cooperative
real-service shutdown path, not every descendant/failure scenario.

For the targeted startup race, the user launched the TUI in a second terminal
while the first was still refreshing configuration kits after restart. The
registered server PID was 525, with parent 523 identified as the kit supervisor.
The verifier passed; after TUI exit, the same server PID and supervisor ancestry
remained. This is live evidence for that early-TUI schedule, not exhaustive
concurrency qualification. Browser continuity after this particular race was
not separately reported. Upstream credential propagation remains unresolved.

## Security boundaries and active merge blockers

**Upstream environment propagation remains unresolved.** OpenChamber 2.9.1 and
inspected main assign the discovered password to `process.env` as
`OPENCODE_SERVER_PASSWORD`. Terminal and Git helper environments inherit it.
Transfer is therefore not exclusively file-based, and the proposed file
exception does not cover unrelated child environments. A qualified upstream
sanitization fix and real descendant-environment tests are required, or explicit
human acceptance of accurately described broader exposure. Neither has occurred.
No private upstream report has been sent.

**Lifecycle ownership remains under review.** Timers and cleanup use saved PIDs;
PID reuse after reaping and descendants that escape the owned process group need
resolution and tests. The mocked early-client ancestry test and real wrapper
control-flow test do not replace full-vendor concurrent startup qualification.
Do not mark these findings resolved based only on successful ordinary launches.

**Storage checks are not same-UID isolation.** Another process under the agent UID
can read credentials and mutate paths. Different unprivileged users are protected
by directory/file permissions, subject to filesystem races and effective mount
checks. Privileged mounts, snapshots, swap, and host administrator access are
outside the tmpfs guarantee. Remaining race and alias tests must bound the claims.

**The UI is unauthenticated.** Its guest wildcard bind is published to host
loopback by the backend. Anyone able to access that UI can drive the authenticated
server through it. This is not a tenant boundary. Use a trusted single-tenant
host; never forward the UI more broadly. Host publisher isolation must be
qualified separately.

## Recorded evidence

User-observed macOS / acq 4.2.1 / MSB 0.6.15, using local kits and OpenCode 2.4.3:

- Automatic browser startup and a completed model turn passed.
- Native credential metadata was owner-matching regular `0600` files; runtime
  directories were owner-only and `/dev/shm` was observed as tmpfs.
- Normal OpenCode-agent `acq run` dispatch opened the TUI without credential entry.
- Restart restored browser/TUI access, and TUI exit left the browser connected.
- After the review's TUI readiness change, an initial startup deadlock was found:
  the server supervisor invoked the waiting client wrapper. Invoking the pinned
  server directly fixed that path; the verifier and TUI then ran successfully.
- The user confirmed browser continuity after TUI Ctrl-C. Session-list matching
  was not observed in the latest test and was explicitly removed as a requirement.

Local review-remediation checks:

- Cooperative and TERM-ignoring service children/descendants were tested on Linux.
- Runtime rejection cases execute injected filesystem operations for wrong mode,
  UID, filesystem type, symlink and non-directory substitution. Removing mode or
  effective tmpfs rejection was caught by mutation testing.
- The wrapper was executed through a synthetic failed-health/ready transition;
  client dispatch occurred only after readiness. Mocked client tests reject foreign
  ancestry and require the explicit endpoint. These are limited tests, not live
  upstream descendant-environment qualification.
- Strict stable version parsing rejects prereleases, leading zeros and malformed
  versions. The health request refuses redirects and has a three-second timeout.
- The static network guard admits only the health URL and explicit loopback TUI
  URL, and rejects additional HTTP transport syntax. Syntax-aware transport
  analysis and mutation evidence still warrant reviewer scrutiny.
- Latest recorded full Python run: 986 passed, 58 subtests. Kit suite passed after
  correcting the explicit TUI URL guard. Ruff, ShellCheck, Markdown and whitespace
  checks passed. Final checks must be repeated after further code changes.

An existing provider-writer concurrency test failed once, then passed in isolation
and in a subsequent full run without test changes. Its cause was not established.
This evidence is not a claim that the intermittent behavior was fixed.

## Tracked qualification work and pickup conditions

- Upstream credential sanitization: resume when a qualified release filters auth
  values from unrelated descendants, or a human explicitly accepts broader risk.
  No package upgrade or public security issue is authorized by this record.
- Package pinning: the pinned vendor installer still resolves an unversioned
  OpenChamber package and transitive lifecycle scripts. Select and independently
  verify immutable package artifacts before adding a pin; no current pin changed.
- Lifecycle/race/storage hardening: resolve the active review gates above and
  re-run targeted automated and real MSB checks before requesting re-review.
- SBX, host-port isolation, native rotation and upgrades of existing sandboxes:
  qualify separately; current MSB observations do not establish these properties.
- Selector rollout: after the Patterns fix is accepted, a separate Quickstart
  update must pin a compatible bundle and verify the actual interactive picker.
- Final secrets scan and independent human review remain required. None of the
  current local or AI-assisted checks constitutes code-owner approval.

Playbook-fetch remediation is expressly outside this update. Its observed HTTP
401 is not attributed to the OpenChamber fix; rules/skills completeness was not
qualified by the live connection checks.

## Rollback

Preserve mounted work before recreating disposable sandboxes with an accepted
compatible bundle. Revert via normal review. Do not restore passwordless-server
assumptions, reuse exposed credentials, or copy service metadata to persistent
storage. Intermediate branch history remains in Git, not as active run instructions.

## Sources

- [OpenCode 2.4.3 managed server](https://github.com/anomalyco/opencode/blob/v2.4.3/packages/cli/src/server-process.ts)
- [OpenCode service configuration](https://github.com/anomalyco/opencode/blob/v2.4.3/packages/cli/src/services/service-config.ts)
- [OpenChamber 2.9.1 shared discovery](https://github.com/openchamber/openchamber/blob/v2.9.1/packages/web/server/lib/opencode/shared-service.ts)
- [OpenChamber authentication state](https://github.com/openchamber/openchamber/blob/v2.9.1/packages/web/server/lib/opencode/auth-state-runtime.ts)
- [OpenChamber compatibility contract](https://github.com/openchamber/openchamber/blob/v2.9.1/packages/web/server/lib/opencode/compatibility.ts)
