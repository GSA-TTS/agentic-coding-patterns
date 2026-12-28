# mote (acq mixin kit)

Installs [slavingia/mote](https://github.com/slavingia/mote) (MIT), a small
terminal agent, and connects it to the model provider `acq` selected. That is
USAi by default. Opt-in; no published ports.

mote is about 2,300 lines of Python with no dependencies. It has four tools:
`bash`, `read`, `edit` and `mcp`. It keeps its memory and skills as plain files
in `~/.mote`.

**mote has no permission prompts.** Every command the model asks for runs. mote
leaves access control to its environment, so the `acq` sandbox (egress rules,
mounts and credentials) is the only boundary. Do not copy this setup to a host
without one.

## Status

Experimental. The spec, the installer and the provider setup are tested
offline, and a full turn was run against a stand-in server. The kit has **not**
yet been run in a live `acq` sandbox or against USAi.

## Use

```bash
acq run opencode /path/to/project \
  --kit 'git+https://github.com/GSA-TTS/agentic-coding-patterns.git#ref=<full-sha>&dir=integrations/isolation/acq-kits/mote'

acq shell <sandbox>       # then, inside the sandbox:
mote                      # chat; the first run asks who owns the agent
mote -m <id>              # another model from the provider's catalog
```

`opencode` is the sandbox's launch target. mote is a separate program beside it.
`acq exec` has no terminal, so a first run through it needs the owner in the
command:

```bash
acq exec <sandbox> -- env MOTE_OWNER='Ada Lovelace (Example Agency)' mote 'what is in this folder?'
```

## What it does

1. **At every start**, `mote-install.sh` checks out one pinned commit into
   `~/.local/share/mote/src`. If a checkout is there, it does nothing. A failure
   prints a message and does not stop the sandbox.
2. **On mote's first run**, `~/.local/bin/mote` reads the provider input `acq`
   mounts and sets the defaults of the new `~/.mote/config.json`:

   | Provider input | mote setting |
   |---|---|
   | `openai-compatible` | `provider`: `openai` |
   | `facts.baseUrl` | `base_url` |
   | `facts.keyEnv` | `key` (the variable's name, never its value) |
   | `recommendations.primary`, or the first model | `model` |
   | the other model ids | `models`, for `mote -m <id>` |

   Input that is malformed, or names more than one provider, stops mote with an
   error. After the first run, `config.json` is yours and the kit does not
   change it.

mote removes the variable named by `key` from the environment of the model's
shell commands and masks its value in their output.

## Egress

`github.com`, for the checkout. The provider's host comes from the provider kit.

## Updating the pin

Change the commit id in `files/home/mote-install.sh`, and review the
[changes](https://github.com/slavingia/mote/commits/main) between the two.
`MOTE_KIT_REF` overrides it for a trial. A sandbox that already has a checkout
keeps it; recreate the sandbox to update. See
[the decision](docs/decisions/pinned-git-checkout.md).

## Backend parity

Neutral vocabulary only, with no `backend_shortcuts` or `backend_extras`. sbx
and msb mount the provider input at different paths, and both name it in
`ACQ_PROVIDER_INPUT_ROOT`, which is what the kit reads.

## Test

```bash
PYTHONPATH=scripts pytest scripts/tests/test_mote_kit.py      # offline, in CI
RUN_ACQ=1 RUN_MODEL=1 integrations/isolation/acq-kits/mote/scripts/verify
```
