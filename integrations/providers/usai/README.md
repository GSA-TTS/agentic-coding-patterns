# USAi Model Catalog (harness-neutral)

This directory holds the harness-neutral USAi model catalog: one source of
truth for the models available through the GSA USAi gateway, independent of any
single agent harness.

## Data flow

```
live feeds (USAi model list + models.dev)
  -> one source pull
  -> catalog.json                      (this directory)
  -> registered provider-neutral artifacts
       neutral model snapshot          (acq-kits/usai-provider, via its normalizer)
  -> drift check / review / commit by a person
```

- **catalog.json** — the generated catalog. **GENERATED — do not hand-edit**
  (except the `recommendations` role defaults, which a person curates).
- **neutral snapshot** — the metadata-only `acq-neutral-model-catalog/v1`
  document the USAi provider kit vendors. It is derived from `catalog.json`.
- **harness-native configuration** is not produced here. Each harness kit renders
  its own configuration from the neutral inputs. The refresh never writes or
  reads one.

The decision behind this lifecycle is
[ADR 0003](../../../docs/decisions/0003-repo-time-provider-catalog-refresh.md).
For the step-by-step maintainer procedure (refresh, review, drift issue,
onboarding), see the [provider refresh runbook](../README.md). The weekly
offline drift report is recorded in
[ADR 0004](../../../docs/decisions/0004-offline-catalog-drift-workflow.md).

## Refreshing the catalog (the one command)

```bash
make refresh-usai-catalog          # pull once, rewrite catalog.json and the snapshot
make refresh-usai-catalog-check    # same pull, report drift, write nothing
```

Run these on a maintainer host. A live pull needs `USAI_API_KEY` in the process
environment (the gateway rejects unauthenticated requests). The key is read from
the environment only, never from a flag, and is never printed or written to a
file. The command refuses to run a live pull when it detects CI.

What happens:

1. Both feeds are fetched **once** (https only, bounded time and size) into
   `tmp/usai-source/`, which is git-ignored.
2. `catalog.json` is built from that pull. Role defaults, model order and
   verified capability values are carried forward from the existing catalog.
   Valid USAi limits take precedence over models.dev limits. The current refresh
   does **not** carry forward existing limits or pricing. Missing limits become
   generic defaults of 128,000 context tokens and 8,192 output tokens; missing
   pricing is omitted. These defaults are not verified deployment limits.
   `/api/v1/models` currently supplies model identity, not context limits, so
   models.dev limits are upstream metadata, not guaranteed USAi limits.
   Refreshing can overwrite reviewed metadata and reintroduce upstream base-only
   Haiku pricing without its unsupported 100K tier. Review and reconcile every
   changed limit and price before committing; do not treat refresh output as
   verification. See [catalog data review](catalog-data-review.md) for retained
   evidence and intentional omissions.
3. Every artifact in [`refresh-registry.json`](refresh-registry.json) is
   regenerated from the new catalog by its file-to-file generator.
4. Only if every step succeeded are the files written. Nothing is committed.
   Review `git diff`, then commit as a normal change.

Check mode compares in a temporary directory and exits `1` on drift, naming the
artifact and the models that were added, removed or changed (and, for capability
values, the model and field that were added, changed or dropped). `sources` is not
compared, because it records where a run read from, not what the catalog says.

### Offline and deterministic

```bash
node integrations/providers/usai/scripts/refresh.mjs --from <dir> [--check]
```

`<dir>` holds `usai-models.json` and `models-dev.json` (the two feeds saved
earlier, for example by a previous live pull under `tmp/usai-source/`).
No network and no credential are needed. The fixtures under
`tests/fixtures/refresh/` are such a directory, and `tests/fixtures/refresh/artifacts/`
holds the catalog and snapshot they regenerate byte for byte. The tests use those
copies, so they do not change when the real catalog is refreshed.

### When a refresh fails

- **A recommended model left the feed.** The build names each role and id and
  writes nothing. Choose a replacement, edit `recommendations` in `catalog.json`,
  and re-run.
- **The catalog at the output path is not a catalog.** The build refuses to
  overwrite it. Repair or remove the file.
- **No key / CI detected / feed unreachable.** The command exits `2` with the
  reason. Use `--from` to work from a saved pull.

### Adding a provider-neutral artifact

Add an entry to `refresh-registry.json` with a repository-relative `path` and a
`generator` (a Node script that reads the catalog and writes the artifact, using
the `{catalog}` and `{out}` placeholders). The generator must be a pure
file-to-file transform: no network, no credential, no harness-native output.
Add a fixture test next to `tests/refresh.test.mjs`.

## Checking for drift in the catalog alone

```bash
node scripts/build-catalog.mjs --check --models-url <usai-models.json> --models-dev <models-dev.json>
```

`build-catalog.mjs` has no default source and no bootstrap mode; run without
`--models-url` it refuses and points at the refresh command.

The check compares the **substantive** catalog: `schemaVersion`, `generatedBy`,
`gateway`, `vendors`, `models` and `recommendations`. It deliberately ignores
`sources`, which records *which feed or file a given run read*. Two runs over
byte-identical models disagree there by design, so comparing it would fail every
run regardless of real drift — and a detector that always fires is one everybody
learns to ignore.

## Role defaults (`recommendations`)

`recommendations` maps a role (`primary`, `small`, `compaction`, `summary`,
`title`) to a model id. A person chooses these; the feeds do not. So a
regeneration carries the existing values forward from the catalog at `--out`
rather than recomputing them.

- Every value must name a model in `models[]`. A role name outside the schema,
  or an id that is not in `models[]`, fails validation.
- If a recommended model is no longer in the regenerated list, the build **fails**
  and names each missing role and id. Nothing is written and nothing is
  re-picked automatically. Choose a replacement, edit `recommendations` in
  `catalog.json`, and re-run.
- The file at `--out` must be absent or a real catalog (a JSON object with
  `schemaVersion` `usai-model-catalog/v1` and a `models` array). Anything else,
  including invalid JSON, `[]`, `null`, a number, `{}`, or a catalog with no
  `models`, fails the build and leaves the file untouched, instead of
  overwriting it with a catalog that has no roles.
- A real catalog that has no `recommendations` yet is accepted: there are no
  roles to lose, so the new catalog is written without any. Roles are only ever
  added by a person editing `recommendations`; the build never invents them.
  The shipped catalog always carries them, so deleting the block from it is a
  reviewable diff, not a silent build outcome.
- `--check` applies the same rules: a recommended model that left the feed makes
  it fail with the message above, and `describeDrift` also names any role whose
  value differs between the two catalogs it compares.

## Verified capability values across a refresh

Verified `reasoning` and `inputModalities` values are curated data, like
`recommendations`: the feeds never supply them, a person commits them with
per-model evidence, and a regeneration carries them forward from the catalog at
`--out`, keyed by model id. The neutral snapshot is regenerated from the result,
so it carries them too.

- A model that is still in the feed keeps its values. A model that leaves the
  feed takes its values with it: the build names the model and fields on
  stderr, and `--check` reports them as drift (`capability values dropped with
  removed model: <id> (<fields>)`).
- `sources.capabilitiesVerified` is the release reminder, not evidence. A refresh
  carries it unchanged while any verified value is carried, never writes or
  advances it, and drops it when no verified value remains.
- Values are treated as verified only when the existing catalog has a valid
  `sources.capabilitiesVerified`. Without one they are not carried (a warning
  names how many) and `--check` reports them as dropped.
- `--include-capabilities` is refused, before any write, whenever a verified
  value is carried and the upstream copy would either differ from it or add a
  value for a field that has no verified value. The message lists each model and
  field with the verified and upstream values. Mixing unverified values under a
  string that vouches for verified ones is the hazard; to compare upstream values,
  build to a scratch `--out` that has no verified values. With no verified value
  present the flag behaves as before and labels its output unverified.
- `--check` reports capability values per model and field as `capability added`,
  `capability changed` or `capability dropped`, for the catalog and the snapshot.

To change a verified value, re-verify it and edit `catalog.json` by hand with its
evidence file; the refresh never edits one.

## Files

- `catalog.schema.json` — JSON Schema (draft 2020-12), id
  `usai-model-catalog/v1`. Defines the catalog shape, including the advisory
  `recommendations` roles (`primary`, `small`, `compaction`, `summary`, `title`),
  which match the neutral catalog contract and the OpenCode kit renderer.
- `catalog.json` — the generated catalog.

## Capability metadata

`reasoning` (boolean) and `inputModalities` (subset of `text`, `image`, `audio`,
`video`, `pdf`) are optional per-model fields. **Absent means unknown**; `false`
and `["text"]` mean known-unsupported and known text-only. The builder does
**not** copy them by default. Passing `--include-capabilities` to a live-feed
build copies them from the matched models.dev entry and labels that provenance
in `sources.capabilities`; models.dev describes the upstream provider, not
necessarily the USAi gateway, so that output must not be committed until each
value is confirmed against the gateway with per-model, per-field evidence (a
data PR description plus a committed evidence file; see the ADR). The
`sources.capabilitiesVerified` string (`<date>; opencode <version>`) is only a
catalog-wide release reminder, not evidence. Malformed upstream values are
treated as unknown with a warning. Nothing is inferred from model ids or names.
The committed `inputModalities` values are listed, with their evidence, in
[the capability evidence file](../../isolation/acq-kits/opencode/docs/capability-evidence/2026-11-04-opencode-2.0.30.md).
See [ADR 0006](../../isolation/docs/decisions/0006-neutral-model-capability-metadata.md).

## Legacy provider-owned renderer

`emitters/opencode.mjs` is **legacy**. Its header says so. It is a test-only
regression contract: the OpenCode kit renders its own configuration from the
neutral inputs. The refresh never runs or imports it, and it is not a registered
artifact, so a refresh does not write any harness-native file.

`tests/legacy-isolation.test.mjs` fails if an emitter becomes a default refresh
step.

## Safety guarantee

A byte-exact round-trip test against the durable OpenCode renderer contract is the safety
guarantee: the emitter must reproduce the current, human-reviewed config exactly.
That test is the gate that lets us treat `catalog.json` as the source of truth
without silently changing any shipped kit.

## `apiKeyEnv` is a name, not a secret

The `gateway.apiKeyEnv` field holds the **name** of an environment variable
(e.g. `USAI_API_KEY`), never a key value. It is validated to be an uppercase
env-var identifier. Never place a secret in the catalog or the schema.
