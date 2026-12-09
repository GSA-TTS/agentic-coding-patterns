// Credentials stay in the environment, never argv, URLs, or diagnostic output.
const password = process.env.OPENCODE_PASSWORD || process.env.OPENCODE_SERVER_PASSWORD;
if (!password || !/^[A-Za-z0-9_-]{32,}$/.test(password)
    || (process.env.OPENCODE_PASSWORD && process.env.OPENCODE_SERVER_PASSWORD
      && process.env.OPENCODE_PASSWORD !== process.env.OPENCODE_SERVER_PASSWORD)) {
  console.error('openchamber: valid runtime server credential required for health probe');
  process.exit(1);
}
try {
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
