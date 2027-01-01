# Small sandbox image: what acq and its built-in kits need, and nothing else.
# No Nix, devenv, Docker engine, Go, Java, or compilers. Projects that need those
# use the devenv image, or a team image built FROM this one. See README.md.
#
# To update: bump the pins below and VERSION together. Every download is checked
# against a SHA-256 recorded here, one per architecture.

# debian:trixie-slim. The digest is the multi-arch index, so one pin covers amd64
# and arm64.
ARG BASE_IMAGE=debian:trixie-slim@sha256:faa19aad47c2bab02ff384beff2e98af8a452d6a089015a639b502e123d48979

# ---- downloads (not shipped) ---------------------------------------------
FROM ${BASE_IMAGE} AS downloads

# Node 24 is the newest line every kit in this repo accepts.
ARG NODE_VERSION=24.24.0
ARG NODE_SHA256_AMD64=e18f625c59096773a08eabc889e41a9b44a265478ca3ad36441b66f8216dde17
ARG NODE_SHA256_ARM64=1d72b6c0f94bed300f455af7a57c373b1b899cf6768c51176b336a200db5de31

ARG GH_VERSION=2.108.0
ARG GH_SHA256_AMD64=09e70fd99387e52be0194131aafbac111d3404970ccc0a936f77654bba5f691e
ARG GH_SHA256_ARM64=46bb1b078dc84ce817b6a14dc1eeb3e1d7c7e6c16f61a84b73ed8a2f4466df02

ARG TARGETARCH

RUN apt-get update \
 && apt-get install -y --no-install-recommends ca-certificates curl xz-utils

# Node's headers and docs (about 80 MB) stay behind: nothing here compiles
# native modules.
RUN set -eu; \
    case "$TARGETARCH" in \
      amd64) node_arch=x64;   node_sha="$NODE_SHA256_AMD64"; gh_sha="$GH_SHA256_AMD64" ;; \
      arm64) node_arch=arm64; node_sha="$NODE_SHA256_ARM64"; gh_sha="$GH_SHA256_ARM64" ;; \
      *) echo "unsupported architecture: $TARGETARCH" >&2; exit 1 ;; \
    esac; \
    curl -fsSL "https://nodejs.org/dist/v${NODE_VERSION}/node-v${NODE_VERSION}-linux-${node_arch}.tar.xz" -o /tmp/node.tar.xz; \
    echo "${node_sha}  /tmp/node.tar.xz" | sha256sum -c -; \
    curl -fsSL "https://github.com/cli/cli/releases/download/v${GH_VERSION}/gh_${GH_VERSION}_linux_${TARGETARCH}.tar.gz" -o /tmp/gh.tar.gz; \
    echo "${gh_sha}  /tmp/gh.tar.gz" | sha256sum -c -; \
    mkdir -p /tmp/node /tmp/gh /out/bin /out/lib/node_modules /out/share/licenses/node /out/share/licenses/gh; \
    tar -xJf /tmp/node.tar.xz -C /tmp/node --strip-components=1 --no-same-owner; \
    tar -xzf /tmp/gh.tar.gz -C /tmp/gh --strip-components=1 --no-same-owner; \
    mv /tmp/node/bin/node /tmp/gh/bin/gh /out/bin/; \
    mv /tmp/node/lib/node_modules/npm /out/lib/node_modules/; \
    rm -rf /out/lib/node_modules/npm/docs /out/lib/node_modules/npm/man; \
    ln -s ../lib/node_modules/npm/bin/npm-cli.js /out/bin/npm; \
    ln -s ../lib/node_modules/npm/bin/npx-cli.js /out/bin/npx; \
    cp /tmp/node/LICENSE /out/share/licenses/node/; \
    cp /tmp/gh/LICENSE /out/share/licenses/gh/

# ---- the image -----------------------------------------------------------
FROM ${BASE_IMAGE}

# socat and openssh-client carry the host's SSH agent for commit signing.
# ripgrep is here because OpenCode searches with it, and sandbox network rules can
# stop OpenCode from downloading its own copy. tini reaps the background processes
# that kits start. apt moves to HTTPS because acq's network rules allow Debian's
# mirrors only on port 443, and `sudo apt-get install` should work in a sandbox.
RUN apt-get update \
 && apt-get install -y --no-install-recommends \
      ca-certificates \
      curl \
      git \
      jq \
      less \
      openssh-client \
      procps \
      python3 \
      python3-venv \
      ripgrep \
      socat \
      sudo \
      tini \
      unzip \
      xz-utils \
 && sed -i 's|http://|https://|' /etc/apt/sources.list.d/debian.sources \
 && rm -rf /var/lib/apt/lists/* /var/cache/apt/* /var/log/apt /var/log/dpkg.log

COPY --from=downloads /out/ /usr/local/

# The user contract shared by the sbx and msb backends: `agent`, UID 1000,
# passwordless sudo, proxy and CA settings kept across sudo, and an npm prefix the agent
# can write to. acq also looks for Node at /usr/bin/node.
# /etc/sandbox-persistent.sh is where sandboxes built on Docker's templates keep
# environment settings for every shell; kit docs refer to it.
# Debian's stock ~/.profile goes: acq writes its own, which loads the snippets kits
# put in ~/.rc.d, but only when there is no ~/.profile already.
RUN useradd --create-home --uid 1000 --shell /bin/bash agent \
 && printf '%s\n' \
      'agent ALL=(ALL) NOPASSWD:ALL' \
      'Defaults:agent env_keep += "HTTP_PROXY HTTPS_PROXY NO_PROXY http_proxy https_proxy no_proxy"' \
      'Defaults:agent env_keep += "SSL_CERT_FILE NODE_EXTRA_CA_CERTS REQUESTS_CA_BUNDLE CURL_CA_BUNDLE"' \
      > /etc/sudoers.d/agent \
 && chmod 0440 /etc/sudoers.d/agent \
 && visudo -cq \
 && rm /home/agent/.profile \
 && ln -s /usr/local/bin/node /usr/bin/node \
 && install -d -o agent -g agent \
      /usr/local/share/npm-global \
      /home/agent/.local /home/agent/.local/bin \
      /home/agent/.rc.d \
      /home/agent/workspace \
 && install -o agent -g agent -m 0644 /dev/null /etc/sandbox-persistent.sh

# NODE_USE_SYSTEM_CA: Node ignores the system's CA certificates by default, and that
# is where kits and msb put the certificate of a TLS-inspecting proxy.
ENV PATH=/home/agent/.local/bin:/usr/local/share/npm-global/bin:/usr/local/sbin:/usr/local/bin:/usr/sbin:/usr/bin:/sbin:/bin \
    NPM_CONFIG_PREFIX=/usr/local/share/npm-global \
    BASH_ENV=/etc/sandbox-persistent.sh \
    NODE_USE_SYSTEM_CA=1 \
    LANG=C.UTF-8

USER agent
WORKDIR /home/agent/workspace
ENTRYPOINT ["tini", "--"]
CMD ["bash"]
