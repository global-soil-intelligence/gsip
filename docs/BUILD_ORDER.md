# GSIP Build Order — Work Plan

**Project:** Global Soil Intelligence Project (open soil spectral library, captured through smartphones, for people and agents)
**Version:** 20.0 — 2026-12-26 (side-by-side comparison on the phone; SPEC §19)
**v20 amendment status:** registers WP-SITE-1M after Justin's "ok as recommended" on 26 December 2026. Source build and merge only; the Pages deployment needs his separate go.
**v19 amendment status (proposed):** registers WP-COLLECT-6 at Justin's 23 November 2026 direction, as one draft pull request carrying SPEC §18 and the source together. No production, estimator, training, purchasing or collection action is authorized.
**v18 amendment status (proposed):** registers docs/spec-v18 and WP-CARD-3 under Justin's 15 November 2026 delegation of source builds and merges. No production, estimator, training or collection action is authorized.
**v17 amendment status (approved/merged #89):** Justin approved the design and reviewed source-build sequence with a subsequent “go”. WP-COLLECT-4A ([#90](https://github.com/global-soil-intelligence/gsip/issues/90)) prepares the session/queue and declared shared-writer boundary before live preview. 4B still requires reviewed, green and merged 4A. No actual camera/device or production action is authorized; every deployment/activation gate remains held.
**v16 amendment status:** Justin authorized source updates following the card-overlay research. WP-COLLECT-3 clarifies the already optional card and simplifies progressive library details. A live camera guide, automatic unknown-depth sample registration and every production/activation action remain outside that package.
**v15 amendment status:** Justin approved ordered merges #79/#81 and building #82 for invited phone-browser contributors. The source contract is in [COLLECTION_PILOT_DESIGN.md](COLLECTION_PILOT_DESIGN.md); implementation is authorized, all production and activation gates remain held.
**v14 amendment status (approved/merged #79):** records Justin's decision that outside counsel does not gate collection. WP-COLLECT-1 prepares policy/readiness; WP-COLLECT-2 remains a separate, review-gated collection build/auth/publication-boundary package. The invited audience is selected; operational exceptions, enrollment and every production go remain unresolved. No current packaging check is removed or weakened.
**v13 amendment status:** exact APP-2C2A native scope is proposed in [IOS_NATIVE_SCOPE.md](IOS_NATIVE_SCOPE.md). Justin approved #70 and the passcode-required/preserve-quarantine/no-automatic-reset policy; do not re-ask those choices. Native-language/file/effect approval and implementation remain held. All existing acceptance states remain unchanged.
**v12 amendment status (historical proposal):** proposal only. [The concrete native design](IOS_NATIVE_STORAGE_DESIGN.md) follows the APP-2C1 source audit merged in [#69](https://github.com/global-soil-intelligence/gsip/pull/69). No backend is admitted, no native-language exception is granted and all implementation/device/production gates remain held. Existing acceptance states are preserved.
**v11 amendment status:** Justin approved and merged the specification in [#68](https://github.com/global-soil-intelligence/gsip/pull/68); APP-2C schedules source/feasibility review, conditional migration and separately authorized device proof. [APP-2C1](IOS_STORAGE_FEASIBILITY.md) records a source-only blocked result, not a selected storage backend. No backend is selected and all current source/launch/device gates remain.
**v10 amendment status:** the four LIB-5B local accounting/fence/admission/root clarifications are merged in [#60](https://github.com/global-soil-intelligence/gsip/pull/60). The approved v9 LIB-5A contract source is merged in [#58](https://github.com/global-soil-intelligence/gsip/pull/58); the synthetic LIB-5B ledger/rights simulator is merged in [#64](https://github.com/global-soil-intelligence/gsip/pull/64).
**Owner approval:** Justin approved ordered #51–#56 source merges after green CI on 2026-10-13; those source/specification merges are complete. LIB-5A and LIB-5B source are merged after their specification prerequisites. Real-sharing source/retention/peer/credential choices remain unresolved; no federation rollout or production authority is granted.

**Baseline:** v3 plus the v4 amendment merged in #38 and the v5 library foundation merged under Justin's 2026-10-12 owner authorization, with separately gated v6/v7 private intake. v8 defines exact WP-6f database/worker/review/export authority under the approved photo policy. Implementation preparation and code merges follow their own prerequisite review/CI; all production gates remain required.
**Builder:** Codex, acting for Justin Hart as human of record.
**Independent review:** every PR is reviewed by fresh-context adversarial review agents (no memory of authoring the code) against the §5 review gates; findings and resolutions are posted to the PR. Justin Hart provides the final product-owner go/no-go. On 2026-10-12 he approved an owner exception: the extra non-author GitHub approval is no longer required for this owner-operated repository. Independent adversarial review and green CI remain required; an agent never submits an approving review or certifies the human DCO.
**Product owner:** Justin Hart
**Governing document:** reviewed `docs/SPEC.md` on `main` (v5 foundation, v6/v7 private intake, v8 photo privacy, v9 bounded local exchange architecture and merged v10 local simulator clarification in §16.12). Existing launch gates are preserved; merged source is not deployment or external-readiness evidence. If this document and the spec conflict, the spec wins; flag the conflict instead of guessing. The v2.2 work plan, with the full WP-0 to WP-6 acceptance criteria, is archived in `docs/archive/v2.2/`.

---

## 1. Roles and workflow

- The builder implements **one work package (WP) per pull request**, on a branch named `wp-<id>-<slug>` (e.g. `wp-6b-launch-hardening`). Specification updates use `docs/spec-v<version>`.
- **No direct commits to `main`.** Merges happen only after (a) CI green, (b) adversarial review findings resolved, (c) the product owner's explicit go/no-go. An authorised agent may execute an ordered merge after these gates, but never bypass a protection or approve its own work.
- Work packages that depend on each other are opened as **stacked pull requests**: each PR targets its predecessor's branch and is retargeted to `main` when the predecessor merges. Merge in the order of §7.
- Every PR description contains: the WP id, the WP's acceptance criteria checked or explained, the spec invariants (I1–I15) and business guardrails (B1–B8) it touches, and any deviation from this build order with justification.
- Commits use Conventional Commits. Human commits carry a DCO sign-off (`git commit -s`). Agent-authored commits carry a `Co-Authored-By` trailer for the agent and are signed off by the human of record who adopts them; an agent never certifies the DCO itself.
- If a WP is under-specified, the builder opens an issue stating the question and stops on that WP. Spec gaps are not filled with assumptions; assumptions that must be made to proceed are listed in the PR.

## 2. Hard guardrails (violations = automatic PR rejection)

1. **Languages: TypeScript and Python only.** TS strict mode; Python 3.11+, fully type-hinted.
2. **No license changes.** Code MIT; databases and structured data ODbL 1.0; photos CC BY-SA 4.0. No dependency with a license incompatible with MIT distribution without reviewer sign-off.
3. **No schema change outside a migration**, and no migration that contradicts `docs/SPEC.md` §6 without a spec update first.
4. **Never store or export precise contributor coordinates in any public path** (I7), including image metadata, logs, URLs, analytics and calls to external services. Public artifacts use k-anonymous H3 cells only.
5. **UI and API copy never says "soil test."** Always "estimate" with uncertainty (I5).
6. **No paid or closed services in the default deployment path.** Anything with a bill or a proprietary SDK needs product-owner sign-off. Known decisions: Supabase Pro before public launch; Apple ($99 a year) and Google Play ($25 once) developer accounts for WP-APP-1; CAPTCHA provider for anonymous sign-in (Turnstile and hCaptcha are both closed services).
7. **No secrets in the repo.** All configuration via environment variables; `.env.example` documents every variable.
8. **Every WP ships with tests.** A PR with production code and no tests is incomplete.
9. **Agents see no more than the public (I12).** No agent-facing interface may use the service role key or a contributor's session.
10. **Business guardrails B1–B8** in `GOVERNANCE.md` hold: no paywall on contribution or released data, no embargo fields, no trackers or advertising SDKs, no payment input to QA, consensus or evaluation code.

## 3. Repository

`https://github.com/global-soil-intelligence/gsip`, public, with branch protection on `main` (PR required, zero extra approving reviews under the owner exception, stale approvals dismissed, conversation resolution, no force-push or deletion). The product owner adds the CI `validate` job as a required status check.

GitHub Pages serves one site per repository: the site at `/`, capture at `/capture/`, the map at `/map/`, and the reference card PDFs at `/reference-card/`, from one combined artifact. The canonical domain fronts it after WP-SITE-1D.

```
gsip/
├── docs/                 SPEC.md, BUILD_ORDER.md, AGENTS.md, legal/ drafts, archive/
├── apps/
│   ├── capture-pwa/      capture app (web PWA; Capacitor phone app from WP-APP-1)
│   ├── map-web/          MapLibre map
│   └── site-web/         public site (prerendered from WP-AGENT-1)
├── packages/schema/      shared TS types, zod schemas, prior logic, palettes, agent API logic
├── supabase/             migrations, pgTAP tests, Edge Functions (TS), seed
├── pipeline/             Python workers: QA, priors drain, export, rights, tiles
├── ml/                   Python models (Phase 2)
├── card/                 reference-card generator and validation
└── .github/              workflows, PR and issue templates
```

Tooling: pnpm workspaces; ESLint + Prettier; Vitest + Playwright; uv, ruff, mypy --strict, pytest; pgTAP via `supabase test db`. `pnpm test`, `uv run pytest` and `pnpm db:test` from the root run everything.

## 4. Work packages

### Collection readiness (SPEC §11.1; proposed, no activation authority)

**WP-COLLECT-1 — Owner-reviewed collection policy and readiness** ([issue #78](https://github.com/global-soil-intelligence/gsip/issues/78))

Record Justin's removal of the outside-counsel prerequisite. Preserve I1–I15/B1–B8, immutable grants, private data, default-closed builds and every publication/production hold. Define local storage versus hosted intake, recommend an invited adult browser pilot, and document the missing implementation, schema, operational proof and owner decisions. Contribution documents remain drafts until Justin resolves their factual inputs and adopts a version; no agent supplies acceptance or invents policy details. No code, dependency, schema, worker or configuration change.

Acceptance: coherent SPEC/runbook/document status; a concrete readiness matrix and sequencing; no assertion that merged source is deployed or that collection is already ready; independent review and document-format/processor checks.

**WP-COLLECT-2 — Bounded collection build, account flow and publication boundary** ([issue #82](https://github.com/global-soil-intelligence/gsip/issues/82); source implementation authorized, production held)

Depends on reviewed/merged v14 (#79); Justin selected invited browser accounts and authorized implementation. Follow SPEC §11.2 and COLLECTION_PILOT_DESIGN.md before source changes. Implement a separately explicit browser collection-artifact path, preserving the default Pages/native closed paths, protected Pages approval and exact activation-manifest validation. Invited mode requires an existing owner-provisioned account and never falls back to anonymous account creation; public signup/anonymous mode needs its own reviewed abuse-control/CAPTCHA plan and approval. Keep existing submission/library gates, owner binding, rights/holdout/quota checks and unverified receipts. Specify an enforceable collection-only publication hold, including manual export/public-cell refresh paths, before real collection. No new paid/closed service or dependency without its own approval and audit.

Acceptance tests must fail on current behavior and prove: ordinary Pages/native paths refuse open artifacts; collection packaging rejects unknown/missing/mismatched mode/manifest and only admits the reviewed target; unauthenticated/expired/wrong-owner callers never create an anonymous account or upload; valid invited sign-in and lost-response/idempotent retries work; an absent library capability holds before mutation; real collection cannot flow to export, map refresh, photos, spectra or field training; withdrawal/deletion clears covered payloads and preserves refusals. Add a synthetic browser end-to-end rehearsal and closed rollback proof. CI/review/merge do not authorize deployment.

**Operator sequence after the source prerequisite:** refresh production inventory/counts/gates and security; run migration regression and show only the reviewed pending migration plan; obtain a separate migration go; verify closed schema/capabilities; finalize/adopt/publish the contributor notices and version; prove the required cleanup/rights/sanitization operations and the publication hold; configure only the owner-approved account/provider/tier choices; then present an exact collection artifact, target and activation/rollback commands for a separate go. Do not create accounts, dispatch workers, flip gates, deploy or migrate while preparing this package.

**WP-COLLECT-3 — Phone-first observations with an optional reference card** ([issue #85](https://github.com/global-soil-intelligence/gsip/issues/85))

Branch: `wp-collect-3-phone-first-capture`. Depends on source-merged COLLECT-2 (#84) and the specification-first v16 clarification. Follow SPEC §5.1 and [PHONE_FIRST_CAPTURE.md](PHONE_FIRST_CAPTURE.md). Preserve I1–I15, L1–L7 and B1–B8, required A+B/optional C, existing QA/admission/rights/closed-build behavior and honest uncalibrated camera records. Align first-party website/app/protocol/builder instructions so printing is never a prerequisite. Keep card downloads and physical-reference help reachable. Reveal advanced optional instrument JSON on request while preserving strict validation/persistence/clear behavior and blank, required declared depth on explicit sample opt-in. No new dependency, permission, camera implementation, schema, account, service, measurement tier or licence.

Acceptance:

- [ ] Fail-before regressions prove visible optional-card guidance and reachable optional physical-reference help in app, native fallback and public/prerendered protocol/site copy.
- [ ] A+B remain necessary, C optional; ordinary observations queue with no library sample/instrument/depth invented. Opted-in sample depth stays blank until supplied.
- [ ] Advanced instrument JSON starts collapsed, works when explicitly opened, and retains strict invalid/import/clear and draft-recovery behavior.
- [ ] Existing sharp-cardless/uncalibrated QA, closed landing, explicit authenticated rights recovery, invited admission, queue/rights, built-artifact and native permission/SDK checks still pass; no test is weakened.
- [ ] Independent review and required CI are green. Default Pages/native artifacts keep both flags false; no deployment, field experiment, photo publication or scientific accuracy claim.

**WP-COLLECT-4 — Optional live browser framing guide** ([design #88](https://github.com/global-soil-intelligence/gsip/issues/88), approved/merged #89; 4A source build [#90](https://github.com/global-soil-intelligence/gsip/issues/90), 4B waits for reviewed/green/merged 4A)

Follow SPEC §5.2, [LIVE_CAMERA_GUIDE.md](LIVE_CAMERA_GUIDE.md) and the prospective browser-camera-design.json scope. First version: invited existing-account browser only, explicit video-only start, plain SVG outside saved pixels, full-frame JPEG snapshot and review. Guide mode starts with an empty observation, retains its photos in RAM and never mixes/replaces picker drafts. The existing picker remains the fallback; switching discards unqueued guide photos after confirmation. No new dependency, native code/permission, backend schema, IndexedDB store/version, measurement tier or activation flag.

**WP-COLLECT-4A — Guarded guide session and atomic queue commit.** Branch `wp-collect-4a-guide-session`. After reviewed v17 and a separate owner implementation go, add the pure session/selection contract and a narrow existing-store queue transaction. Capture no real media in this package. Prove owner/auth/shot/observation/revision and access-lease fences, one immutable queue snapshot/double-submit behavior, empty persisted photo slots at entry and inside commit, exact opted-in library context with real depth, no loose photo pre-save and no blanket cleanup. Atomically advance revision on every new guide commit; reconcile existing immutable identities first without another consume/bump. Shared photo/library writers retain original operation revisions, hold missing/ambiguous legacy revisions and expose refused saves for fresh user retry. Cross-tab writes before commit hold without deletion; old late writes refuse and genuinely new successor-revision drafts survive. Normal successful picker/native capture and QueueRecord/backend formats stay unchanged; stale-writer feedback is an explicit narrow correction.

**WP-COLLECT-4B — Optional browser preview and framing UI.** Branch `wp-collect-4b-browser-guide`. Depends on green/reviewed/merged 4A and the owner implementation go. Add only the bounded controller/UI/App/styles and declared test scope. Prove zero camera calls on closed/default/native/rights paths, video-only explicit start, one owned stream/pending request/encoder, JPEG/memory bounds, full-frame orientation and overlay exclusion, actionable fallback, late-result disposal, held foreground revalidation and no automatic restart. Synthetic browser tests precede any separately approved physical-phone qualification.

4B is delivered as two reviewed pull requests so each can be read whole. Neither changes the approved scope, files or limits.

- **WP-COLLECT-4B1 — Camera controller and guide window, not yet used by the app.** Branch `wp-collect-4b1-camera-controller`. Adds `apps/capture-pwa/src/platform/browserCamera.ts`, `apps/capture-pwa/src/BrowserPhotoGuide.tsx`, their styles and their tests. `App.tsx` does not import either, so no build can open a camera. Acceptance: no media call before an explicit start; video only; one request, one track and one encoder at a time; a late stream stops itself and never a replacement; frame limits enforced before a canvas is allocated, and the byte limit before the encoded bytes are read or decoded; a single JPEG attempt, refused when null, not JPEG, another size or too large; stop cleans up without waiting for an event; the window is a labelled modal with Escape, focus return and an outline placed on the image; the copy takes only the video element. Proof by decoding a real JPEG belongs to 4B2.
- **WP-COLLECT-4B2 — App integration and synthetic browser tests.** Branch `wp-collect-4b2-guide-app`. Depends on merged 4B1. Adds the eligibility conjunction, the separate guide mode, the guarded queue handoff, lifecycle and fallback in `App.tsx`, and `tests/e2e/browser-camera.spec.ts` with synthetic media and real JPEG decoding in Chromium and WebKit. The CI step that runs the invited pilot on the phone Chromium and WebKit profiles also runs this file; that one-line workflow change is part of the package. Acceptance: the guide is offered only where every eligibility conjunct holds and a supported top-level secure page exists, with zero media calls on mount and on the closed, native and rights paths; entry needs finished restoration and empty picker and persisted photo slots, and deletes nothing; one explicit start per camera use; guide photos reach no GSIP store before the queue transaction; the commit advances the revision once, consumes only its own private sample and never calls the blanket draft clear; hidden, pagehide, a different owner, a rights request, the rights view and a changed device revision stop the camera; a repeated sign-in event for the same owner and an unanswered access check hold the guide without discarding it, and held photos need a fresh check before they are shown; nothing restarts the camera by itself; decoded uploads keep the frame's size and corner colours and contain no outline.

**Held follow-ups:** the account check cannot tell "no user" from "no answer" (`pilot.ts`, outside the 4B file scope), so a server-side revocation with no local sign-out event leaves a guide held, hidden and unusable, until the page closes rather than discarded; the sync drain still calls the admission check outside the guide's shared refresh; lease expiry has no dedicated app-level test; a hung access request is joined, not replaced. Also: mixed picker/guide sources, durable guide restart recovery or per-shot persisted replacement first require an owner/selection-bound draft contract; no claim that the existing unowned draft store supplies it. ImageCapture stills, RAW/flash/exposure controls, native preview and unknown-depth/default sample registration need later reviewed scope. No device operation, useful scientific accuracy or universal-smartphone claim follows from a source/CI pass.

**WP-CARD-2 — Credit-card-size node card: design, print file and detector, not yet used by the pipeline.** Branch `wp-card-2-node-card`. Justin asked on 15 November 2026 for a card people can order. Adds `card/node_design.py`, `card/node_generate.py`, `card/node_validate.py`, `card/node_fixtures.py`, their tests and a section of [CARD_SPEC.md](../card/CARD_SPEC.md). The node card is ISO ID-1, carries the A6 card's nine colours, a five-step neutral ramp, a 20 mm scale line, ArUco ID 12 and a print-run code. `card/design.py` and `card/validate.py` are unchanged, because the photo-privacy calibration binds their bytes; nothing in `pipeline/` or the apps changes. Until a later package, a node card in a submitted photo is counted as soil and the photo is marked uncalibrated, so the card must not be used in submissions yet. No printer is chosen, nothing is ordered and no price is set. Ordering stays optional: contributors never pay to contribute (B3), and the free A6 card remains.

Acceptance:

- [ ] The print file is 85.6 x 53.98 mm and deterministic for a run code; its drawn patches, marker and scale line match the detector's layout; all text is inside the safe margin. A run code outside the format is refused. The format cannot stop a code naming a person, and the documents say so.
- [ ] Every patch and the marker's light border fit the card, and nothing overlaps.
- [ ] On synthetic photographs at ten angles, at 560 and 1100 pixels wide, rotated by quarter turns, compressed, and under colour cast, tone change, vignette and noise, every patch is read from inside its own cell; the card's corners and its scale in both directions match the photograph.
- [ ] A mirrored photo, a card cut off by the frame, a card too small, a half-covered patch, glare over a repeated patch or a ramp step, a ramp out of order, a clipped patch, no card, two node cards and an A6 card are each refused. An evenly covered ordinary patch is a stated limit.
- [ ] Lint, type checks and the Python suite pass; independent review has no open finding. Recognising the node card in the pipeline, colour correction, choosing a printer and characterising a run are separate packages.

**docs/spec-v18 — Card editions, colour normalisation and estimate basis (SPEC §17).** Branch `docs/spec-v18`. Specification only. Three points are Justin's 15 November 2026 direction: photo plus soil maps, a physical colour control in the photo, and a card people can order. The rest is the authoring agent's proposal: the node card beside the A6 card in QA, a per-photo normalisation for the estimator only, and no image evidence from photos that are not normalised, pending held-out evidence. No code, schema, permission or activation change.

Acceptance:

- [ ] SPEC §17, its header status and changelog entry agree with each other and with CARD_SPEC.md; no sentence claims measured accuracy. The language guard does not scan these files, so the I5 read is done by hand and recorded in the pull request.
- [ ] The meaning of `calibration_status`, `camera_rgb` records, L1–L7, B3, card-less contribution and every existing gate are unchanged; lint passes; independent review has no open finding.

**WP-CARD-3 — QA recognises both card editions and fits the colour normalisation (SPEC §17.2–17.3).** Branch `wp-card-3-pipeline-correction`. Depends on merged docs/spec-v18. `pipeline/qa.py`, `card/design.py` and `card/validate.py` stay byte-identical, because the photo-privacy configuration binds them. New modules `pipeline/cards.py`, `pipeline/colour_correction.py` and `pipeline/qa_cards.py` find and mask every card and fit the normalisation; `pipeline/qa_worker.py` calls the new entry point and takes `card_detected` from the card finding. `photos.card_color_correction` changes from a patch dictionary to a versioned object, in the existing column; `pipeline/export.py` forbids that key in public rows. The new entry point records QA version `deterministic-v3`, because node-card photos, two A6 cards and an A6 card cut by the frame are judged differently (SPEC §17.2); `QA_MODEL_VERSION` in `pipeline/qa.py` is untouched. No migration, no app change, no production action.

Acceptance:

- [ ] A photo with no card, or with one A6 card, gets the same events, status, `calibration_status`, hash and stored bytes from the new entry point as from `pipeline/qa.py`, and `card_detected` is true exactly when a card is present; only the recorded version differs.
- [ ] A node card is masked from soil QA; a sharp node card beside blurred soil fails sharpness. A card that is refused, too small or cut off by the frame is masked, gives no record and never rejects the photo; two cards (A6 and node, two node, two A6) give no record and both are masked.
- [ ] On synthetic photos under colour cast and tone change, which is the model being fitted, the normalised soil colour is within 2.5 (CIE76) of the true colour for both editions. Outside the model, uneven light is not reliably caught: the tests pin how large the error can be when a 15 to 45 % fall-off is still normalised. A black-and-white card and a card whose colours do not fit (residual above 5.0) are not normalised.
- [ ] The stored photo bytes are unchanged; `card_color_correction` is a forbidden public key; the three bound files are unchanged against main. Lint, type checks and the Python suite pass; independent review has no open finding.

Held follow-ups: a check for uneven light between card and soil; flatness and clipping refusals for the A6 reader; a public-copy package for "down-weighted" and "uncalibrated, even with the reference card"; handling of legacy unversioned `card_color_correction` rows by any future reader.

**WP-COLLECT-5 — Proposed notice choices and pilot bounds for the invited pilot.** Branch `wp-collect-5-pilot-notice-choices`. Documentation only. Justin asked on 14 November 2026 for the open points in `docs/legal/` to be filled in. Each **[DECISION]** point in the five notices now carries a proposed choice, or is marked as an owner input or left open, for the invited, adult, United States-only phone-browser pilot, summarized in [docs/legal/README.md](legal/README.md), and [COLLECTION_READINESS.md](COLLECTION_READINESS.md) records proposed pilot bounds. Every document keeps its "Draft — awaiting product-owner adoption. Not in force." banner. This package adopts nothing, publishes no terms version, selects no processor, publishes no contact address and opens nothing. It changes no code, schema, dependency, licence or activation flag.

Acceptance:

- [ ] No **[DECISION]** marker remains in the five notices; the one point left blank is marked as an owner input. Every notice still says it is a draft and not in force, and says where it describes the later public service and not the pilot.
- [ ] The proposals are labelled as prepared by an agent and not legal advice. The owner-only inputs are named: the contact mailbox, postal address and controlling company; the hosting plan and its retention periods; the Supabase project region; approval and audit of a sign-in e-mail provider; and an impact record for any launch-gate exception.
- [ ] The language check, lint, the processor-list test and the Python suite pass; independent review has no open finding. Adoption, the `TERMS_VERSION` source change, publication of a terms version, account creation, migration and activation remain separate owner steps.

**WP-COLLECT-5B — Record the owner's choice of controller for the invited pilot.** Branch `wp-collect-5b-controller-montana`. Follows WP-COLLECT-5. Documentation only. Asked which company is the controller, Justin answered "Montana" on 14 November 2026. The draft terms, privacy notice and withdrawal procedure now propose the Montana company (working name Viridis North) as the controller for the invited pilot and Montana as the governing law, and record the Supabase region the repository already states. Viridis LLC remains the project steward everywhere else, and in the withdrawal procedure "the steward" is read as the controller for the pilot; no governance, specification, trademark or site text changes. This supersedes the "controlling company" and "Supabase project region" owner inputs listed under WP-COLLECT-5; the registered name and confirmation of the live region remain owner inputs. Nothing is adopted and every banner stays.

Acceptance:

- [ ] The terms, the privacy notice and the legal README agree on the controller and the governing law, each marked as proposed, with the registered company name and the contact still owner inputs.
- [ ] The difference between the named steward and the proposed controller is stated as a point to settle before adoption.
- [ ] The language check, lint, the processor-list test and the Python suite pass; independent review has no open finding.

**WP-STEWARD-1 — Name Viridis North LLC as steward and controller.** Branch `wp-steward-1-viridis-north`. Follows WP-COLLECT-5B. On 25 December 2026 Justin confirmed that Viridis North LLC, his Montana company, is the company GSIP users contract with. Text only: governance, specification, trademarks, licence notices, the site's stewardship lines and the draft legal pack name one company. No data, licence grant, governing law, terms version or activation flag changes. Dated and archived documents and author affiliations keep the earlier name.

Acceptance:

- [ ] Outside archived documents, dated work packages and author affiliations, no file names Viridis LLC.
- [ ] Every legal notice still says it is a draft and not in force.
- [ ] The pull request stays open for at least 14 days, as GOVERNANCE.md requires for a change to that document.

**WP-COLLECT-6 — Standard capture procedure, field kit and acquisition record (SPEC §18).** Branch `wp-collect-6-capture-standard`. Justin asked on 23 November 2026 for outside feedback on capture consistency to become a standard procedure and field kit, in one draft pull request. Adds [capture-protocol.md](capture-protocol.md), [field-kit.md](field-kit.md) and [validation-plan.md](validation-plan.md); the `gsip-capture-acquisition-v1` block in `packages/schema/src/captureAcquisition.ts` and `pipeline/capture_acquisition.py` with a shared fictional corpus; `gsip-library-v2` with one optional member in `pipeline/library.py`; the card gate in `pipeline/phone_optics.py`; an optional checklist and a stub card detector in the capture app; `acquisition` as a forbidden public key in `pipeline/export.py`; and `scripts/list_photo_galleries.py`, which reads album and licence metadata only. `pipeline/qa.py`, `card/design.py` and `card/validate.py` stay byte-identical. No migration, no new dependency, no change to the public protocol text, the hosted worker, the release format or any activation flag. The specification text arrives with the source at the owner's direction, which departs from the usual specification-first order.

Acceptance:

- [ ] C1: the block's only observation kind is `rgb_photo`; unknown fields, wavelengths and soil-property values are refused in both languages; a test reads the three documents and the new app copy for a photo called a spectrum or a claimed soil property.
- [ ] C2: every listed field is required inside the block, with unknown written out; a place is refused without consent and a point is refused always; every observation the app queues carries a valid block; the block is a forbidden public key and nothing sends it.
- [ ] C3: only one detected, identified card is `calibrated`, in both languages; the extractor overrules a template that claims a card; calibrated and uncalibrated records are written to separate files and a mixed list is refused; a record without a block is uncalibrated.
- [ ] C4: the colour record of a generated photograph gives the same pinned digest on every run, for both card editions, and a different image or card gives another.
- [ ] C5: a version-1 library record validates, re-imports idempotently and has the same stored-bytes digest as on `main`; the new member is optional and refused on version-1 and instrument records.
- [ ] Lint, type checks, the JavaScript and Python suites and the builds pass; the three bound files are unchanged against `main`; independent review has no open finding. The draft pull request is not merged, tagged, released or deployed.

Held follow-ups: masking the node card in the offline RGB summary, so that a node-card capture can be `calibrated` there; a pipeline-set proof of the status, so that a hand-written local record cannot declare it; a real card detector in the app, with its dependency review; a server column for the block and sending it; splitting the public release by calibration status; reading a commercial colour card in photo QA; the public-copy change for §5's distance and "down-weighted" wording; running the validation plan; checking the procedure against the three cited papers; an instrument measurement of a print.

**WP-COLLECT-7 — Score the first bench test.** Branch `wp-collect-7-bench-score`. Justin asked on 26 December 2026 to continue building toward the first real card test. Adds `pipeline/bench_test.py` (shot list, photo filing and the scores of [validation-plan.md](validation-plan.md)), `pipeline/judge_card.py` (an independent reader for a commercial 24-patch card) and [FIRST_BENCH_TEST.md](FIRST_BENCH_TEST.md). Offline and owner-run. It changes no photo QA, correction, capture, schema, service, dependency, licence or activation flag, and estimates no soil property.

Acceptance:

- [ ] The tool refuses a folder inside the repository; the two shareable files hold no file name, folder name or digest.
- [ ] Soil colour comes only from one fixed square in the card's plane; if any part leaves the frame there is none.
- [ ] Before and after use the same photos; refused and missing cards are counted; the plan's targets are unchanged and thin data reads "not enough data".
- [ ] The commercial card is optional, is never used in a fit, and no maker's reference values are committed.
- [ ] Tests use drawn photographs only; lint, types, the Python suite and independent review pass.

The independent **WP-SITE-1H** ([issue #80](https://github.com/global-soil-intelligence/gsip/issues/80)) copy repair may correct the contradictory closed-page status and remove an assertion that only a legal review blocks collection. It changes no activation behavior and requires a negative regression proving the page remains closed with no upload controls. Collection readiness is tracked in [COLLECTION_READINESS.md](COLLECTION_READINESS.md).

### Completed (Phase 0 and Phase 1 code)

WP-0 repository bootstrap · WP-1 schema and RLS · WP-2 reference card · WP-3 capture PWA · WP-4 prior-attach worker · WP-4b deterministic ingest QA · WP-5 map site · WP-6 nightly export · public website. All merged on 2026-10-01; acceptance criteria in `docs/archive/v2.2/BUILD_ORDER.md`.

### Phase 1.1 — Launch hardening (before the first real contribution)

**WP-OPS-2: Production migration-history reconciliation**

Before deploying the reviewed stack, reconcile the owner-confirmed legacy timestamp drift and accidental foreign deployment. Preserve application rows, schema, RLS, grants, capture restrictions and anonymous-auth settings. [PRODUCTION_RECONCILIATION.md](PRODUCTION_RECONCILIATION.md) records the effective-schema comparison, thirteen timestamp pairs, a private ledger backup and exact commands. The read-only catalog comparator must reject any difference beyond the documented aliases and platform metadata; tests must reject missing or changed privacy protections. Rehearse metadata alignment and all nine pending migrations in an isolated database, and run `scripts/db-migration-test.sh` before requesting approval. Justin authorizes history repair and the stray function deletion separately; new migrations and deployments each require their own subsequent go. No foreign application migration is imported into GSIP.

Acceptance:

- [ ] Compare production's effective baseline with all seventeen reviewed July migrations, including private functions, Storage policies and grants.
- [ ] Confirm aggregate counts and the absence of foreign tables; preserve recoverable original history privately before any repair.
- [ ] Test strict drift rejection and rehearse history alignment without application changes, then the nine pending migrations on synthetic existing rows.
- [ ] Show the exact project and commands; execute only after Justin's explicit go, with a stop on any failed step or changed evidence.
- [ ] Read back seventeen canonical baseline identities, exactly nine pending migrations, unchanged application counts/privacy controls and removal of only the approved stray function.

**WP-6b: Ingest, QA and release integrity**
Fixes launch blockers 1, 4, 5, 6 and 8 from the 2026-10-10 review.
Scope:

1. **Path binding.** A trigger binds `photos.storage_path` to `{auth_uid}/{submission_id}/{shot_type}/{uuid}.jpg` for every role, using the submission contributor's `auth_uid`. The `incoming-photos` insert policy requires the same full pattern. The QA worker re-derives the expected prefix from database facts and refuses any mismatch before touching Storage.
2. **Finalize and settle.** `submissions.finalized_at`; `finalize_submission(uuid)` for the owner, requiring photo rows for shots A and B, idempotent. `photos.qa_status` (`pass|fail|flagged|error`) written by the QA worker. `settle_submission(uuid)` (service role) implements the SPEC §5 settlement table; the worker settles every finalized, pending submission each run. The capture client finalizes after its last photo insert.
3. **Soil-region QA.** Locate the card from the marker homography and mask it with a margin; require at least 20 % soil (`soil_region` check); compute sharpness, exposure and the perceptual hash on the soil region. Apply EXIF orientation and convert embedded ICC profiles to sRGB before stripping, recording only a colour-space class (`srgb|display_p3|other|none`) in private metadata. Missing GPS accuracy scores as unknown (null) and passes. QA version `deterministic-v2`.
4. **Release integrity.** Export selects `qa_pass` submissions with passing shots A and B and, within them, photos with `qa_status = 'pass'`, re-deriving each photo's owner path. A per-row data failure (a missing photo object, for example) is set aside in a private `export_report.json` and the release continues. A privacy assertion failure, an infrastructure error (Storage or database 5xx, timeouts) or more than 10 % of rows set aside aborts the release. Rows carry per-photo QA checks; location-derived scores and point-level priors are never released (SPEC I7).
5. **k-anonymous publication.** Export assigns each row the finest published cell (r8, then r6, then r4) aggregating at least 3 distinct contributors, or withholds it. Rows carry `h3_cell` and `h3_resolution` instead of `h3_r8`/`h3_r6`. `h3_cells` gains `resolution` and `n_contributors`; `refresh_public_h3_cells` rejects any item with fewer than 3 contributors or a resolution that does not match its index. The map draws all three resolutions, finer above coarser, with popups showing count, resolution and latest date.
6. **Capture gate.** `service_state` (one row; `capture_open` defaults to false; readable by everyone; writable only by the service role). Insert policies on `contribution_grants`, `submissions`, `photos` and `incoming-photos` require it. The capture app renders an "opening soon" state unless built with `VITE_CAPTURE_LIVE=true`, and pauses sync while the database reports capture closed.
7. **Quarantine cleanup** runs hourly on its own schedule (`quarantine-cleanup.yml`, `python -m pipeline.qa_worker --cleanup-only`).
8. **Attribution.** New grants reject attribution names containing control characters, markup characters or URLs; existing rows are not revalidated. Capture warns that a typed name is published with the observation's area and date.
9. **Workflow hygiene.** Every workflow reads `vars.SUPABASE_URL`; uv and Python versions are pinned in every workflow.
10. **Copy.** "Two required photos, one optional" everywhere; the capture app stops promising a history view until WP-APP-1 ships My Soil.
11. **Client function boundary (SPEC §6).** An additive migration makes `capture_is_open()` an invoker function reading only the already-readable gate column and moves the guarded finalization body to `private`. Its unchanged public signature uses a definition-time bound SQL-standard invoker wrapper; caller ACLs and client table, column and private-schema privileges stay unchanged.

Acceptance criteria:

- [ ] pgTAP: a photo row naming another user, another submission, another shot, a non-UUID object or a `..` segment is rejected for both `authenticated` and `service_role`; incoming uploads outside the pattern are rejected.
- [ ] pgTAP: `finalize_submission` refuses non-owners and submissions missing shot A or B, and is idempotent; `settle_submission` produces every row of the settlement table; a failed shot C leaves a passing submission at `qa_pass`.
- [ ] pgTAP: with capture closed, authenticated inserts into grants, submissions, photos and incoming storage fail; with it open they succeed; clients cannot change `service_state`.
- [ ] pgTAP: anonymous and authenticated gate reads need no singleton-column privilege; an absent singleton row returns false. Finalization retains owner, required-shot and idempotence checks through the invoker wrapper; its private dependency is recorded, direct private name resolution is denied, and only authenticated callers can execute the private finalizer. Existing ACLs and service operations remain unchanged.
- [ ] pgTAP: `refresh_public_h3_cells` rejects fewer than 3 contributors and mismatched resolutions.
- [ ] pytest: blurred soil beside a sharp card fails sharpness; sharp soil beside a card passes; a card-only frame fails `soil_region`; different soils photographed with the card at one pose are not near-duplicates; orientation and Display P3 conversion are applied; missing accuracy is unknown and passes.
- [ ] pytest: the QA worker refuses a mismatched storage path before any Storage request.
- [ ] pytest: no exported cell aggregates fewer than 3 distinct contributors; sparse rows roll up to r6, then r4, else are withheld; one missing photo is set aside and the release completes; a metadata finding, a Storage outage or widespread set-asides abort; only `qa_status = 'pass'` photos are exported; no row carries priors or a GPS-derived score.
- [ ] vitest: capture shows the closed state without `VITE_CAPTURE_LIVE`; sync finalizes after the last photo insert; the attribution warning is visible; the map renders cells of all three resolutions.
- [ ] A test fails if any workflow reads `vars.VITE_SUPABASE_URL` or runs `setup-uv` without a pinned version.

**WP-6c: Priors and tiles**
Fixes launch blockers 2 and 3.
Scope:

1. **No-prior is terminal.** The SoilGrids parser accepts null values; a property with a null mean yields no row. A definitive empty answer completes the job and records the source in `prior_jobs.empty_sources`; it never dead-letters.
2. **Cell-centre lookups and cache.** All upstream lookups use the centre of the submission's resolution-9 cell. Static sources (SoilGrids, SSURGO, elevation) are cached in the server-only `prior_cell_cache` keyed by cell and source for 365 days. Precipitation covers the 3 days ending at `captured_at`: the forecast API for captures within 90 days, the archive API before that.
3. **Upstream token buckets, claimed and paid atomically.** `upstream_buckets` holds one bucket per source: SoilGrids one token refilled five times a minute (calls at least 12 s apart, never more than five in 60 s), SSURGO 30 a minute, Open-Meteo 60. `begin_prior_attempt(submission, owner_request, costs)` (service role) claims a job and spends the tokens for its cache misses in one transaction: a request that cannot be claimed, or must wait, claims and spends nothing, and a deferral returns its wait (202 with `Retry-After`). Each upstream call is made once; the job retry is the retry.
4. **Job claims.** `verify_jwt` is pinned on for `prior-attach`. A contributor's request reads the submission through RLS and can start only their own `pending` job with zero attempts; service mode needs the exact service-role key, never a token claim. Only the service role retries `pending` and `dead_letter` jobs, up to 32 attempts; `requeue_stale_prior_jobs()` returns `processing` claims older than 15 minutes to `pending`, or to `dead_letter` once the attempts are spent; `fail_prior_job()` ends a job that can never succeed. The drain waits out `Retry-After` within a 240-second budget and moves failed, unclaimed jobs behind the queue. Orchestration lives in a tested module in `packages/schema`; the Edge Function is a thin adapter.
5. **Tiles.** A versioned palette file in `packages/schema/src/palettes/` holds stops in canonical units plus each SoilGrids scale factor. The builder converts stops to raw units, colours with `gdaldem color-relief -alpha` (nodata transparent), tiles RGBA PNG, stamps each archive with the palette version and writes it under that version's directory, the path the map requests. Map legends render from the same file, and the Pages deploy fails unless every archive for the current palette version exists and carries its stamp. The WMS fallback shows ISRIC's legend graphic. CI installs GDAL.

Acceptance criteria:

- [ ] vitest: an all-null SoilGrids response (urban fixture) parses to zero rows without throwing; a mixed response keeps the non-null properties; lookups use the r9 cell centre, never the input point; precipitation windows end at `captured_at` and use the archive API for old captures.
- [ ] vitest: a cache hit makes no upstream call; a deferred or unclaimable request makes no upstream call and consumes no attempt; empty answers complete the job.
- [ ] pgTAP: claiming and spending are atomic (unclaimable and deferred requests spend no tokens); the SoilGrids bucket never banks a burst and refills every 12 s; contributors cannot restart completed jobs or claim others' jobs; stale `processing` jobs requeue, or end once their attempts are spent.
- [ ] pytest: the drain waits for `Retry-After` within its budget and never touches a `processing` claim.
- [ ] pytest: palette conversion to `gdaldem` stops is exact; a golden-tile test colours a synthetic Int16 raster with nodata to the palette (±2 per channel), with alpha 0 at nodata and correct colours above 255; archives are stamped with the palette version.
- [ ] vitest: every prior layer's legend is generated from the palette file; the deploy gate rejects archives that are missing or carry another palette version.

**WP-6d: Contributor rights and launch paperwork**
Fixes the mechanisms behind launch blocker 7; Justin adopts the complete contributor text before collection (SPEC §11.1). Outside counsel is optional for that project gate.
Scope:

1. **Requests.** `deletion_requests` (kinds `withdraw_contributions` and `delete_account`; owner insert and select; one open request per contributor; an empty withdrawal completes when filed) and append-only, untruncatable `grant_withdrawals` (service role). Filing a request withdraws every grant the contributor holds in the same transaction, so publication stops at once. Nothing a request covers comes back: a grant accepted at or before a request, or any grant once an account deletion is requested, is refused with SQLSTATE `WD001`, as are submissions, photo rows and uploads under a withdrawn grant; a contributor can be created only for an auth user that exists.
2. **Rights worker.** `pipeline/rights_worker.py` (service role, hourly workflow, 20-minute budget, requests with data first) deletes every submission under a withdrawn grant (cascading) and every object in either bucket under the contributor's folder that no remaining submission owns (one database snapshot), and for `delete_account` also withdraws any remaining grant, deletes the auth user through the Admin API and only then pseudonymizes the contributor row and replaces the attribution names on its grants with the default pseudonym (the only change a grant ever undergoes). Idempotent; a failed step returns the request to the queue after a one-hour wait; a failed run opens an issue, and a request older than 25 days fails the run. Every run also deletes canonical photo objects that no photo row owns, and the QA worker undoes a promotion whose photo was withdrawn mid-check.
3. **Export filters.** Withdrawn grants never export, and the export re-reads withdrawals just before publishing, rebuilding once without late ones (or refusing to publish if they keep arriving). Photos publish only under the default pseudonym or an approved attribution (`attribution_reviews`, service role, with a small review CLI); otherwise the row is released without photos until review.
4. **Legal pack drafts** in `docs/legal/`, each marked "Draft — awaiting product-owner adoption": terms, privacy notice with processor list, withdrawal and deletion procedure (including Hugging Face history), classroom and minors policy, sampling and land-access rules.
5. **Capture.** A "Your data" panel to withdraw contributions or delete the account, with typed confirmation and status (account deletion revokes every session); queued observations record their account and are never sent as another or a new account (held for the person to discard or release); `WD001` refusals drop the observation; adding an e-mail upgrades an anonymous account in place; acknowledgement of the sampling rules and the age statement before queueing; terms, privacy and sampling-rules links from `VITE_TERMS_URL`, `VITE_PRIVACY_URL` and `VITE_SAMPLING_RULES_URL` (HTTPS or same-site only), defaulting to the drafts in the repository.
6. **Rights function boundary (SPEC §6).** A later additive migration moves the guarded auth-existence and upload-check bodies to `private` behind unchanged public invoker signatures with definition-time bound SQL-standard bodies. It preserves authenticated and service-role execution, including the upload-helper grant, and adds restrictive false policies to the two service-only rights tables without granting client access.

Acceptance criteria:

- [ ] pgTAP: owners create and read only their own requests, with at most one open; clients cannot write withdrawals or attribution reviews; grants stay immutable and untruncatable; grants accepted before a request, grants during an account deletion, and submissions, photos and uploads under withdrawn grants are refused; a deleted auth user cannot recreate a contributor; the orphan listing never lists a live submission's object.
- [ ] pgTAP: rights wrappers record their private dependencies, refuse missing auth UIDs and preserve deleted-user and withdrawn-grant checks. Anonymous callers cannot execute their private callees, and client private-schema and table privileges remain denied. In a rolled-back synthetic fixture, restrictive false policies defeat temporary permissive policies plus SELECT grants; service-role rights operations still succeed.
- [ ] pytest: the rights worker removes both buckets' objects and the rows, pseudonymizes only after the auth user is gone, is idempotent, and stays within its budget; Storage or Auth failures leave the request retryable.
- [ ] pytest: export excludes withdrawn grants, including withdrawals filed during the export; pending or rejected attributions release rows without photos; default and approved attributions publish photos.
- [ ] vitest: deletion requires confirmation and shows status; an unreadable session is a failure, not "no account"; records are never sent as another account; `WD001` records are dropped; sampling rules must be acknowledged before queueing.
- [ ] A test checks that every external host the code calls appears in the privacy notice's processor list.

**WP-6e: Provenance foundation**
Lands I9–I11 and the I15 holdout flag while production holds little or no real data.
Scope:

1. **Actors.** `actors` (`human|agent|device|lab`); a human actor per contributor (backfilled, then created by trigger; revoked when the contributor has no sign-in); non-human actors require an active human operator; revocation is final and reaches every actor the operator runs. A submission's actor is the contributor's human actor unless a server path names an active actor that human operates. Clients read only their own actor and write none.
2. **Submission provenance.** `actor_id` (server-set), client claims `ingest_path` (`web|app`), `capture_method` (`camera|file|unknown`), `location_source` (`device_gps|manual_pin|unknown`) and `client_version`, and server-only `provenance_tier` (-1 synthetic, 0 unattested, 1 corroborated, 2 attested, 3 lab-verified). Synthetic rows are exactly tier -1 and never become field data again.
3. **Photo evidence.** Before stripping, QA derives private `capture_evidence_private` (EXIF time present and absolute, its difference from the claimed capture time, its age when the terms were accepted, EXIF GPS present, distance to the claimed point — never coordinates or timestamps). The database derives every tier from that evidence; a direct write cannot set one. A photo reaches tier 1 when its absolute EXIF capture time agrees with the claimed capture time and was taken within the hour before the contributor accepted the terms for the observation (five minutes of clock skew allowed), and any EXIF GPS agrees with the claimed point; a submission's tier is the minimum of shots A and B. Tiers 2 and 3 are reserved for attestation and lab pairing.
4. **Grants under I9.** Published `terms_versions` (versions recorded only from existing grants are retired); a grant must cite a published version, its client acceptance time must fall within the last 30 days and not in the future, and the server records `received_at`. A device holds an observation whose acceptance has expired, once the server has shown it was not withdrawn, until its person accepts the current terms again.
5. **Holdout.** `gold_labels.holdout` (server-only); export drops holdout labels and aborts if one remains.
6. **Export.** Rows require tier ≥ 0 and carry `provenance_tier`, `location_source` and `capture_method`; the dataset card documents tiers. The capture client sends its claims.

Acceptance criteria:

- [ ] pgTAP: every contributor has exactly one human actor; a non-human actor without an active human operator is rejected; clients cannot write `provenance_tier`, `actor_id`, `received_at` or `holdout`; tiers follow the evidence whatever is written; synthetic rows are exactly tier -1.
- [ ] pgTAP: grants citing an unpublished terms version or an out-of-window acceptance time are rejected; a withdrawn acceptance is refused as withdrawn (`WD001`) even when it is also out of window.
- [ ] A migration test applies WP-6e to a database holding pre-WP-6e rows and checks the backfill and the account-deletion flow on them.
- [ ] pytest: capture evidence contains only allowlisted fields and no coordinates; hostile metadata yields empty evidence; client claims are never read when tiering.
- [ ] pytest: export refuses rows below tier 0 and aborts on holdout labels; the dataset card lists tiers.
- [ ] vitest: the capture client sends `ingest_path`, `capture_method`, `location_source` and `client_version`; an expired acceptance is held only after the server has not refused it as withdrawn.

### Phase 1.5 — App and agent readers

**WP-SITE-1D: Canonical domain cutover** (product-owner action)
Point `globalsoilintelligence.com` at GitHub Pages, set the Pages custom domain, enforce HTTPS and retire the Squarespace page.
Acceptance: the canonical domain serves the Pages site; `robots.txt` allows crawlers; canonical URLs and the sitemap resolve.

**WP-SITE-1E: Prior-tile host policy**
Scope: record the product owner's conditional approval for same-origin repository GitHub Pages
prior tiles in the privacy notice and a deployment plan. Tiles remain palette-version release
assets outside git and enter the Pages artifact only at deploy time. This package documents the
host; it does not build or publish archives, change workflows or authorize deployment.

Acceptance criteria:

- [ ] The privacy notice identifies GitHub Pages as the map tile host and discloses browser
      requests; its draft/owner-adoption status remains unchanged; SPEC §11.1 removes outside-counsel sign-off as a collection prerequisite.
- [ ] The plan requires SoilGrids-only values, palette and checksum evidence, a tile target of
      700 MB or less, a whole site well below 1 GB, and verified Pages 206 range responses.
- [ ] WMS remains the fallback until every condition passes; release publication and Pages
      deployment remain gated by Justin's explicit go.
- [ ] The privacy disclosure test fails without the host entry; processor and language checks and
      documentation formatting pass. No dependency or licence changes.

**WP-SITE-1F: Open soil spectral library website and announcement**
Scope: communicate SPEC §16’s existing library mission across the five public site pages,
search/social metadata and `llms.txt`; refresh the social preview; link the private local node
and synthetic demo guide; update the repository description and draft a project announcement.
This is a copy and release-preparation package, not an architecture amendment or deployment go.

Acceptance criteria:

- [ ] Smartphones are described as image/context/sample-link capture tools; ordinary RGB remains
      uncalibrated and distinct from measured spectra. Same-sample instrument/lab evidence and
      independent evaluation precede model claims; biological claims require assays.
- [ ] Public capture and hosted library uploads stay closed. New releases remain structured-only
      until photo screening is deployed and its calibration approved; individual spectra remain
      private pending fingerprinting/privacy review. No global measured coverage is claimed.
- [ ] Builders can find the entire public software stack, component entry points, private local
      node tools and explicitly synthetic demo. Private nodes protect records, not proprietary
      software. MIT, documentation CC BY 4.0, ODbL 1.0, CC BY-SA 4.0, withdrawal limits and
      public-only agent access stay explicit. Hosted-service approval adds no software restriction.
- [ ] Regression tests fail on the old copy; prerendering, hydration, accessibility, responsive
      layout, lint, types, unit tests, build and asset budgets pass, with independent review.
- [ ] The GitHub description is verified, a LinkedIn draft is prepared, and the closed Pages
      artifact is reviewable. Justin retains merge and Pages deployment approval; no production,
      DNS, account, dependency, licence or activation change is included.

**WP-SITE-1G: Package the map worker and verify the built map**
Scope: repair the existing MapLibre/Vite build so its worker and shared imports are emitted,
served from the same origin, and configured before map construction. This implements the
existing SPEC §8 map architecture; it changes no data, service, licence or capture authority.

Acceptance criteria:

- [ ] Vite bundles the pinned MapLibre worker and its dependencies; worker configuration
      precedes every map construction. Full upstream licence notices ship with the artifact.
      Root and repository-subpath deployments both work.
- [ ] A browser regression fails on the old built artifact, loads the real worker as JavaScript,
      rejects worker/page errors and proves worker-backed processing of synthetic public cells.
      It uses no live backend, real contributor records or external tile service.
- [ ] The loopback test server serves the built map at both layouts without widening capture's
      synthetic-fixture route or permitting path traversal; its boundary tests stay effective.
- [ ] Lint, types, unit/browser tests, the build and the unchanged 5 MiB whole-map budget pass;
      the closed Pages artifact, independent review and exact-head CI are recorded. No new
      dependency, CSP relaxation, merge or production deployment is included. Justin retains
      merge and Pages approval; capture and library uploads stay closed.

**WP-SITE-1I: Steward links and stewardship line**
Scope: the public site footer links two sibling open projects (VergeCommon and Dendritic
Forest Management) and the steward's own page, and states who stewards GSIP. This is a copy
and navigation package. It changes no data, service, licence, dependency, capture authority or
activation flag.

Acceptance criteria:

- [ ] Every prerendered page's footer carries exactly those three links under "From the
      steward" and the sentence "GSIP is stewarded by Viridis North LLC."
- [ ] No GSIP page states a price or links directly to a checkout, pricing or access-request
      page. The three links are plain https addresses with no query string; the site requests
      none of them, and no tracker or analytics is added. The steward's page is a company page
      that links onward to its own paid services; that is recorded for the product owner.
- [ ] A regression test fails on the old footer; lint, the language check, types, unit tests,
      the build, the site budget and independent review pass. Justin retains merge and Pages
      approval; capture and library uploads stay closed.

**WP-SITE-1J: Home page fits the screen** ([issue #103](https://github.com/global-soil-intelligence/gsip/issues/103))
Scope: the public home page scrolled sideways in two width ranges because the hero's tilted decorative
ring has a box wider than the ring: on phones up to about 500 px wide (17 px at 320 px, 11 px at 390 px)
and, in the two-column layout, from 921 to about 1170 px (6 px at 1024 px). This is a presentation
package. It changes the ring's inset in those two ranges. It changes no copy, data, service, licence,
dependency, capture authority or activation flag. Widths below 320 px are out of
scope.

Acceptance criteria:

- [ ] From 320 px wide upward, none of the five prerendered information pages is wider than the screen.
      A browser regression test at 320, 360, 390, 412, 480, 921, 1024 and 1100 px fails on the old style.
- [ ] The ring stays visible and the three hero cards and their shadows are not clipped: no card rule
      and no overflow rule changes.
- [ ] Lint, the language check, types, unit tests, the build, the site budget and independent review
      pass. Justin retains merge and Pages approval; capture and library uploads stay closed.

**WP-SITE-1K: The map explains itself**
Scope: the public map page went blank in a browser without WebGL2, because MapLibre's constructor
threw and React unmounted the page. While the ISRIC fallback is in use, the page also labelled ISRIC's
key in g/kg and pH although it prints stored values (carbon in dg/kg, pH times ten), let that tall key
cover the introduction, and invited contributions while capture is closed. This is a presentation
package. It changes no data, tile source, service, licence, dependency, capture authority or
activation flag.

Acceptance criteria:

- [ ] Without WebGL2 the page keeps its heading and navigation and says why there is no map.
- [ ] The note beside ISRIC's key gives its real units, derived from the palette's `soilgrids.scale`.
- [ ] At phone sizes from 360x640 and laptop windows from 1024x600 the two panels do not overlap, with the key folded or
      open, and the zoom buttons stay reachable.
- [ ] With capture closed, the header link reads "Public capture closed" and opens the launch status.
- [ ] Regression tests fail on the old page; lint, the language check, types, unit tests, the build, the
      map budget, browser tests and independent review pass. Capture and library uploads stay closed.

**WP-SITE-1L: Say what GSIP adds**
Scope: the home page promised to "build the world's open soil spectral library", which describes the
existing Open Soil Spectral Library. The headline, introduction, home metadata, footer line, `llms.txt`
summary and README now say what GSIP adds, linking phone photos to measured evidence, and name that
library. This is a copy package. SPEC §16's library scope is unchanged, and so are data, services,
licences, dependencies, capture authority and activation flags. The social preview image is unchanged.

Acceptance criteria:

- [ ] The home page names and links the Open Soil Spectral Library, says GSIP is independent of it and
      claims no partnership or endorsement.
- [ ] Photos are never called spectra; the in-development and closed statements stay.
- [ ] A regression test fails on the old copy; lint, the language check, types, unit tests, prerendering,
      the build, the site budget, browser tests and independent review pass.

**WP-AGENT-1: Agent-readable GSIP**
Scope:

1. **`gsip-public` Edge Function** (`verify_jwt = false`) using only the publishable key, so the anonymous role's grants bound every read (I12). REST: `GET /v1/protocol`, `GET /v1/cells/{h3}`, `GET /v1/cells?within={h3}&limit=`, `GET /v1/releases/latest`, `GET /v1/openapi.json`. Cells finer than resolution 8 are refused: GSIP publishes nothing finer, so a finer question only reveals more about where the asker is. MCP over Streamable HTTP at `POST /mcp` (stateless JSON responses) with tools `get_protocol`, `get_cell`, `list_cells` and `get_release`. Every response carries license, attribution and citation fields; free text appears only in fields marked untrusted. Best-effort per-client rate limit with a per-instance ceiling, and cache headers. Request logic lives in `packages/schema/src/agent/`.
2. **Releases.** `dataset_releases` (public read, service-role insert), written by export after each successful push.
3. **Site.** Prerender every page at build time and hydrate in the browser; static Dataset and Organization JSON-LD; `llms.txt` at the site root; `docs/AGENTS.md` for agent builders.

Acceptance criteria:

- [ ] vitest: REST handlers validate H3 input, return only public fields with license and citation, and answer unknown cells with "no published observations" without distinguishing withheld from empty.
- [ ] vitest: MCP `initialize` negotiates a supported protocol version; `tools/list` returns four tools with JSON Schemas; `tools/call` returns structured and text content; malformed requests return JSON-RPC errors; notifications return 202.
- [ ] vitest: people-written text appears only inside untrusted fields.
- [ ] pgTAP: the anonymous role can read `dataset_releases` and `h3_cells` and nothing private; a test fails if the function source references the service role.
- [ ] Build check: every built site page contains its headline and JSON-LD without JavaScript, and `llms.txt` is published at the root.

**WP-APP-1: GSIP phone app**
Scope:

1. **Capacitor** in `apps/capture-pwa` (`appId com.globalsoilintelligence.app`, web directory `dist`) with the core, camera and geolocation plugins. The geolocation plugin is included on iOS only: on Android it compiles in Google's closed Play services location SDK (guardrail 6), so the Android app uses the web view's location API, which asks for the same permissions.
2. **Platform layer** (`src/platform/`): native or web camera (normalized to the queue's JPEG photo shape), geolocation (accuracy and source), an attestation-provider interface (`none` until a server verifier exists), and the `app` ingest-path claim.
3. **My Soil**: the signed-in contributor's submissions with date, status, shots and public cell, read through RLS; never coordinates.
4. **Builds.** `app-build.yml` generates the iOS and Android projects from the Capacitor config, applies permission strings with a checked-in script, and builds an unsigned Android debug APK and an iOS simulator build as artifacts. Signing and store upload are out of scope.
5. **`docs/APP_STORE.md`**: permissions text, privacy labels, the in-app deletion path (WP-6d), no in-app purchase for physical goods, review notes.

Acceptance criteria:

- [ ] vitest: the platform layer selects native implementations on native platforms and web ones otherwise; native camera output becomes a JPEG queue photo; geolocation maps accuracy and source.
- [ ] vitest: My Soil lists only the signed-in contributor's submissions and renders no coordinates.
- [ ] `app-build.yml` produces the Android debug APK and the iOS simulator build.
- [ ] The app requests only camera and when-in-use location permissions, each with a purpose string.

### Merged v4.0 specification follow-ups — separate implementation PRs

The following packages follow approved SPEC §15, merged in #38; their source status and remaining gates are recorded below. Owner-approved policy decisions are recorded there. Capture and production anonymous sign-in remain closed. The specification PR carries no code, dependencies or migrations. Follow-up branches stack after WP-APP-1 until the existing stack merges, with this specification amendment as the first change for the new architecture. Already-authorized WP-APP-2A CI/Android backup preparation may be built and reviewed against this proposal after its specification commit; its merge follows specification approval. APP-2B notification source is merged in [#63](https://github.com/global-soil-intelligence/gsip/pull/63), and screening implementation has the stronger explicit approval-and-merge gate below. Justin retains final review and merge authority; the documented owner exception permits an explicitly authorized agent to execute ordered merges after green CI, without submitting an approving review.

**WP-APP-2A: Account-free app build readiness and private backup exclusions**

Branch: `wp-app-2a-build-readiness`. Scope: validated CI build numbers and one marketing-version source; source/toolchain/lockfile/artifact receipts and honest reproducibility comparisons; Android exclusion of private queue, photo and session stores from cloud backup, with direct device transfer allowed only under tested cloud/transfer separation; otherwise exclude both. Update the app-store checklist to distinguish Android artifact evidence from iOS readiness. No signing, store accounts, keystores, deep-link account setup or store submission.

Acceptance criteria:

- [ ] Tests reject invalid/out-of-range build numbers and verify that both generated platform configurations use the declared marketing/build versions; CI reads the values back from the built APK and simulator app.
- [ ] CI records input versions/digests and artifact hashes. A repeated build with the same inputs records either byte equality or explicit normalized-content differences; do not call an ordinary successful build reproducible.
- [ ] Tests cover legacy Android backup rules, current cloud-backup/device-transfer rules and effective manifest wiring. The compiled app excludes WebView private storage and draft photos from cloud backup; a synthetic device backup/transfer check is required before claiming device protection.
- [ ] Android 12+ direct device transfer may preserve private queue/session storage only if cloud and transfer rules are cleanly separated and synthetic checks prove the cloud channel excludes all private stores. Legacy Android or unproven separation excludes both. A fresh install/cloud restore starts a new anonymous account; verified direct transfer may preserve it.
- [ ] iOS backup protection is marked **blocked/unverified** until a separately specified reliable method passes synthetic real-device backup/restore checks. A no-cloud filesystem directory does not exclude existing IndexedDB/localStorage. Any storage migration requires its own architecture review and regression tests; any new native-language code requires Justin's exception first.
- [ ] Existing permission and Android `check-dependencies` checks pass unchanged in strength; no new dependency/service or signing secret is needed.

**WP-APP-2B: Local sync reminders in version 1 (source merged; device gates remain)**

Branch: `wp-app-2b-local-notifications`. Depends on approved SPEC §15 and WP-APP-2A. Version 1 schedules opt-in on-device sync reminders only, using `@capacitor/local-notifications`, with no push service or location calculation. Nearby suggestions are deferred until Most Wanted and land-access eligibility inputs exist; their later implementation needs its own reviewed scope under SPEC §9. Notifications contain no private payload and do not invite contribution with capture closed. [The proposed plugin audit](PHOTO_PRIVACY_SCREENING.md#notification-candidate) must be refreshed for the pinned version in the implementation PR.

Acceptance criteria:

- [ ] Behavior tests cover opt-in, denial, unsupported/web fallback, queue-empty/no-repeat behavior, cancellation after sync/deletion/withdrawal/sign-out, capture-closed behavior and notification actions through existing access checks.
- [ ] Tests prove version 1 never computes, schedules or exposes nearby targets and adds no location request, coordinate upload, background geolocation or land-access/minor targeting. The deferred follow-up must establish Most Wanted and land-access eligibility before any nearby suggestion.
- [ ] Generic notification text and opaque identifiers contain no location, photo, contributor name, token or private queue metadata; copy does not equate a withheld public cell with an unobserved cell.
- [ ] Inexact scheduling works without `SCHEDULE_EXACT_ALARM` or `USE_EXACT_ALARM`; compiled-permission tests cover removal of plugin defaults and only needed notification/boot/wake additions.
- [ ] Android `check-dependencies` still rejects proprietary SDKs. List the chosen plugin's code license, release/maintenance signal, compressed/unpacked size and measured APK impact; inspect transitive dependencies rather than assume the plugin name proves compliance.
- [ ] Android/iOS synthetic device evidence covers permission prompts/denial, scheduled reminder delivery and cancellation. Unsupported behavior is documented honestly; no claim of App Store guideline 4.2 acceptance follows from an artifact build.

**APP-2C sequence: iOS private-storage feasibility, migration and device proof**

Architecture first: `docs/spec-v11`, SPEC §15.10 and [IOS_PRIVATE_STORAGE.md](IOS_PRIVATE_STORAGE.md). Existing TypeScript/Python-only, no-new-service/licence and no-production rules remain. No backend is selected. C2 remains held until an exact mechanism is independently reviewed and approved; custom native code requires Justin's explicit native-language exception before implementation. The existing filesystem API's directory name cannot satisfy a proof gate.

**WP-APP-2C1: Source inventory and storage capability feasibility**

Branch: `wp-app-2c1-storage-feasibility`. The v11 prerequisite is approved and merged in #68. [The source-only audit and offline checker](IOS_STORAGE_FEASIBILITY.md) bind a complete inventory and record blocked feasibility without selecting a backend. Scope: exact resolved source/API evidence, classified complete persistence inventory, generic capability/failure results and a concrete next mechanism proposal; negative evidence is a valid blocked result. No application migration, native implementation, real app-data read, signing/account or device action.

- [x] Bind actual npm/native versions, source digests, licences/maintenance/size and relevant API semantics. Generated resolution is not a repository-native lock. Existing readback/error/transaction gaps remain explicit; no positive capability is inferred from a method name or promise.
- [x] Inventory all six queue/draft/library/generation/reminder stores, session/last UID/compatible SDK keys, WebKit/native cookies/caches/preferences, camera/picker and proposed staging/journal remnants. Classify sensitive vs generic state and known vs unverified coverage.
- [x] Source/synthetic policy tests reject missing exclusion-before-write/readback/error propagation, unsafe replacement/transactions, implicit web fallback and false device proof. Record no-backend-selected/blocked results; choose no new language or dependency without its own required review.

**WP-APP-2C2: Private-store migration — held pending concrete mechanism**

Branch: `wp-app-2c2-private-storage`. Depends on C1 review, approved exact backend/transaction/lifecycle design and any needed native-language exception. No implementation against the current unproved filesystem API.

- [ ] Tests prove excluded containment before all private writes, error propagation/readback and effective coverage after save/replacement/restart. No iOS fallback to IndexedDB/localStorage or web plugin; web/Android behavior and backup rules remain unchanged.
- [ ] Actual backend conformance/fault tests preserve acknowledged writes, combined six-store clears, generation/owner/revision/reminder fences, stale callbacks and single-writer or proven multi-context guarantees. Define process-kill and power-loss scopes separately.
- [ ] Migration tests cover verified copy before deletion, exact binary round trips, quota/corruption/partial commit, interruption at every step, idempotent recovery and incomplete legacy purge. Downgrade/restore cannot silently re-enable discarded/withdrawn state; check current ownership/server rights fences first. No guessed live WebKit internal-file rewrite.
- [ ] Review SDK cookie/cache/preferences and camera/picker/temp/journal coverage; preserve generic bounded diagnostics, I7/I12 and current permission/closed-SDK checks. No real data or secret values in any fixture, log or artifact.

**Proposed v12 APP-2C2 decomposition — all implementation held**

The umbrella APP-2C2 criteria above remain unchanged and unchecked. SPEC §15.11 and [the concrete design](IOS_NATIVE_STORAGE_DESIGN.md) propose the following separate PRs in order. This records a candidate for review, not backend adoption. Justin's explicit architecture/native-language exception, exact file scope and passcode/recovery decisions are prerequisites to code; no exception is inferred from a design merge. C2 remains held until its full mechanism acceptance, and C3 remains a separate physical-device gate.

**WP-APP-2C2A: Native primitives and bounded host prototype — held**

Branch: `wp-app-2c2a-native-primitives`. Synthetic records only; enter after the exact scope/owner prerequisites above, not by assuming a Swift exception. No application migration or real device/account/signing action.

- [ ] Bind actual native/platform inputs, licences/maintenance/size and fixed operation/limit contract. Fault tests prove excluded containment before SQLite open/recovery, actual DELETE/EXTRA settings, all journal/temp placement, serialized receipts and acknowledgment ordering. Separate process-kill from power-loss limits.
- [ ] Prove clean/pending/unknown anchor state handling, no automatic reset/fallback, passcode/lifecycle holds and bounded main-frame host/bridge/prompt enforcement including dynamic class-name routes. Stop for another review if public seams cannot enforce it; no upstream fork or weakened checks.

**Exact v13 native-scope review — implementation still held**

SPEC §15.12 and [the finite scope](IOS_NATIVE_SCOPE.md) propose exactly 21 future Swift files, three new Python/CI support files and nine finite generated-edit targets in a disposable synthetic harness. The core package has no new external dependency; host linking must reuse fresh existing Capacitor/Cordova selection. Passcode and preserve-quarantine/no-automatic-reset policy are approved by Justin with #70; the native-language/file/effect exception and prototype go are not. No scope preparation implements or checks off A/B/C/C3. Existing ordinary app/configuration/workflow/permission/lockfile behavior remains unchanged.

- [ ] Justin explicitly approves the exact reviewed native/support/import/API-effect/generated-patch manifest and synthetic APP-2C2A implementation go. Any extra file/capability/wiring need stops for amended scope; no implicit exception or current private-data/Keychain/device access.
- [ ] The authorized prototype records exact native inputs, finite generation/test membership and actual ordinary compile/link/bundle exclusion evidence, with unsupported simulator/passcode/public-seam states held. No DEBUG-only, mock, source or simulator result is promoted to physical backup/backend/store or production readiness.

**WP-APP-2C2B: TypeScript private-store integration — held after A**

Branch: `wp-app-2c2b-storage-integration`. Depends on independently reviewed/green A and approved exact typed facade, async SDK adapter, capacity/paging and callback lifecycle. No legacy migration.

- [ ] Preserve every current six-store operation, exact bytes and atomic clears, owner/generation/revision/auth/lease/reminder fences, staging/receipt replay bounds and lost replies. Quota never evicts/truncates; late callbacks and unknown storage errors cannot create replacement accounts.
- [ ] Prove bounded native paging/stream access, offline same-install restart, fresh hosted rights checks and separate OS notification cleanup; review all private temporary/native surfaces. Web/Android and permission/closed-SDK behavior remain unchanged.

**WP-APP-2C2C: Legacy migration and recovery — held after B**

Branch: `wp-app-2c2c-legacy-recovery`. Depends on independently reviewed/green B and a separately approved exact legacy-export/purge/reset protocol; no ordinary old-app bootstrap or guessed WebKit file editing.

- [ ] Frozen isolated exporter copies all six stores/session/compatible SDK keys with bounded binary/schema/account checks, verified durable copy before deletion, and kill/quota/corruption/lost-reply tests at every transition. No native bridge await inside an IndexedDB transaction.
- [ ] Unknown restore/downgrade, partial purge or anchor mismatch stays quarantined. Supported app-owned cleanup callbacks/readback do not establish physical erasure; preserve bytes until an explicitly approved recovery/reset decision. Bind residual limitations and the subsequent C3 device protocol without executing it.

**WP-APP-2C3: Synthetic physical-device backup and recovery evidence — owner inputs required**

Branch: `wp-app-2c3-backup-evidence`. Depends on reviewed C2 build, exact private experiment protocol and Justin's device/account/signing inputs. This scope grants no automatic device or account action.

- [ ] With synthetic canaries only, verify offline restart durability and actual cloud backup/restore on supported physical iOS versions, including updates, writes/replacements during backup, crashes and incomplete cleanup. Inspect only the app's private synthetic scope; report counts/outcomes, never unrelated personal files or credentials.
- [ ] Verify tested restore contains no private queue/photos/library context/session/last UID/fenced intent; a fresh restore starts a new anonymous account and loses unsynced work. Test the inaccessible old-account privacy-contact route. Older provider backups remain outside retraction control. Computer backup and direct transfer need explicit separate scopes.
- [ ] Report exact build/native inputs, OS/device class, transport, store generations and residual limitations. Simulator/native artifact success does not close this gate. APP-2B device notifications, legal/store, production/capture and photo-publication/calibration gates remain separate.

**WP-6f: Every-photo publication privacy screen — source merged; deployment and calibration gated**

Branch: `wp-6f-photo-privacy-screening`. Justin's chosen policy is server-side open-detector screening of every photo, with individual flagged photos withheld for private human CLI review and no automatic blur. Start with face and scene-text screening. Until WP-6f is deployed and Justin approves calibration evidence, releases contain structured data only under the SPEC §11 photo-publication gate; passing existing QA or individual review cannot bypass it. After that gate, eligible observation data and other cleared photos proceed normally. **The specification approval and merge prerequisite was satisfied in #38.** WP-6fA/B/C source is merged in [#53](https://github.com/global-soil-intelligence/gsip/pull/53), [#54](https://github.com/global-soil-intelligence/gsip/pull/54) and [#55](https://github.com/global-soil-intelligence/gsip/pull/55); unresolved weight licenses, uncalibrated category coverage and separate production authorization remain gates. See SPEC §15.4 and [the detector comparison](PHOTO_PRIVACY_SCREENING.md).

Acceptance requirements for source and separately gated deployment:

- [ ] Migration/pgTAP tests give every existing/new photo a pending private publication state, reject client clearance, bind clearance to content/version evidence and preserve RLS strength. QA settlement remains independent of privacy withholding.
- [ ] Worker tests cover every sanitized/oriented A/B/C photo. Face screening covers the entire frame. Scene-text may exclude only the detected GSIP reference-card quadrilateral plus a bounded margin from the existing marker homography; screen the entire remainder of the frame. With no reliably localized card, screen the entire frame. Tests cover text immediately outside the margin, rotation/partial cards and failed localization; no soil-region mask or other context exclusion is used. Retries are bounded/idempotent; detector errors, unsupported input and ambiguous detections withhold only that photo.
- [ ] Export/release/training tests reject pending/review/error/withheld photo bytes, shards, thumbnails and URLs; eligible structured data and other cleared photos survive a privacy flag, including an empty-photo observation. Existing QA, finalized A/B, grant, withdrawal, provenance, holdout and k-anonymity checks still apply.
- [ ] Private CLI tests reject unauthorized review, preserve audit decisions, suppress private payloads from logs and prevent withdrawn content from reappearing. Only explicit human clearance can overturn a flagged result; no automatic blur exists.
- [ ] Every code/runtime dependency and exact model artifact has verified separate licenses, source/payload digest, maintenance signal and size. An MIT wrapper cannot imply an MIT weight license; unresolved artifacts cannot be deployed.
- [ ] Before photo publication, WP-6f is deployed and Justin approves calibration evidence from private synthetic/staged evaluation: per-category sample counts, misses/false positives and uncertainty, high-recall thresholds and unsupported cases. Start with face and scene-text screening; add a dedicated plate detector only if staged evaluation exposes a material gap and its exact artifact has verified code and weight licenses. No claimed GSIP recall is borrowed from an upstream benchmark; an ineligible unselected plate candidate does not become a mandatory dependency.
- [ ] Contributor-facing copy explains individual photo withholding, private review and residual privacy limits, subject to product-owner adoption. Any immutable older release is identified honestly; no retroactive erasure claim.
- [ ] No raw images, precise points, OCR strings or private screening metadata enter public fixtures/reports, CI logs or agent surfaces; I7/I11/I12 tests cover the new path.

**WP-6f implementation details (merged v8 architecture, SPEC §15.5–15.9):** `docs/spec-v8` → `wp-6fa-private-photo-privacy` → `wp-6fb-photo-privacy-worker` → `wp-6fc-photo-export-enforcement`, separate independently reviewed PRs with green CI. The architecture is merged in [#52](https://github.com/global-soil-intelligence/gsip/pull/52), and the three source packages are merged in #53–#55 after their specification/predecessor prerequisites. Owner-authorized code merges supply no production migration, dispatch, model approval, operator credential or photo-publication permission.

| Package    | Deliverable                                                | Acceptance refinements                                                                                                                                                                                                                                                                                                                                                                                                     |
| ---------- | ---------------------------------------------------------- | -------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| **WP-6fA** | Additive private SQL state, worker/review/export authority | Every existing/new photo starts pending; private restrictive RLS/direct table deny; immutable content/policy/audit bindings; default-closed owner-admin publication gate; SQL-standard service-only invoker wrappers; exact bounded RPC shapes; contributor-first rights cleanup and honest old-worker completion. No detector selection or remote worker dispatch.                                                        |
| **WP-6fB** | Detector adapter, bounded worker and private operator CLI  | Exact configured model/configuration digests; actual sanitized-byte digest registration before current-lease screening; whole-frame face and bounded homography card exception for scene text; five-attempt/300-second lease bound; generic logs; personally authenticated review with server-derived live operator identity. No auto-blur, public review interface or calibration approval.                               |
| **WP-6fC** | Structured-only compatibility and photo export enforcement | Old/missing schema or closed/unapproved gate loads no media and emits empty photo lists. Current clear source/policy required; exact staged bytes hashed and freshly service-authorized immediately before artifact promotion and any separately authorized publication. Changed bytes/versions/manual review/rights remove photos; eligible structured rows survive. No publication dispatch or new training eligibility. |

Additional acceptance for the three implementation PRs:

- [ ] A schema/RPC manifest fixes the exact service-only entry-point grants. `anon`/ordinary `authenticated` cannot call capabilities, worker, receipt, review or export authorization or clear via direct writes; no private schema exposure or public screening field is added. Existing client-RPC allowlists and capture fixtures remain exact.
- [ ] Existing-data migration tests preserve public rows, QA/settlement, source paths, capture gates, rights-worker signatures and existing RLS, while every legacy/new photo begins pending with no fabricated digest. Content/version changes invalidate detector/manual clearance; permanent human withholding remains binding to the photo UUID across content/policy generations and human retries, with no reversal API. Stale lease, lost response, unknown revision, conflicting receipt UUID and policy revision regressions fail closed.
- [ ] Real concurrent tests cover claim/registration/completion/review/authorization versus withdrawal in both orders, consistent contributor-first locking and claim `SKIP LOCKED` order, stale content/policy races, tombstones, and completion refusal for every residual private content/job/screen/review row. No long SQL lock is held across image processing or network publication.
- [ ] Runtime/detector evidence separately records every exact code/weight license, source digest, maintenance and payload/runtime size. Benchmark candidates and upstream performance remain unapproved; owner-admin policy/calibration approval records require the exact immutable manifests and separate owner go.
- [ ] Personal operator token is exactly 64 lowercase hexadecimal characters from 32 cryptographically random bytes, env/secret-store-only, hashes to a live private allowlist mapping and server-derived opaque reviewer. Only Justin's owner-admin provisioning may create/revoke/reassign operators after a separate production go. Service keys cannot provision/reassign operators, approve calibration/policies or open publication through an RPC/private CRUD grant. Revoked token, missing/deleted user, wrong operator, stale content/version and client-call tests refuse review; audit append-only and erasure tests pass.
- [ ] Private synthetic/staged evaluation covers every A/B/C shot, tiny/occluded faces, varied skin tones, full frame including card, text/plate/numerals immediately outside the bounded mask, rotation/partial cards and failed/ambiguous localization. Bound private exclusion-mask dimensions/count/SHA256/margin evidence to the exact screen receipt; no face/text boxes/OCR/crops enter it. Missing coverage or detector/decode errors cannot produce clear. Human false-positive review cannot clear an unsupported/missing screen, permanently withheld photo or open the gate.
- [ ] Export tests prove no download against an old schema or closed gate; no pending/review/error/withheld bytes, shards, thumbnails or URLs; metadata/path failure handling; actual staged-byte SHA256 comparison including changed bytes from a second sanitizing JPEG encoding; late content/policy/review/withdrawal mutations before promotion/publication; same-date/previous artifact reuse after gate closure; and intact eligible structured rows with no photos. Preserve publish-ready canonical bytes exactly. A cached receipt, pixel equivalence, old artifact or manual decision never substitutes for fresh authorization.
- [ ] Logs, fixtures, review transport logs/errors and CI artifacts contain no real images, raw uploads, OCR strings, precise points, arbitrary incoming values or operator tokens. The personal token is allowed only in the private authenticated RPC request body over protected transport, never a URL or transport log. I7/I11/I12 and existing field-training/publication gates remain enforced. Local passes establish code behavior only; calibration, production migration/worker deployment, operator provisioning and gate opening are separately evidenced owner actions.

Remaining **WP-APP-2 store-release scope** stays gated: Apple/Google accounts, signing, store listings and deep links require Justin's accounts and decisions. No account, certificate or keystore is created by WP-APP-2A/2B.

### Phase 1.5a — Follow-ups independent of production deployment

**WP-DOC-1: Merged source status and remaining readiness gates**

Scope: update only `README.md`, `docs/SPEC.md` and this build order with verified merged-source/specification status and PR links. This factual documentation package adds no architecture, runtime behavior, dependency or future implementation promise. Acceptance: every completion claim is bound to a merged PR present on `main`; existing documentation link, language and formatting checks pass; all existing acceptance boxes, invariants and deployment/calibration/operator/model/photo/capture/real-peer/scientific/device gates remain intact. Source and CI verification never supplies external-readiness evidence.

**WP-DOC-2: Open-source front door after v18**

Branch `wp-doc-2-open-source-readiness`. Scope: `README.md`, `.github/ISSUE_TEMPLATE/config.yml` and this entry. The README names both reference cards, states where the science stands with links to merged pull requests, and lists four help-wanted issues (#114 to #117). The issue-template chooser gains private security reporting and the contributing guide. Documentation only: no runtime behaviour, dependency, architecture or gate changes, and no claim of accuracy or of open capture.

Acceptance:

- [ ] Every completion claim added by this package links to a merged pull request, and every stated gap to an open issue or a SPEC section; nothing claims measured accuracy, calibration, an estimator, an orderable card or open capture.
- [ ] `pnpm lint` and `tests/test_coding_guidance.py`, `tests/test_spec_v4.py` and `tests/test_collection_build.py` pass. The language guard does not scan the README, so that read is done by hand. Independent review has no open finding.

**WP-DOC-3: First tagged pre-release and Discussions**

Branch: `wp-doc-3-first-release`. Scope: `README.md`, `CITATION.cff`, `CHANGELOG.md`, `.github/ISSUE_TEMPLATE/config.yml` and this entry. Justin approved on 16 November 2026 turning on GitHub Discussions, turning off the empty Wiki and cutting a first tagged release. This package records software version 0.1.0 in the citation file, adds a changelog that says what the snapshot is and is not, and links Discussions. The tag `v0.1.0` is created on the merge commit, the same day, as a GitHub pre-release. Documentation only. It is a software snapshot: no data or photo release, no Zenodo record, no opening of capture and no accuracy claim. No deployment follows beyond the routine Pages rebuild that every merge to main requests; the tag triggers only the secret scan.

Acceptance:

- [ ] `CITATION.cff` parses and carries version 0.1.0 and the release date; the README and changelog describe a pre-release source snapshot and claim no launch, estimator, calibration, validation, store release or hosted service. The language guard does not scan these files, so that read is done by hand.
- [ ] `pnpm lint` and `tests/test_coding_guidance.py`, `tests/test_spec_v4.py` and `tests/test_collection_build.py` pass. At pull-request time `git ls-remote --tags origin v0.1.0` is empty; after merge the tag points at the merge commit, the GitHub release is marked pre-release, and its only assets are the automatic source archives.

**WP-AGENT-0: Coding-agent guidance**
Scope: add root `AGENTS.md` for repository contributors, linking the public-reader guide at
`docs/AGENTS.md`; collect the invariant, reviewed-stack, privacy, verification and per-step
production-authorization rules. This is documentation of existing authority, not an architecture
change or deployment permission.

Acceptance criteria:

- [ ] The root guide distinguishes coding agents from public API consumers and links every
      read-first governing document.
- [ ] A documentation usability test proves the local links and documented repository check
      commands resolve; it fails without the guide.
- [ ] Formatting and language checks pass; no dependency, licence, workflow or production change.

**WP-3b: Cross-tab queue sync**
Scope:

1. Coordinate the existing queue drain with the origin's exclusive Web Lock `gsip-sync`, requested with `ifAvailable: true`. A context that cannot acquire it returns immediately without reading or changing the queue.
2. Hold the lock until the complete drain settles, including queue writes and failures. Browsers without Web Locks keep the current drain behavior; existing per-screen trigger coalescing and retry scheduling continue.
3. Preserve account binding, withdrawn-record removal, queue-generation checks, terms reconfirmation, backoff and dead-letter handling. No data, credential, capture-gate or dependency changes.

Acceptance criteria:

- [ ] vitest: overlapping tabs sharing a queue send each record only once with Web Locks; an unavailable lock causes no queue reads, writes or sends.
- [ ] vitest: a queue exception releases the lock so a later drain can acquire it; browsers without Web Locks retain the existing behavior.
- [ ] Existing queue, ownership, terms, rights and startup-sync tests pass.

### Phase 1.5b and Phase 2+ (specified after launch review)

WP-AGENT-2 delegated capture for assistants (scoped tokens, consent screen, path-bound upload URLs) · WP-APP-2 store release of the phone app (deep-link e-mail sign-in, icons, signing and store listings; `docs/APP_STORE.md`) · WP-7 QA gate model (slots into the WP-4b/6b interface) · WP-8 estimator v0 · WP-9 nightly retrain and model cards · WP-10 estimate API · WP-11 gold-label bulk ingestion and gold kits · WP-12 fused correction and Most Wanted layers with information-gain credit · WP-13 SoilGrids file sampler replacing the REST dependency · WP-14 silver-label protocols · WP-AGENT-3 verifier task API with I13 consensus · WP-AGENT-4 evaluation service (I15) · WP-DATA-1 Parquet photo shards, Croissant metadata and PROV provenance · WP-OPS-1 event-driven worker queue.

### Library-first implementation sequence (SPEC §16)

The spectral library is the primary asset. The existing capture, QA, rights and provenance infrastructure remains the collection foundation; priors and the map are downstream context. Do not train an estimator on unpaired imagery and imply measured spectra or biological ground truth.

| Package       | Deliverable                                                       | Acceptance and dependencies                                                                                                                                                                                                                                                                                                                                                                                                   |
| ------------- | ----------------------------------------------------------------- | ----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| **WP-LIB-1**  | Private sample/measurement contract and runnable local node store | Strict versioned validation; RGB distinct from reflectance; dimensions/units/calibration/source hashes; immutable idempotent imports; conflicting UUID rejection; private filesystem; sample-wide tombstones; generic logs; synthetic tests. No credentials, network or public release.                                                                                                                                       |
| **WP-LIB-2**  | Smartphone-photo optical extraction                               | Sanitization, orientation and sRGB conversion reuse; detected card excluded with margin; mean/dispersion/pixel count/source hash; no card is explicit unknown and all outputs uncalibrated; reject insufficient soil region; synthetic fixtures prove masking and deterministic output. Depends on LIB-1. Offline staged utility only while WP-6f remains gated.                                                              |
| **WP-LIB-3**  | Paired dataset and reconstruction baseline                        | Same-sample RGB↔instrument pairing, aligned wavelength grids; sample-level disjoint partitions; rights/QA/holdout propagation; field vs synthetic separation; deterministic baseline and reproducibility receipts; honest development errors only. No public predictions, publication or hosted retraining. Depends on LIB-1/2; meaningful field evaluation awaits paired data.                                               |
| **WP-LIB-4A** | Shared caller contract and instrument parser                      | `gsip-library-intake-v1` strict envelope and bounded declaration JSON; UUID/context/band/unit validation; reject local rights/QA/holdout fields, unknown/duplicate fields and unsupported files. Shared synthetic TS/Python conformance corpus. No network, app activation or schema change. Depends on LIB-1/2/3 and reviewed v6 specification.                                                                              |
| **WP-LIB-4B** | Additive private hosted intake                                    | Service-owned private tables, caller-bound invoker RPC, independent closed gate, immutable idempotence/digests, owner/grant/actor checks, quota, withdrawal/tombstones and monotonic sample holdout. Existing-data/role/race tests; unchanged rights-worker RPC signatures. Receipts are stored private declarations only; original source and physical pairing stay unverified. Depends on LIB-4A.                           |
| **WP-LIB-4C** | Compatible phone sample form and queue                            | Optional sample depth/condition and strict JSON attachment; restart-safe draft IDs; staged/lost-response retry, legacy queues, original-account binding, discard/withdraw clearing, native backup coverage and false-by-default build flag. Capability absence holds safely without changing the legacy capture read or creating an account. Synthetic end-to-end unverified receipt and deletion test. Depends on LIB-4A/4B. |
| **WP-LIB-5A** | Strict private exchange event contract                            | Approved v9 contract; bounded typed declare/retire envelopes, exact-byte retries/conflicts and synthetic conformance. No authority, network, secret, real export or scientific verification.                                                                                                                                                                                                                                  |
| **WP-LIB-5B** | Local private ledger and rights simulator                         | Recipient-scoped aliases, private filesystem, priority bounded cleanup, durable refusals and honest acknowledgments under fake authority/transport. Synthetic-only; no real peer exchange. Depends on merged 5A and reviewed/green/merged v10 local accounting clarification.                                                                                                                                                 |
| **WP-LIB-5C** | Scoped peer authority and transport (held)                        | Separate owner-approved private-sharing, peer, credential/cleanup and cross-contributor decisions first; fresh original rights, additive role/migration/race tests and synthetic end-to-end evidence. No default private/public rollout or training.                                                                                                                                                                          |
| **WP-LIB-6**  | Scientific reference adapters and evaluation                      | Lab/biological assay vocabulary, licensed instrument adapters, paired field pilot, sealed spatial/device holdout, uncertainty calibration and model card. Device spectral hardware is optional; no closed SDK without approval. Requires real verified reference data and expert review.                                                                                                                                      |
| **WP-LIB-7**  | Eligible library releases and map integration                     | Fingerprinting/linkage privacy evaluation, k-anonymity, consent/withdrawal checks, photo gate, licenses, dataset card and approved release pipeline; map advertises measurement basis and uncertainty. No individual spectral release by default.                                                                                                                                                                             |

New dependencies: none for LIB-1/2/3 or the proposed LIB-4A/4B/4C path; use the existing locked TypeScript validation stack, Pydantic, NumPy/OpenCV and Pillow plus standard libraries/Postgres. Instrument/model/detector dependencies in later packages require license (including weights), maintenance and payload-size audits before adoption. The linear baseline is research plumbing; it does not supersede WP-8's estimator/evaluation gates. WP-11's gold-label ingestion and WP-DATA-1 join the library contract rather than a competing identity system.

The v5 foundation sequence is `docs/spec-v5` → WP-LIB-1 → WP-LIB-2 → WP-LIB-3. The next sequence is `docs/spec-v6` → `wp-lib-4a-intake-contract` → `docs/spec-v7` (additive rights integration and durable refusal identities) → `wp-lib-4b-private-intake` → `wp-lib-4c-phone-intake`, as separate PRs in that order. Implementation can be prepared after the specification commit, with no merge before its prerequisite and independent review/green CI. Execute only owner-authorized merges; this order supplies no deployment, worker dispatch, capture opening or release authority. LIB-5B additionally awaits the reviewed v10 local clarification; LIB-5C/6/7 still need their separate scientific/privacy specifications and prerequisites.

**WP-LIB-4A acceptance (SPEC §16.5):**

- [ ] Strict envelope/declaration parser accepts only the specified IDs, version, context and optional instrument payload; all local verified-state, label, URL, timestamp and arbitrary-file fields are refused.
- [ ] Reject duplicate/unknown keys, invalid UUIDs, non-finite values, malformed/misaligned/non-increasing bands, unsupported units and input above 2,000,000 UTF-8 bytes before full parsing.
- [ ] Shared valid/invalid synthetic corpus proves TS parser and Python instrument-validator agreement; ordinary local `gsip-library-v1` files are not silently promoted into hosted requests.
- [ ] No dependencies, network, private data, app activation or database changes; no weakening of LIB-1/2/3's field-training/photo gates.

**WP-LIB-4B acceptance (SPEC §16.6–16.7):**

- [ ] Fresh additive migration creates RLS-protected, service-owned private tables, durable tombstones and an independent default-closed gate; no exposed private schema or direct client table privilege.
- [ ] `library_intake_capabilities()` returns exactly `{version: 'gsip-library-intake-v1', available: boolean}`; `record_library_intake(p_request jsonb)` and `my_library_intake_receipt(p_intake_id uuid)` return only the specified safe receipt. Public wrappers are invoker with definition-time bound private dispatch and narrowly granted execution.
- [ ] pgTAP covers anon, owner, another contributor and service roles; server structural/bound/quota validation; live auth/actor/grant/submission/photo ownership; forbidden authority fields; absent/closed gates; identical retry and conflicting UUID/context/source requests.
- [ ] Instrument source/calibration and physical-pair verification stay pending; no positive verification API, field RGB extraction, labels/adapters, new generic Storage, public release or training path.
- [ ] Rights tests prove shared-lock serialization against intake/withdrawal, immediate invalidation, tombstones before payload erasure, no revival, monotonic sample holdout and no owner-visible seal/label/evidence leakage.
- [ ] Existing-data migration tests preserve legacy rows, grants and function signatures, keep capture/auth/gates closed, create no acceptance backfill and prove an older rights worker cannot complete a request while library payload remains.
- [ ] Existing worker/export/public-reader suites stay green; library fields never reach agent APIs, export, map aggregates or ordinary model preparation.

**WP-LIB-4C acceptance (SPEC §16.8):**

- [ ] Optional form accepts explicit depth/condition and one strict JSON instrument declaration; private IDs/metadata/bytes survive draft restart and queue upgrade without inventing library records for legacy observations.
- [ ] Tests prove exact retries after partial upload or lost response, capability absence/unsupported service as a non-consuming hold, terminal conflict handling, withdrawal rejection and no premature queue removal.
- [ ] Account-switch tests prove immutable namespace/owner binding, new namespace for new-account captures and no silent reassignment through bulk held-record release.
- [ ] Queue/draft clear and withdrawal/account deletion erase new private bytes, with generation/cross-tab race tests and compiled native backup assertions.
- [ ] `VITE_LIBRARY_INTAKE_LIVE=false` default preserves existing UI and sends no new RPC; capability probing does not change the legacy gate query or trigger anonymous sign-in. Actual intake also requires compatible capabilities, server library gate and existing capture gates.
- [ ] Synthetic end-to-end capture → queued sample → owner-private unverified receipt → exact retry → withdrawal/deletion succeeds; the test artifact stays local, and the actual app/Pages artifact is rebuilt with both build flags false.

**Approved local LIB-5 sequence (v9 and merged v10 §16.12 clarification):** merged `docs/spec-v9` → `wp-lib-5a-exchange-contract` ([#58](https://github.com/global-soil-intelligence/gsip/pull/58)) → `wp-lib-5b-private-exchange-ledger` ([#64](https://github.com/global-soil-intelligence/gsip/pull/64)), with the reviewed/green/merged `docs/spec-v10` ([#60](https://github.com/global-soil-intelligence/gsip/pull/60)) prerequisite satisfied before LIB-5B. Justin approved the local v9 architecture on 2026-10-13. v10 resolves only the four local simulator ambiguities; it changes neither LIB-5A's approved contract nor the unresolved real-sharing policies and transport in LIB-5C. Each package is a separate PR with independent adversarial review and green CI. `wp-lib-5c-scoped-peer-transport` remains blocked until the new source-sharing/privacy, peer-admission, credential/cleanup and same-material policy decisions are resolved. Preparing synthetic local code never permits real exchange, peer enrollment, production migration, deployment, public release or field training. Existing public readers remain anonymous/read-only and no service-role key or contributor session reaches an agent interface.

**WP-LIB-5A: Strict private exchange event contract**

Branch: `wp-lib-5a-exchange-contract`. Depends on the approved v9 amendment and existing LIB-1/4 contracts. Implement only the exact `gsip-node-exchange-v1` parser, exact-byte integrity/idempotency convention and synthetic TS/Python conformance corpus. No network, secret, listener, schema migration, real record export or scientific verification. Keep phone/library namespace distinct from an enrolled federation peer.

- [ ] Strict byte-only UTF-8 parsing proves 2,000,000-byte and 12-container limits before unsafe allocation; rejects BOM, malformed UTF-8, unpaired surrogates and fractional/exponent/negative-zero integer spellings; unknown/duplicate fields, non-finite values, wrong types/UUIDs, unsafe sequence numbers and unsupported versions are refused generically.
- [ ] Both event variants accept only SPEC §16.10 fields; context and camera/instrument payloads retain LIB-1's units/bounds and RGB-versus-spectrum distinction. Raw files, images, precise/time/device-serial/person/path/URL/credential fields and caller authority/labels are rejected.
- [ ] Exact retries retain identical transmitted bytes and digest. Same event identity with different bytes conflicts; no unproved cross-language canonical-number/signature claim.
- [ ] Stream tuple and immutable event/sequence-slot ownership are explicit; the committed digest head advances only through verified contiguous predecessors. Out-of-order retirement restricts immediately without inventing chain progress; unrecoverable gaps remain held.
- [ ] Synthetic tests fail without rejection, including malformed/deep/oversized input, fake rights/provenance, conflicting event/measurement identity, stable identical retries, immutable sample/scientific binding, monotonic synthetic restriction and incorrect previous digest. Parser success remains an unverified declaration, never a credential, permission or physical-pair receipt.
- [ ] No dependency or license change; no change to capture, photo publication, public APIs, local field baseline or production configuration.

**WP-LIB-5B: Local private exchange ledger and rights simulator**

Branch: `wp-lib-5b-private-exchange-ledger`. Depends on merged LIB-5A and independently reviewed/green/merged v10 §16.12. Implement one deterministic synthetic-only draft/outbox/receiver simulator per operator-designated private root with fake authority and transport; do not add a real sender, downloader, peer listener, automatic contributor-directory scan or field-data export. A locally stored record's verified-state declarations and LIB-5A supplied-fact helpers cannot be treated as source authority. The synthetic-only source is merged in [#64](https://github.com/global-soil-intelligence/gsip/pull/64); source/CI verification supplies no real-sharing, scientific or production readiness.

- [ ] Operator-designated private storage enforces the configured allowed root, directory/file permissions, regular single-link payloads, no-follow reads, atomic writes and locks. Tests reject symlink/traversal/special/multi-link paths and conflicting IDs. Shared/cloud folders are prohibited by operator policy; no claim of exhaustive provider detection.
- [ ] Recipient/scope-specific handles are allocated once and remain tied to the same original simulated lineage. Repeated copies never increase independent sample/contributor counts; only within-owner known aliases group, and unverified physical pairing remains held.
- [ ] Tests prove synthetic/restricted/withdrawn inheritance across every known alias, no unsealing or identity revival, gap/disconnection holds, exact retries, conflict stop and late declaration refusal after a retirement received first.
- [ ] Minimal immutable tombstones precede erasure of draft/context/measurement/preparation payload. Acknowledgment requires absence of covered simulated payload. Unknown/lost acknowledgment stays pending; receipts do not claim immediate distributed deletion.
- [ ] Daily admission proves independent source/outbox and recipient 100-per-original-fake-human/UTC-day views across scopes, persisted first durable charge including recipient quarantine, free exact retries across restart/midnight, charged distinct repeated-measurement events, no charge on refused admission and no refund after accepted-event erasure. Twenty-event batches, five-attempt backoff and priority cleanup remain bounded; cleanup ignores spent contribution allowances. No network/upstream calls; logs contain only counts and generic classes.
- [ ] SPEC §16.12 aggregate scope/declaration/gap/slot/refusal/cleanup capacities and the existing 200,000,000 queued-byte cap apply across all managed state in the single root before writes. A separate 200,000,000 retained-managed-payload-byte cap counts every source/recipient event copy, scientific/context payload, draft and synthetic preparation until verified absence; claim/dequeue/receipt never frees remaining file bytes. Separate roots confer no shared authority/global-quota claim.
- [ ] One complete authoritative metadata image is at most 32,000,000 encoded bytes; at most current plus one replacement image coexist, with one staged payload blob at most 2,000,000 bytes per transaction. Recover/refuse unfinished work before more staging, keep all files under private/no-follow/single-link/atomic/locking rules, and refuse generically without eviction at metadata saturation. Boundaries, simultaneous reservations and interrupted writes/erasure are tested; no unbounded metadata history/staging accumulates.
- [ ] Before declaration admission, every enrolled scope reserves permanent fence state and a generic pending-erasure marker plus their metadata budget in its existing at-most-100 scope record, separate from alias-refusal/cleanup capacities. Tests exhaust alias, slot and cleanup storage: fence activation allocates no new such record, no partial payload or tombstone eviction occurs, all scope declarations/use remain held, and completion stays pending until exact covered absence is verified. No normal retry/dequeue reopens the fence.
- [ ] Retired declaration bytes and derived scientific/context files are erased; private integrity digests are separate from minimal refusal identities and supply no anonymity or remote-erasure claim. Real digest/lineage retention remains a LIB-5C owner/legal/privacy hold.
- [ ] Existing LIB-1/2/3 and hosted/phone tests remain intact; no real-source authorization, dependency, public release, physical verification, training, worker dispatch or production change.

**WP-LIB-6A: Colour benchmark on open laboratory spectra**
Scope: a reproducible offline benchmark of how well soil colour, simulated from openly licensed laboratory
spectra, predicts laboratory values, plus a reviewed list of open projects to build on. It serves WP-LIB-6's
evaluation goal without field data. It is not an estimator and approves none (SPEC §17.1 K1). It changes no
contributor data, schema, service, dependency, licence, capture authority or activation flag, and copies no
third-party data into the repository.

Acceptance criteria:

- [ ] Colours are described as simulated and never as photographs; the report says it is not an estimator.
- [ ] Only rows whose sample and scan are both CC-BY are admitted; refused rows are counted.
- [ ] Samples from one place never appear on both sides of a split.
- [ ] The report holds aggregate scores with a baseline and interval coverage, and no location, sample
      identity, prediction or model. Scores for mineral soil are reported apart from organic soil.
- [ ] Tests use invented spectra only; lint, types, the Python suite and independent review pass.

**WP-LIB-6B: Side-by-side comparison, tested on real phone photos**
Scope: Justin directed on 26 December 2026 that the test must suit a farmer with one phone and no printer, and
that the engine be built and tested on data GSIP finds itself. Adds `pipeline/compare_soils.py`,
`ml/phone_pair_benchmark.py` and [SIDE_BY_SIDE_BENCHMARK.md](SIDE_BY_SIDE_BENCHMARK.md). Offline research
code: K1 still binds, and no app, API, map, schema, service, dependency or activation flag changes.

Acceptance criteria:

- [ ] The engine returns a comparison or declines; it never returns an amount, and every answer carries the caveat.
- [ ] It refuses unless both soils are declared dry, and refuses small, blown-out or black regions.
- [ ] The cut-off is fixed before scoring and pinned by a test; nothing is fitted to the photos scored.
- [ ] The benchmark checks every photo's published hash, stops on a missing or unreadable photo, and writes
      totals only. No third-party photo or laboratory value enters the repository.
- [ ] The write-up says pairs are two photos, not one, and states what is untested.
- [ ] Tests use invented images only; lint, types, the Python suite and independent review pass.

**WP-SITE-1M: Compare two soils on the phone**
Branch: `wp-site-1m-compare`. Depends on SPEC §19. A page at `/compare/` where a person takes or picks one photo, puts a
circle on each soil and reads the comparison. Changes no table, permission, dependency, capture gate or activation flag.

Acceptance criteria:

- [ ] S1–S6 of SPEC §19 hold, each with the check named there.
- [ ] It works with one phone and nothing else, by touch, mouse and keyboard, and at 320 px wide.
- [ ] The page reads without JavaScript, passes the accessibility checks and stays inside the site budget.
- [ ] Lint, types, unit and end-to-end tests and independent review pass. Deployment waits for Justin's go.

**WP-SITE-1N: Share picture matches the headline**
Branch: `wp-site-1n-share-image`. The picture shown when someone shares the site still read "An open soil spectral
library." It now carries the headline chosen in WP-SITE-1L. Same background, headline set in Source Serif 4 (OFL-1.1, not bundled), 1200 by 630, and a new name so that caches fetch it again.

Acceptance criteria:

- [ ] Every page names the new picture, and its alt text says what the picture says.
- [ ] Lint, tests, build, site budget and independent review pass. Deployment waits for Justin's go.

**WP-LIB-5C: Scoped peer authority and transport — owner-policy hold**

Branch: `wp-lib-5c-scoped-peer-transport`. Depends on LIB-5A/5B, original-source/physical-reference verification in LIB-6 where claimed, approved legal/private-sharing purpose, peer admission, exact credential/cleanup lifecycle and the SPEC §16.13 choices. Its architecture detail and real-source implementation require a subsequent reviewed amendment after those choices; do not fill the gaps with an invented token or trust scheme.

- [ ] Record Justin/counsel's recipient-specific consent/purpose/retention/privacy decision, peer registry authority, exact credential/cleanup mechanism and policy for different contributors claiming the same material. No existing public-photo grant is silently repurposed.
- [ ] Fresh authority derives original grant/terms/licenses/contributor/source relationships and restrictions; scoped live human-of-record credentials can neither reach another owner/recipient nor assign QA, provenance, labels, holdout or publication permission. Generic unavailable receipts reveal no hidden evaluation membership.
- [ ] Source and receiver recheck current rights before admission/use; expired/missing/disconnected authority holds data. Deleting or revoking a contributor never restores their old session/token to deliver cleanup; separately scoped steward cleanup is authenticated and bounded.
- [ ] Additive SQL role/existing-data tests and real two-connection races prove contributor-first rights serialization, both operation orders, partial source locks, tombstones, unknown late records, recipient isolation and honest unchanged older-worker completion. No RLS weakening or captured acceptance backfill.
- [ ] Synthetic end-to-end enrollment/scope/transfer/retry/withdrawal/revocation/acknowledgment passes against fake/local adapters before a separately authorized real pilot. Count declarations, verified physical pairs, pending erasure and measured scientific evidence separately.
- [ ] No automatic training, map/model ingestion or spectral/photo publication. LIB-7's fingerprinting/privacy approval and WP-6f's deployment/calibration remain independent. Every new dependency/service/key location needs its existing audit/owner gate; all production commands wait for a separate exact-target go.

**LIB-5 assumptions and unresolved choices:** this proposal treats private peer sharing as a new unapproved purpose; known lineage identity as weaker than verified physical pairing; recipient handles as weaker than anonymity; and size/quota/retry values as provisional. Recommended rollout is owner-enrolled peers and explicit recipient opt-in, with same-owner aliases only and real sharing held until consent/privacy/credential decisions are approved. Released-data-only tools may remain public anonymous consumers; they are not evidence that private federation exists. Code and data licenses remain unchanged, no new default service/dependency is selected, and no program collects real samples or trains/publishes automatically.

**WP-SEC-4: December minor and patch updates**

Branch: `wp-ops-4-dependency-refresh`. Replaces Dependabot #134 and #135 except the Capacitor packages, which wait
for their own native review. Scope: the `package.json` files, both lockfiles, the Edge Functions' zod pin, two type
casts in `pipeline/node_exchange.py`, `.github/dependabot.yml`, the two bindings in `docs/ios-native-scope.json` and
their note, [DEPENDENCY_REMEDIATION.md](DEPENDENCY_REMEDIATION.md) and this entry. No new direct dependency,
override, age exemption or production action.

Acceptance:

- [ ] No Capacitor or native pin changes; a frozen install passes the release-age check.
- [ ] The apps and the Edge Functions resolve the same zod; the type casts change no behaviour.
- [ ] Dependabot proposes Capacitor version and security updates apart from the rest, so one cannot block the other.
- [ ] Every CI job passes, including both native builds.

**WP-SEC-3: Third dependency security remediation**

Branch: `wp-sec-3-dependency-remediation`. Scope: the three app `package.json` files, `pnpm-lock.yaml`, `pnpm-workspace.yaml`, `pyproject.toml`, `uv.lock`, `tests/test_dependency_pins.py`, [DEPENDENCY_REMEDIATION.md](DEPENDENCY_REMEDIATION.md), the `pnpm-lock.yaml` and `apps/capture-pwa/package.json` bindings in `docs/ios-native-scope.json` with their note in `docs/IOS_NATIVE_SCOPE.md`, and this entry. Moves vite, cross-spawn, tar, terser, semver, parse5, pypdf and filelock to patched releases. Replaces Dependabot #130, #127 and #126. One override is added: Capacitor CLI resolves tar 8. No release-age exemption, no application source change, no production action. Glob, minimatch and pillow advisories without a compatible fix stay open with reasons recorded.

Acceptance:

- [ ] The npm lockfile changes only the listed packages and what they bring; a frozen install passes the supply-chain check with no new exclusion.
- [ ] A test fails if the apps' vite pins differ or if a patched package falls back below its fixed version.
- [ ] Lint, type checks, all tests, the build and both size budgets pass; native CI builds both platforms with tar 8 unpacking the Capacitor templates.
- [ ] The remediation note lists licence, release date and reason for each update, and each advisory left open with why; dependency-alert state is read back after merge.

**WP-APP-2B-CAMERA: Review the iOS camera library 2.0.2 selection**

Branch: `wp-app-2b-camera-2-0-2`. Scope: the `ion-ios-camera` entry in `scripts/app_notification_audit.py`, its review note in [APP_NOTIFICATION_NATIVE_AUDIT.md](APP_NOTIFICATION_NATIVE_AUDIT.md), that script's binding in `docs/ios-native-scope.json` with its note in `docs/IOS_NATIVE_SCOPE.md`, and this entry. No audit rule, application source, permission or production change. Justin approved the review and update on 2026-12-26.

Acceptance:

- [ ] The full 2.0.0 to 2.0.2 source difference is reviewed against what the app calls, and the result is recorded.
- [ ] Version, revision, manifest, licence, archive and source-tree values are exact; the audit still refuses any other selection.
- [ ] The iOS job passes, including the audit, the parent build and the comparison.

**WP-SEC-2: Second dependency security remediation**

Branch: `wp-sec-2-dependency-remediation`. Scope: `packages/schema/package.json`, the root `package.json`, `pnpm-lock.yaml`, `supabase/functions/deno.json`, `supabase/functions/deno.lock`, `tests/test_dependency_pins.py`, [DEPENDENCY_REMEDIATION.md](DEPENDENCY_REMEDIATION.md), the `pnpm-lock.yaml` binding in `docs/ios-native-scope.json` with its note in `docs/IOS_NATIVE_SCOPE.md`, and this entry. Moves zod to 4.6.6 in both places that resolve it (pnpm and the Edge Functions' Deno import map), serialize-javascript to 7.1.4 in the lockfile, and vitest to 4.1.12. Replaces Dependabot #110 and #105. No new dependency, no override, no age exemption, no application source change, no production action. Three build-tooling advisories (minimatch, glob, deepmerge) stay open with reasons recorded.

Acceptance:

- [ ] The npm lockfile changes only zod, serialize-javascript and the vitest release set; a frozen install passes the supply-chain check with no new exclusion.
- [ ] `deno.json` and `deno.lock` pin zod 4.6.6 with the registry integrity; `deno check` passes in CI; a test fails if the Deno pin and the schema package's zod version, or their integrity hashes, differ.
- [ ] Lint, type checks, all JavaScript tests, the build and both size budgets pass; native CI builds both platforms.
- [ ] The remediation note lists licence, release date and reason for each update, and each advisory left open with why; dependency-alert state is read back after merge.

**WP-SEC-1: Existing dependency security remediation**

Branch: `wp-sec-1-dependency-remediation`. Update the four confirmed vulnerable resolutions (source-map-js, xcode's UUID dependency, fsspec and multidict) to the smallest compatible patched versions. Keep frozen installation, package release-age policy, native dependency/permission checks and full-history secret scanning unchanged. Record exact advisory, license, maintenance/release signal and artifact size for each updated package. No new runtime capability, production change or new service.

- [ ] Frozen lockfiles install and resolve only patched versions of the four affected packages; explain any additional solver change.
- [ ] CommonJS Xcode tooling still generates project IDs with the scoped UUID upgrade; UUID boundary regression and the existing Python/web/native suites pass.
- [ ] Read back the repository's dependency-alert status after merge; do not call unavailable evidence zero findings.

## 5. Review gates (checked on every PR)

1. Acceptance criteria demonstrably met (CI evidence or reproducible commands, not claims).
2. Guardrails §2: automatic rejection on violation.
3. Invariant and guardrail impact honestly declared. I5 (language), I7 (privacy in rows, Storage, image bytes, logs and external calls) and I12 (agent surfaces) are checked on every PR regardless of declaration.
4. Tests test behavior (reviewers may run mutation spot-checks).
5. No scope creep: work outside the WP goes to a separate PR.
6. Each new dependency justified in the PR (license, maintenance, size).
7. Licensing boundaries explicit: ODbL 1.0 data, CC BY-SA 4.0 photos, MIT code. Complete contributor notices require Justin's adoption; the applicable collection/public-launch gates in SPEC §11 and §11.1 remain required.

## 6. Environment variables (`.env.example`)

```
SUPABASE_URL=                    # project URL (GitHub variable: vars.SUPABASE_URL)
SUPABASE_PUBLISHABLE_KEY=        # public client key for server-side tools
SUPABASE_SERVICE_ROLE_KEY=       # server-only: workers and export; never in clients or agent interfaces
VITE_SUPABASE_URL=               # browser build of SUPABASE_URL
VITE_SUPABASE_PUBLISHABLE_KEY=   # browser-safe publishable key
VITE_CAPTURE_LIVE=false          # "true" opens capture in the site and the capture app
VITE_TERMS_URL=                  # published contribution terms (WP-6d)
VITE_PRIVACY_URL=                # published privacy notice (WP-6d)
VITE_SAMPLING_RULES_URL=         # published sampling and land-access rules (WP-6d)
VITE_PRIOR_TILES_BASE=           # PMTiles archive base URL; empty uses the ISRIC WMS fallback
VITE_DATASET_URL=                # published Hugging Face dataset URL
HF_TOKEN=                        # dataset push (CI secret)
HF_DATASET_REPO=                 # e.g. global-soil-intelligence/gsip-observations
OPEN_METEO_BASE=https://api.open-meteo.com
OPEN_METEO_ARCHIVE_BASE=https://archive-api.open-meteo.com
SOILGRIDS_BASE=https://rest.isric.org
VITE_GSIP_PUBLIC_API=            # deployed gsip-public URL for the site and llms.txt; empty until it answers
GSIP_PUBLIC_BASE_URL=            # gsip-public function secret: its public URL (default SUPABASE_URL/functions/v1/gsip-public)
GSIP_PUBLIC_RATE_LIMIT_PER_MINUTE=60   # gsip-public best-effort per-client limit
GSIP_PUBLIC_INSTANCE_LIMIT_PER_MINUTE=1200   # gsip-public ceiling per function instance across clients
```

## 7. Sequencing

`docs/spec-v3` → WP-6b → WP-6c → WP-6d → WP-6e → WP-AGENT-1 → WP-APP-1, as stacked pull requests merged in that order. WP-SITE-1D can happen at any time. The launch gates of SPEC §11 are checked after WP-6e merges; the product owner then sets `service_state.capture_open`. The read-only parts of WP-AGENT-1 may deploy before launch because they touch no contributor data. WP-3b is an independent queue follow-up stacked on WP-APP-1 until the reviewed stack merges.

Historical v4.0 review/merge sequence (#38 and WP-APP-2A have merged; remaining implementation and calibration gates still apply): WP-APP-1 → `docs/spec-v4` (Justin approval/merge) → WP-APP-2A → WP-APP-2B. Owner-authorized account-free WP-APP-2A preparation can start after the specification commit exists, while its PR remains stacked and awaits the merge sequence. WP-6f may be a separate branch after the approved specification, with no dependency on notifications, but stays blocked until that specification approval and its model/license/calibration gates. Retarget successors after Justin merges; merge main forward to resolve conflicts, never rebase or force-push the reviewed stack. §11 launch and production-command gates remain independent of this sequence.

## 8. Changelog

- **v20.0 (2026-12-26):** registers WP-SITE-1M (side-by-side comparison page; SPEC §19). Every production gate is unchanged.
- **v19.0 proposed (2026-11-23):** registers WP-COLLECT-6 (standard capture procedure, field kit, acquisition record; SPEC §18). Adds unchecked criteria only; every existing acceptance state and production gate remains.

- **v18.0 proposed (2026-11-15):** registers docs/spec-v18 and WP-CARD-3 (both card editions in QA, per-photo colour normalisation). Adds unchecked criteria only; every existing acceptance state and production gate remains.

- **v13.0 proposed (2026-10-14):** records accepted passcode/recovery policy and exact synthetic native-scope review before A. Adds two unchecked admission criteria; all 138 prior acceptance states and production/device/implementation gates remain.

- **v12.0 proposed (2026-10-14):** registers conditional APP-2C2A native prototype, APP-2C2B TypeScript integration and APP-2C2C legacy recovery. Keeps every existing acceptance state and adds only held criteria; native-language, passcode/recovery, device and production decisions remain separate.

- **v11.0 proposed (2026-10-14):** schedules APP-2C1 exact-source feasibility, held APP-2C2 storage/migration and owner-input APP-2C3 physical backup evidence. Preserves current implementation and every existing acceptance box; no backend, native-language exception, new dependency or deployment permission is selected.

- **v10.0 (2026-10-13; clarification merged in [#60](https://github.com/global-soil-intelligence/gsip/pull/60)):** records only the four LIB-5B local accounting, reserved-fence, daily-admission and single-root clarifications in SPEC §16.12. Adds the reviewed/green/merged clarification as a 5B code prerequisite while keeping LIB-5A independent, all existing queued/capacity limits and all real-sharing/scientific/production gates. The specification amendment itself claims no implementation, new dependency or test evidence.

- **v9.0 (2026-10-13):** owner-approved local architecture splits LIB-5 into a strict local event contract, synthetic private ledger/rights simulator and separately held peer authority/transport. Flags unapproved private-sharing purpose, credential/cleanup and same-material policy; preserves anonymous readers and all scientific/privacy/production gates.

- **v8.0 proposed (2026-10-12):** defines separately reviewed WP-6fA private SQL authority, WP-6fB bounded detector/worker/personal-operator CLI and WP-6fC exact-byte export enforcement. Records default-closed owner-admin policy approval, contributor erasure, legacy structured-only compatibility and fresh actual-byte authorization, without detector selection/calibration, operator provisioning or production permission.

- **v6.0 proposed (2026-10-12):** splits private intake into LIB-4A caller contract/parser, LIB-4B additive hosted rights/holdout enforcement and LIB-4C compatible phone queue integration. Registers exact branches/acceptance and keeps original source-file/physical verification, field training, federation, production activation and publication outside these packages.

- **v5.0 proposed (2026-10-12):** library-first mission and seven explicit work packages, executable private foundations before hosted integration, federation and evaluated models. Existing launch/owner gates retained.

- **v4.0 (2026-10-12; specification merged in #38):** schedules account-free WP-APP-2A, sync reminders only in version 1 for WP-APP-2B, and gated every-photo screening WP-6f. Nearby suggestions wait for Most Wanted and land-access eligibility. Records the separate data-only publication gate, bounded card exception for scene-text, and evaluation/license conditions for a dedicated plate detector without claiming iOS protection, model recall or store readiness; WP-6f source subsequently merged in #53–#55, while deployment and calibration remain separately gated.
- **v3.0 (2026-10-10):** follows SPEC v3.0. Completed WP-0 to WP-6 summarized and archived. Added Phase 1.1 launch hardening (WP-6b ingest, QA and release integrity; WP-6c priors and tiles; WP-6d contributor rights; WP-6e provenance), Phase 1.5 (WP-SITE-1D, WP-AGENT-1, WP-APP-1) and the Phase 2+ outline. Added stacked-PR workflow, human-of-record DCO rule, guardrails 9 (I12) and 10 (B1–B8), updated environment variables, and review gates for I12.
- **v2.2 (2026-07-22):** anonymous sign-ins; immutable per-submission grants; canonical units and depth constraints; owner-prefixed quarantine paths.
- **v2.1 (2026-07-22):** builder changed to Claude; non-author approval plus product-owner go/no-go; WP-4b ingest QA; z8 native tiles; export metadata assertions.
- **v2.0 (2026-07-22):** initial build order, WP-0 to WP-6.

---

_Builder: read `docs/SPEC.md` in full before starting a WP. When in doubt, open an issue: a question costs minutes; an assumption costs a rebuild._
