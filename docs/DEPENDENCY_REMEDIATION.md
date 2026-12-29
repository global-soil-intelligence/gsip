# WP-SEC-1 dependency remediation

These are updates to four existing dependencies, not new capabilities or services.
Code/data/photo licenses, frozen installs, release-age policy, Android SDK checks
and full-history secret scanning are unchanged.

| Package                        | Locked version | License      | Maintenance signal                                                                   | Representative artifact size                                            |
| ------------------------------ | -------------- | ------------ | ------------------------------------------------------------------------------------ | ----------------------------------------------------------------------- |
| source-map-js                  | 1.2.2          | BSD-3-Clause | Security release published 2026-09-30                                                | npm tarball 36,349 bytes; unpacked 142,723 bytes                        |
| uuid (only xcode's dependency) | 11.1.1         | MIT          | Patched CommonJS release published 2026-04-29; newer major releases remain available | npm tarball 19,965 bytes; unpacked 134,222 bytes                        |
| fsspec                         | 2026.6.0       | BSD-3-Clause | Maintained fsspec project; this compatible patched release published 2026-06-16      | Universal wheel 203,949 bytes                                           |
| multidict                      | 6.9.1          | Apache-2.0   | Maintained aio-libs project; patched release published 2026-09-21                    | Python 3.12 macOS ARM wheel 57,736 bytes; Linux x64 wheel 336,881 bytes |

Primary package registry metadata and artifacts were inspected on 2026-10-12.
These are package sizes, not measured APK or site growth.

The advisories are [source-map-js GHSA-68fv-2mgg-jv7q](https://github.com/advisories/GHSA-68fv-2mgg-jv7q),
[uuid GHSA-w5hq-g745-h8pq](https://github.com/advisories/GHSA-w5hq-g745-h8pq),
[fsspec GHSA-27vj-qcqg-25rc](https://github.com/advisories/GHSA-27vj-qcqg-25rc)
and [multidict GHSA-54p9-h82j-f925](https://github.com/advisories/GHSA-54p9-h82j-f925).

The source-map override covers both existing consumers. The UUID override is
scoped to `xcode`: its upstream manifest still asks for UUID 7 and its project ID
generator uses CommonJS `require`. UUID 11 retains that interface; versions 12+
are not substituted. Tests exercise the actual Xcode consumer and prove short
destination buffers are rejected by v3/v5; both bounds checks fail on UUID 7.0.3.
Native CI must still build both platforms and inspect their compiled artifacts.

`datasets` 5.0.1 requires fsspec at or below 2026.6.0, so a blanket latest-version
upgrade would break its declared constraint. Existing aiohttp permits multidict
6.9.1. Only these two Python package records were replaced with generated,
hash-bound resolutions; unrelated lock metadata is preserved. Frozen installation
and the existing dataset/export suites verify compatibility.

Dependabot #41 also refreshed unrelated PostCSS to a release less than one day
old, causing CI and both app builds to stop at the unchanged release-age check.
This package retains the age-eligible existing PostCSS resolution and replaces
#41's broader lock refresh. No age exemption is added.

No production deployment, dependency-alert dismissal or security check waiver
follows from this package. Read back alert state after merging rather than infer
zero findings from a successful install.

# WP-SEC-2 dependency remediation

Three updates to existing dependencies. No new capability, service or package is added.

| Package              | Was    | Now    | License      | Why                                                                                                       | Released   | Unpacked size   |
| -------------------- | ------ | ------ | ------------ | --------------------------------------------------------------------------------------------------------- | ---------- | --------------- |
| zod                  | 4.6.5  | 4.6.6  | MIT          | [GHSA-mrhx-c7xc-m3w5](https://github.com/advisories/GHSA-mrhx-c7xc-m3w5) (high)                           | 2026-10-11 | 6,148,944 bytes |
| serialize-javascript | 7.1.2  | 7.1.4  | BSD-3-Clause | [GHSA-m5mm-p8h7-m29v](https://github.com/advisories/GHSA-m5mm-p8h7-m29v) (low)                            | 2026-10-23 | 25,708 bytes    |
| vitest (and its set) | 4.1.11 | 4.1.12 | MIT          | [GHSA-qxg6-89mg-rqv8](https://github.com/advisories/GHSA-qxg6-89mg-rqv8) and GHSA-xp26-3454-mjgp (medium) | 2026-10-15 | 1,909,161 bytes |

Registry metadata was read on 2026-11-16. Sizes are package sizes, not measured site or app growth.

- **zod** validates input in two places that resolve it separately. The apps and `@gsip/schema`
  use the pnpm lockfile. The Edge Functions import the schema sources directly and resolve zod
  through `supabase/functions/deno.json` and `deno.lock`. Both now pin 4.6.6 with the same
  integrity hash, and a test keeps them equal. 4.6.6 is the smallest patched release; 4.6.7
  exists and was not taken. The advisory is memory exhaustion while validating oversized
  collections. Accept and reject outcomes are unchanged; an oversized array now reports only
  the size issue, without per-element issues.
- **serialize-javascript** is used only at build time by `@rollup/plugin-terser`, which declares
  `^7.0.3`. The lock entry alone was moved; no override is needed. 7.1.3 is the first patched
  release; 7.1.4 adds one further correction and was the latest age-eligible release.
- **vitest** is a development dependency. `@vitest/mocker` and the other packages of the same
  release move with it.

The npm lockfile changes only these packages. The Dependabot pull requests could not be merged
as they were: #110 and #99 refresh many unrelated packages to releases younger than the
release-age policy allows, so their frozen installs stop at the supply-chain check; #105 changes
`packages/schema/package.json` without the lockfile, so its frozen install fails on the
mismatch. None of them touches the Deno pin. This package replaces #110 and #105. No age
exemption is added.

## Advisories left open, and why

| Package   | Advisory                                                                          | Why it stays                                                                                                                                                                                                                     |
| --------- | --------------------------------------------------------------------------------- | -------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| minimatch | [GHSA-g3hv-75wg-m249](https://github.com/advisories/GHSA-g3hv-75wg-m249) (medium) | Advisory metadata lists 11.0.1 as the first patched release. The locked 10.2.6 comes from eslint, `@eslint/config-array`, `typescript-estree` and glob, which all declare `^10`. The locked 5.1.9 is outside the affected range. |
| glob      | [GHSA-3g3m-2fjr-6pw4](https://github.com/advisories/GHSA-3g3m-2fjr-6pw4) (medium) | Advisory metadata lists 14.0.2 as the first patched release. workbox-build declares `^11.0.1` and rimraf (Capacitor CLI) declares `^13.0.3`. A later 13.0.7 exists; whether it carries the fix was not evaluated.                |
| deepmerge | GHSA-gcqx-w48m-w2h4 (low)                                                         | GitHub lists the advisory as withdrawn with no patched release, and `pnpm audit` did not report it on 2026-11-16. 4.3.1 is the latest release.                                                                                   |

All three are reached only through build and lint tooling run on repository input. They were
not found in the three built web bundles or in `deno.lock`; the native Android and iOS bundles
were not inspected. Forcing a new major through an override was not tried here; that is a
separate package with its own build and native-CI evidence.

No production deployment, dependency-alert dismissal or security check waiver follows from this
package. The Edge Functions on the hosted service keep running whatever was last deployed until
a separately approved deployment. Read back alert state after merging rather than infer it from
a successful install.

# WP-SEC-3 dependency remediation

Security updates to existing dependencies. No new capability or service is added.

| Package     | Was             | Now             | License       | Why                                                                                                                                                            | Released   |
| ----------- | --------------- | --------------- | ------------- | -------------------------------------------------------------------------------------------------------------------------------------------------------------- | ---------- |
| vite        | 8.3.3           | 8.3.7           | MIT           | [GHSA-p4f5-76q4-ffq7](https://github.com/advisories/GHSA-p4f5-76q4-ffq7) (critical): remote code execution through a network-exposed development server        | 2026-11-09 |
| cross-spawn | 7.0.6           | 7.1.2           | MIT           | [GHSA-ghv9-86vm-4v8m](https://github.com/advisories/GHSA-ghv9-86vm-4v8m) (critical) and two high: command injection on Windows                                 | 2026-11-29 |
| tar         | 7.5.22          | 8.0.2           | BlueOak-1.0.0 | 23 advisories, 22 of them high, including [GHSA-4pf9-5fpx-xmr6](https://github.com/advisories/GHSA-4pf9-5fpx-xmr6): links that escape the extraction directory | 2026-11-28 |
| parse5      | 8.0.1           | 8.1.1           | MIT           | [GHSA-wp8c-jm64-5g84](https://github.com/advisories/GHSA-wp8c-jm64-5g84) (high), reported by `pnpm audit`; tests only, through jsdom                           | 2026-11-07 |
| pypdf       | 6.21.4          | 7.4.2           | BSD-3-Clause  | [GHSA-vxwm-8m4v-3m2w](https://github.com/advisories/GHSA-vxwm-8m4v-3m2w) (high): memory exhaustion; tests only                                                 | 2026-12-19 |
| filelock    | 4.2.1           | 4.3.0           | MIT           | 30 advisories, low and medium                                                                                                                                  | 2026-11-22 |
| terser      | 5.51.2          | 5.51.4          | BSD-2-Clause  | [GHSA-6jpm-p5cq-9q44](https://github.com/advisories/GHSA-6jpm-p5cq-9q44) (medium)                                                                              | 2026-11-20 |
| semver      | 6.3.1 and 7.8.5 | 6.3.2 and 7.8.6 | ISC           | [GHSA-rfgr-cjwv-66j6](https://github.com/advisories/GHSA-rfgr-cjwv-66j6) (medium)                                                                              | 2026-11-02 |
| glob        | 13.0.6          | 13.0.7          | BlueOak-1.0.0 | [GHSA-3g3m-2fjr-6pw4](https://github.com/advisories/GHSA-3g3m-2fjr-6pw4) (medium), for the Capacitor CLI copy only                                             | 2026-11-06 |

Registry metadata was read on 2026-12-25.

- **tar** is used by the Capacitor CLI to unpack its own bundled templates when a native project is
  created. The locked CLI, 8.5.2, declares tar 7, and most of the advisories are fixed only in tar 8,
  so `pnpm-workspace.yaml` gains one override limited to that parent. The CLI declares tar 8 itself
  from 8.7.1 on the 8.x line and from 9.2.0 on the 9.x line (9.0.0 and 9.1.1 still declare tar 7).
  Remove the override when the CLI moves to one of those.
- **vite** brings rolldown 1.2.19, postcss 8.5.33 and rolldown's WebAssembly fallback, listed
  below. postcss stays at 8.5.33 because 8.5.35 declares `source-map-js ^1.3.0`, outside the
  repository's existing 1.2.2 override. **parse5** brings entities 9.0.0.
- **pypdf** crosses a major version. Only two test files use it, to read back generated cards.

Unpacked sizes in bytes: vite 8.3.7 2,377,792, cross-spawn 7.1.2 23,410, tar 8.0.2 3,148,468, parse5 8.1.1 387,231, terser 5.51.4 2,355,190, semver 6.3.2 74,173, semver 7.8.6 118,657, glob 13.0.7 1,607,352, postcss 8.5.33 221,284. Python
wheels: pypdf 441,183 and filelock 244,553. These are package sizes, not measured app growth.

## New optional packages

rolldown 1.2.19 adds its WebAssembly fallback to the lockfile. These packages are optional, for
platforms with no native rolldown build, and all are MIT licensed. The two `@emnapi` packages at
2.0.0-beta.2 are prereleases that rolldown's own binding pins exactly; they were not chosen here.

| Package                       | Version      | Unpacked size    |
| ----------------------------- | ------------ | ---------------- |
| @rolldown/binding-wasm32-wasi | 1.2.19       | 12,362,210 bytes |
| @emnapi/core                  | 2.0.0-beta.2 | 948,301 bytes    |
| @emnapi/runtime               | 2.0.0-beta.2 | 312,178 bytes    |
| @emnapi/wasi-threads          | 2.2.0        | 55,330 bytes     |
| @napi-rs/wasm-runtime         | 1.2.6        | 763,319 bytes    |
| @tybys/wasm-util              | 0.10.5       | 830,847 bytes    |

Dependabot #130 changes one manifest without the lockfile, so its frozen install fails. #127
refreshes many unrelated packages. This package replaces both, and #126.

## Advisories left open, and why

| Package   | Advisory                                                                                                                                                       | Why it stays                                                                                                                          |
| --------- | -------------------------------------------------------------------------------------------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------- |
| minimatch | [GHSA-g3hv-75wg-m249](https://github.com/advisories/GHSA-g3hv-75wg-m249) and [GHSA-c859-jr93-m5j4](https://github.com/advisories/GHSA-c859-jr93-m5j4) (medium) | Fixed only in major 11. The locked 10.2.6 comes from the lint tooling and from both glob copies, which declare `^10`.                 |
| glob      | [GHSA-3g3m-2fjr-6pw4](https://github.com/advisories/GHSA-3g3m-2fjr-6pw4) and [GHSA-qxr8-q827-836c](https://github.com/advisories/GHSA-qxr8-q827-836c) (medium) | workbox-build declares `^11.0.1`, which has no fix. The Capacitor CLI copy is at 13.0.7; the second advisory is fixed only in 14.0.6. |
| pillow    | [GHSA-rr9w-vmjp-9cg9](https://github.com/advisories/GHSA-rr9w-vmjp-9cg9) (medium)                                                                              | No patched release exists.                                                                                                            |

The minimatch and glob copies are reached only through build and lint tooling run on repository
input. No production deployment, dependency-alert dismissal or security check waiver follows from
this package.

# WP-SEC-4 December updates

Minor and patch updates to existing dependencies. No new capability, service, direct dependency, override or release-age
exemption. Registry metadata was read on 2026-12-26.

| Package               | Was     | Now     | License      | Released   |
| --------------------- | ------- | ------- | ------------ | ---------- |
| vite                  | 8.3.7   | 8.4.4   | MIT          | 2026-12-15 |
| @vitejs/plugin-react  | 6.1.1   | 6.3.1   | MIT          | 2026-12-02 |
| react, react-dom      | 19.3.0  | 19.3.1  | MIT          | 2026-10-14 |
| @types/react          | 19.3.0  | 19.3.4  | MIT          | 2026-12-14 |
| maplibre-gl           | 6.11.2  | 6.23.0  | BSD-3-Clause | 2026-12-18 |
| @supabase/supabase-js | 2.117.2 | 2.120.1 | MIT          | 2026-12-15 |
| zod                   | 4.6.6   | 4.6.7   | MIT          | 2026-10-12 |
| idb                   | 8.0.3   | 8.0.4   | ISC          | 2026-10-06 |
| fake-indexeddb        | 6.2.5   | 6.2.9   | Apache-2.0   | 2026-12-04 |
| supabase (CLI)        | 2.118.0 | 2.122.1 | MIT          | 2026-11-02 |
| @playwright/test      | 1.63.0  | 1.66.1  | Apache-2.0   | 2026-12-17 |
| @axe-core/playwright  | 4.13.0  | 4.14.1  | MPL-2.0      | 2026-11-24 |
| eslint                | 10.11.0 | 10.17.0 | MIT          | 2026-12-11 |
| typescript-eslint     | 8.70.1  | 8.76.0  | MIT          | 2026-12-14 |
| prettier              | 3.9.9   | 3.10.3  | MIT          | 2026-12-14 |

The Python lockfile takes Dependabot #134 unchanged: datasets 5.2.0, pydantic 2.14.4, pytest 9.2.0, ruff 0.17.8 and
their set. datasets no longer brings aiohttp or requests, so those and their helpers leave the lockfile. The new
pydantic types need two casts in `pipeline/node_exchange.py`; the validators are the same.

**Not taken:** the Capacitor packages in #135. They carry native iOS and Android code that GSIP pins and audits by
source hash, so they need their own review. Dependabot now proposes them separately.

Three packages arrive indirectly. None has an install script.

| Package                                | License       | Released   | Unpacked size | Brought by                       |
| -------------------------------------- | ------------- | ---------- | ------------- | -------------------------------- |
| zustand 5.1.1                          | MIT           | 2026-12-22 | 112,261 bytes | maplibre-gl; runs in the map app |
| @isaacs/nonrecursive-glob-match 1.1.13 | BlueOak-1.0.0 | 2026-12-25 | 292,698 bytes | minimatch, for linting only      |
| napi-windows-process-start-time 0.1.0  | MIT           | 2026-11-13 | 12,867 bytes  | vite; optional, Windows only     |

Some indirect packages are only days old: minimatch 11.0.26 and its helper about a day, and zustand, earcut 3.3.0 and
the MapLibre style spec under five days. They pass pnpm's own release-age check. Every direct update is over a week old.

**Two records now describe older versions.** [PRODUCTION_RECONCILIATION.md](PRODUCTION_RECONCILIATION.md) expects
Supabase CLI 2.118.0 and stops on any other: re-verify its commands with 2.122.1 before the next production step. The
iOS storage evidence was gathered with supabase-js 2.117.2 and is unchanged history.

# WP-SEC-5 tar 8.1.5

One security update to an existing dependency. No new package, capability, service, override or release-age exemption.
Registry metadata was read on 2026-12-29.

| Package | Was   | Now   | License       | Released   | Unpacked size   |
| ------- | ----- | ----- | ------------- | ---------- | --------------- |
| tar     | 8.0.2 | 8.1.5 | BlueOak-1.0.0 | 2026-12-07 | 3,358,730 bytes |

It closes two high advisories: [GHSA-q6pp-gp3x-fc7h](https://github.com/advisories/GHSA-q6pp-gp3x-fc7h) (reading a small
entry can expose other process memory) and [GHSA-qxp6-2fh7-hvwj](https://github.com/advisories/GHSA-qxp6-2fh7-hvwj) (a
damaged gzip stream can crash the process). 8.1.5 is the first release with both fixes.

tar is used only by the Capacitor CLI, to unpack its own bundled templates, so neither was reachable from public input.
The existing override, still limited to that parent, moves to 8.1.5. It can go when the CLI declares tar 8 itself, as
described under WP-SEC-3. No other locked package moves.
