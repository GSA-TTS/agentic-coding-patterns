#!/bin/sh
# paseo-start.sh — install/update the pinned Paseo CLI, then supervise the Paseo
# daemon (which serves the API, the WebSocket, AND the bundled web UI on one port)
# so it auto-restarts if it exits.
#
# SCOPE: this startup script manages the Paseo daemon only. It persists the
# daemon settings Paseo 0.9 reads from config.json, then supervises a single
# `paseo daemon run`. The daemon runs under a respawn loop, so a crash, a
# self-update, or a wrapper-triggered restart (to apply a new worktrees.root)
# self-heals. Because this script runs as a
# `startup` command — which fires on EVERY sandbox start, including a detached
# `acq create` with nobody attached, and runs under the sandbox's tini keepalive
# (PID 1), independent of any interactive session — the daemon + UI come up on
# their own. No `acq exec` / no `acq run` is needed to bring the daemon up.
#
# It ALSO pre-populates Paseo projects from the mounted host directories: after
# the daemon answers /api/health it runs paseo-register-mounts.mjs in the
# background (fail-open, idempotent) so every read-write host project mount is
# registered with the daemon and shows up in the web UI without a manual "Add
# project". See docs/decisions/prepopulate-projects-from-mounts.md.
#
# The kit's `opencode` WRAPPER (files/home/.local/bin/opencode) does NOT own the
# daemon. It is only the entrypoint on the interactive `acq run` path, where it
# pins Paseo's worktree root under the current project, prints connect info, and
# holds PID 1 so that session's sandbox stays up. See
# docs/decisions/supervisor-owns-daemon-wrapper-pins-worktrees.md.
#
# Runs as the agent user (whose uid is assigned at provision and is not
# necessarily 1000) in the background on every sandbox start and is fully
# idempotent: it installs the pinned Paseo CLI only if missing or older than the
# pin (a newer CLI, e.g. self-updated inside the sandbox, is kept, never
# downgraded), then starts a supervisor for the daemon only if one isn't already
# running.
#
# Pins are provided via the environment, with an in-script fallback default kept
# in sync with the kit spec's documented pin:
#   PASEO_CLI_VERSION   — minimum @getpaseo/cli version to have installed (default 0.21.3)
#   PASEO_LISTEN        — daemon bind address (default 0.0.0.0:6767)
#   PASEO_RESTART_DELAY — seconds to wait before respawning the daemon (default 5)

set -eu

# Reconcile a lock left behind by a sandbox restore/migration. This runs only in
# this startup process, never from the daemon's respawn loop. A lock is eligible
# only when its timestamp predates the current kernel boot and its PID is the
# Paseo-owned supervisor-entrypoint, not merely any live process.
reconcile_preboot_lock() {
  _lock="${PASEO_HOME_DIR:-${PASEO_HOME:-$HOME/.paseo}}/paseo.pid"
  _log="${STATE_DIR:-${XDG_STATE_HOME:-$HOME/.local/state}/paseo}/paseo-start.log"
  _proc_root=/proc
  _btime=""
  _pid=""
  _started=""
  _started_epoch=""

  mkdir -p "$(dirname "$_log")" 2>/dev/null || true

  [ -f "$_lock" ] || return 0
  _btime="$(awk '$1 == "btime" { print $2; exit }' "$_proc_root/stat" 2>/dev/null || true)"
  if [ "${PASEO_START_RECONCILE_TEST:-}" = 1 ]; then
    _proc_root="${PASEO_PROC_ROOT:-$_proc_root}"
    _btime="${PASEO_KERNEL_BOOT_TIME:-$_btime}"
  fi
  if ! case "$_btime" in ''|*[!0-9]*) false ;; *) true ;; esac; then
    echo "paseo: pre-boot lock check: kernel boot time unavailable; leaving $_lock untouched" >>"$_log" 2>/dev/null || true
    return 1
  fi

  # Node parses the lock's JSON and normalizes ISO or numeric startedAt values.
  # It emits one tab-separated record and rejects malformed or implausible fields.
  _lock_record="$(node -e '
    const fs = require("fs");
    try {
      const value = JSON.parse(fs.readFileSync(process.argv[1], "utf8"));
      const pid = value.pid;
      const started = value.startedAt;
      const epoch = typeof started === "number" ? started : Date.parse(String(started)) / 1000;
      if (
        typeof pid !== "number" ||
        !Number.isInteger(pid) ||
        pid <= 1 ||
        !Number.isFinite(epoch) ||
        epoch <= 0 ||
        epoch > Date.now() / 1000
      ) process.exit(2);
      process.stdout.write(String(pid) + "\t" + Math.floor(epoch) + "\n");
    } catch { process.exit(2); }
  ' "$_lock" 2>/dev/null || true)"
  _tab="$(printf '\t')"
  _pid="${_lock_record%%"$_tab"*}"
  _started="${_lock_record#*"$_tab"}"
  case "$_pid" in
    ''|*[!0-9]*)
      echo "paseo: pre-boot lock check: malformed or ambiguous lock $_lock; leaving it untouched" >>"$_log" 2>/dev/null || true
      return 1 ;;
  esac
  case "$_started" in
    ''|*[!0-9]*)
      echo "paseo: pre-boot lock check: malformed or ambiguous lock $_lock; leaving it untouched" >>"$_log" 2>/dev/null || true
      return 1 ;;
  esac
  _started_epoch="$_started"
  if [ "$_started_epoch" -ge "$_btime" ] 2>/dev/null; then
    return 0
  fi

  _cmdline="$(tr '\0' ' ' <"$_proc_root/$_pid/cmdline" 2>/dev/null || true)"
  _start_ticks="$(awk '{ print $22 }' "$_proc_root/$_pid/stat" 2>/dev/null || true)"
  _uid="$(awk '/^Uid:/ { print $2; exit }' "$_proc_root/$_pid/status" 2>/dev/null || true)"
  _self_uid="$(id -u)"
  case "$_cmdline" in
    *supervisor-entrypoint.js*)
      case "$_start_ticks" in
        ''|*[!0-9]*)
          echo "paseo: pre-boot lock check: PID $_pid has unreadable process identity; leaving $_lock untouched" >>"$_log" 2>/dev/null || true
          return 1 ;;
      esac
      if [ "$_uid" != "$_self_uid" ]; then
        echo "paseo: pre-boot lock check: PID $_pid has unexpected owner; leaving $_lock untouched" >>"$_log" 2>/dev/null || true
        return 1
      fi ;;
    '')
      echo "paseo: pre-boot lock check: PID $_pid is not live; leaving $_lock for Paseo to reclaim" >>"$_log" 2>/dev/null || true
      return 0 ;;
    *)
      echo "paseo: pre-boot lock check: PID $_pid is live but is not the Paseo supervisor; leaving $_lock untouched" >>"$_log" 2>/dev/null || true
      return 1 ;;
  esac

  _tree_pids="$_pid"
  _pending="$_pid"
  while [ -n "$_pending" ]; do
    _children=""
    for _parent in $_pending; do
      _children="$_children $(pgrep -P "$_parent" 2>/dev/null || true)"
    done
    _pending=""
    for _child in $_children; do
      case " $_tree_pids " in *" $_child "*) ;; *) _tree_pids="$_tree_pids $_child"; _pending="$_pending $_child" ;; esac
    done
  done

  echo "paseo: pre-boot lock check: stopping restored Paseo supervisor PID $_pid" >>"$_log" 2>/dev/null || true
  _check_start_ticks="$(awk '{ print $22 }' "$_proc_root/$_pid/stat" 2>/dev/null || true)"
  _check_cmdline="$(tr '\0' ' ' <"$_proc_root/$_pid/cmdline" 2>/dev/null || true)"
  [ "$_check_start_ticks" = "$_start_ticks" ] && [ "$_check_cmdline" = "$_cmdline" ] || {
    echo "paseo: pre-boot lock check: supervisor identity changed before stop; leaving $_lock untouched" >>"$_log" 2>/dev/null || true
    return 1
  }
  kill -TERM "$_pid" 2>/dev/null || {
    echo "paseo: pre-boot lock check: could not stop PID $_pid; leaving $_lock untouched" >>"$_log" 2>/dev/null || true
    return 1
  }
  _deadline=$(( $(date +%s) + 20 ))
  while :; do
    _tree_live=""
    for _tree_pid in $_tree_pids; do
      [ -e "$_proc_root/$_tree_pid" ] && _tree_live=yes
    done
    [ -z "$_tree_live" ] && [ ! -f "$_lock" ] && {
      echo "paseo: pre-boot lock check: restored supervisor stopped and lock released" >>"$_log" 2>/dev/null || true
      return 0
    }
    if [ "$(date +%s)" -ge "$_deadline" ]; then
      echo "paseo: pre-boot lock check: timeout waiting for PID $_pid and $_lock; leaving lock untouched" >>"$_log" 2>/dev/null || true
      return 1
    fi
    sleep 1
  done
}

# Test-only entry point used by the kit regression suite. It is deliberately
# checked before installation and daemon startup, so it cannot affect a sandbox.
if [ "${PASEO_START_RECONCILE_TEST:-}" = 1 ]; then
  PASEO_HOME_DIR="${PASEO_HOME:-$HOME/.paseo}"
  STATE_DIR="${XDG_STATE_HOME:-$HOME/.local/state}/paseo"
  mkdir -p "$STATE_DIR"
  reconcile_preboot_lock
  exit $?
fi

. "$HOME/paseo-timing.sh"
paseo_timing startup_begin

# Seed only an absent config, before npm work gives attach time to race us.
# ACQ_WORKSPACE is the primary GUEST mount (also under --clone), not necessarily
# an overridden attach cwd. Existing configs belong to the normal shim path.
seed_initial_worktrees_root() {
  case "${ACQ_WORKSPACE:-}" in /*) ;; *) return 0 ;; esac
  _seed_home="${PASEO_HOME:-$HOME/.paseo}"
  # Shell startup and the Node helper must address the same home. Do not infer
  # meanings for relative or literal-tilde homes in this optional optimization.
  case "$_seed_home" in /*) ;; *) return 0 ;; esac
  # The helper trims and lexically resolves its argument. Reject forms that can
  # disagree with shell/filesystem traversal, especially symlink/.. components.
  case "$_seed_home" in
    *[[:space:]]|*/../*|*/..|*/./*|*/.|*//*) return 0 ;;
  esac
  [ -d "$ACQ_WORKSPACE" ] || return 0
  command -v node >/dev/null 2>&1 || return 0
  [ -r "$HOME/paseo-set-worktrees-root.mjs" ] || return 0
  _seed_workspace="$(CDPATH='' cd -- "$ACQ_WORKSPACE" && pwd -P)" || return 1
  _seed_result="$(node "$HOME/paseo-set-worktrees-root.mjs" \
    --initialize-only --paseo-home "$_seed_home" \
    --root "${_seed_workspace%/}/.paseo-worktrees")" || return 1
  case "$_seed_result" in changed|existing) return 0 ;; *) return 1 ;; esac
}
if ! seed_initial_worktrees_root; then
  echo "paseo: initial workspace root could not be seeded; retaining attach-time handling" >&2
fi

# Daemon bind. Keep in sync with the kit spec's publishedPorts guest port (6767)
# and PASEO_LISTEN env. We derive the port from PASEO_LISTEN so a single override
# moves both the bind and the health probe. The default is 0.0.0.0 (all guest
# interfaces): acq's create-time port publish (msb `-p HOST:GUEST`) binds a host
# listener but dials the sandbox's GUEST NETWORK IP, not guest loopback, so a
# 127.0.0.1-only bind is unreachable from the published host port ("Empty reply
# from server" / ERR_EMPTY_RESPONSE). Binding 0.0.0.0 makes the guest port
# reachable through create-time publishedPorts. See spec.yaml environment.
PASEO_LISTEN="${PASEO_LISTEN:-0.0.0.0:6767}"
PASEO_PORT="$(printf '%s' "$PASEO_LISTEN" | sed -n 's/.*:\([0-9][0-9]*\)$/\1/p')"
[ -n "$PASEO_PORT" ] || PASEO_PORT=6767

# The mount-based project registrar (registers each read-write host project
# directory with the daemon so the web UI pre-lists them). Backend-agnostic; see
# the file header and docs/decisions/prepopulate-projects-from-mounts.md.
REGISTER_MOUNTS_SCRIPT="${HOME}/paseo-register-mounts.mjs"
STATE_DIR="${XDG_STATE_HOME:-$HOME/.local/state}/paseo"
mkdir -p "$STATE_DIR" 2>/dev/null || true

# npm global installs land in this prefix's bin, which is NOT on the startup
# shell's PATH by default. Put both possible bins on PATH up front so a
# freshly-installed `paseo` resolves in THIS shell (otherwise the post-install
# `command -v paseo` guard trips and the supervisor section never runs on first
# boot). `$HOME/.npm-global/bin` is the intended Paseo install location; the
# default global prefix remains present so an existing globally-installed Paseo in
# an older sandbox still resolves.
#
# SCOPE LIMIT — this PATH addition is PROCESS-LOCAL. It cannot be persisted for
# other, later `acq exec … sh -c '…'` invocations from here: this script runs as
# the non-root agent user, which cannot write the only files a bare non-login
# `sh -c` would pick up PATH from (/etc/environment, /etc/profile.d/* are
# root-owned, and a plain `sh -c` sources neither /etc/profile nor ~/.profile).
# Below, publication into ~/.local/bin makes the installed CLI discoverable to
# later callers that retain the image PATH, without inheriting this adjustment.
NPM_BIN="$(npm prefix -g 2>/dev/null)/bin"
case ":$PATH:" in *":$NPM_BIN:"*) : ;; *) PATH="$NPM_BIN:$PATH" ;; esac
case ":$PATH:" in *":$HOME/.npm-global/bin:"*) : ;; *) PATH="$HOME/.npm-global/bin:$PATH" ;; esac
export PATH
paseo_timing startup_path_done

# --- Install the pinned Paseo CLI if it is missing or older than the pin. ----
# The pin is a floor, not an exact match. Paseo can update itself inside the
# sandbox, and the sandbox's home persists across stop/start while the kit is
# re-applied from its (possibly older) spec on each start. Reinstalling the older
# pin over a newer CLI is a downgrade, and an interrupted `npm install -g` swap
# can leave the CLI half-written. So a CLI at or above the pin is left alone.
# Compares x.y.z numerically; returns non-zero if either value is not x.y.z.
paseo_version_at_least() {
  for _arg in "$1" "$2"; do
    case "$_arg" in ''|*[!0-9.]*|.*|*.|*..*|*.*.*.*) return 1 ;; esac
    case "$_arg" in *.*.*) ;; *) return 1 ;; esac
  done
  _have="$1"
  _want="$2"
  _oldifs="$IFS"
  IFS=.
  # shellcheck disable=SC2086 # intentional word splitting on "."; digits and dots only
  set -- $_have $_want
  IFS="$_oldifs"
  [ "$#" -eq 6 ] || return 1
  for _field in "$@"; do
    case "$_field" in ''|*[!0-9]*) return 1 ;; esac
  done
  [ "$1" -eq "$4" ] || { [ "$1" -gt "$4" ]; return; }
  [ "$2" -eq "$5" ] || { [ "$2" -gt "$5" ]; return; }
  [ "$3" -ge "$6" ]
}

_ver="${PASEO_CLI_VERSION:-0.21.3}"
_installed_ver=""
paseo_timing version_begin
if command -v paseo >/dev/null 2>&1; then
  _installed_ver="$(paseo --version 2>/dev/null | sed -n 's/^[^0-9]*\([0-9][0-9]*\.[0-9][0-9]*\.[0-9][0-9]*\).*/\1/p; q')"
fi
paseo_timing version_end
if ! paseo_version_at_least "$_installed_ver" "$_ver"; then
  paseo_timing install_begin
  # Route npm through the sandbox proxy. npm honors HTTP(S)_PROXY automatically,
  # but be explicit so any Node-side downloads (none expected for the sherpa
  # prebuilt, which is a plain npm tarball) also proxy.
  [ -n "${HTTPS_PROXY:-${https_proxy:-}}" ] && export npm_config_https_proxy="${HTTPS_PROXY:-$https_proxy}"
  [ -n "${HTTP_PROXY:-${http_proxy:-}}" ]  && export npm_config_proxy="${HTTP_PROXY:-$http_proxy}"
  export npm_config_user_agent="npm"
  # Block install-time lifecycle scripts (preinstall/install/postinstall) across
  # the whole tree (wz-gsa hardening #2). @getpaseo/cli + @getpaseo/server are
  # plain JS packages and sherpa-onnx-node resolves via platform PREBUILT
  # optionalDependencies (no build step), so nothing in this tree NEEDS a
  # lifecycle script to be usable — cutting them removes the postinstall
  # arbitrary-code-execution vector at install time. `bin` symlinks for the
  # top-level `paseo` command are created by npm regardless of --ignore-scripts,
  # so the CLI still resolves. If a future @getpaseo release grows a required
  # postinstall, the `command -v paseo` guard below trips and verify step 3
  # (Paseo CLI installed) fails — drop --ignore-scripts then. Verified live: see
  # scripts/verify (install + daemon-up assertions run with this in place).
  export npm_config_ignore_scripts="true"
  # Build a CA bundle for Node-based downloads. NODE_EXTRA_CA_CERTS *appends* to
  # Node's built-in roots, which lack both the sandbox proxy CA and any
  # HTTPS-inspection CA (e.g. Zscaler). Concatenate the sandbox proxy CA
  # (PROXY_CA_CERT_B64) and the system trust store (populated with the inspection
  # CA by the zscaler-ca-certificate kit) so the full chain validates behind an
  # inspecting proxy — the proxy CA alone is not sufficient.
  _ca="$HOME/.local/state/paseo/ca-bundle.pem"
  mkdir -p "$(dirname "$_ca")"
  : > "$_ca"
  [ -n "${PROXY_CA_CERT_B64:-}" ] && printf %s "$PROXY_CA_CERT_B64" | base64 -d >> "$_ca" 2>/dev/null
  [ -f /etc/ssl/certs/ca-certificates.crt ] && cat /etc/ssl/certs/ca-certificates.crt >> "$_ca"
  [ -s "$_ca" ] && export NODE_EXTRA_CA_CERTS="$_ca"
  # On the sbx-template base the default npm global prefix's lib/ dir is
  # root-owned (the template provisions global tooling as root), so installing
  # there as the agent fails EACCES. Do NOT use `sudo npm`: npm resolves its cache
  # from HOME, and root + HOME=/home/agent creates root-owned files in the agent's
  # ~/.npm cache. Install into an agent-owned per-user prefix/cache instead. The
  # package is still invoked as a global install, but all files it writes are owned
  # by the agent user and lifecycle scripts remain disabled above.
  #
  # `--prefix`/`--cache` on the COMMAND LINE, not just npm_config_prefix/
  # npm_config_cache env exports: verified live that this kit's own base image
  # persistently exports an uppercase NPM_CONFIG_PREFIX, which npm's config
  # precedence reads over a lowercase npm_config_prefix export — an env-only
  # override would silently install back into the root-owned system prefix and
  # fail EACCES, defeating this entire fix. A CLI flag always outranks any env
  # var regardless of case, so it can't be silently shadowed the same way. Same
  # pattern the sibling pi-coding-agent kit uses for the identical reason.
  mkdir -p "$HOME/.npm-global" "$HOME/.npm"
  _install_rc=0
  npm install -g --prefix "$HOME/.npm-global" --cache "$HOME/.npm" \
    "@getpaseo/cli@${_ver}" >>"$HOME/.local/state/paseo/paseo-install.log" 2>&1 || _install_rc=$?
  paseo_timing install_end "$_install_rc"
fi
command -v paseo >/dev/null 2>&1 || {
  # Route the marker to BOTH the log and stderr. This is written for ANY
  # unsuccessful install (the install above runs with `|| true`), including
  # TRANSIENT causes (npm/registry 503, a proxy blip). It is NOT a
  # definitive-failure signal — verify's fast-fail path does not trip on it, so a
  # transient failure can ride the normal readiness timeout.
  echo "paseo install failed; see $HOME/.local/state/paseo/paseo-install.log" \
    | tee -a "$HOME/.local/state/paseo/paseo-install.log" >&2
  exit 0   # never fail the sandbox over an optional UI
}

# Publish into the image's existing user bin, without changing later shells' PATH.
# The receipt records only a link we created. Never replace a foreign destination,
# even when it happens to point at the same CLI. Canonical targets keep readlink-
# based package discovery working and avoid linking back to our own public name.
publish_paseo_cli() {
  _cli_target=""
  for _cli_candidate in "$HOME/.npm-global/bin/paseo" "$NPM_BIN/paseo"; do
    if [ -f "$_cli_candidate" ] && [ -x "$_cli_candidate" ]; then
      _cli_target="$(readlink -f "$_cli_candidate" 2>/dev/null)" || return 1
      break
    fi
  done
  if [ -z "$_cli_target" ]; then
    _cli_candidate="$(command -v paseo 2>/dev/null)" || return 1
    _cli_target="$(readlink -f "$_cli_candidate" 2>/dev/null)" || return 1
  fi
  _cli_link="$HOME/.local/bin/paseo"
  [ "$_cli_target" != "$_cli_link" ] && [ -f "$_cli_target" ] && [ -x "$_cli_target" ] || return 1
  _cli_receipt="$STATE_DIR/paseo-cli-link-target"
  _cli_owned=""
  if [ -r "$_cli_receipt" ]; then
    read -r _cli_owned < "$_cli_receipt" || return 1
  fi
  if [ -e "$_cli_link" ] || [ -L "$_cli_link" ]; then
    if [ ! -L "$_cli_link" ] || [ -z "$_cli_owned" ]; then
      echo "paseo: preserving existing CLI destination; public CLI link not managed by kit" >&2
      return 0
    fi
    _cli_current="$(readlink "$_cli_link")" || return 1
    if [ "$_cli_current" != "$_cli_owned" ]; then
      echo "paseo: preserving changed CLI link; destination no longer managed by kit" >&2
      return 0
    fi
    [ "$_cli_current" != "$_cli_target" ] || return 0
    # -n prevents following a stale link that now points to a directory.
    ln -sfn "$_cli_target" "$_cli_link" || return 1
  else
    mkdir -p "$HOME/.local/bin" || return 1
    # No force: a destination created since the check is preserved.
    ln -s "$_cli_target" "$_cli_link" || return 1
  fi
  printf '%s\n' "$_cli_target" > "$_cli_receipt" || return 1
}
if ! publish_paseo_cli; then
  echo "paseo: could not publish managed CLI link; check user bin/state permissions" >&2
fi

# --- Persist daemon configuration that Paseo 0.9 no longer accepts as flags. ---
# Paseo 0.9 removed `paseo daemon start --listen/--web-ui/--foreground` and, in
# managed `daemon start` mode, strips PASEO_* daemon-setting env vars before the
# worker starts. Persist the settings the sandbox depends on so both `daemon run`
# and any local status/config tooling agree on the expected shape.
PASEO_HOME_DIR="${PASEO_HOME:-$HOME/.paseo}"
mkdir -p "$PASEO_HOME_DIR" 2>/dev/null || true
CONFIG_LOCK_DIR="$PASEO_HOME_DIR/.config-json.lock"
_have_config_lock=""
cleanup_config_lock() {
  [ "$_have_config_lock" = yes ] && rmdir "$CONFIG_LOCK_DIR" 2>/dev/null || true
}
trap cleanup_config_lock EXIT HUP INT TERM
acquire_config_lock() {
  _deadline=$(( $(date +%s) + 30 ))
  while ! mkdir "$CONFIG_LOCK_DIR" 2>/dev/null; do
    [ "$(date +%s)" -ge "$_deadline" ] && return 1
    sleep 1
  done
  _have_config_lock=yes
}
release_config_lock() {
  cleanup_config_lock
  _have_config_lock=""
}

config_ok=yes
paseo_timing config_begin
if ! acquire_config_lock; then
  paseo_timing config_end 1
  echo "paseo: error: could not lock $PASEO_HOME_DIR/config.json; not starting unverified daemon" >&2
  exit 0
fi
if ! paseo daemon config set --home "$PASEO_HOME_DIR" --string daemon.listen "$PASEO_LISTEN" >>"$STATE_DIR/paseo-config.log" 2>&1; then
  echo "paseo: error: could not persist daemon.listen=$PASEO_LISTEN; see $STATE_DIR/paseo-config.log" >&2
  config_ok=""
fi
if ! paseo daemon config set --home "$PASEO_HOME_DIR" features.webUi.enabled true >>"$STATE_DIR/paseo-config.log" 2>&1; then
  echo "paseo: error: could not persist features.webUi.enabled=true; see $STATE_DIR/paseo-config.log" >&2
  config_ok=""
fi
if ! paseo daemon config set --home "$PASEO_HOME_DIR" daemon.relay.enabled false >>"$STATE_DIR/paseo-config.log" 2>&1; then
  echo "paseo: error: could not persist daemon.relay.enabled=false; see $STATE_DIR/paseo-config.log" >&2
  config_ok=""
fi
if ! node "$HOME/paseo-assert-daemon-config.mjs" --paseo-home "$PASEO_HOME_DIR" --listen "$PASEO_LISTEN" >>"$STATE_DIR/paseo-config.log" 2>&1; then
  echo "paseo: error: config.json does not contain required daemon settings; not starting unverified daemon" >&2
  config_ok=""
fi
release_config_lock
if [ -z "$config_ok" ]; then
  paseo_timing config_end 1
  exit 0
fi
paseo_timing config_end

if ! reconcile_preboot_lock; then
  echo "paseo: pre-boot lock reconciliation did not complete; not starting a second daemon" >&2
  exit 0
fi

# --- Supervise the Paseo daemon (idempotent). --------------------------------
# The daemon runs UNSECURED (no PASEO_PASSWORD) — the sandbox is the security
# boundary, and the published host port is loopback only. `daemon run` is Paseo
# 0.9's foreground/deployment launch path: it keeps daemon-setting env overrides
# available and runs Paseo's own supervisor-entrypoint (IPC restart + crash
# restart) in the foreground, so our outer loop can still see it exit and relaunch
# it. No systemd — this script is launched in the background by the kit's startup
# command, so the supervisor loop runs backgrounded here and lives for the
# container's lifetime, held open by the sandbox's tini keepalive (PID 1)
# regardless of whether anyone attaches.
#
# RESTART_DELAY: seconds to wait before respawning a stopped daemon.
RESTART_DELAY="${PASEO_RESTART_DELAY:-5}"

# Guard against a second startup run (idempotent restarts) spawning a duplicate
# supervisor: only start one if it isn't already running. The loop is launched
# with a marker ARGUMENT ("supervisor:paseo-daemon") that the inner `sh -c`
# ignores; pgrep -f matches the whole command line, so it finds the loop by that
# marker. (An argument, not `exec -a` — the startup shell is POSIX sh/dash, which
# has no `exec -a`.)
supervisor_running() { pgrep -u "$(id -u)" -f "supervisor:$1" >/dev/null 2>&1; }

DAEMON_LOG="$HOME/.local/state/paseo/paseo-daemon.log"
mkdir -p "$(dirname "$DAEMON_LOG")" 2>/dev/null || true

# Start the daemon supervisor unless already running. `paseo daemon run` blocks,
# so the supervisor can see it exit and relaunch it.
# argv to the inner sh -c: $0=marker, $1=RESTART_DELAY, $2=PASEO_LISTEN.
if ! supervisor_running paseo-daemon; then
  paseo_timing supervisor_spawn
  ( sh -c '
      . "$HOME/paseo-timing.sh"
      while :; do
        echo "[supervisor] starting paseo daemon at $(date -u +%FT%TZ)"
        # Let Paseo own its PID lock. It already reclaims dead-owner/stale locks,
        # and deleting the lock here could remove a live worker lock during
        # restart races.
        paseo_timing daemon_launch
        _daemon_rc=0
        PASEO_LISTEN="$2" PASEO_WEB_UI_ENABLED=true PASEO_RELAY_ENABLED=false paseo daemon run --home "${PASEO_HOME:-$HOME/.paseo}" || _daemon_rc=$?
        paseo_timing daemon_exit "$_daemon_rc"
        echo "[supervisor] paseo daemon exited; restarting in ${1}s"
        paseo_timing backoff_begin
        sleep "$1"
        paseo_timing backoff_end
      done
    ' "supervisor:paseo-daemon" "$RESTART_DELAY" "$PASEO_LISTEN" \
    >>"$DAEMON_LOG" 2>&1 ) &
else
  paseo_timing supervisor_existing
fi

# --- Pre-populate projects from the mounted host directories (every boot). -----
# Register each read-write host project directory mounted into this sandbox with
# the daemon so the web UI pre-lists them (no manual "Add project" per repo).
# This runs on EVERY start (idempotent — the daemon dedups by root path), so a
# mount added on a later start is picked up too. It is intentionally NOT gated on
# a marker file. We run it in the BACKGROUND after waiting (bounded) for the
# daemon to answer /api/health, so it neither blocks the supervisor loop nor
# races the daemon's first listen. The helper itself is fully fail-open (it never
# exits non-zero and never throws out of its loop), so this can never break the
# sandbox; a transient failure just means the UI shows fewer projects until the
# next start. Log to its own file for diagnosis.
REGISTER_LOG="$HOME/.local/state/paseo/paseo-register.log"
if [ -f "$REGISTER_MOUNTS_SCRIPT" ] && command -v node >/dev/null 2>&1; then
  (
    _i=0
    while [ "$_i" -lt 60 ]; do
      if curl -fsS "http://127.0.0.1:$PASEO_PORT/api/health" >/dev/null 2>&1; then
        break
      fi
      _i=$((_i + 1))
      sleep 2
    done
    node "$REGISTER_MOUNTS_SCRIPT" >>"$REGISTER_LOG" 2>&1 || true
  ) &
fi
