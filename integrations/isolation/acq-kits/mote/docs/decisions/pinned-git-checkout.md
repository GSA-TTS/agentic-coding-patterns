# Decision: install mote as a pinned git checkout

**Status:** accepted

## Context

mote is not published on PyPI. Upstream installs it with `uv` or `pipx` from
git, which adds a tool the base image may not have and fetches a build backend
from PyPI. mote has no dependencies, so it can run from its source. Its prompt
also tells the agent that its source is a git repo where it may make fixes on a
branch.

## Decision

Fetch one commit by its full id, check it out, and run it from there with a
small launcher.

## Consequences

- The commit id is the integrity check. No separate checksum is needed, and
  GitHub's generated archives, whose bytes can change, are not used.
- The kit needs one host, `github.com`.
- The installer never touches an existing checkout, because it may hold the
  agent's work. A new pin takes effect in a new sandbox.
- The checkout belongs to the agent user, as with any per-user install. The pin
  protects what is fetched, not what the agent changes later. The sandbox is the
  boundary.
