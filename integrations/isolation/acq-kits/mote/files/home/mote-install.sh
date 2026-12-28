#!/bin/sh
# mote-install.sh — check out one pinned commit of mote, at every sandbox start.
#
# The commit id is the integrity check: git only accepts objects that hash to
# it. mote has no dependencies, so there is no package manager and no build.
#
# An existing checkout is left alone. mote is told that its source is a git
# repo it may fix on a branch, so a later start must not discard that work.
# To move to a new pin, recreate the sandbox.
#
# Every failure exits 0: an optional CLI must not stop the sandbox. The next
# start tries again.
set -u

ref="${MOTE_KIT_REF:-5079e5bdae9729563868b992a7de1690d0b2c84e}"
repo="https://github.com/slavingia/mote.git"
src="$HOME/.local/share/mote/src"
state="$HOME/.local/state/mote-kit"
log="$state/install.log"
ca="$state/ca-bundle.pem"

give_up() {
  echo "mote: $1; mote is not available this start" >&2
  exit 0
}

mkdir -p "$state" "$(dirname "$src")" || give_up "cannot write under $HOME/.local"

# Behind a TLS-inspecting proxy, trust its CA as well as the system's. Rebuilt
# at every start; ~/.local/bin/mote uses the same file.
rm -f "$ca"
if [ -n "${PROXY_CA_CERT_B64:-}" ]; then
  if printf %s "$PROXY_CA_CERT_B64" | base64 -d > "$ca.new" 2>/dev/null; then
    [ -f /etc/ssl/certs/ca-certificates.crt ] && cat /etc/ssl/certs/ca-certificates.crt >> "$ca.new"
    mv "$ca.new" "$ca"
    export GIT_SSL_CAINFO="$ca"
  else
    rm -f "$ca.new"
    echo "mote: PROXY_CA_CERT_B64 is not valid base64; the proxy CA is not trusted" >&2
  fi
fi

[ -e "$src" ] && exit 0

command -v git >/dev/null 2>&1 || give_up "git not found"
python3 -c 'import sys; sys.exit(sys.version_info < (3, 10))' 2>/dev/null || give_up "Python 3.10 or newer not found"

case "$ref" in
  *[!0-9a-f]*) give_up "MOTE_KIT_REF is not a full commit id" ;;
esac
[ "${#ref}" -eq 40 ] || give_up "MOTE_KIT_REF is not a full commit id"

# Fetch beside the target and rename, so a stopped start leaves no half checkout.
new="$src.new"
rm -rf "$new"
if git init -q "$new" > "$log" 2>&1 \
  && git -C "$new" remote add origin "$repo" >> "$log" 2>&1 \
  && GIT_TERMINAL_PROMPT=0 git -C "$new" -c http.lowSpeedLimit=1 -c http.lowSpeedTime=30 \
       fetch -q --depth 1 origin "$ref" >> "$log" 2>&1 \
  && git -C "$new" checkout -q --detach "$ref" >> "$log" 2>&1; then
  mv "$new" "$src"
else
  rm -rf "$new"
  give_up "could not fetch $ref (see $log)"
fi
