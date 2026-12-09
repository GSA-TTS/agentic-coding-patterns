#!/bin/sh
# Credential arrives on stdin, not argv. Keep the supervised launch attached.
set -eu
case "${1:-}" in
  --apply|--health) ;;
  *) echo "Usage: sh openchamber-launch.sh --apply|--health (credential on stdin)"; exit 2 ;;
esac
if [ "$1" = --apply ]; then
  for service in 'opencode[-]serve' 'open[c]hamber'; do
    if pgrep -u "$(id -u)" -f "supervisor:$service" >/dev/null 2>&1; then
      echo "openchamber: existing supervisor; stop the old launch before retrying" >&2
      exit 1
    fi
  done
fi
unset OPENCODE_PASSWORD OPENCODE_SERVER_PASSWORD
if ! IFS= read -r OPENCODE_PASSWORD; then
  echo "openchamber: credential handoff ended before a complete line" >&2
  exit 1
fi
# shellcheck source=integrations/isolation/acq-kits/openchamber/files/home/openchamber-auth.sh
. "$HOME/openchamber-auth.sh"
export OPENCODE_PASSWORD
openchamber_auth || exit 1
if [ "$1" = --health ]; then
  exec node "$HOME/openchamber-health.mjs"
fi
export OPENCHAMBER_ATTACHED_LAUNCH=1
exec sh "$HOME/openchamber-start.sh"
