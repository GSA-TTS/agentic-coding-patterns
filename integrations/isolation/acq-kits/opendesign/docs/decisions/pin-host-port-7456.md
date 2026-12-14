# Decision: pin the published host port to 7456

**Status:** accepted

## Context

The daemon's browser origin guard (`server.ts`, `isAllowedBrowserOrigin` in
`origin-validation.ts`) accepts an `Origin` only when its port is one of the
daemon's own port (`17456` here) or `OD_WEB_PORT` (`7456`). The guard is
identical in `open-design-v0.24.0` and `open-design-v0.27.4`.

Browsers send `Origin` on every `POST`, including same-origin ones. When `acq`
published guest port 7456 on an ephemeral host port, the UI at
`http://localhost:44963` sent `Origin: http://localhost:44963` and the daemon
answered `403 {"error":"Cross-origin requests are not allowed"}`. Page loads and
`GET`s without an `Origin` still worked, so the failure looked like a broken
action rather than a broken sandbox. Observed live: creating a project failed, and
Settings -> Local Agent -> Test reported "Daemon responded with 403". The kit's own
verify run caught it as 403s on the host-side checks.

Measured against the relay with browser-style headers:

| Origin / Host port | `GET /api/diagnostics/export` | `POST /api/projects` |
|---|---|---|
| 7456 | 200 | passes the guard (400 for an empty body) |
| 44963 | 403 | 403 |
| 44963 with `OD_ALLOWED_ORIGINS=http://127.0.0.1:44963` | 200 | passes the guard |

## Decision

Declare `host: 7456` on the `publishedPorts` entry in `spec.yaml`. The host port
then matches `OD_WEB_PORT`, which the kit already sets to 7456, so the guard
accepts the browser's origin with no daemon change.

## Alternatives rejected

- **Rewrite `Origin` in the relay.** Works at any port, but turns the relay from a
  plain byte pipe into an HTTP-aware proxy that edits a security header. The relay
  design deliberately avoids parsing (see the loopback-boundary ADR).
- **Set `OD_ALLOWED_ORIGINS` for the actual host port.** The port is chosen by
  `acq` at create time and is not known to the guest, so the kit cannot set it.
- **Document the limitation only.** Leaves the default experience broken.

## Consequences

- Only one OpenDesign sandbox per host can run at a time, and host port 7456 must
  be free. On msb a taken `host:` port fails the create (see
  `integrations/isolation/docs/scope-layers.md`), which is loud instead of a UI that
  loads but cannot write. The sbx backend is not verified to honor `host:`; there
  the live `scripts/verify` check (`acq ports` must show host 7456) is the detector.
- Reaching the UI through another hostname or a forwarded port (SSH tunnel, reverse
  proxy) still hits the guard. `OD_ALLOWED_ORIGINS` is the upstream escape hatch;
  the kit does not set it.
- `scripts/verify` now asserts the mapping is 7456 and that a browser-style `POST`
  with the mapped origin gets past the guard. Its rollout check also uses `GET`,
  which is the only method upstream registers for that route.
- If `acq` later maps `host:` differently, or upstream widens its origin guard,
  revisit this record.
