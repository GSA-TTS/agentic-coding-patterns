#!/usr/bin/env node
// paseo-register-mounts.mjs — pre-populate Paseo PROJECTS from the host
// directories mounted into this sandbox, so the web UI already lists mounted
// repos the moment you connect (no manual "Add project" per repo).
//
// WHY THIS EXISTS: acq bind-mounts one or more host project directories into the
// guest. Paseo, however, only learns about a project when something registers it
// (the `acq run` entrypoint opens the FIRST/primary mount via the shim; the
// others are invisible until you add them by hand). This helper registers EVERY
// mounted host project directory with the daemon at startup, idempotently.
//
// HOW IT TALKS TO THE DAEMON: via the CLI's own public `paseo project create
// <path> --json` subcommand (one short-lived subprocess per project directory).
// That subcommand calls the daemon's `project.add.request` internally
// (`client.addProject(cwd)`) and is:
//   * idempotent — the same rootPath returns the same projectId (no duplicates),
//   * works for non-git dirs (registered as kind "non_git"),
//   * exits 1 with `{"error":{"code":..., "message":...}}` on stderr for a bad
//     path or an unreachable daemon, instead of throwing out of this script.
// Before registering, a qualifying mount is expanded: if the mount is itself a
// Git repo, register it; otherwise register direct child dirs that have a `.git`
// entry; if none exist, fall back to the mount itself. The child scan is shallow
// by design. (Alternatives were rejected: `workspace create` mints a NEW
// workspace record every call — workspace spam across restarts — and `terminal
// create` leaves a stray terminal behind. See
// docs/decisions/prepopulate-projects-from-mounts.md.)
//
// WHY THE PUBLIC CLI SUBCOMMAND, NOT AN INTERNAL IMPORT: this script originally
// imported the CLI's internal connector module directly
// (`<cli-pkg>/dist/utils/client.js` -> `connectToDaemon`) because, at the CLI
// version first pinned here (0.4.0), there was no `paseo project` subcommand at
// all. The CLI gained a public `project create`/`project ls` surface in 0.9.0.
// That internal path was never a stable contract: a CLI bundling change moved
// `connectToDaemon` into a content-hashed chunk file starting at CLI 0.18.x,
// which made the internal import throw ENOENT on every sandbox boot. Because
// this script is deliberately fail-open (see below), that failure was silent —
// it logged one line and exited 0, leaving the project picker empty with no
// visible error. Shelling out to the CLI's OWN public subcommand removes the
// dependency on CLI-internal file layout entirely: the `paseo project create`
// argument/output contract is versioned by commander, not by the bundler.
//
// WHICH MOUNTS COUNT (backend-agnostic — no reliance on the source-name token,
// which is a per-path hash on msb and the literal "host" on sbx, i.e. NOT a
// stable key across users or backends): a mount is treated as a host project
// directory when ALL of these hold, read from /proc/mounts:
//   1. fstype == "virtiofs"                      (the host-share fstype both
//                                                 acq backends use)
//   2. mounted read-write                        (ro mounts are SKIPPED by
//                                                 requirement)
//   3. the target is an existing DIRECTORY       (excludes sbx's /etc/resolv.conf
//                                                 and /etc/hosts, which are bind
//                                                 FILES over virtiofs)
//   4. the target is NOT under a system prefix    (/etc /run /proc /sys /dev, or
//                                                 "/" itself)
//   5. the target's basename does NOT start "."   (skips the backend runtime dir
//                                                 — /.msb today, and any future
//                                                 /.<backend> by convention —
//                                                 without hard-coding a name)
//
// FAIL-OPEN: project pre-population is a convenience, never a reason to break the
// sandbox. Every per-directory registration attempt is isolated in try/catch,
// and the process ALWAYS exits 0 — even if `paseo` cannot be found on PATH, the
// daemon is unreachable, or some registrations fail. Errors are logged for
// diagnosis (one line per directory, so a single failure never hides the rest).

import { existsSync, readdirSync, readFileSync, statSync } from "node:fs";
import { execFile, execFileSync } from "node:child_process";
import { basename, join, resolve } from "node:path";
import { pathToFileURL } from "node:url";
import { promisify } from "node:util";

const execFileAsync = promisify(execFile);

// Target-path prefixes we never treat as a host project (system / pseudo mounts).
// Matching is prefix-aware: an exact match or a "<prefix>/" child both count.
const SYSTEM_PREFIXES = ["/etc", "/run", "/proc", "/sys", "/dev"];

function log(msg) {
  process.stdout.write(`paseo-register-mounts: ${msg}\n`);
}

// Resolve the `paseo` binary's absolute path from PATH, so the subprocess calls
// below do not depend on PATH being identical in a later shell.
function resolvePaseoBinary() {
  try {
    const binPath = execFileSync("sh", ["-c", "command -v paseo"], {
      encoding: "utf8",
    }).trim();
    return binPath || null;
  } catch {
    return null;
  }
}

// Interpret `paseo project create --json`'s successful stdout payload.
export function parseCreateSuccess(stdout) {
  let payload;
  try {
    payload = JSON.parse(stdout);
  } catch (err) {
    throw new Error(`could not parse CLI output: ${err.message}`);
  }
  if (!payload || typeof payload.projectId !== "string") {
    throw new Error(`unexpected CLI output: ${stdout.trim()}`);
  }
  return payload;
}

// Interpret a failed `paseo project create --json` invocation (non-zero exit).
// The CLI reports structured errors as JSON on stderr; fall back to the raw
// stderr text, then the subprocess error message, so a skip reason is never
// empty even if the CLI's output shape changes.
export function describeCreateFailure(err) {
  const stderr =
    err && typeof err === "object" && typeof err.stderr === "string"
      ? err.stderr.trim()
      : "";
  if (stderr) {
    try {
      const parsed = JSON.parse(stderr);
      if (parsed?.error?.message) return parsed.error.message;
      if (parsed?.error?.code) return parsed.error.code;
    } catch {
      // Not JSON (e.g. a crash trace) — fall through to the raw text below.
    }
    return stderr;
  }
  return err && err.message ? err.message : String(err);
}

function isUnderSystemPrefix(target) {
  if (target === "/") return true;
  return SYSTEM_PREFIXES.some(
    (prefix) => target === prefix || target.startsWith(`${prefix}/`),
  );
}

// Un-escape the octal escapes the kernel uses in /proc/mounts fields (space =
// \040, tab = \011, newline = \012, backslash = \134).
function unescapeMountField(field) {
  return field.replace(/\\(\d{3})/g, (_, oct) =>
    String.fromCharCode(parseInt(oct, 8)),
  );
}

export function hasGitEntry(dir) {
  return existsSync(join(dir, ".git"));
}

export function expandMountToProjectDirs(mount) {
  // If the mount itself is a repo, preserve the existing one-mount-one-project
  // behavior rather than expanding nested repos or submodules beneath it.
  if (hasGitEntry(mount)) return [mount];

  let entries;
  try {
    entries = readdirSync(mount, { withFileTypes: true });
  } catch {
    return [mount];
  }

  const childRepos = [];
  for (const entry of entries.sort((a, b) => a.name.localeCompare(b.name))) {
    const child = join(mount, entry.name);
    let isDir = entry.isDirectory();
    if (!isDir && entry.isSymbolicLink()) {
      try {
        isDir = statSync(child).isDirectory();
      } catch {
        isDir = false;
      }
    }
    if (isDir && hasGitEntry(child)) childRepos.push(child);
  }

  return childRepos.length > 0 ? childRepos : [mount];
}

export function projectDirsFromMounts(mounts) {
  const seen = new Set();
  const projects = [];
  for (const mount of mounts) {
    for (const project of expandMountToProjectDirs(mount)) {
      if (seen.has(project)) continue;
      seen.add(project);
      projects.push(project);
    }
  }
  return projects;
}

// Parse /proc/mounts and return the set of host-project target directories,
// applying the backend-agnostic rule documented in the header.
export function discoverProjectMounts() {
  let raw;
  try {
    raw = readFileSync("/proc/mounts", "utf8");
  } catch (err) {
    log(`cannot read /proc/mounts: ${err.message}`);
    return [];
  }

  const seen = new Set();
  const targets = [];
  for (const line of raw.split("\n")) {
    if (!line) continue;
    // fields: source target fstype options dump pass
    const parts = line.split(/\s+/);
    if (parts.length < 4) continue;
    const fstype = parts[2];
    if (fstype !== "virtiofs") continue;

    const options = parts[3].split(",");
    // The first option token is the ro/rw flag on Linux mounts. Skip ro.
    if (options[0] !== "rw") continue;

    const target = unescapeMountField(parts[1]);
    if (isUnderSystemPrefix(target)) continue;
    // Skip backend runtime dirs by convention (/.msb, future /.<backend>).
    if (basename(target).startsWith(".")) continue;

    // Must be a real directory (excludes bind-mounted files like /etc/hosts,
    // already covered by the prefix rule, but also any odd file-over-virtiofs).
    let isDir = false;
    try {
      isDir = statSync(target).isDirectory();
    } catch {
      isDir = false;
    }
    if (!isDir) continue;

    if (seen.has(target)) continue;
    seen.add(target);
    targets.push(target);
  }
  return targets;
}

async function registerProject(paseoBin, dir) {
  const env = {
    ...process.env,
    PASEO_HOME: process.env.PASEO_HOME || `${process.env.HOME}/.paseo`,
  };
  try {
    const { stdout } = await execFileAsync(
      paseoBin,
      ["project", "create", dir, "--json"],
      { env },
    );
    const payload = parseCreateSuccess(stdout);
    log(`registered ${payload.projectId}  ${dir}`);
  } catch (err) {
    log(`skipped ${dir}: ${describeCreateFailure(err)}`);
  }
}

async function main() {
  const mounts = discoverProjectMounts();
  if (mounts.length === 0) {
    log("no read-write host project mounts found; nothing to register");
    return;
  }
  log(`found ${mounts.length} qualifying host mount(s): ${mounts.join(", ")}`);
  const projects = projectDirsFromMounts(mounts);
  log(
    `registering ${projects.length} project director${projects.length === 1 ? "y" : "ies"}: ${projects.join(", ")}`,
  );

  const paseoBin = resolvePaseoBinary();
  if (!paseoBin) {
    log("could not locate the `paseo` CLI on PATH");
    return; // fail-open
  }

  for (const dir of projects) {
    await registerProject(paseoBin, dir);
  }
}

// Always exit 0 — never let project pre-population fail the sandbox.
if (
  process.argv[1] &&
  import.meta.url === pathToFileURL(resolve(process.argv[1])).href
) {
  main()
    .catch((err) => {
      log(`unexpected error: ${err && err.message ? err.message : String(err)}`);
    })
    .finally(() => {
      process.exit(0);
    });
}
