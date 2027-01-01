#!/bin/sh
# Checks that run INSIDE the slim image, as the `agent` user:
#
#   podman run --rm -i IMAGE sh -s < smoke-test.sh
#
# Offline on purpose: it tests what the image ships, not the network.
set -u

fails=0
check() {
  label="$1"
  shift
  if out=$("$@" 2>&1); then
    printf 'ok    %s\n' "$label"
  else
    printf 'FAIL  %s: %s\n' "$label" "$out"
    fails=$((fails + 1))
  fi
}

check "runs as agent, UID 1000" sh -c '[ "$(id -un):$(id -u)" = agent:1000 ]'
check "home is writable" test -w /home/agent
check "sudo needs no password" sudo -n true
check "sudo keeps proxy settings" sh -c \
  '[ "$(HTTPS_PROXY=http://proxy.example:1 sudo -n printenv HTTPS_PROXY)" = http://proxy.example:1 ]'
check "sudo keeps CA settings" sh -c \
  '[ "$(NODE_EXTRA_CA_CERTS=/x.pem sudo -n printenv NODE_EXTRA_CA_CERTS)" = /x.pem ]'
check "node is at /usr/bin/node" /usr/bin/node --version
check "node is 22.19 or newer" node -e \
  'const [a, b] = process.versions.node.split(".").map(Number); process.exit(a > 22 || (a === 22 && b >= 19) ? 0 : 1)'

for tool in bash curl gh git jq less npm npx python3 rg socat ssh ssh-add ssh-keygen tar unzip xz; do
  check "$tool is on PATH" sh -c 'command -v "$1"' sh "$tool"
done

check "npm runs" npm --version
check "npm global prefix is writable" sh -c 'test -w "$(npm prefix -g)"'
check "gh runs" gh --version
check "python venv with pip" sh -c 'd=$(mktemp -d) && python3 -m venv "$d" && "$d/bin/pip" --version'
check "git commits" sh -c 'd=$(mktemp -d) && git init -q "$d" && git -C "$d" -c user.name=t -c user.email=t@example.gov commit -q --allow-empty -m t'
check "root can write system git config" sudo -n git config --system acq.smoke-test true
check "CA bundle can be rebuilt" sudo -n update-ca-certificates
check "apt uses HTTPS only" sh -c '! grep -rqs "http://" /etc/apt/sources.list /etc/apt/sources.list.d'
check "shell snippet directory exists" test -d /home/agent/.rc.d
check "no stock ~/.profile, so acq can write its own" test ! -e /home/agent/.profile

# These belong in the devenv image. Finding one here means the image has grown
# past its purpose.
for tool in nix devenv dockerd go gcc java; do
  check "$tool is absent" sh -c '! command -v "$1"' sh "$tool"
done

if [ "$fails" -ne 0 ]; then
  printf '%s check(s) failed\n' "$fails"
  exit 1
fi
echo "all checks passed"
