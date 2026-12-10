// Prepare native discovery on verified tmpfs; never print service metadata.
import fs from 'node:fs';
import path from 'node:path';
import { projectConfiguration } from './openchamber-projection.mjs';

const root = `/dev/shm/acq-openchamber-${process.getuid()}`;
export function privateDirectory(directory, filesystem = fs, uid = process.getuid()) {
  try { filesystem.mkdirSync(directory, { mode: 0o700 }); } catch (error) {
    if (error.code !== 'EEXIST') throw error;
  }
  const info = filesystem.lstatSync(directory);
  if (!info.isDirectory() || info.isSymbolicLink() || info.uid !== process.getuid()
      || (info.mode & 0o777) !== 0o700) throw new Error('Unsafe runtime directory');
  if (info.uid !== uid || Number(filesystem.statfsSync(directory).type) !== 0x01021994) {
    throw new Error('Unsafe runtime storage');
  }
}
export function prepareRuntime() {
 try {
  if (Number(fs.statfsSync('/dev/shm').type) !== 0x01021994) {
    throw new Error('Runtime storage is not tmpfs');
  }
  privateDirectory(root);
  for (const name of ['config', 'state']) {
    privateDirectory(path.join(root, name));
    privateDirectory(path.join(root, name, 'opencode'));
  }
  const source = process.env.OPENCHAMBER_SOURCE_CONFIG
    || process.env.OPENCODE_CONFIG_DIR
    || path.join(process.env.XDG_CONFIG_HOME || path.join(process.env.HOME, '.config'), 'opencode');
  projectConfiguration(source, path.join(root, 'config/opencode'));
  if (process.argv[2] === '--prepare-ui') {
    // Non-secret UI preference only; preserve every unrelated existing setting.
    const home = process.env.OPENCHAMBER_DATA_DIR || path.join(process.env.HOME, '.config/openchamber');
    fs.mkdirSync(home, { recursive: true, mode: 0o700 });
    const file = path.join(home, 'settings.json');
    if (fs.existsSync(file) && !fs.lstatSync(file).isFile()) throw new Error('Unsafe UI settings');
    const settings = fs.existsSync(file) ? JSON.parse(fs.readFileSync(file, 'utf8')) : {};
    if (!settings || typeof settings !== 'object' || Array.isArray(settings)) throw new Error('Invalid UI settings');
    const temp = `${file}.${process.pid}.tmp`;
    fs.writeFileSync(temp, JSON.stringify({ ...settings, useGlobalOpenCodeService: true }), {
      flag: 'wx', mode: 0o600,
    });
    fs.renameSync(temp, file);
  }
} catch {
  console.error('openchamber: private tmpfs runtime or valid UI settings unavailable');
  process.exitCode = 1;
}
}
if (process.argv[1] && path.resolve(process.argv[1]) === new URL(import.meta.url).pathname) prepareRuntime();
