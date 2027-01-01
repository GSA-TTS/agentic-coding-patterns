# slim sandbox image

A small base image for agentic-coding sandboxes. It has what `acq` and its built-in
kits need, and leaves out everything else, so a first sandbox starts sooner.

It has no agent in it. A kit installs the agent when the sandbox is created.

## Which image do I want?

| Your project | Image |
|--------------|-------|
| Most projects, and anyone trying `acq` for the first time | `slim-shell` (this one) |
| Uses [devenv](https://devenv.sh) or Nix, builds or runs Docker containers, or needs Go, Java or a C compiler | [`devenv-shell`](../devenv/) |
| Needs one or two extra tools | Your own image, built from this one (see below) |

## Use it

```sh
ACQ_IMAGE=ghcr.io/gsa-tts/agentic-coding-patterns/slim-shell:<tag> acq create opencode .
```

## What is in it

| Included | Why |
|----------|-----|
| bash, curl, CA certificates, sudo, tar, unzip, xz | Kits install and configure tools with these |
| git, GitHub CLI, SSH client, socat | Clone, open pull requests, and sign commits with the host's SSH agent |
| Node 24 and npm | The OpenCode kit renders its settings with Node; other agent kits install with npm |
| Python 3 with `venv` and pip | Everyday scripts |
| ripgrep, jq, less, procps | Search and inspection. OpenCode searches with ripgrep, and sandbox network rules can stop it from downloading its own copy |

**Not included**, compared with `devenv-shell`: Nix, devenv, direnv, the Docker
engine and CLI, Go, Java, C and C++ compilers, `make`, `uv`, `bubblewrap`, and
Docker's clipboard bridge. An npm or Python package that has to compile native code
will not install until you add a compiler.

## Add a tool

For one sandbox, install it from inside. `acq`'s network rules allow Debian's
mirrors:

```sh
sudo apt-get update && sudo apt-get install -y make gcc libc6-dev
```

For a whole team, build an image, so nobody has to repeat that step:

```dockerfile
FROM ghcr.io/gsa-tts/agentic-coding-patterns/slim-shell:<tag>
USER root
RUN apt-get update \
 && apt-get install -y --no-install-recommends make \
 && rm -rf /var/lib/apt/lists/*
USER agent
```

## Test a change before it is published

Every pull request that touches this directory builds both architectures, runs
[`smoke-test.sh`](smoke-test.sh), checks the download size, and attaches the images
to the workflow run. To try one with the `msb` backend:

```sh
gh run download <run-id> --name slim-shell-arm64    # or slim-shell-amd64
msb image load -i slim-shell-arm64.tar -t localhost/slim-shell:test
ACQ_MSB_PULL=never acq create opencode . --image localhost/slim-shell:test
```

## Size budget

The build fails when the download is over 130 MB. If a new tool needs more room,
raise `MAX_MB` in [`slim-image.yml`](../../../../.github/workflows/slim-image.yml) in
the same change, so reviewers can weigh the cost.

Layers use zstd compression, which is about a quarter smaller than gzip here. A
container tool that cannot read zstd layers needs a newer version.

## Versions

[`VERSION`](VERSION) is the published tag. Bump it with any change to the
`Dockerfile`. The workflow refuses to publish a version twice. `latest` moves, so pin
a version or a digest in anything that lasts.

The base image, Node and GitHub CLI are pinned by SHA-256. Debian packages come from
Debian's signed repositories at build time, so a new version also picks up their
security updates.
