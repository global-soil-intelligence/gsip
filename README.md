# Global Soil Intelligence Project

**Part of [Viridis Conservation](https://viridisconservation.com).** Read the research findings at [viridisconservation.com/findings](https://viridisconservation.com/findings). Viridis's [paid services](https://viridisconservation.com/services) are separate from this open project.

GSIP is building an **open soil spectral reference library**, with smartphones as the accessible capture and sample-linking tool. The library connects camera observations and metadata to instrument spectra and verified laboratory evidence; open AI models and the soil map are downstream goals. GSIP is independent of the existing [Open Soil Spectral Library](https://soilspectroscopy.github.io/ossl-manual/), which holds measured spectra; GSIP works on linking phone photos to that kind of evidence. Ordinary RGB phone photos are optical observations, not wavelength-resolved spectra. See the [library specification](docs/SPEC.md#16-open-soil-spectral-library-v5-foundation-v6v7-private-intake) and [implementation sequence](docs/BUILD_ORDER.md#library-first-implementation-sequence-spec-16).

The collection foundation includes a phone app and a no-install web app for guided, privacy-safe soil photography; no printed card is needed. A reference card is optional and free to print at home in two layouts: A6, or a credit-card-size node card ([card guide](card/CARD_SPEC.md)). No printed node card can be ordered yet. Ordinary photo observations and explicitly registered library samples remain distinct; sample registration asks for real declared depth. See the [phone-first capture scope](docs/PHONE_FIRST_CAPTURE.md). The current map supplies public soil-map priors; later evaluated library models will supply estimates with explicit uncertainty. Agents can read public cells, the protocol and dataset releases through a public API and an MCP server; see the [agent guide](docs/AGENTS.md).

GSIP is not a laboratory replacement. Public outputs locate observations by k-anonymous H3 cells, never precise coordinates. Photos are sanitized before canonical storage and checked again before release.

## Build on GSIP

**The whole GSIP software stack is open source.** The public repository contains the apps,
backend, data pipeline, library tools, modelling code, API, reference-card generator and tests.
You can use, fork, modify, self-host and extend the software under MIT, including in your own
products. You can also build on one component without running the whole service.
Documentation is CC BY 4.0; released structured data is ODbL 1.0 and contributed photos are
CC BY-SA 4.0. Third-party dependencies and model artifacts retain their own licences.

“Private local node” means that your records and credentials stay under your control. The node
software itself is public. GSIP’s hosted-service and publication approvals protect contributors;
they do not add restrictions to the open-source software licence. Names and marks remain
separate under [TRADEMARKS.md](TRADEMARKS.md).

| Build with                                           | Public source and starting point                                                                  |
| ---------------------------------------------------- | ------------------------------------------------------------------------------------------------- |
| Phone and web capture app                            | [`apps/capture-pwa/`](apps/capture-pwa/) · [app build guide](docs/APP_STORE.md)                   |
| Soil map and public website                          | [`apps/map-web/`](apps/map-web/) · [`apps/site-web/`](apps/site-web/)                             |
| Library store, optical extraction and synthetic demo | [`pipeline/`](pipeline/) · [library developer guide](docs/SOIL_LIBRARY.md)                        |
| Modelling and evaluation baseline                    | [`ml/`](ml/) · [synthetic demo and its limits](docs/SOIL_LIBRARY.md#run-the-complete-local-demo)  |
| Shared schemas and exchange contracts                | [`packages/schema/`](packages/schema/) · [node exchange contract](docs/NODE_EXCHANGE_CONTRACT.md) |
| Database, security policies and Edge Functions       | [`supabase/`](supabase/) · [local database commands](supabase/README.md)                          |
| QA, rights, export and tile workers                  | [`pipeline/`](pipeline/) · [deployment runbook](docs/PHASE1_DEPLOYMENT.md)                        |
| Public REST API and MCP server                       | [`packages/schema/src/agent/`](packages/schema/src/agent/) · [agent guide](docs/AGENTS.md)        |
| Reference cards (A6 and node card) and detectors     | [`card/`](card/) · [card guide](card/CARD_SPEC.md)                                                |
| Card-aware photo checks and colour normalisation     | [`pipeline/qa_cards.py`](pipeline/qa_cards.py) · [photo QA notes](pipeline/PHOTO_QA.md)           |
| Capture procedure, field kit and acquisition record  | [`docs/capture-protocol.md`](docs/capture-protocol.md) · [field kit](docs/field-kit.md)           |
| Tests and build workflows                            | [`tests/`](tests/) · [`.github/workflows/`](.github/workflows/)                                   |

The implemented source and tests are available now, including development branches and pull
requests. Public source is not a promise that every planned feature is complete: real peer
exchange, verified field adapters, independently validated field models and public spectral
releases remain scheduled/gated work. The iOS storage prototype is public in [draft #73](https://github.com/global-soil-intelligence/gsip/pull/73)
and remains held on its native CI/device requirements. See [BUILD_ORDER](docs/BUILD_ORDER.md)
for acceptance criteria. Public capture and hosted library uploads remain closed.

## Where the science stands

- **Estimate basis (proposed).** [SPEC §17](docs/SPEC.md#17-reference-card-editions-colour-normalisation-and-estimate-basis-v18)
  proposes a phone photo plus existing soil maps, never a photo alone, always with uncertainty.
  [SPEC §19](docs/SPEC.md#19-side-by-side-comparison-on-the-phone-v20) makes one exception: an on-phone comparison
  of two dry soils that gives no amount.
  §17 was merged in [#112](https://github.com/global-soil-intelligence/gsip/pull/112) as a
  proposal and is not yet adopted by the owner. No estimator of a soil-property amount is built, and none is approved;
  `ml/` holds only a synthetic reconstruction demo and the two benchmarks below.
- **What colour alone can say.** On open laboratory spectra from the Open Soil Spectral Library,
  simulated colour explained about 39 % of the variation in organic carbon on a log scale
  (28 to 30 % in plain percent) in soil with at most 12 % carbon, and about a tenth or less for clay
  and pH. No photograph was used, and field photos will usually do worse.
  See the [colour benchmark](docs/COLOUR_BENCHMARK.md), the
  [side-by-side phone photo test](docs/SIDE_BY_SIDE_BENCHMARK.md) and the
  [open projects GSIP can build on](docs/UPSTREAM_PROJECTS.md).
- **Which of two soils looks richer.** Offline research code compares two dry soils by how dark they
  look, or says "too close to call". On open photos of 84 Brazilian soils from four phones it was right
  92 to 93 % of the time when it answered, which was for 26 to 44 % of pairs. Made to answer every
  pair, it was right 77 to 79 % of the time. Those photos show one
  prepared soil each, so a real side-by-side field photo is still untested. It is in no app.
- **Reference cards.** Photo checks find either card, hide it from the soil checks and, when
  exactly one card can be read, fit a per-photo colour normalisation
  ([#113](https://github.com/global-soil-intelligence/gsip/pull/113)). That normalisation is for
  a future estimator. It is not calibration: reference values are digital targets.
- **Tested on generated photos only.** No printed card or phone photo has been used to test this.
  The [44-photo bench test](docs/FIRST_BENCH_TEST.md) is ready for the first real card and phones.
  Uneven light between card and soil is not reliably caught
  ([#114](https://github.com/global-soil-intelligence/gsip/issues/114)).
- **No field validation.** Nothing here predicts real-world accuracy.
- **A standard way to take the photos (proposed, untested).** A reviewer from the soil
  spectroscopy community pointed out that the photo pipeline is only part of what is needed:
  light, distance, angle, phone hardware and phone software all change the colours recorded, so
  photos must be taken the same way every time, with a colour reference. In response there is
  now a written [capture procedure](docs/capture-protocol.md), a [field kit list](docs/field-kit.md)
  and a [plan for the first real test](docs/validation-plan.md). None of it has been tried with
  a printed card or a phone. The procedure was written from general photographic practice; the
  three papers it cites were not read in full when it was written.
- **What the app records about a capture.** An optional checklist in the capture app records
  what the person says they did (light, locked white balance and exposure, HDR, filters and
  flash off, angle, distance). The app cannot read camera settings, and it does not detect the
  reference card: its detector is a stub, so every observation the app queues is marked
  uncalibrated. The record stays on the phone; the service has no place to store it yet.
- **Calibrated and uncalibrated are kept apart, in one place only.** Capture records written
  for dataset preparation go into separate calibrated and uncalibrated files. The public release
  format is unchanged: it still labels each photo's status inside one file.

## Help wanted

Good places to start, each with its constraints written out:

- [#114](https://github.com/global-soil-intelligence/gsip/issues/114) Detect uneven light between
  the reference card and the soil.
- [#115](https://github.com/global-soil-intelligence/gsip/issues/115) Give the A6 card reader the
  same refusals as the node card.
- [#116](https://github.com/global-soil-intelligence/gsip/issues/116) Point us to open data: soil
  photos with laboratory values and locations.
- [#117](https://github.com/global-soil-intelligence/gsip/issues/117) Add the node card and the
  normalisation wording to public copy.

Questions and ideas are welcome in
[Discussions](https://github.com/global-soil-intelligence/gsip/discussions). To take an issue,
comment on it. A maintainer registers the work package in
[BUILD_ORDER](docs/BUILD_ORDER.md) and gives you its id before you open a pull request. Then
follow [CONTRIBUTING.md](CONTRIBUTING.md): tests for every behaviour change, and no real
contributor data anywhere in the repository. Hosted capture is closed, so nobody can submit soil
photos to GSIP yet.

## Start locally

Requirements: Node 24+, pnpm 11.9.0, Python 3.11–3.13, and uv. The library CLI and synthetic
demo need no GSIP account or production credential; follow the [library guide](docs/SOIL_LIBRARY.md)
to choose private output directories and run them.

```sh
git clone https://github.com/global-soil-intelligence/gsip.git
cd gsip
cp .env.example .env
pnpm install --frozen-lockfile
uv sync --frozen --all-groups
pnpm build
pnpm test
```

Keep both activation flags in `.env` false. The example values are placeholders; no production
secret is needed to build the source. Start the public site with
`pnpm --filter @gsip/site-web dev`, the closed capture app with
`pnpm --filter @gsip/capture-pwa dev`, or the map with
`pnpm --filter @gsip/map-web dev`. Live backend reads require your own configured instance.

Additional checks have separate tooling requirements: Docker plus the local Supabase CLI stack
for database checks; GDAL for the full tile tests; and Android SDK/Xcode for native builds.
See [CONTRIBUTING.md](CONTRIBUTING.md), [AGENTS.md](AGENTS.md) and the
[app build guide](docs/APP_STORE.md). Store signing and accounts are separate from source access.
Use the [deployment runbook](docs/PHASE1_DEPLOYMENT.md) when preparing an instance under your
own operator authority; it does not authorize changes to GSIP’s canonical production service.

For the private soil-library record contract and local node commands, see the
[soil library developer guide](docs/SOIL_LIBRARY.md). Private intake and compatible
phone integration have merged source, including [LIB-4C (#51)](https://github.com/global-soil-intelligence/gsip/pull/51).
The [LIB-5A exchange contract (#58)](https://github.com/global-soil-intelligence/gsip/pull/58)
and [LIB-5B synthetic local simulator (#64)](https://github.com/global-soil-intelligence/gsip/pull/64)
are also merged. Hosted deployment and activation, real peer sharing and scientific
model validation remain gated; these tools do not open capture.

Source for opt-in local sync reminders is merged in [APP-2B (#63)](https://github.com/global-soil-intelligence/gsip/pull/63).
The device, backup, store, legal and production gates remain separate from source completion.

## Governing documents

- [Architecture specification](docs/SPEC.md)
- [Build order](docs/BUILD_ORDER.md)
- [Agent guide](docs/AGENTS.md)
- [Governance and business guardrails](GOVERNANCE.md)
- [Phase 1 deployment handoff](docs/PHASE1_DEPLOYMENT.md)
- [Archived planning](docs/archive/)

Code is MIT. Databases and structured data are ODbL 1.0. Contributed photos are CC BY-SA 4.0 with recorded contributor grants and pre-launch legal review. Names and marks are covered by [TRADEMARKS.md](TRADEMARKS.md).

## Status, AI use and citation

GSIP is preparing for collection; public capture is closed. Soil estimates are not laboratory results, and no model output
has been peer reviewed or field-validated. Most of the code was written with AI coding agents
(mainly OpenAI Codex, some Claude by Anthropic), as the `Co-Authored-By` trailers in the history
show; [CONTRIBUTING.md](CONTRIBUTING.md) sets the rules for agent-written contributions. Justin D.
Hart (Viridis LLC, ORCID [0009-0008-3082-2482](https://orcid.org/0009-0008-3082-2482)) reviews
changes and is accountable for the project. Cite with [CITATION.cff](CITATION.cff). This source is versioned 0.1.0, a
pre-release snapshot marked by the `v0.1.0` tag; see the [changelog](CHANGELOG.md). There is no
Zenodo record or DOI yet.

## Contributing and security

See [CONTRIBUTING.md](CONTRIBUTING.md) for the workflow, DCO sign-off and rules for agent-written contributions. Report vulnerabilities privately using [SECURITY.md](SECURITY.md).

## Software and documentation licenses

Software is MIT (see [LICENSE](LICENSE)). Documentation terms are recorded in [DOCUMENTATION_LICENSE.md](DOCUMENTATION_LICENSE.md).
