// Strict source guard for the exceptional local health/client transport.
import assert from 'node:assert/strict';

export function assertLocalHealthTransport(source) {
  assert.equal((source.match(/\bfetch\s*\(/g) || []).length, 1);
  assert.match(source, /fetch\('http:\/\/127\.0\.0\.1:4096\/api\/info',/);
  assert.match(source, /redirect:\s*'error'/);
  assert.match(source, /signal:\s*AbortSignal\.timeout\(3000\)/);
  const urls = source.match(/https?:\/\/[^'"`\s]+/g) || [];
  assert.deepEqual([...new Set(urls)].sort(), [
    'http://127.0.0.1:4096', 'http://127.0.0.1:4096/api/info',
  ].sort());
  assert.match(source, /spawn\('\/usr\/local\/bin\/opencode', \['--server', 'http:\/\/127\.0\.0\.1:4096'/);
  assert.doesNotMatch(source, /(?:node:)?https?["']|XMLHttpRequest|\b(?:require|import)\s*\(|\bhttps?\s*\.\s*(?:get|request)\s*\(/);
}
