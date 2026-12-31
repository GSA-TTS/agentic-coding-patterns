import assert from "node:assert/strict"
import { mkdtemp, readFile, rm, writeFile } from "node:fs/promises"
import os from "node:os"
import path from "node:path"
import { test } from "node:test"
import { parseJsonc, renderProviderConfig, ownershipFromRendered, writeConfigAtomically } from
  "../../../isolation/acq-kits/opencode/files/home/opencode-config/render-provider-config.mjs"

const catalog = JSON.parse(await readFile(new URL("../catalog.json", import.meta.url), "utf8"))
const snapshot = JSON.parse(await readFile(new URL(
  "../../../isolation/acq-kits/usai-provider/files/home/usai-config/model-catalog-snapshot.json", import.meta.url), "utf8"))
const facts = {
  schemaVersion: "acq-provider-facts/v1", providerId: "usai", apiProtocol: "openai-compatible",
  host: catalog.gateway.host, baseUrl: catalog.gateway.baseUrl,
  modelsUrl: `${catalog.gateway.baseUrl}/models`, keyEnv: catalog.gateway.apiKeyEnv,
}

for (const retired of ["gemini-2.5-flash", "gemini-2.5-flash-lite"]) {
  test(`retired ${retired} requires reselection then supports repeated refresh without rewriting user choice`, async () => {
    const directory = await mkdtemp(path.join(os.tmpdir(), "usai-retirement-"))
    try {
      for (const input of [catalog, snapshot]) assert.equal(input.models.some((model) => model.id === retired), false)
      const file = path.join(directory, "opencode.jsonc")
      const original = JSON.stringify({ model: `usai/${retired}`, provider: {} })
      await writeFile(file, original)
      const rendered = renderProviderConfig([{ facts, catalog: snapshot }])
      await assert.rejects(writeConfigAtomically(directory, rendered, ownershipFromRendered(rendered)),
        new RegExp(`dangling primary default 'usai/${retired.replaceAll(".", "\\.")}'`))
      assert.equal(await readFile(file, "utf8"), original)
      await writeFile(file, JSON.stringify({ model: "usai/gemini-4-hydrogen", provider: {} }))
      await writeConfigAtomically(directory, rendered, ownershipFromRendered(rendered))
      const reselected = await readFile(file, "utf8")
      assert.equal(parseJsonc(reselected).model, "usai/gemini-4-hydrogen")
      for (let attempt = 0; attempt < 2; attempt++) {
        const refreshed = renderProviderConfig([{ facts, catalog: snapshot }])
        await writeConfigAtomically(directory, refreshed, ownershipFromRendered(refreshed))
        assert.deepEqual(parseJsonc(await readFile(file, "utf8")), parseJsonc(reselected))
      }
    } finally {
      await rm(directory, { recursive: true, force: true })
    }
  })
}
