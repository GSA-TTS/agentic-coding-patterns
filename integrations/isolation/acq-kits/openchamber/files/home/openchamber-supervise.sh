#!/bin/sh
# Compatibility entrypoint for the pidfd-owning Linux supervisor.
set -eu
exec python3 "$(dirname "$0")/openchamber-process.py" "$@"
