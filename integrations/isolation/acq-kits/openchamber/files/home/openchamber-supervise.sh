#!/bin/sh
# Run one child at a time; termination cleans up that child before releasing lock.
set -eu
# $1 is a non-secret supervisor marker for process-count diagnostics.
delay=$2
shift 2
child=""
stop_child() {
  trap '' INT TERM HUP
  if [ -n "$child" ]; then
    if kill -0 "$child" 2>/dev/null; then
      kill -TERM "$child"
    fi
    if wait "$child"; then :; else
      echo "openchamber: service child stopped with nonzero status" >&2
    fi
  fi
}
trap stop_child EXIT
trap 'exit 130' INT
trap 'exit 143' TERM HUP
while :; do
  "$@" &
  child=$!
  if wait "$child"; then code=0; else code=$?; fi
  child=""
  printf 'openchamber: service exited (%s); retrying in %ss\n' "$code" "$delay" >&2
  sleep "$delay" &
  child=$!
  wait "$child"
  child=""
done
