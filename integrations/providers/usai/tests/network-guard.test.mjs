import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import test from 'node:test';
import { assertLocalHealthTransport } from './network-guard.mjs';

const source = readFileSync(new URL('../../../isolation/acq-kits/openchamber/files/home/openchamber-health.mjs', import.meta.url), 'utf8');

test('local transport guard accepts the shipped helper', () => {
  assertLocalHealthTransport(source);
});

test('local transport guard catches additional transport and request mutations', () => {
  const mutations = [
    source + "\nimport https from 'node:https'; https.get(process.env.DESTINATION);",
    source + "\nconst http = await import('node:http');",
    source + '\nnew XMLHttpRequest();',
    source.replace("redirect: 'error'", "redirect: 'follow'"),
    source.replace('AbortSignal.timeout(3000)', 'AbortSignal.timeout(0)'),
    source.replace('127.0.0.1:4096/api/info', 'example.invalid/api/info'),
    source + "\nfetch('http://127.0.0.1:4096/api/info');",
  ];
  for (const mutation of mutations) {
    assert.throws(() => assertLocalHealthTransport(mutation));
  }
});
