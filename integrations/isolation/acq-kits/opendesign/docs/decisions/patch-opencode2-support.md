# Decision: backport upstream OpenCode 2.x support onto the pinned OpenDesign release

**Status:** accepted (temporary; retire when an upstream release supports OpenCode 2.x)

## Context

The sandbox base ships OpenCode 2.x (2.0.30 when this was written; 2.5.1 was the
latest release). OpenCode 2.x removed CLI surface that OpenDesign
`open-design-v0.27.4` depends on: `run --dir`, `run --pure`, `run --variant`, and
`models --verbose`. Unpatched, every OpenDesign run fails within a second with
`Unrecognized flag: --dir in command opencode run`, and the model list silently
falls back to a hardcoded catalog.

Upstream tracks this in nexu-io/open-design#8523. Roughly ten competing fix PRs
are open and none is merged. The maintainers pointed at
nexu-io/open-design#9121 as the likely consolidation path, but it still needs
review upstream.

## Decision

Ship a source-only backport of upstream PR 9121 (head
`d3167fab3ef90eeb2dbb82ef6058f6774328d773`, Apache-2.0, tests and docs omitted) as
`files/home/opendesign-opencode2.patch`. `opendesign-install.sh` applies it with
`git apply` right after verifying the pinned commit and before `pnpm install` and
the build. The patch is pinned by SHA-256 and verified before it is applied; a
mismatch fails soft like every other install error. The build marker includes the
patch hash, so changing the patch rebuilds.

The checkout step uses `git checkout --force` so a patch applied on a previous
start is discarded and re-applied cleanly.

## Alternatives rejected

- **Pin OpenCode 1.19.x for OpenDesign** (via `OPENCODE_BIN`). Works, but adds a
  second OpenCode install and diverges from the sandbox's real OpenCode and its
  config.
- **Build from the PR branch.** Pins an unmerged fork commit instead of a release
  tag, and picks up unrelated upstream changes.
- **Upstream PR 9700 instead of 9121.** It only switches to 2.x flags when
  `run --help` advertises `--archived`, so it failed on 2.0.30 here.
- **Do nothing and document.** Leaves the kit broken on its own base image.

## Verification (linux/arm64, one `pong` run through USAi each)

| OpenCode | result |
|---|---|
| 2.0.30 (sandbox base) | works; live model list (25 models) |
| 2.5.1 (latest release) | works; live model list (25 models) |

OpenCode 1.x with the patched build was not tested.

## Licensing

The patch is Apache-2.0 code from upstream, redistributed inside a CC0 repository.
The kit keeps a copy of the license (`LICENSE`) and an attribution `NOTICE`, as
Apache-2.0 section 4 requires, following the `git-ssh-sign` kit. They apply to the
patch file only.

## Consequences

- The kit now runs unreviewed, unmerged upstream code (about 530 added lines
  across 11 source files in the daemon's OpenCode runtime). Reviewers should read
  the patch, not just its header. It is a supply-chain surface the previous pin did
  not have, mitigated by the SHA-256 pin.
- The patch is verified (present, SHA-256 match) before the checkout is touched, so
  a missing or altered patch leaves the previously built tree and `dist/` as they
  were. The patch is re-applied on every start after `git checkout --force`; ignored
  build output (`dist/`, `apps/web/out`) survives that reset, so restarts stay fast.
- If upstream rewrites or abandons PR 9121, the kit keeps working because the
  patch is vendored, but it drifts from upstream.
- **Exit criteria:** when an upstream OpenDesign release includes OpenCode 2.x
  support, bump the pin, delete the patch file, the `files[]` entry, the install
  step, the verify checks, and this record.
- A bump of the OpenDesign pin must re-check that the patch still applies
  (`git apply --check`); a conflict fails soft and leaves the daemon unbuilt.
