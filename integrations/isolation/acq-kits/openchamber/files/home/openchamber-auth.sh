# shellcheck shell=sh
# Sourced by startup and terminal entrypoints. Never print credential values.
# See docs/decisions/shared-server-authentication.md.
openchamber_auth() {
  if [ -n "${OPENCODE_PASSWORD:-}" ] && [ -n "${OPENCODE_SERVER_PASSWORD:-}" ] &&
     [ "$OPENCODE_PASSWORD" != "$OPENCODE_SERVER_PASSWORD" ]; then
    echo "openchamber: conflicting runtime server credentials" >&2
    return 1
  fi
  OPENCODE_PASSWORD="${OPENCODE_PASSWORD:-${OPENCODE_SERVER_PASSWORD:-}}"
  case "$OPENCODE_PASSWORD" in
    ''|*[!A-Za-z0-9_-]*)
      echo "openchamber: runtime server credential required (32+ URL-safe characters)" >&2
      return 1 ;;
  esac
  if [ "${#OPENCODE_PASSWORD}" -lt 32 ]; then
    echo "openchamber: runtime server credential must contain at least 32 characters" >&2
    return 1
  fi
  OPENCODE_SERVER_PASSWORD="$OPENCODE_PASSWORD"
  export OPENCODE_PASSWORD OPENCODE_SERVER_PASSWORD
}
