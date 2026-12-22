#!/bin/sh
# Compatibility entrypoint: startup owns the native service, not private prompts.
set -eu
case "${1:-}" in
  --health) exec node "$HOME/openchamber-health.mjs" ;;
  *) echo "openchamber: services start automatically; use acq run for the TUI" >&2; exit 2 ;;
esac
