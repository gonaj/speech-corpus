---
description: "Implementation tasks for the Public Information Site"
---

# Tasks: Public Information Site

**Input**: [Specification](./spec.md), [implementation plan](./plan.md), [research](./research.md), [data model](./data-model.md), [public site contract](./contracts/public-site.md), and [quickstart](./quickstart.md).

**Project context**: [MVP user stories](../../mvp-discussions/mvp-user-stories.md), [UI requirements](../../mvp-discussions/ui-ux-requirements.md), [security requirements](../../mvp-discussions/security-requirements.md), and [constitution](../../.specify/memory/constitution.md). The feature spec takes precedence over broader MVP examples such as the counter and recording links.

**Tests**: FR-011 requires automated coverage for signed-out access and same-page language switching. Write the story-level request tests before implementing the behavior they cover; use the quickstart for browser, content, and operational verification.

## Format: `T### [P?] [US#?] Description with file paths`

`[P]` marks work that can run alongside a listed peer once its prerequisites are complete. Paths in tasks are repository-relative unless linked as feature documents.

## Phase 1: Setup (Shared Infrastructure)

**Purpose**: Establish the Python dependency and repository baseline.

- [X] T001 [P] Declare Python 3.13 runtime dependencies for Django 5.2 LTS, Gunicorn, and Psycopg 3 in `backend/requirements.in`; generate `backend/requirements.txt` with supported patch pins and hashes for the full runtime dependency tree.
- [X] T002 [P] Update `.gitignore` and `.dockerignore` to exclude real environment files, caches, and local build artifacts from source control and Docker build context, while retaining `.env.example` and the source translation catalog.
- [X] T003 Bootstrap the Django monorepo entry points and public app in `backend/manage.py`, `backend/config/__init__.py`, `backend/config/wsgi.py`, `backend/public_site/__init__.py`, and `backend/public_site/tests/__init__.py`; do not scaffold admin, account, or dataset apps.

## Phase 2: Foundational (Blocking Prerequisites)

**Purpose**: Provide stable public routes, a locale-aware renderer, shared design, and configuration for all stories.

- [X] T004 [P] Configure Django in `backend/config/settings/base.py`, `backend/config/settings/development.py`, and `backend/config/settings/production.py`: load `frontend/` templates, assets, and translations; set up PostgreSQL with no public-page data tables; keep local HTTP separate from production HTTPS, trusted proxy settings, secure cookies, and strict host/secret configuration. Apply the HSTS warning exceptions by ID as documented in [research](./research.md#merge-checks-and-public-launch-dependencies).
- [X] T005 [P] Implement environment parsing and validation in `backend/config/public_content.py` for `DELETION_EMAIL` and `DATASET_URL`, applying [Deletion contact.Configured Gonaj email address](./data-model.md) and [Dataset release reference.Optional official release URL](./data-model.md). Report invalid configuration explicitly; defer verification of ownership, delivery, and release visibility to the maintainer, with no outbound lookups at render time.
- [X] T006 [P] Define the shared typography, colour, spacing, focus, and control tokens in `frontend/static/public_site/site.css`; add licensed first-party Manjari assets and upstream notices under `frontend/static/public_site/fonts/`. Apply the mobile and accessibility targets from the [public site contract](./contracts/public-site.md#backend-to-frontend-contract).
- [X] T007 Register the anonymous GET routes in `backend/config/urls.py` and `backend/public_site/urls.py` using [Public page.Page key](./data-model.md) and [Public page.stable path](./data-model.md). In `backend/public_site/views.py` and `backend/public_site/localization.py`, apply [Language preference.One value](./data-model.md) on reads, construct localized `page_urls`, and render with the selected Django locale and validated content configuration. Wire configuration into `backend/config/settings/base.py`; serve private, non-cacheable HTML without database queries.
- [X] T008 Implement [Public page.shared layout](./data-model.md) in `frontend/templates/public_site/base.html`, `frontend/templates/public_site/header.html`, and `frontend/templates/public_site/footer.html`: include the full name, skip link, landmarks, three locale-aware page links in both navigation areas, FAQ fragment links, and the conditional dataset link. Create extensible route shells in `frontend/templates/public_site/home.html`, `frontend/templates/public_site/faq.html`, and `frontend/templates/public_site/guide.html` so each story can add content without waiting for another. These shells are for internal integration, not public launch.
- [X] T009 Bootstrap [Public page.translated title and body](./data-model.md) with gettext-marked shared labels and page titles, and provide their Malayalam text in `frontend/locale/ml/LC_MESSAGES/django.po`. Compile the catalog and check that shared labels render in both languages before starting the story phases.

**Checkpoint**: The shared shell renders all three route shells without sign-in; tests and page content can proceed independently. Use Python 3.13 with the locked dependencies, gettext, and the development settings for request tests before Compose is available.

## Phase 3: User Story 1 - Learn about the corpus (Priority: P1)

**Goal**: Help signed-out visitors understand the project and find the Guide and FAQ.

**Independent test**: Open Home without a session, read its explanation, and reach the other two public routes from both navigation areas. Route shells suffice for this story's navigation check; full Guide and FAQ content is delivered by US3 and US2.

### Tests

- [X] T010 [P] [US1] Add request tests in `backend/public_site/tests/test_home.py` for direct signed-out access to `/`, `/guide`, and `/faq`, locale-aware header and footer destinations, the Home introduction, and Home/footer dataset links with and without a configured release. Verify the Home content tests fail before implementing the page.

### Implementation

- [X] T011 [US1] Write the translatable project introduction, read–review–publish summary, Guide link, and conditional dataset state in `frontend/templates/public_site/home.html`, implementing [Public page.translated title and body](./data-model.md) for Home. Do not show the community goal counter or a link to unavailable recording/sign-in flows.
- [X] T012 [US1] Add the Home messages to `frontend/locale/ml/LC_MESSAGES/django.po`; compile the catalog and run `backend/public_site/tests/test_home.py` through the Django test runner.

## Phase 4: User Story 2 - Understand publication and deletion (Priority: P1)

**Goal**: Explain collection, publication, licensing, deletion, and the distinction from Swathanthra Malayalam Computing's (SMC) corpus before a visitor shares their voice.

**Independent test**: Open the FAQ directly while signed out in both languages. Find all five answers, the license link, and the configured deletion contact without interacting with any contribution workflow.

### Tests

- [X] T013 [P] [US2] Add FAQ contract tests in `backend/public_site/tests/test_faq.py` for signed-out rendering in both locales, stable privacy/license/deletion fragments, the CC BY-SA 4.0 link, the same configured deletion contact in both locales, and accurate pre-release versus released states. Verify these fail against the FAQ shell.

### Implementation

- [X] T014 [US2] Implement [Public page.translated title and body](./data-model.md) for the FAQ in `frontend/templates/public_site/faq.html`: distinguish collected and published fields, describe eligible recordings and versioned Hugging Face releases, explain CC BY-SA 4.0 and deletion limits, and credit SMC's corpus as inspiration without implying affiliation. Expose the configured email without a request form; keep stable footer targets in both locales.
- [X] T015 [US2] Add Malayalam FAQ messages to `frontend/locale/ml/LC_MESSAGES/django.po`; compile the catalog and run `backend/public_site/tests/test_faq.py` through the Django test runner.

## Phase 5: User Story 3 - Learn how to contribute in either language (Priority: P2)

**Goal**: Give visitors a Malayalam-first Guide and a switch that keeps them on the same page while making the chosen language both shareable and memorable.

**Independent test**: On a 360 px viewport, open the Guide in a fresh browser, read a recording-quality tip in Malayalam, and switch to English using the keyboard-accessible globe control. Confirm it saves English and retains that language in subsequent navigation; explicitly constructed language URLs still work when cookies are unavailable.

### Tests

- [X] T016 [P] [US3] Add Guide and switch contract tests in `backend/public_site/tests/test_language.py`: verify URL-over-saved-over-Malayalam precedence, unsupported values, the combined switch-and-remember form, and all three same-page `303` save targets. Verify that explicit language URLs work without cookies. With a CSRF-enforcing client, verify `400` for invalid POST values with a valid token, `403` for a tokenless POST and PUT, and `405` with `Allow: POST` for GET and a PUT with a valid token. Verify localized error text and document language for all three statuses in both locales, including a source locale that differs from the saved or target locale, no shared caching, and no change to the preference on errors. Run the tests against the foundation before implementing the switch.

### Implementation

- [X] T017 [P] [US3] Implement [Public page.translated title and body](./data-model.md) for the Guide in `frontend/templates/public_site/guide.html` using short recording and review steps, a concrete usable-recording example, and a locale-aware FAQ link. Keep all guidance readable without an account or a working contribution flow.
- [X] T018 [P] [US3] Implement the [language switch contract](./contracts/public-site.md#public-routes-and-language) in `backend/public_site/switch.py` and `backend/public_site/urls.py`. Expose the source-localized `switch_url` in `backend/public_site/views.py` for the compact globe switch form in `frontend/templates/public_site/header.html`. Keep Django's CSRF-before-view order, register the localized CSRF failure view in `backend/config/settings/base.py`, and use `frontend/templates/public_site/switch_error.html` for bilingual, non-cacheable `400`, `403`, and `405` errors. Apply [Language preference.One value](./data-model.md) on successful writes only; do not accept caller-provided return URLs.
- [X] T019 [US3] Add Malayalam Guide, switch control, and switch error messages to `frontend/locale/ml/LC_MESSAGES/django.po`; compile the catalog and run `backend/public_site/tests/test_language.py` through the Django test runner.

## Phase 6: User Story 4 - Run and verify the public site from a fresh checkout (Priority: P2)

**Goal**: Supply a reproducible local stack, a repository README and maintainer docs, and enforceable CI checks.

**Independent test**: Use only the repository README from a clean checkout, start the services with sample configuration, and open all three pages within 15 minutes with prerequisites installed. On the hosted repository, confirm the three required jobs report results and a failed job prevents merging.

### Implementation

- [X] T020 [P] [US4] Build the non-root Django/Gunicorn app image in `Dockerfile` using Python 3.13 and the hash-locked requirements. Compile the Malayalam catalog with gettext, include the frontend templates, and start WSGI on an internal container port. Use `backend/` as the runtime working directory so the documented `manage.py` commands run without path overrides. Do not bake credentials into the image.
- [X] T021 [P] [US4] Configure `deploy/Caddyfile` to proxy the app on the Compose network and serve only the public `frontend/static/` assets via a read-only mount. Bind the container listener without requiring privileged ports and keep local HTTP distinct from production TLS.
- [X] T022 [P] [US4] Add push and pull-request jobs `tests`, `dependency-audit`, and `deployment-check` in `.github/workflows/ci.yml`. Install from the lock, compile translations for request tests, run `pip-audit` against the locked runtime dependencies, and run `manage.py check --deploy --fail-level WARNING` using production settings with disposable, explicitly provided values. Make failures visible and do not require production credentials.
- [X] T023 [P] [US4] Configure Dependabot in `.github/dependabot.yml` to monitor the Python dependency files under `backend/`.
- [X] T024 [US4] Set up the app, PostgreSQL 17, and Caddy in `compose.yaml` with local-only values documented in `.env.example`; publish only Caddy at `127.0.0.1:8000`. Gate app startup on database health and make `docker compose up --wait` wait for an HTTP readiness check through Caddy. Provide no production secrets or data in the sample.
- [X] T025 [P] [US4] Write `docs/architecture.md` documenting the backend/frontend boundary, module and public interface responsibilities, configuration inputs, locale and rendering contract, and request behavior on invalid input. Link the [public site contract](./contracts/public-site.md) instead of duplicating it.
- [X] T026 [P] [US4] Write `docs/operations.md` with environment variables, troubleshooting and shutdown commands, required-check setup for `main`, and an incident runbook for this stack. Document the production proxy, headers, verified deletion contact, and privacy review. Assign the production maintainer the pre-launch backup restore and alert delivery checks, with the required evidence and backup schedule from [quickstart.md](./quickstart.md#public-launch-gates). Separate public-site launch from dataset-release and later MVP gates.
- [X] T027 [P] [US4] Write `CONTRIBUTING.md` for local checks, bilingual page and catalog changes, accessibility review, and pull-request expectations. Write `SECURITY.md` with private reporting guidance; do not publish an email address or reporting channel unless the maintainer verifies it.
- [X] T028 [US4] Write the root `README.md` as the entry point: explain the Gonaj project, credit SMC as inspiration and state the lack of affiliation, distinguish current public features from planned contribution flows, and distinguish the CC BY-SA 4.0 dataset license from any separately approved software license. Include the monorepo layout, prerequisites, copy-paste Compose setup, public local URLs, tests and CI, and links to `CONTRIBUTING.md`, `SECURITY.md`, `docs/architecture.md`, and `docs/operations.md`. Do not claim a software license or a live dataset without confirmation.
- [ ] T029 [US4] Follow `docs/operations.md` to require the three jobs from `.github/workflows/ci.yml` on hosted `main` and verify a PR with a failed required job cannot merge. This needs a hosted repository and maintainer permissions; record it as pending if they are unavailable, not as a passed gate.

## Phase 7: Polish & Cross-Cutting Validation

**Purpose**: Verify the product and documentation end to end without expanding scope.

- [X] T030 [P] From a clean checkout, follow `README.md` and [quickstart.md](./quickstart.md) to time Compose startup, require an exact HTTP `200` without redirects for each public route through Caddy, verify the local listener and first-party assets, and run the request tests and production settings check. Measure SC-004 against 15 minutes; the remote merge gate is verified separately in T029.
- [ ] T031 [P] Run the six page/language checks, native Malayalam copy review, and five-visitor Guide/FAQ walkthrough in [quickstart.md](./quickstart.md) against SC-001 through SC-003. Record actual widths, keyboard/screen-reader and contrast findings, and task completion times; leave unrun device or participant checks pending.
- [ ] T032 Review the launch gates in `docs/operations.md` and [quickstart.md](./quickstart.md#public-launch-gates). Before public launch, the production maintainer must record dated evidence of a successful encrypted off-site backup restore and receipt of a triggered operational test alert, and confirm the required backup schedule. Verify the real Gonaj deletion inbox and bilingual privacy/deletion copy; check the dataset link only when a real release is configured. Record unfulfilled gates as pending; do not deploy or publish data as part of this task.

### Pending externally owned evidence

- **T029 — blocked**: This checkout has no configured Git remote and the hosted repository could not be queried for maintainer access. Keep required-check verification pending. T029's text predates the `license-check` job: when it is performed, all four checks (`tests`, `dependency-audit`, `license-check`, `deployment-check`) must be required, as `docs/operations.md` and the quickstart now state.
- **T031 — partially verified**: Browser automation checked all six page/language combinations at 360 px and 1280 px. There was no horizontal overflow, the correct Manjari/system font was selected, and every visible link/button measured at least 48 px high. Native-speaker and five-visitor checks remain pending.
- **T032 — blocked**: No production inbox, backup, alert destination, or release URL was supplied. The documented gates remain pending until the production maintainer records real evidence.
- **T039 — convergence verified 2026-12-28**: `license-check` passed for the six locked packages; 34 tests passed inside the rebuilt Compose app; `check --deploy --fail-level WARNING` passed with disposable production values; `pip-audit` found no known vulnerabilities; `/licenses`, its license texts, and the Manjari `OFL.txt` returned `200` through Caddy while undeclared files returned `404`; and the licenses page showed no overflow, with all targets at least 48 px, at 360, 768, and 1280 px in both languages. Container image inspection showed `LICENSE`, `NOTICE.md`, and `third-party/` present, `msgfmt` absent, and pure-Python Psycopg connecting to PostgreSQL 17 through Debian `libpq5`. The hosted `license-check` run, hosted branch protection (T029), native-speaker review of the new Malayalam license-page copy (T031), and production launch evidence (T032) remain pending.

## Dependencies & Execution Order

### Phase and story graph

```text
Setup → Foundation
Foundation → US1 (Home and navigation)
Foundation → US2 (FAQ)
Foundation → US3 (Guide and language switch)
Foundation → US4 infrastructure (T020–T024)
US3 switch interface (T018) → US4 architecture docs (T025)
US4 infrastructure → operations and contributor docs (T026–T027)
US4 architecture, operations and contributor docs (T025–T027) → root README (T028)
US1 + US2 + US3 complete + root README → local and visitor validation
Completed story tests + US4 CI/operations docs + hosted CI and maintainer access → required-check verification (T029)
Local and visitor validation + applicable hosted and launch gates → public release readiness
```

US1–US3 can be built against the shared foundation. US4's workflow and Compose can start against the common routes and test command; its documentation and hosted verification finish after the dependencies shown above. For dependencies between tasks:

- **Setup and foundation**: T003 follows T001. Complete setup before T004–T006; T007 follows the settings and content config (T004–T005). T008 follows T006–T007, and T009 follows T008.
- **US1**: T010 → T011 → T012.
- **US2**: T013 → T014 → T015.
- **US3**: T016 → T017 and T018 → T019; T019 needs both implementation tasks.
- **US4**: T024 follows T020 and T021. T025 follows the interface work through T018; T026 and T027 follow T022–T024. T028 follows T025–T027. T029 follows T022 and T026 and requires a hosted run with the completed story tests so all three checks are available for selection.
- **Validation**: T030 and T031 follow completed page work and T028. Run them in parallel on separate checkouts or environments so a setup or shutdown does not interrupt the visitor walkthrough. T032 follows local and visitor validation; public launch remains blocked on all applicable operational gates, including T029. Update the shared catalog in T012, T015, and T019 one writer at a time, preserving prior entries.

### Parallel execution examples

| Story | Example |
| --- | --- |
| US1 | Draft T010's request tests alongside T013's FAQ tests and T016's switch tests after the foundation; run Home implementation only after its own red tests. |
| US2 | Draft T013 alongside T010 and T016; after T013 is red, edit the FAQ template in T014 independently of the Home template or Guide template. |
| US3 | After T016 is red, run T017 (Guide template) alongside T018 (handler and shared header); merge their messages once in T019. |
| US4 | Run T020–T023 in parallel on their distinct files; build the Compose wiring in T024 after the image and proxy configuration exist. |

## Implementation Strategy

1. **MVP demo**: Complete setup, foundation, and US1. Demonstrate Home and signed-out navigation internally; the route shells are not a public release.
2. **Incremental delivery**: Add US2 and US3 in priority order or use the parallel lanes above. Run each story's tests and independent walkthrough when its content is ready.
3. **Repository readiness**: Finish US4, verify the documented setup and CI, and record evidence against the four success criteria. Public launch requires the verified contact, quality review, and applicable constitutional gates. Recording, sign-in, deletion processing, dataset publishing, and the community goal counter remain out of scope.

## Phase 8: Convergence

- [X] T033 CRITICAL: Record the license of every third-party item in `research.md` and `plan.md` (Django, Gunicorn, asgiref, sqlparse, packaging, Psycopg and psycopg-binary, Manjari fonts, the Caddy, PostgreSQL and Python base images, and Debian `gettext`), verifying each against the pinned versions in `backend/requirements.txt` and the image tags in `compose.yaml` and `Dockerfile`. Justify the LGPL-3.0-only Psycopg packages as weak copyleft used unmodified with notices retained, or record a maintainer-approved exception or replacement per Constitution VI (missing)
- [X] T034 CRITICAL: Replace the generic "Python dependencies keep their own licenses" line in `NOTICE.md` with a declaration of each third-party item from T033, and add the required upstream license texts under `third-party/` (Django, Gunicorn, asgiref, sqlparse, packaging, Psycopg including its LGPL terms), keeping the Manjari `OFL.txt` beside the font per Constitution VI (partial)
- [X] T035 HIGH: Add a `license-check` job to `.github/workflows/ci.yml` that inspects the hash-locked runtime dependencies and fails on GPL, AGPL, unlicensed, or use- or redistribution-restricting licenses, and on LGPL or MPL unless a recorded exception exists in a checked-in exceptions file under `third-party/`. Run it with the same command locally and record the result per Constitution Development and Release Gates (missing)
- [X] T036 HIGH: Add a bilingual open-source licenses page at `/licenses` linked from `frontend/templates/public_site/footer.html` in both languages, with `backend/public_site/views.py`, `backend/public_site/urls.py`, `frontend/templates/public_site/licenses.html`, and Malayalam messages in `frontend/locale/ml/LC_MESSAGES/django.po`. List each declared item with its license and link to license texts served first-party, apply [Public page.Page key](./data-model.md) and [Public page.stable path](./data-model.md) for the new key, add request tests in `backend/public_site/tests/test_licenses.py`, and update `specs/20261227-193850-public-information-site/data-model.md`, `contracts/public-site.md`, and `docs/architecture.md` where they limit public pages to Home, Guide, and FAQ per Constitution VI (missing)
- [X] T037 HIGH: Make the `Dockerfile` copy `LICENSE`, `NOTICE.md`, and `third-party/` into the application image, confirm `.dockerignore` does not exclude them, and verify with a built image that those files and the bundled font license are present and that the Caddy and PostgreSQL images are documented in `NOTICE.md` as unmodified upstream images per Constitution VI (missing)
- [X] T038 MEDIUM: Document the license gates in `docs/operations.md` (a pre-launch evidence row for the footer licenses link, image and served-asset notices, and `NOTICE.md` matching shipped dependencies), in `CONTRIBUTING.md` and `.github/PULL_REQUEST_TEMPLATE.md` (license check and `NOTICE.md` update for any added or upgraded dependency or asset), and in the README CI section for the `license-check` job per Constitution Development and Release Gates (partial)
- [X] T039 MEDIUM: Verify convergence end to end: run `license-check`, `backend/manage.py test public_site`, and the production deployment check; rebuild with `docker compose up --build --wait`; confirm `/licenses` and its footer link at 360 px and 1280 px in both languages; then record dated results beside the pending T029, T031, and T032 evidence without marking those external gates passed per Constitution VI (partial)

## Phase 9: Convergence

- [X] T040 MEDIUM: Extend `.github/dependabot.yml` with `docker` (for `Dockerfile`), `docker-compose` (for `compose.yaml`), and `github-actions` ecosystems alongside the existing `pip` entry, and add a note to `docs/operations.md` and `.github/PULL_REQUEST_TEMPLATE.md` that bumping a base or service image requires re-checking its license and updating `NOTICE.md` and `backend/public_site/licenses.py` per plan: Primary Dependencies, DEV-02, Constitution VI (partial)
- [X] T041 MEDIUM: Update `specs/20261227-193850-public-information-site/quickstart.md` and `research.md` for the four required checks (`tests`, `dependency-audit`, `license-check`, `deployment-check`), and add quickstart validation steps for the `/licenses` page and footer link in both languages, `python backend/tools/check_licenses.py`, `LICENSE`, `NOTICE.md`, and `third-party/` present in the built image, and the `libpq` prerequisite for Python runs outside Docker. Record that T029 must require all four checks, since its existing text predates `license-check` per SC-004, Constitution Development and Release Gates (partial)

## Phase 10: Convergence

- [X] T042 CRITICAL: Add the GNU GPL version 3 text under `third-party/` (for example `third-party/gpl-3.0-LICENSE`) and declare it as accompanying `third-party/psycopg-LICENSE` in `NOTICE.md`, `backend/public_site/licenses.py` (so `/licenses` links it and `backend/public_site/tests/test_licenses.py` covers it), and the Psycopg entry in `third-party/license-exceptions.json`. In `NOTICE.md` and on the `/licenses` page, state prominently that Psycopg is used by the application and covered by the LGPL, and that it is installed unmodified from `backend/requirements.txt` so a recipient can replace it, with Malayalam copy in `frontend/locale/ml/LC_MESSAGES/django.po`. Rebuild and confirm the text is present in the image per Constitution VI (partial)
- [X] T043 LOW: Update `README.md` so the current public scope and repository layout mention the open-source licenses page (`/licenses`), `third-party/`, `NOTICE.md`, and `backend/tools/` per FR-010 and Constitution V (partial)
