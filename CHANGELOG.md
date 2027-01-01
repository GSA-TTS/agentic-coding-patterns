# Changelog

## [2.3.0](https://github.com/GSA-TTS/agentic-coding-patterns/compare/v2.2.1...v2.3.0) (2027-01-01)


### Features

* **acq-kits:** bump OpenDesign pin to v0.27.4 ([#631](https://github.com/GSA-TTS/agentic-coding-patterns/issues/631)) ([6f7787e](https://github.com/GSA-TTS/agentic-coding-patterns/commit/6f7787e90a342a1c0613935ca3a30241831e340f))
* Add gemini 4 models and anthropic 5.6 ([#647](https://github.com/GSA-TTS/agentic-coding-patterns/issues/647)) ([81192b6](https://github.com/GSA-TTS/agentic-coding-patterns/commit/81192b6b525d4456de611a7d08a9f4f4f5f8d7a9))
* **images:** add a small sandbox image (115 MB download) ([#653](https://github.com/GSA-TTS/agentic-coding-patterns/issues/653)) ([a38b2da](https://github.com/GSA-TTS/agentic-coding-patterns/commit/a38b2da87fa4d25b8ac8b39fcb5271e9f584db81))


### Bug Fixes

* **deps:** update markdown tooling js-yaml to 4.3.3 ([#648](https://github.com/GSA-TTS/agentic-coding-patterns/issues/648)) ([fc40435](https://github.com/GSA-TTS/agentic-coding-patterns/commit/fc40435573aae7f53d37e213b9672f12e6ec5009))

## [2.2.1](https://github.com/GSA-TTS/agentic-coding-patterns/compare/v2.2.0...v2.2.1) (2026-12-09)


### Bug Fixes

* **paseo:** register mounts via the public project create subcommand ([#629](https://github.com/GSA-TTS/agentic-coding-patterns/issues/629)) ([60d3ee0](https://github.com/GSA-TTS/agentic-coding-patterns/commit/60d3ee0f0da815d6b1b7acf86585bc732639d253))

## [2.2.0](https://github.com/GSA-TTS/agentic-coding-patterns/compare/v2.1.0...v2.2.0) (2026-12-07)


### Features

* **paseo:** bump pinned CLI to 0.20.1 ([#626](https://github.com/GSA-TTS/agentic-coding-patterns/issues/626)) ([06dc558](https://github.com/GSA-TTS/agentic-coding-patterns/commit/06dc558995031319f121e2dad2991f7ea66a14d5))

## [2.1.0](https://github.com/GSA-TTS/agentic-coding-patterns/compare/v2.0.0...v2.1.0) (2026-12-04)


### Features

* **paseo:** bump pinned CLI to 0.19.1 ([#623](https://github.com/GSA-TTS/agentic-coding-patterns/issues/623)) ([f0bf671](https://github.com/GSA-TTS/agentic-coding-patterns/commit/f0bf6713f1b0c8fa351fca3216c0e302dc704327))

## [2.0.0](https://github.com/GSA-TTS/agentic-coding-patterns/compare/v1.19.0...v2.0.0) (2026-12-02)


### ⚠ BREAKING CHANGES

* **integrations:** the Prime Agent kit path and emitter export are removed. Select OpenCode or Pi explicitly; no automatic fallback or configuration conversion. Pi is still CLI-install-only with USAi configuration deferred; this change claims no operational parity.

### Features

* **catalog:** add opt-in model release metadata ([#603](https://github.com/GSA-TTS/agentic-coding-patterns/issues/603)) ([d8fdfaf](https://github.com/GSA-TTS/agentic-coding-patterns/commit/d8fdfaf0a4b28fa65a238c2ea4f34e20ceb7b0ad))
* **integrations:** retire Prime Agent reference harness ([#585](https://github.com/GSA-TTS/agentic-coding-patterns/issues/585)) ([60e411e](https://github.com/GSA-TTS/agentic-coding-patterns/commit/60e411e0954e06ad3e725080c00b06b05161acb5))
* **models:** add bounded guest model preparation ([#602](https://github.com/GSA-TTS/agentic-coding-patterns/issues/602)) ([4bc66f7](https://github.com/GSA-TTS/agentic-coding-patterns/commit/4bc66f74e5cc93afc76973056f3a39763085c4c6))
* **oci-engine:** add opt-in volatile metadata runtime ([#589](https://github.com/GSA-TTS/agentic-coding-patterns/issues/589)) ([a945b56](https://github.com/GSA-TTS/agentic-coding-patterns/commit/a945b56f81c44b9292b4ceddfb530a9cefe0631f))
* **paseo:** bump pinned CLI to 0.16.2 ([#612](https://github.com/GSA-TTS/agentic-coding-patterns/issues/612)) ([48ff174](https://github.com/GSA-TTS/agentic-coding-patterns/commit/48ff17464e7278005a776f6bb05de5a11428b454))
* **paseo:** bump pinned CLI to 0.18.2 ([#620](https://github.com/GSA-TTS/agentic-coding-patterns/issues/620)) ([5fbf0fd](https://github.com/GSA-TTS/agentic-coding-patterns/commit/5fbf0fd821e76543996398d574d128fbb1d749a0))
* **paseo:** bump pinned Paseo CLI to 0.15.4 ([#592](https://github.com/GSA-TTS/agentic-coding-patterns/issues/592)) ([1ff65ef](https://github.com/GSA-TTS/agentic-coding-patterns/commit/1ff65efd684655304864aae502ab7e88fae16973))
* **providers:** add data-only discovery bundle v3 ([#595](https://github.com/GSA-TTS/agentic-coding-patterns/issues/595)) ([395319f](https://github.com/GSA-TTS/agentic-coding-patterns/commit/395319f2a22a004a6fedb12196b33fab6a2b5995))
* **usai-catalog:** legacy renderer disposition, offline drift report and refresh runbook ([#582](https://github.com/GSA-TTS/agentic-coding-patterns/issues/582)) ([abd854b](https://github.com/GSA-TTS/agentic-coding-patterns/commit/abd854b7ca05c3abc8e67be22ba25bda4df5bb57))


### Bug Fixes

* **acq-kits:** bump opencode kit to OpenCode 2.4.3 ([#622](https://github.com/GSA-TTS/agentic-coding-patterns/issues/622)) ([f9640d6](https://github.com/GSA-TTS/agentic-coding-patterns/commit/f9640d6aca9584f34d057e8ad179bb87f2210d80))
* **lint:** print the --count-only number without color escapes ([#606](https://github.com/GSA-TTS/agentic-coding-patterns/issues/606)) ([956f448](https://github.com/GSA-TTS/agentic-coding-patterns/commit/956f448b8b4a2415722531e697e7d3871542aa51))
* **models:** regenerate runtime model preparation artifact ([#607](https://github.com/GSA-TTS/agentic-coding-patterns/issues/607)) ([b11ae8f](https://github.com/GSA-TTS/agentic-coding-patterns/commit/b11ae8f662190438d2e290e94ed217742175cbed))
* **validator:** make normalizer exec-bit check Windows-aware ([#547](https://github.com/GSA-TTS/agentic-coding-patterns/issues/547)) ([2fe9641](https://github.com/GSA-TTS/agentic-coding-patterns/commit/2fe9641da0578a958f15f130479728ad95d3da48))
* **validator:** validate Git executable modes ([#596](https://github.com/GSA-TTS/agentic-coding-patterns/issues/596)) ([af0271a](https://github.com/GSA-TTS/agentic-coding-patterns/commit/af0271a14cb52ce6109a11420fcf43ce3f7b03f2))

## [1.19.0](https://github.com/GSA-TTS/agentic-coding-patterns/compare/v1.18.0...v1.19.0) (2026-11-05)


### Features

* **oci-engine:** qualify bounded rootless resource controls ([#562](https://github.com/GSA-TTS/agentic-coding-patterns/issues/562)) ([cf6d7a5](https://github.com/GSA-TTS/agentic-coding-patterns/commit/cf6d7a524b0106b8050e63ee9d0f9a88df0f6571))
* **opencode:** add live image-capability verification script (not yet run) ([#572](https://github.com/GSA-TTS/agentic-coding-patterns/issues/572)) ([f0a951f](https://github.com/GSA-TTS/agentic-coding-patterns/commit/f0a951f363f26031a28faaafff70ab116b14cde2))
* **paseo:** bump pinned Paseo CLI to 0.15.0 ([#560](https://github.com/GSA-TTS/agentic-coding-patterns/issues/560)) ([0c4e1a8](https://github.com/GSA-TTS/agentic-coding-patterns/commit/0c4e1a82231e0f03bbb42039d51f210c0776ee42))
* **usai-catalog:** carry verified capability metadata through a catalog refresh ([#578](https://github.com/GSA-TTS/agentic-coding-patterns/issues/578)) ([fcd94e5](https://github.com/GSA-TTS/agentic-coding-patterns/commit/fcd94e5e12ae0b91ddc7857aec89f28bcf36785e))
* **usai-catalog:** publish verified image input modality for 12 USAi models ([#575](https://github.com/GSA-TTS/agentic-coding-patterns/issues/575)) ([907d486](https://github.com/GSA-TTS/agentic-coding-patterns/commit/907d486720eaf1288ea8603332d8919bc905554c))
* **usai-catalog:** single refresh entrypoint for the catalog and neutral artifacts ([#573](https://github.com/GSA-TTS/agentic-coding-patterns/issues/573)) ([0c1b145](https://github.com/GSA-TTS/agentic-coding-patterns/commit/0c1b1451a81605557a5528a7f8aa5aa54190086f))


### Bug Fixes

* **ci:** validate pending release comparisons against their commit ([#570](https://github.com/GSA-TTS/agentic-coding-patterns/issues/570)) ([0961019](https://github.com/GSA-TTS/agentic-coding-patterns/commit/0961019bd24b67ab929e807f8b3b73cf2256de02))
* **deps:** update Ruff package and hook together to 0.17.3 ([#568](https://github.com/GSA-TTS/agentic-coding-patterns/issues/568)) ([a6266dd](https://github.com/GSA-TTS/agentic-coding-patterns/commit/a6266dde2f912b13c52efaf9406e01e050766f1b))
* **opencode:** prepare agent-owned sandbox scratch directory ([#561](https://github.com/GSA-TTS/agentic-coding-patterns/issues/561)) ([89a66b2](https://github.com/GSA-TTS/agentic-coding-patterns/commit/89a66b2279145595c32dfda84b3ddb9f141d2f14))
* **paseo:** launch real opencode outside PID 1 ([#559](https://github.com/GSA-TTS/agentic-coding-patterns/issues/559)) ([ce4aa08](https://github.com/GSA-TTS/agentic-coding-patterns/commit/ce4aa08162b22858cda85e7fae0345326ea6f1a3))
* **paseo:** verify runtime identity without false orphan verdicts ([#567](https://github.com/GSA-TTS/agentic-coding-patterns/issues/567)) ([1062244](https://github.com/GSA-TTS/agentic-coding-patterns/commit/1062244d75c9883bcfa9500a1a1e32f523969987))
* **usai-catalog:** allow summary and title roles in catalog recommendations schema ([#551](https://github.com/GSA-TTS/agentic-coding-patterns/issues/551)) ([ad2aadd](https://github.com/GSA-TTS/agentic-coding-patterns/commit/ad2aaddd6c8a4239b665c8d192b1b4d9e260298d))
* **usai:** retire stale references to the removed model sync script ([#552](https://github.com/GSA-TTS/agentic-coding-patterns/issues/552)) ([95be9b9](https://github.com/GSA-TTS/agentic-coding-patterns/commit/95be9b9bee6916cb69a93b60816ca292f9f3c6d5))

## [1.18.0](https://github.com/GSA-TTS/agentic-coding-patterns/compare/v1.17.0...v1.18.0) (2026-10-28)


### Features

* **kits:** run oci-engine root startup scripts from the read-only host mount ([#543](https://github.com/GSA-TTS/agentic-coding-patterns/issues/543)) ([94f807a](https://github.com/GSA-TTS/agentic-coding-patterns/commit/94f807a294c7ed0202fc0783980e82499d18017e))
* **opencode:** carry reasoning and input-modality metadata in the neutral catalog ([#542](https://github.com/GSA-TTS/agentic-coding-patterns/issues/542)) ([918e46d](https://github.com/GSA-TTS/agentic-coding-patterns/commit/918e46db4a8e10da3ea2f475bf98d4979e66b064))


### Bug Fixes

* **devenv-image:** take devenv 2.4.0 from a pinned nixos-unstable rev ([#550](https://github.com/GSA-TTS/agentic-coding-patterns/issues/550)) ([ae0a921](https://github.com/GSA-TTS/agentic-coding-patterns/commit/ae0a9214e02fdec26d7ffb6c4aa0dbdc7cd2ac8c))
* **opencode:** allow five-minute stream idle gaps ([#533](https://github.com/GSA-TTS/agentic-coding-patterns/issues/533)) ([9fe6440](https://github.com/GSA-TTS/agentic-coding-patterns/commit/9fe644008ff300eae48e2ebe95c5c4da5a461d15))
* **paseo-kit:** improve startup readiness and CLI discovery ([#535](https://github.com/GSA-TTS/agentic-coding-patterns/issues/535)) ([3fcab2d](https://github.com/GSA-TTS/agentic-coding-patterns/commit/3fcab2d43476ac5d25f931e35238d7b55d1bd81e))
* **paseo:** bump pinned CLI to 0.13.0 ([#536](https://github.com/GSA-TTS/agentic-coding-patterns/issues/536)) ([a290d5d](https://github.com/GSA-TTS/agentic-coding-patterns/commit/a290d5d80737fc739e7ec139da0eeaf438631631))

## [1.17.0](https://github.com/GSA-TTS/agentic-coding-patterns/compare/v1.16.1...v1.17.0) (2026-10-23)


### Features

* **opencode:** render neutral provider config ([#530](https://github.com/GSA-TTS/agentic-coding-patterns/issues/530)) ([6285570](https://github.com/GSA-TTS/agentic-coding-patterns/commit/62855703b86d4d2639d2b7ac2fba46da4895899a))


### Bug Fixes

* **paseo-kit:** reconcile pre-boot daemon lock ([#488](https://github.com/GSA-TTS/agentic-coding-patterns/issues/488)) ([3a7f25b](https://github.com/GSA-TTS/agentic-coding-patterns/commit/3a7f25b304c05536128ed8694e402ad71f96f950))

## [1.16.1](https://github.com/GSA-TTS/agentic-coding-patterns/compare/v1.16.0...v1.16.1) (2026-10-22)


### Bug Fixes

* **usai:** enable restored GPT-6 chat deployments ([#528](https://github.com/GSA-TTS/agentic-coding-patterns/issues/528)) ([3b61054](https://github.com/GSA-TTS/agentic-coding-patterns/commit/3b61054a20b18a35a11201a5add843f9caadd7eb))

## [1.16.0](https://github.com/GSA-TTS/agentic-coding-patterns/compare/v1.15.0...v1.16.0) (2026-10-21)


### Features

* **isolation:** support backend-supplied provider roots ([#522](https://github.com/GSA-TTS/agentic-coding-patterns/issues/522)) ([78d88e4](https://github.com/GSA-TTS/agentic-coding-patterns/commit/78d88e495ea2f14c72ec2b39b69e4a46da90e2d3))

## [1.15.0](https://github.com/GSA-TTS/agentic-coding-patterns/compare/v1.14.0...v1.15.0) (2026-10-21)


### Features

* **acq-kits:** add OpenDesign browser kit ([#438](https://github.com/GSA-TTS/agentic-coding-patterns/issues/438)) ([83e202f](https://github.com/GSA-TTS/agentic-coding-patterns/commit/83e202f229204a1f65ea819de094ce2586bb7b54))
* **isolation:** define provider-neutral input contract ([#518](https://github.com/GSA-TTS/agentic-coding-patterns/issues/518)) ([28a8ebd](https://github.com/GSA-TTS/agentic-coding-patterns/commit/28a8ebdd38865a74d1705a0908328c637bb570a8))
* **usai-catalog:** refresh models and withhold undeployed gateway entries ([#519](https://github.com/GSA-TTS/agentic-coding-patterns/issues/519)) ([03421e0](https://github.com/GSA-TTS/agentic-coding-patterns/commit/03421e0826da507a730279224ad4161fd53e1c9e))


### Bug Fixes

* **usai-catalog:** refuse a near-miss instead of enriching from the wrong model ([#484](https://github.com/GSA-TTS/agentic-coding-patterns/issues/484)) ([c3a6dac](https://github.com/GSA-TTS/agentic-coding-patterns/commit/c3a6dacc534eee008efa1a0edb353e7b39a53e63))

## [1.14.0](https://github.com/GSA-TTS/agentic-coding-patterns/compare/v1.13.0...v1.14.0) (2026-10-19)


### Features

* **paseo:** bump pinned Paseo CLI to 0.12.0 ([#504](https://github.com/GSA-TTS/agentic-coding-patterns/issues/504)) ([0c5258e](https://github.com/GSA-TTS/agentic-coding-patterns/commit/0c5258e7464c3cf8cf0aee1bf45876247aec72f7))


### Bug Fixes

* **acq-kits:** bump opencode kit to OpenCode 2.0.30 ([#499](https://github.com/GSA-TTS/agentic-coding-patterns/issues/499)) ([c9d2281](https://github.com/GSA-TTS/agentic-coding-patterns/commit/c9d228109937bc9b85c7ae83d65578d56a3c3085))
* **acq-kits:** give verify scripts a "could not check" verdict state ([#460](https://github.com/GSA-TTS/agentic-coding-patterns/issues/460)) ([306906a](https://github.com/GSA-TTS/agentic-coding-patterns/commit/306906a58602993d79909176171c27fdbf0c295b))

## [1.13.0](https://github.com/GSA-TTS/agentic-coding-patterns/compare/v1.12.1...v1.13.0) (2026-10-12)


### Features

* **devenv-image:** move to nixos-26.05 (devenv 2.1.2), VERSION 2.0.0 ([#480](https://github.com/GSA-TTS/agentic-coding-patterns/issues/480)) ([e042f14](https://github.com/GSA-TTS/agentic-coding-patterns/commit/e042f14c056da7936839f5b7e83ef1ce506befda))
* **isolation:** add personal-kit template for the scope-layers pattern ([8c9e84a](https://github.com/GSA-TTS/agentic-coding-patterns/commit/8c9e84aa6a1281dee8cb9d1d1476499d9420f43e))
* **isolation:** add the scope-layers pattern and a team-kit template ([#441](https://github.com/GSA-TTS/agentic-coding-patterns/issues/441)) ([35ea9b0](https://github.com/GSA-TTS/agentic-coding-patterns/commit/35ea9b0b27e38b4531c7d638cf1323a68fe6680e))
* **isolation:** validate kit templates under acq-kits/examples/ ([#476](https://github.com/GSA-TTS/agentic-coding-patterns/issues/476)) ([3aeae67](https://github.com/GSA-TTS/agentic-coding-patterns/commit/3aeae676e7310cb368dc4dfbfdcf3131ad8da8a4))
* **patterns:** add paseo kit identity gate for a stale host forwarder ([#453](https://github.com/GSA-TTS/agentic-coding-patterns/issues/453)) ([35306d9](https://github.com/GSA-TTS/agentic-coding-patterns/commit/35306d98571cad6695e46243c6ec160fc5e76224))
* **usai-provider:** normalize and vendor USAi model catalog ([#436](https://github.com/GSA-TTS/agentic-coding-patterns/issues/436)) ([665373d](https://github.com/GSA-TTS/agentic-coding-patterns/commit/665373d79214fd459f02bad444cd08dfaa486b70))


### Bug Fixes

* **usai-catalog:** serialize feed data before config emission ([800ba7e](https://github.com/GSA-TTS/agentic-coding-patterns/commit/800ba7ede6759e6bc5e24e161b1e8197f14f504c))

## [1.12.1](https://github.com/GSA-TTS/agentic-coding-patterns/compare/v1.12.0...v1.12.1) (2026-10-06)


### Bug Fixes

* **ci:** clear two new markdownlint-cli transitive CVEs (katex, smol-toml) ([#478](https://github.com/GSA-TTS/agentic-coding-patterns/issues/478)) ([f1913ba](https://github.com/GSA-TTS/agentic-coding-patterns/commit/f1913bae5754f2401a165ed5bc961a0a61f697f7))

## [1.12.0](https://github.com/GSA-TTS/agentic-coding-patterns/compare/v1.11.0...v1.12.0) (2026-10-05)


### Features

* **acq-kits:** install OpenCode v2 via opencode kit ([#466](https://github.com/GSA-TTS/agentic-coding-patterns/issues/466)) ([dc84c6c](https://github.com/GSA-TTS/agentic-coding-patterns/commit/dc84c6c2d0756447f88931a04c15e5fe438062a6))


### Bug Fixes

* **ci:** replace markdownlint-cli2 with markdownlint-cli, drop the shim ([#471](https://github.com/GSA-TTS/agentic-coding-patterns/issues/471)) ([dd22daf](https://github.com/GSA-TTS/agentic-coding-patterns/commit/dd22daffcafe7aa54f9c6074bb95cca51b71c8c1))

## [1.11.0](https://github.com/GSA-TTS/agentic-coding-patterns/compare/v1.10.0...v1.11.0) (2026-10-02)


### Features

* **acq-kits:** add opencode agent-harness kit (SHA-pinned release binary) ([#455](https://github.com/GSA-TTS/agentic-coding-patterns/issues/455)) ([36038a6](https://github.com/GSA-TTS/agentic-coding-patterns/commit/36038a6d1a7055ae90c775be94bd4d4f3d08805a))


### Bug Fixes

* **usai-provider:** drop embedding models from the chat-model catalog ([#462](https://github.com/GSA-TTS/agentic-coding-patterns/issues/462)) ([56500ba](https://github.com/GSA-TTS/agentic-coding-patterns/commit/56500baec328ba26041878d03bab35e2a997e401))
* **usai-provider:** make the catalog drift check report real drift ([#459](https://github.com/GSA-TTS/agentic-coding-patterns/issues/459)) ([73606d7](https://github.com/GSA-TTS/agentic-coding-patterns/commit/73606d73be670754c33002765de1a2d6ad996c45))

## [1.10.0](https://github.com/GSA-TTS/agentic-coding-patterns/compare/v1.9.0...v1.10.0) (2026-10-02)


### Features

* **isolation:** add generic devenv sandbox image built and published to GHCR ([#395](https://github.com/GSA-TTS/agentic-coding-patterns/issues/395)) ([8c7e9ca](https://github.com/GSA-TTS/agentic-coding-patterns/commit/8c7e9ca50cda3409234b8f38e6a5e89f20a87598))
* **oci-engine:** add rootless podman OCI-engine capability kit ([#437](https://github.com/GSA-TTS/agentic-coding-patterns/issues/437)) ([b980c93](https://github.com/GSA-TTS/agentic-coding-patterns/commit/b980c936ef9fda66c3a6324005f39f8ea5ed8a40))
* **paseo:** bump pinned Paseo CLI to 0.10.2 ([#439](https://github.com/GSA-TTS/agentic-coding-patterns/issues/439)) ([ef3aa29](https://github.com/GSA-TTS/agentic-coding-patterns/commit/ef3aa290dcf0842cd90843dd97ada546ca6b47ac))
* **paseo:** register child repos in parent mounts ([#391](https://github.com/GSA-TTS/agentic-coding-patterns/issues/391)) ([eded00c](https://github.com/GSA-TTS/agentic-coding-patterns/commit/eded00cecaea06e34a732eb28468efa0808f4b28))
* **patterns:** add pi-coding-agent acq-kit (earendil-works/pi, npm install, unprivileged startup-only) ([#399](https://github.com/GSA-TTS/agentic-coding-patterns/issues/399)) ([5d1a877](https://github.com/GSA-TTS/agentic-coding-patterns/commit/5d1a87714b6e500c4c910ab1b0dcf11baba09d13))
* **schema:** add optional agent block to hybrid/v1 kit schema ([#454](https://github.com/GSA-TTS/agentic-coding-patterns/issues/454)) ([856c975](https://github.com/GSA-TTS/agentic-coding-patterns/commit/856c9759ba2aa54f35c87a0c0b8d1fa97e3a806d))


### Bug Fixes

* **ci:** bump js-yaml to 4.3.2 to clear a high-severity CPU-DoS advisory ([#409](https://github.com/GSA-TTS/agentic-coding-patterns/issues/409)) ([086f9f6](https://github.com/GSA-TTS/agentic-coding-patterns/commit/086f9f6c99908b76d7b66b9b4877debe33aa8cf9))
* **ci:** bump smol-toml to 1.7.1 to clear an infinite-loop DoS advisory ([#411](https://github.com/GSA-TTS/agentic-coding-patterns/issues/411)) ([acc0346](https://github.com/GSA-TTS/agentic-coding-patterns/commit/acc03460565b842876eba63ac43c955140f0b792))
* **ci:** pin markdownlint-cli2 once and stop the pre-commit/CI drift ([#451](https://github.com/GSA-TTS/agentic-coding-patterns/issues/451)) ([543e08f](https://github.com/GSA-TTS/agentic-coding-patterns/commit/543e08f089f1f8992504a041f4662991948516ba))
* **paseo:** keep npm cache agent-owned ([#402](https://github.com/GSA-TTS/agentic-coding-patterns/issues/402)) ([c0ad118](https://github.com/GSA-TTS/agentic-coding-patterns/commit/c0ad1186fad7ce54eaed9102010e74526bb3d445))
* **usai-provider:** USAi model catalog refresh + NIST-grounded permission hardening ([#417](https://github.com/GSA-TTS/agentic-coding-patterns/issues/417)) ([b3afd89](https://github.com/GSA-TTS/agentic-coding-patterns/commit/b3afd899ea0652a9f4f8bdbdccb79e0f0f72f4db))

## [1.9.0](https://github.com/GSA-TTS/agentic-coding-patterns/compare/v1.8.0...v1.9.0) (2026-08-25)


### Features

* **kits:** add neutral network.tier vocab (strict/balanced/open) to hybrid/v1 ([#300](https://github.com/GSA-TTS/agentic-coding-patterns/issues/300)) ([#313](https://github.com/GSA-TTS/agentic-coding-patterns/issues/313)) ([3f51984](https://github.com/GSA-TTS/agentic-coding-patterns/commit/3f519840aabdf106693862f8218102c0128a687b))
* **kits:** add neutral volumes to hybrid/v1 schema ([#353](https://github.com/GSA-TTS/agentic-coding-patterns/issues/353)) ([7d742fb](https://github.com/GSA-TTS/agentic-coding-patterns/commit/7d742fbbeb0d98e8109fedb5d724e50172bf7e4a))
* **kits:** add paseo self-hosted web UI acq mixin kit ([#312](https://github.com/GSA-TTS/agentic-coding-patterns/issues/312)) ([de22b4e](https://github.com/GSA-TTS/agentic-coding-patterns/commit/de22b4e5d9692ce5c02c97c98e14c1a9b593d8e3))
* **kits:** pre-populate Paseo projects from mounted host directories ([#349](https://github.com/GSA-TTS/agentic-coding-patterns/issues/349)) ([4dc2a52](https://github.com/GSA-TTS/agentic-coding-patterns/commit/4dc2a527ffba48fd4c64162bb3cad0ba9b440111))
* **network-tiers:** balanced baseline allowlist + deterministic additions guard ([#301](https://github.com/GSA-TTS/agentic-coding-patterns/issues/301), [#302](https://github.com/GSA-TTS/agentic-coding-patterns/issues/302)) ([#315](https://github.com/GSA-TTS/agentic-coding-patterns/issues/315)) ([aff5d63](https://github.com/GSA-TTS/agentic-coding-patterns/commit/aff5d631672a10748598f02380fb3670c0d1afee))
* **prime-agent:** add kit skeleton + spec.yaml (hybrid/v1) ([#378](https://github.com/GSA-TTS/agentic-coding-patterns/issues/378)) ([dd80e38](https://github.com/GSA-TTS/agentic-coding-patterns/commit/dd80e384663ef31b162c9d0bb0f0b1fb87c03210))
* **skills:** executive technical explainer capability (3 skills + technical-explainer profile) ([#329](https://github.com/GSA-TTS/agentic-coding-patterns/issues/329)) ([2a82c1b](https://github.com/GSA-TTS/agentic-coding-patterns/commit/2a82c1b23dedbed8c9601cc64fdfec73f14400cc))
* **usai-catalog:** harness-neutral USAi model catalog — schema, build, emitters + byte-exact guarantee ([#358](https://github.com/GSA-TTS/agentic-coding-patterns/issues/358)/[#359](https://github.com/GSA-TTS/agentic-coding-patterns/issues/359)/[#360](https://github.com/GSA-TTS/agentic-coding-patterns/issues/360)/[#361](https://github.com/GSA-TTS/agentic-coding-patterns/issues/361)) ([#379](https://github.com/GSA-TTS/agentic-coding-patterns/issues/379)) ([305dfa8](https://github.com/GSA-TTS/agentic-coding-patterns/commit/305dfa80e661d3ca0308dbbf1dd8a4627a215b7c))


### Bug Fixes

* **ci:** authenticate Link Check to github.com to stop rate-limit false-positives ([#316](https://github.com/GSA-TTS/agentic-coding-patterns/issues/316)) ([#317](https://github.com/GSA-TTS/agentic-coding-patterns/issues/317)) ([e71209f](https://github.com/GSA-TTS/agentic-coding-patterns/commit/e71209f11aa0fa7f96a0a6aa33d823ba6ac47b03))
* **ci:** enforce pattern test-cases in CI + keep ruff pins in lockstep ([#345](https://github.com/GSA-TTS/agentic-coding-patterns/issues/345)) ([0ea5bac](https://github.com/GSA-TTS/agentic-coding-patterns/commit/0ea5bac71382ce2635352178d512184636cb1dbc))
* **ci:** ignore climbing relative links in Link Check (400 false positives) ([#309](https://github.com/GSA-TTS/agentic-coding-patterns/issues/309)) ([118825c](https://github.com/GSA-TTS/agentic-coding-patterns/commit/118825c06cf64de0a2cea2e4d97b027ccb535905))
* **ci:** scope link-check GITHUB_TOKEN to the real github hosts (trailing slash) ([#354](https://github.com/GSA-TTS/agentic-coding-patterns/issues/354)) ([ac9b794](https://github.com/GSA-TTS/agentic-coding-patterns/commit/ac9b794aeec36ec9206f4488369dc7c111b6f149))
* **kits:** bind Paseo daemon to 0.0.0.0 so create-time publish reaches it ([#335](https://github.com/GSA-TTS/agentic-coding-patterns/issues/335)) ([61c8a5a](https://github.com/GSA-TTS/agentic-coding-patterns/commit/61c8a5ad8b4ae98cb5b19e8c1ab73ed5765b70d2))
* **links:** repoint dead federal links to live official/GitHub sources ([#311](https://github.com/GSA-TTS/agentic-coding-patterns/issues/311)) ([a73f9c1](https://github.com/GSA-TTS/agentic-coding-patterns/commit/a73f9c1f882965b7f078351048fbb76df547be6a))
* **openchamber:** install @openchamber/web unprivileged (drop sudo/root) ([#355](https://github.com/GSA-TTS/agentic-coding-patterns/issues/355)) ([2c27856](https://github.com/GSA-TTS/agentic-coding-patterns/commit/2c27856895081b89f289a3a7f88c1590418a455e))
* repair 11 dead skill links, align local audit to CI, doc-honesty fixes ([#350](https://github.com/GSA-TTS/agentic-coding-patterns/issues/350)) ([ae5b0dd](https://github.com/GSA-TTS/agentic-coding-patterns/commit/ae5b0dd95c78aa3ef6d61ee52ce8549ef5582049))
* **schema:** enforce prohibited_content minimum + category coverage ([#340](https://github.com/GSA-TTS/agentic-coding-patterns/issues/340)) ([#352](https://github.com/GSA-TTS/agentic-coding-patterns/issues/352)) ([0d3266c](https://github.com/GSA-TTS/agentic-coding-patterns/commit/0d3266c10ca3a46475b031db9cd2ab96aed17d24))
* **usai:** add Claude 5 + Gemini 3.x, repoint the dead GPT ids ([#386](https://github.com/GSA-TTS/agentic-coding-patterns/issues/386)) ([f60a805](https://github.com/GSA-TTS/agentic-coding-patterns/commit/f60a805f9a3efb8596043d11d8d508859d80d9b4))

## [1.8.0](https://github.com/GSA-TTS/agentic-coding-patterns/compare/v1.7.0...v1.8.0) (2026-08-04)


### Features

* **acq-kits:** openchamber wrapper owns a shared opencode server ([#234](https://github.com/GSA-TTS/agentic-coding-patterns/issues/234)) ([0e04073](https://github.com/GSA-TTS/agentic-coding-patterns/commit/0e04073056b792ee07840cbca3bf6f1a794d834f))
* **acq-kits:** startup script owns the shared server for a terminal-free openchamber ([#246](https://github.com/GSA-TTS/agentic-coding-patterns/issues/246)) ([d27c22b](https://github.com/GSA-TTS/agentic-coding-patterns/commit/d27c22bb068465abfcbbd13260a25bd59683d156))
* **communications:** design-artifact pack + workflow + multi-artifact output ([#241](https://github.com/GSA-TTS/agentic-coding-patterns/issues/241)) ([#270](https://github.com/GSA-TTS/agentic-coding-patterns/issues/270)) ([74f198e](https://github.com/GSA-TTS/agentic-coding-patterns/commit/74f198e554f62ec42d061d10055ab93571159770)), closes [#237](https://github.com/GSA-TTS/agentic-coding-patterns/issues/237)
* **integrations:** add backend-aware pricing to USAi provider ([#281](https://github.com/GSA-TTS/agentic-coding-patterns/issues/281)) ([acdfae8](https://github.com/GSA-TTS/agentic-coding-patterns/commit/acdfae88217738f82f6a2a2456fb7b048a565394))
* **kits:** add bundle provenance schema + permission/drift guards ([#273](https://github.com/GSA-TTS/agentic-coding-patterns/issues/273)) ([#274](https://github.com/GSA-TTS/agentic-coding-patterns/issues/274)) ([5c55bcf](https://github.com/GSA-TTS/agentic-coding-patterns/commit/5c55bcf9fc77947b145a828f75877797ebd6d178))
* **kits:** add neutral publishedPorts + background to hybrid/v1 schema ([#276](https://github.com/GSA-TTS/agentic-coding-patterns/issues/276)) ([bf8add3](https://github.com/GSA-TTS/agentic-coding-patterns/commit/bf8add33c70191a8e4b6648780dbde480fc4227c))
* **meta:** add data-driven pattern-router + deterministic scorer ([#239](https://github.com/GSA-TTS/agentic-coding-patterns/issues/239)) ([#266](https://github.com/GSA-TTS/agentic-coding-patterns/issues/266)) ([2a805a9](https://github.com/GSA-TTS/agentic-coding-patterns/commit/2a805a9506a5a3ab2b8c552fc4b0e0ef265c1298)), closes [#237](https://github.com/GSA-TTS/agentic-coding-patterns/issues/237)
* **openchamber:** adopt neutral publishedPorts + background; sbx+msb parity ([#283](https://github.com/GSA-TTS/agentic-coding-patterns/issues/283)) ([6230faa](https://github.com/GSA-TTS/agentic-coding-patterns/commit/6230faa53ae88e125f04521ab8eee932eeaacdbc))
* **patterns:** classify patterns + deprecate safe-code-review [MERGE AFTER [#266](https://github.com/GSA-TTS/agentic-coding-patterns/issues/266)] ([#240](https://github.com/GSA-TTS/agentic-coding-patterns/issues/240)) ([#267](https://github.com/GSA-TTS/agentic-coding-patterns/issues/267)) ([ea6ea67](https://github.com/GSA-TTS/agentic-coding-patterns/commit/ea6ea6731ae8af3c3c376b5749c9f3bb3c2099c0))
* **schema:** add collection + routing taxonomy foundation ([#238](https://github.com/GSA-TTS/agentic-coding-patterns/issues/238)) ([#245](https://github.com/GSA-TTS/agentic-coding-patterns/issues/245)) ([25508e4](https://github.com/GSA-TTS/agentic-coding-patterns/commit/25508e41a8e956016268b6a38ef1c127bcf25b6b)), closes [#237](https://github.com/GSA-TTS/agentic-coding-patterns/issues/237)
* **workflows:** language-aware security-scan-review workflow ([#229](https://github.com/GSA-TTS/agentic-coding-patterns/issues/229)) [MERGE AFTER playbook[#157](https://github.com/GSA-TTS/agentic-coding-patterns/issues/157)] ([#230](https://github.com/GSA-TTS/agentic-coding-patterns/issues/230)) ([325b5b0](https://github.com/GSA-TTS/agentic-coding-patterns/commit/325b5b0fdbb740efb821186678ebfbef3c7d26e3))


### Bug Fixes

* **acq-kits:** reject shell-metachar paths in kit specs ([#225](https://github.com/GSA-TTS/agentic-coding-patterns/issues/225)) ([#236](https://github.com/GSA-TTS/agentic-coding-patterns/issues/236)) ([eb8a68c](https://github.com/GSA-TTS/agentic-coding-patterns/commit/eb8a68c870afa6b810d2b298ea4d3791b67215d8))
* **playbook-kit:** fetch via GitHub REST tarball for cross-backend auth (quickstart[#203](https://github.com/GSA-TTS/agentic-coding-patterns/issues/203)) ([#269](https://github.com/GSA-TTS/agentic-coding-patterns/issues/269)) ([3fcde8e](https://github.com/GSA-TTS/agentic-coding-patterns/commit/3fcde8ee396bf9841de47f6f7886db088164243d))
* **router:** stop broad workflow/trigger from displacing specific skills ([#271](https://github.com/GSA-TTS/agentic-coding-patterns/issues/271)) ([#272](https://github.com/GSA-TTS/agentic-coding-patterns/issues/272)) ([c39396d](https://github.com/GSA-TTS/agentic-coding-patterns/commit/c39396dbbee677e70890bb2cc101c18953e733e3))

## [1.7.0](https://github.com/GSA-TTS/agentic-coding-patterns/compare/v1.6.0...v1.7.0) (2026-07-17)


### Features

* **acq-kits:** add environment vocabulary to hybrid/v1 schema ([#227](https://github.com/GSA-TTS/agentic-coding-patterns/issues/227)) ([7181d21](https://github.com/GSA-TTS/agentic-coding-patterns/commit/7181d2150004570ba81b8006b52c318d55fb2bf0))
* **acq-kits:** convert openchamber to hybrid/v1 and move to acq-kits/ ([#224](https://github.com/GSA-TTS/agentic-coding-patterns/issues/224)) ([900d2fa](https://github.com/GSA-TTS/agentic-coding-patterns/commit/900d2fa007c1cb4a32dfad59f0e974260c6fe1ba))

## [1.6.0](https://github.com/GSA-TTS/agentic-coding-patterns/compare/v1.5.0...v1.6.0) (2026-07-16)


### Features

* **integrations:** add neutral hybrid/v1 acq-kits + schema + registry ([#221](https://github.com/GSA-TTS/agentic-coding-patterns/issues/221)) ([f386458](https://github.com/GSA-TTS/agentic-coding-patterns/commit/f386458c67ffd6c3757bf2f7b98af499f0962ab9))
* **sbx-kits:** add opt-in openchamber mixin kit ([#220](https://github.com/GSA-TTS/agentic-coding-patterns/issues/220)) ([9af380f](https://github.com/GSA-TTS/agentic-coding-patterns/commit/9af380f0d85ee07721c3f0b919809a68989f1aee))

## [1.5.0](https://github.com/GSA-TTS/agentic-coding-patterns/compare/v1.4.0...v1.5.0) (2026-07-07)


### Features

* **ci:** add unsafe-shell-pattern scanner + wire into CI (M3 [#154](https://github.com/GSA-TTS/agentic-coding-patterns/issues/154), [#155](https://github.com/GSA-TTS/agentic-coding-patterns/issues/155)) ([#210](https://github.com/GSA-TTS/agentic-coding-patterns/issues/210)) ([f281707](https://github.com/GSA-TTS/agentic-coding-patterns/commit/f281707bac48fc494f5403ccf980b9759c17eed5))
* **integrations:** relax usai-provider permissions for sandbox use ([#201](https://github.com/GSA-TTS/agentic-coding-patterns/issues/201)) ([6cb6cde](https://github.com/GSA-TTS/agentic-coding-patterns/commit/6cb6cde94f228073555837028cb5150b7c80005a))
* **integrations:** vendor git-ssh-sign sbx mixin kit ([#200](https://github.com/GSA-TTS/agentic-coding-patterns/issues/200)) ([b791e04](https://github.com/GSA-TTS/agentic-coding-patterns/commit/b791e04a4dd6b97fe2cf172897e8cb3e9ddef1a1))
* **sbx-kits:** usai kit merges into global opencode config ([#216](https://github.com/GSA-TTS/agentic-coding-patterns/issues/216)) ([5de0f3b](https://github.com/GSA-TTS/agentic-coding-patterns/commit/5de0f3b53c5bd1ac514fdf8b50a7fd2afbad86c8))
* **schema:** add name field + tighten skill schema (additionalProperties: false) ([#202](https://github.com/GSA-TTS/agentic-coding-patterns/issues/202)) ([3f298d1](https://github.com/GSA-TTS/agentic-coding-patterns/commit/3f298d1cab567e1d7d2bce52fefd045ceba2ab85))
* **skills:** add Security Skills Pack M2 — 7 security review/authoring skills ([#205](https://github.com/GSA-TTS/agentic-coding-patterns/issues/205)) ([c736287](https://github.com/GSA-TTS/agentic-coding-patterns/commit/c7362877873f461603d0172c90ea6b517b2791d0))
* **skills:** Security Skills Pack M2 updates — secure-code-review + dependency-analysis ([#206](https://github.com/GSA-TTS/agentic-coding-patterns/issues/206)) ([f5e6898](https://github.com/GSA-TTS/agentic-coding-patterns/commit/f5e68980b341ae2fe4d8fc7f191b966e620fcbb9))
* **test:** security-skill fixtures + runner assertions (M3 [#156](https://github.com/GSA-TTS/agentic-coding-patterns/issues/156)/[#157](https://github.com/GSA-TTS/agentic-coding-patterns/issues/157)/[#158](https://github.com/GSA-TTS/agentic-coding-patterns/issues/158), [#203](https://github.com/GSA-TTS/agentic-coding-patterns/issues/203)) ([#212](https://github.com/GSA-TTS/agentic-coding-patterns/issues/212)) ([ecde334](https://github.com/GSA-TTS/agentic-coding-patterns/commit/ecde3349e398ed77e9bd796b44797c3483004ee0))


### Bug Fixes

* **ci:** suppress low adhoc-packages zizmor findings in frontend-skills-qa ([#215](https://github.com/GSA-TTS/agentic-coding-patterns/issues/215)) ([259ea27](https://github.com/GSA-TTS/agentic-coding-patterns/commit/259ea2704de68c324b4d0d18674b5369d5e0d406))

## [1.4.0](https://github.com/GSA-TTS/agentic-coding-patterns/compare/v1.3.0...v1.4.0) (2026-07-01)


### Features

* **agents:** add sbx mixin kits for USAi provider, playbook, and zscaler cert ([#191](https://github.com/GSA-TTS/agentic-coding-patterns/issues/191)) ([598a57c](https://github.com/GSA-TTS/agentic-coding-patterns/commit/598a57cb9f5fd2e279046a5e740a7e9ea8173c71))

## [1.3.0](https://github.com/GSA-TTS/agentic-coding-patterns/compare/v1.2.0...v1.3.0) (2026-06-30)


### Features

* **schema:** adopt categories taxonomy + additive security-governance fields ([#151](https://github.com/GSA-TTS/agentic-coding-patterns/issues/151)) ([#185](https://github.com/GSA-TTS/agentic-coding-patterns/issues/185)) ([a2aa1ac](https://github.com/GSA-TTS/agentic-coding-patterns/commit/a2aa1ac808a929430d46dcab62d1d53854550bfb))

## [1.2.0](https://github.com/GSA-TTS/agentic-coding-patterns/compare/v1.1.1...v1.2.0) (2026-06-23)


### Features

* **outreach:** Add explainer-video and explainer-gif skills + outreach category ([#141](https://github.com/GSA-TTS/agentic-coding-patterns/issues/141)) ([1497b8c](https://github.com/GSA-TTS/agentic-coding-patterns/commit/1497b8c0700522e9999c5a9ba1cbc93e4c4ef359))
* **skills:** add over-engineering-review skill (ponytail-inspired) ([#140](https://github.com/GSA-TTS/agentic-coding-patterns/issues/140)) ([4209152](https://github.com/GSA-TTS/agentic-coding-patterns/commit/42091523cb4b91637dff437ea04e7b566f841300))

## [1.1.1](https://github.com/GSA-TTS/agentic-coding-patterns/compare/v1.1.0...v1.1.1) (2026-06-22)


### Bug Fixes

* **ci:** Make Readability Check advisory-only so it can't block PRs ([#132](https://github.com/GSA-TTS/agentic-coding-patterns/issues/132)) ([b8ade77](https://github.com/GSA-TTS/agentic-coding-patterns/commit/b8ade774de3c6f99c3f0d93250805cb2abe0d61e))
* gitleaks config auto-load + markdownlint depth-2 globs ([#138](https://github.com/GSA-TTS/agentic-coding-patterns/issues/138)) ([0397900](https://github.com/GSA-TTS/agentic-coding-patterns/commit/039790075b91cff135f9f5f5317288ad4d826040))

## [1.1.0](https://github.com/GSA-TTS/agentic-coding-patterns/compare/v1.0.0...v1.1.0) (2026-06-10)


### Features

* **ci:** add frontend skills QA workflow ([#97](https://github.com/GSA-TTS/agentic-coding-patterns/issues/97)) ([001ad5a](https://github.com/GSA-TTS/agentic-coding-patterns/commit/001ad5a27fbe08d031e0754d382f06403758d938))
* migrate skills/ to .agents/skills/ per Agent Skills standard ([#82](https://github.com/GSA-TTS/agentic-coding-patterns/issues/82)) ([4e7e888](https://github.com/GSA-TTS/agentic-coding-patterns/commit/4e7e888c6508dfe5f3f1f6e869da5371bdb7267e)), closes [#81](https://github.com/GSA-TTS/agentic-coding-patterns/issues/81)
* **skills:** add deterministic tools for frontend skills ([a1e6fe9](https://github.com/GSA-TTS/agentic-coding-patterns/commit/a1e6fe93aba5ab73ea13822a68e60b06d10945f3))
* **skills:** add USWDS-first federal frontend skills pack ([#95](https://github.com/GSA-TTS/agentic-coding-patterns/issues/95)) ([94887ff](https://github.com/GSA-TTS/agentic-coding-patterns/commit/94887ff6fd109ab700eb7f3f3a349f448d0cd1f9))
* **skills:** expand P2 frontend skills ([#100](https://github.com/GSA-TTS/agentic-coding-patterns/issues/100), [#101](https://github.com/GSA-TTS/agentic-coding-patterns/issues/101)) ([cd97acd](https://github.com/GSA-TTS/agentic-coding-patterns/commit/cd97acd64ae0a7feb9ad01136dfcfcc59c6c0211))


### Bug Fixes

* **ci:** repair frontend-skills-qa startup failure and harden filename handling ([#118](https://github.com/GSA-TTS/agentic-coding-patterns/issues/118)) ([e88c4da](https://github.com/GSA-TTS/agentic-coding-patterns/commit/e88c4da15881a567c9e9d81bf9910a7ff1483971)), closes [#113](https://github.com/GSA-TTS/agentic-coding-patterns/issues/113)

## 1.0.0 (2026-05-28)


### Features

* Add AI Agent Integration Guide and tool examples ([aeb4672](https://github.com/GSA-TTS/agentic-coding-patterns/commit/aeb46726384f514b20989a1d4ab2215781a1d207))
* Add Dependabot and security hardening ([46eef8c](https://github.com/GSA-TTS/agentic-coding-patterns/commit/46eef8c568059650d143fde49bd3e151aac5c79e))
* bootstrap agentic-coding-patterns repository ([763c423](https://github.com/GSA-TTS/agentic-coding-patterns/commit/763c423298dad49e4a174e561b90ba9839a570c0))
* **ci:** Add GitHub Actions CI workflow and harden dependencies ([8ae8df1](https://github.com/GSA-TTS/agentic-coding-patterns/commit/8ae8df1bd1f07ec8b5df9ab8d9f20f8e597e7772))
* **ci:** Add pip-audit security scanning and SECURITY.md ([a45cf3d](https://github.com/GSA-TTS/agentic-coding-patterns/commit/a45cf3d7966d679b6f44067224f5c442fedb928b))
* **cli:** Add pattern discovery tool ([12a16ca](https://github.com/GSA-TTS/agentic-coding-patterns/commit/12a16ca04a5cb8fc3f1a22fe331106952a7197f2)), closes [#27](https://github.com/GSA-TTS/agentic-coding-patterns/issues/27)
* **github:** Add issue and PR templates for Epic [#9](https://github.com/GSA-TTS/agentic-coding-patterns/issues/9) ([7a3d660](https://github.com/GSA-TTS/agentic-coding-patterns/commit/7a3d660f23b0adb0d88335c2a94823f9310ccea3))
* **security:** Add CodeQL workflow for Python code scanning ([6492b59](https://github.com/GSA-TTS/agentic-coding-patterns/commit/6492b59b1e5bff0937c7f8e01617a4197182cda8)), closes [#33](https://github.com/GSA-TTS/agentic-coding-patterns/issues/33)
* **testing:** implement readability_max assertion type ([#73](https://github.com/GSA-TTS/agentic-coding-patterns/issues/73)) ([97e2950](https://github.com/GSA-TTS/agentic-coding-patterns/commit/97e2950654d24f051495dd3858d61504d0f004db)), closes [#60](https://github.com/GSA-TTS/agentic-coding-patterns/issues/60)
* **testing:** implement skill test runner for test-cases.yml ([5cab4ff](https://github.com/GSA-TTS/agentic-coding-patterns/commit/5cab4ff7f8c52e039b1a9273196d1bc94a74da8d)), closes [#16](https://github.com/GSA-TTS/agentic-coding-patterns/issues/16)


### Bug Fixes

* **build:** Add build-system config and fix license format ([5b04acd](https://github.com/GSA-TTS/agentic-coding-patterns/commit/5b04acd4b7236c3e7f18b71503f4cc9a75699ec4))
* **ci:** Compare parsed YAML data in generate-check ([b0d2061](https://github.com/GSA-TTS/agentic-coding-patterns/commit/b0d2061eff2f9276a216c86afa350c7b3d2465ca)), closes [#18](https://github.com/GSA-TTS/agentic-coding-patterns/issues/18)
* **ci:** Disable INDEX.yaml generate-check in CI ([9da57b7](https://github.com/GSA-TTS/agentic-coding-patterns/commit/9da57b75e7cc100a3c7f6413dd0b9d7e68940e9c)), closes [#18](https://github.com/GSA-TTS/agentic-coding-patterns/issues/18)
* **ci:** Normalize dict keys for YAML comparison ([12e26cd](https://github.com/GSA-TTS/agentic-coding-patterns/commit/12e26cd31553deda8866210faab49b6c40404e57)), closes [#18](https://github.com/GSA-TTS/agentic-coding-patterns/issues/18)
* **ci:** Remove generated date from INDEX.yaml ([a99d37c](https://github.com/GSA-TTS/agentic-coding-patterns/commit/a99d37c5668e9529c00976164e44596c410928dc)), closes [#18](https://github.com/GSA-TTS/agentic-coding-patterns/issues/18)
* **ci:** remove GITHUB_TOKEN secret from release workflow ([#77](https://github.com/GSA-TTS/agentic-coding-patterns/issues/77)) ([52f1bfb](https://github.com/GSA-TTS/agentic-coding-patterns/commit/52f1bfb4d91970da74b39d259478140be06ff848))
* **ci:** Remove Python 3.11 from CI matrix ([8517a04](https://github.com/GSA-TTS/agentic-coding-patterns/commit/8517a044effbf68b48076a49b814d05ded734fd6))
* **docs:** remove broken conversion-guide.md links ([#71](https://github.com/GSA-TTS/agentic-coding-patterns/issues/71)) ([cca41de](https://github.com/GSA-TTS/agentic-coding-patterns/commit/cca41de0829100ca9900e72450a642f5fccf87a9))
* **docs:** repair broken internal links ([#59](https://github.com/GSA-TTS/agentic-coding-patterns/issues/59)) ([369cabc](https://github.com/GSA-TTS/agentic-coding-patterns/commit/369cabc6c1c1bcc5988269a0c970788005212d1b)), closes [#57](https://github.com/GSA-TTS/agentic-coding-patterns/issues/57)
* **validation:** Add context-aware filtering to sensitive terms validator ([c9867ed](https://github.com/GSA-TTS/agentic-coding-patterns/commit/c9867ed6d9f8676860ca6a45f321e982fff03875)), closes [#13](https://github.com/GSA-TTS/agentic-coding-patterns/issues/13)
