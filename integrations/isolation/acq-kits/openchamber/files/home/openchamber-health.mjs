// Credentials stay in the environment, never argv, URLs, or diagnostic output.
import fs from 'node:fs';
import path from 'node:path';
try {
  const root = `/dev/shm/acq-openchamber-${process.getuid()}`;
  const file = path.join(root, 'state/opencode/service.json');
  if (Number(fs.statfsSync(root).type) !== 0x01021994) throw new Error('Not tmpfs');
  for (const directory of [root, path.join(root, 'state'), path.join(root, 'state/opencode')]) {
    const info = fs.lstatSync(directory);
    if (!info.isDirectory() || info.uid !== process.getuid() || (info.mode & 0o777) !== 0o700) {
      throw new Error('Unsafe directory');
    }
  }
  const stat = fs.lstatSync(file);
  if (!stat.isFile() || stat.uid !== process.getuid() || (stat.mode & 0o777) !== 0o600) {
    throw new Error('Unsafe registration');
  }
  const registration = JSON.parse(fs.readFileSync(file, 'utf8'));
  const password = registration.password;
  if (typeof password !== 'string' || !/^[A-Za-z0-9_-]{32,}$/.test(password)) {
    throw new Error('Invalid registration');
  }
  const response = await fetch('http://127.0.0.1:4096/api/info', {
    redirect: 'error',
    headers: { Authorization: `Basic ${Buffer.from(`opencode:${password}`).toString('base64')}` },
    signal: AbortSignal.timeout(3000),
  });
  if (!response.ok) {
    console.error(response.status === 401
      ? 'openchamber: server authentication rejected (HTTP 401)'
      : 'openchamber: server health request failed');
    process.exitCode = 1;
  } else {
    const info = await response.json();
    const version = typeof info?.version === 'string'
      ? /^(\d+)\.(\d+)\.(\d+)(?:[-+][0-9A-Za-z.-]+)?$/.exec(info.version)
      : null;
    if (!version || Number(version[1]) !== 2) {
      throw new Error('Invalid server identity');
    }
    const minor = Number(version[2]);
    const patch = Number(version[3]);
    if (minor < 2 || (minor === 2 && patch < 4)) {
      console.error('openchamber: incompatible server; OpenCode 2.2.4 or newer within 2.x required');
      process.exitCode = 1;
    } else {
      console.log('yes');
    }
  }
} catch {
  console.error('openchamber: server health unavailable or invalid');
  process.exitCode = 1;
}
