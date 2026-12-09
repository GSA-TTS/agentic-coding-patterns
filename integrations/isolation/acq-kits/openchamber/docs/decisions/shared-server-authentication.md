---
title: "Use one runtime credential for the shared OpenCode server"
description: "Share a runtime credential with OpenChamber and health probes without disabling authentication."
status: proposed
tier: 2
date: "2026-12-09"
nist_controls: ["IA-5", "AC-3", "AU-9"]
risk_treatment: mitigate
ato_relevance: "no"
---

# Use one runtime credential for the shared OpenCode server

## Revised decision: automatic native discovery for browser and TUI

The explicit stdin/prompt design below is historical branch work, not the current
decision. The human requires automatic startup and seamless normal TUI launch.
Use OpenCode 2.4.3 managed-service mode and OpenChamber 2.9.1 shared-service
discovery instead of a custom credential prompt or broker.

A narrowly approved exception permits upstream-managed service configuration
and registration credentials only in verified guest tmpfs beneath an owner-only
0700 directory, with native files 0600. `/dev/shm` was observed as tmpfs in the
MSB guest; the code checks at runtime and refuses unsafe storage. No host files,
kit YAML, logs, or command arguments receive credential values.

Service config/state XDG roots use that private runtime directory, and
OPENCODE_CONFIG_DIR points to a projection within it. Non-service entries from
the original configuration are linked, preserving directory resources; native
service metadata is excluded. Collisions and service-file symlinks are refused.
This replaces the unsafe initial draft that pointed OPENCODE_CONFIG_DIR at the
original directory: upstream managed-service configuration uses Global.config,
so that override could write credential configuration outside tmpfs. Data, database
and log roots remain unchanged. Both startup and the TUI wrapper establish the
same discovery context. Startup sets non-secret bind configuration, supervises
the managed server, waits for authenticated readiness, then starts OpenChamber.
OpenChamber settings preserve unrelated preferences and select shared discovery.

This revision requires fresh live validation: native file permissions/storage,
unchanged provider/data paths, one server PID shared by browser and normal TUI,
TUI exit leaving the browser alive, and restart without credential entry. Prior
explicit-launch qualification does not qualify this revision. Compatible kit-pin
coordination remains separate; no Quickstart runtime changes have been made.

### Observed native-service qualification

On the user's macOS host with acq 4.2.1 and MSB 0.6.15, the local OpenCode kit
installed verified 2.4.3. After first-boot preparation completed, the verifier
returned `yes`, one supervisor per service, and a reachable OpenChamber route.
The browser connected automatically and completed a successful model turn with
no local server credential prompt.

Both native service metadata files were observed as owner-matching regular
0600 files; the provider configuration was a projection symlink. Earlier checks
established tmpfs and owner-only runtime directories; recheck those properties
on the final revision before release.

The user then launched the TUI through acq's explicit command dispatch, selected
the browser conversation, and confirmed the server PID was unchanged. Quitting
the TUI left the browser connected, and the verifier passed afterward. This
qualifies native discovery and sharing for the explicit-wrapper MSB test. It
does not establish implicit OpenCode-agent selection with a compatible built-in
kit, SBX behavior, native service credential rotation, or restart recovery on
the final revision. Those tests remain distinct from historical prompt-launch
qualification below.

The subsequent user-reported restart gate passed: browser reconnection, TUI
launch without credential entry, and browser continuity after TUI exit. A fresh
OpenCode-agent sandbox using the explicit digest-pinned development image and
local kits also passed normal `acq run` dispatch without an explicit wrapper
command. The user confirmed browser prompt submission in that instance.
These observations establish the tested MSB native startup/restart and normal
agent-launch paths; they do not change the installed release's Patterns pin or
qualify SBX. Credential rotation across VM restarts was not independently measured.

Native managed-service credentials may survive service restarts in guest RAM;
rotation on VM restart must be observed, not assumed. Filesystem snapshots/swap
and host administrator access are not eliminated by tmpfs; this exception is not
a claim of protection against privileged host compromise.

The first native live run created private runtime directories but neither a
projection nor supervisors. After provisioning finished, the source rendered
configuration existed and manual projection preparation returned zero. This
supports a background extra-kit/agent-kit ordering race. Startup now waits up
to 120 seconds for the pinned CLI and nonempty rendered configuration before
projection, reporting a fixed prerequisite-timeout error instead of silently
assuming the agent kit already completed. Live restart must confirm recovery.

## Context and problem statement

OpenCode V2 generates a password when a foreground server has no configured
credential. The kit assumed that omitting a password disabled authentication.
OpenChamber received HTTP 401 from a reachable server, and the generated
credential appeared in captured startup output.

This record supersedes only the unauthenticated-server assumption in
[startup-owns-shared-server.md](startup-owns-shared-server.md) and
[wrapper-entrypoint-owns-server.md](wrapper-entrypoint-owns-server.md).
Startup supervision and loopback publishing remain unchanged.

## Decision drivers

- Keep authentication enabled and credentials out of logs and command arguments.
- Share one credential across server restarts, UI requests, and terminal clients.
- Do not store credentials in kit files or parse them from server logs.

## Considered options

1. Disable authentication: rejected because it weakens access control.
2. Parse generated passwords from logs: rejected because logs are not a secret store.
3. Require one runtime-injected credential: selected.

## Decision outcome

Require `OPENCODE_PASSWORD` or compatible `OPENCODE_SERVER_PASSWORD` before
starting either supervisor. Normalize the value into both names. Reject
conflicting values and credentials outside a URL-safe, minimum 32-character
format so client trimming cannot change the credential.

The operator supplies this local credential through an approved runtime mechanism,
not a repository file or shell command argument. Outbound proxy placeholders are
not interchangeable with a credential used between local processes. Missing or
invalid input fails closed. Health probes use Basic authentication with username
`opencode`, check `/api/info`, and emit only fixed status messages.

## Consequences

- Existing installations need runtime credential injection before restarting.
- Rotation requires restarting both supervisors with the new credential.
- The OpenChamber UI remains unauthenticated and loopback-published: server
  authentication does not make the UI safe for untrusted local users or forwarding.
- Live backend qualification is required before claiming the flow works.
- No dependencies, network allowances, or port-publishing changes are introduced.

## Qualification blockers and pickup triggers

### Final review hardening

Private host prompting treats GetPassWarning as an error, refusing echoed-input
fallback. Guest launch holds a flock lock through installation and supervision.
Each supervisor terminates and waits for its owned child; the parent cleans up
both supervisors on exit. The live verifier now checks an existing launch instead
of disabling live modes or creating a credential-less sandbox. Active README,
troubleshooting and agent-context instructions describe explicit launch only.

Fourteen focused regressions cover these contracts, including competing-lock
refusal, private-prompt fallback, and real child termination. ShellCheck passes
with explicit sourced-file annotations. Previous host lifecycle observations
predate this hardening: repeat launch, health, competing-launch refusal and
Ctrl-C port closure on the final revision before claiming it qualified.

Final host requalification succeeded: after installing host flock, the updated
verifier ran all 15 regressions without skips, authenticated health printed
`yes`, and live checks confirmed one supervisor per service and a reachable UI
health route. The user confirmed browser reconnection, prompt return after
Ctrl-C, and TCP probe output `3000: CLOSED` / `4096: CLOSED`. These results
qualify the tested hardened MSB launch and shutdown path, not SBX or all possible
backend diagnostic retention. The EOF regression now explicitly supplies EOF;
the real flock test reports unavailable on hosts without flock, while a separate
portable regression verifies lock-refusal control flow.

Playbook-fetch remediation is explicitly excluded from this update at the user's
direction; its observed HTTP 401 is not attributed to the OpenChamber fix.

### Observed host validation (2026-12-09)

User-reported live execution on macOS, acq 4.2.1 / MSB 0.6.15:

- Explicit stdin launch with the local kits and OpenCode 2.4.3: succeeded.
- Authenticated health helper from a second terminal: actual output `yes`.
- Browser on the published guest-3000 port: OpenChamber launched, connected to
  OpenCode, and accepted a prompt to the model, as confirmed by the user.

This establishes the tested connection path, not a full lifecycle qualification
or an assertion that every model request completed. Playbook fetch recovery was
not explicitly confirmed. No credential values are included in this evidence.

Subsequent user-reported live lifecycle checks on the same local-kit sandbox:

- Ctrl-C returned the launch terminal promptly.
- Both supervisor counts became zero; bounded Node TCP probes reported guest
  ports 3000 and 4096 `CLOSED`.
- After sandbox restart, both supervisor counts remained zero before launch.
- Explicit relaunch with a new credential succeeded; authenticated health printed
  `yes`, while the previous credential produced `HTTP 401` rejection.
- The browser application came back successfully after relaunch.

These observations qualify shutdown, explicit restart, and credential rotation
on the tested MSB host. They do not establish SBX behavior, backend stdin-log
retention, playbook-fetch recovery, or model-request completion after restart.

The user also sent distinct non-secret stdin and stdout markers through acq exec
and queried `msb logs --source all --since 5m --tail 1000 --json`. The observed
results were `stdin marker observed: False` and `output marker observed: True`.
This demonstrates output capture and no observed stdin marker in that bounded
log query. It does not establish absence from other storage, diagnostic levels,
or instrumentation. No actual credential was used for this retention test.

An earlier sandbox persisted both an old remote OpenChamber `extra=` reference
and the new local `kit=` reference. Replaying the old kit recreated supervisors
after restart. A nonempty local `ACQ_EXTRA_KITS` selection plus the explicit local
OpenCode kit eliminated the conflicting selection; prelaunch checks passed.
Empty `ACQ_EXTRA_KITS` must not be documented as an authoritative opt-out.

### Version qualification

The authenticated API probe initially accepted 2.0.30, but OpenChamber 2.9.1
requires at least 2.2.4 within the 2.x line. The probe now enforces that minimum.
The current local OpenCode kit pins verified 2.4.3; acq 4.2.1's built-in kit
installs 2.0.30. Test with a shell sandbox and explicit local OpenCode and
OpenChamber kits, avoiding implicit installation of the older built-in agent kit.
No dependency pin is changed. Resume browser/event-stream qualification after
the guest confirms 2.4.3 and the playbook prerequisite succeeds.

Source: [OpenChamber 2.9.1 compatibility contract](https://github.com/openchamber/openchamber/blob/v2.9.1/packages/web/server/lib/opencode/compatibility.ts).

### Explicit stdin handoff

Host probes observed successful stdin forwarding through acq 4.2.1 and MSB
0.6.15. Use `scripts/launch` (Python stdlib, preview by default, `--apply` required)
to prompt privately and pass the credential to `openchamber-launch.sh` through
stdin. The guest normalizes it and starts both supervisors in one attached
process. Automatic kit startup only reports this prerequisite. No persistent
runtime credential injection is assumed. Each health probe needs another handoff;
sandbox restarts require explicit re-entry. Existing supervisors are refused.

Live qualification must check attached lifetime, server authentication, UI event
stream connection, backend stdin diagnostic retention, and process-tree cleanup
on interruption. Resume these checks on the separate host test sandbox before
claiming lifecycle recovery. Terminal TUI credential handoff is not implemented
by this launcher; use the approved runtime credential path for terminal clients,
or seek approval for a PTY-aware extension after launch qualification.

This draft is not release-ready. Confirm that the supported acq/MSB runtime can
inject this local credential into startup hooks and later execs without storing
it in sandbox definitions or substituting an outbound proxy placeholder. If that
requires a new runtime mechanism, seek approval for the broader change before
implementing it. Pick up live qualification only after that path is confirmed.

Approved validation tooling was installed in an agent-owned environment. The
Python suite passed (987 tests plus 77 subtests), as did Ruff lint/format,
full Markdown lint, repository/kit-schema/executable-mode validators, index
currency, unsafe-shell scan, and the pinned gitleaks hook over changed paths.
Python and npm audits reported no known vulnerabilities on the final run.

The Python audit initially reported filelock 4.2.4, introduced by pre-commit's
virtualenv tooling chain. Updating only the agent-owned validation environment
to filelock 4.3.0 produced a clean re-audit; no repository dependency pin changed.
Gitleaks build attempts exhausted the temporary filesystem; a fresh agent-owned
cache on the project filesystem allowed the pinned hook to pass. Markdown
enumeration initially traversed the project-local virtual environment; relocating
that environment outside the repository restored normal enumeration without
weakening its boundary check.

The complete `make test-kits` run passed with the validation environment on PATH;
the final USAi suite reported 278 passes, zero failures, and one optional
environment-dependent skip. A prior run used system Python for a nested schema
test and failed for missing jsonschema. The new health probe also required a
narrow network-guard update: only its fixed loopback endpoint is additionally
recognized, with redirect refusal and a bounded timeout asserted.

Standalone ShellCheck, authenticated event-stream
details after restart, and backend stdin diagnostic retention remain to be
qualified. Resume these checks before recommending the fix for use. Live MSB
shutdown and explicit restart/rotation passed as recorded above; do not extend
those observations to other backends.

## Sources

- [OpenCode 2.0.30 environment contract](https://github.com/anomalyco/opencode/blob/v2.0.30/packages/cli/src/env.ts)
- [OpenChamber 2.9.1 authentication](https://github.com/openchamber/openchamber/blob/v2.9.1/packages/web/server/lib/opencode/auth-state-runtime.ts)
- [OpenChamber credential initialization](https://github.com/openchamber/openchamber/blob/v2.9.1/packages/web/server/lib/opencode/hmr-state-runtime.ts)
