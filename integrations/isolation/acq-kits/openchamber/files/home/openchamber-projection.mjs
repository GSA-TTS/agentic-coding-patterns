// Non-secret configuration projection. Never link native credential metadata.
import fs from 'node:fs';
import path from 'node:path';

export function serviceMetadata(name) {
  return /^service(?:[-.]|$)/.test(name);
}

export function projectConfiguration(source, destination, filesystem = fs) {
  source = filesystem.realpathSync(source);
  destination = filesystem.realpathSync(destination);
  if (source === destination || source.startsWith(destination + path.sep)
      || destination.startsWith(source + path.sep)) {
    throw new Error('Configuration roots overlap');
  }
  const sourceInfo = filesystem.statSync(source);
  if (!sourceInfo.isDirectory()) throw new Error('Source configuration unavailable');
  const names = filesystem.readdirSync(source).filter((name) => !serviceMetadata(name));
  const selected = new Set(names);
  for (const name of filesystem.readdirSync(destination)) {
    const file = path.join(destination, name);
    const info = filesystem.lstatSync(file);
    if (serviceMetadata(name)) {
      // Upstream creates ordinary 0600 files here; a symlink would leak writes.
      if (!info.isFile() || info.isSymbolicLink() || info.nlink !== 1 || info.uid !== process.getuid()
          || (info.mode & 0o777) !== 0o600) throw new Error('Unsafe service metadata');
      continue;
    }
    const expected = path.join(source, name);
    if (!info.isSymbolicLink() || filesystem.readlinkSync(file) !== expected) {
      throw new Error('Unexpected projected configuration entry');
    }
    if (!selected.has(name)) filesystem.unlinkSync(file);
  }
  for (const name of names) {
    // Existing configuration symlinks (for example playbook rules) are allowed,
    // but their targets are not part of the RAM-only credential guarantee.
    const file = path.join(destination, name);
    try {
      filesystem.symlinkSync(path.join(source, name), file);
    } catch (error) {
      if (error.code !== 'EEXIST') throw error;
      const info = filesystem.lstatSync(file);
      if (!info.isSymbolicLink() || filesystem.readlinkSync(file) !== path.join(source, name)) {
        throw new Error('Configuration projection collision');
      }
    }
  }
}
