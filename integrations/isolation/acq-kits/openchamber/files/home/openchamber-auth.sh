# shellcheck shell=sh
# Native discovery context; credential values never pass through this shell.
openchamber_auth() {
  OPENCHAMBER_SOURCE_CONFIG="${OPENCHAMBER_SOURCE_CONFIG:-${OPENCODE_CONFIG_DIR:-${XDG_CONFIG_HOME:-$HOME/.config}/opencode}}"
  export OPENCHAMBER_SOURCE_CONFIG
  node "$HOME/openchamber-runtime.mjs" || return 1
  # Provider resources are linked into the private native-service config root.
  XDG_CONFIG_HOME="/dev/shm/acq-openchamber-$(id -u)/config"
  XDG_STATE_HOME="/dev/shm/acq-openchamber-$(id -u)/state"
  OPENCODE_CONFIG_DIR="$XDG_CONFIG_HOME/opencode"
  unset OPENCODE_PASSWORD OPENCODE_SERVER_PASSWORD
  export OPENCODE_CONFIG_DIR XDG_CONFIG_HOME XDG_STATE_HOME
}
