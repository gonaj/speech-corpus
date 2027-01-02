---

description: "Task list for Language Configuration Clean-up"
---

# Tasks: Language Configuration Clean-up

**Input**: Design documents from `specs/20270101-134926-language-config-cleanup/`

**Prerequisites**: [plan.md](./plan.md), [spec.md](./spec.md), [research.md](./research.md), [data-model.md](./data-model.md), [contracts/language-configuration.md](./contracts/language-configuration.md), [quickstart.md](./quickstart.md)

**Tests**: Included. The spec requires automated checks (SC-002, SC-003, SC-004), and Constitution Principle V requires tests to change in the same pull request. Within each story, write the tests first and confirm they fail.

**Organization**: Tasks are grouped by user story so that each story can be built and tested on its own.

## Format: `[ID] [P?] [Story] Description`

- **[P]**: Can run in parallel (different files, no dependency on an incomplete task)
- **[Story]**: The user story the task belongs to (US1, US2, US3)

## Path Conventions

This is a web app monorepo. Backend code is in `backend/` (Django project `config`, app `public_site`), and templates and translations are in `frontend/`. Commands run from the repository root and use `.venv/bin/python backend/manage.py …`, as in `CONTRIBUTING.md`.

---

## Phase 1: Setup (Shared Infrastructure)

**Purpose**: Confirm a green baseline before changing anything.

- [X] T001 Run `.venv/bin/python backend/manage.py compilemessages`, `.venv/bin/python backend/manage.py test public_site`, and `.venv/bin/python backend/manage.py check --deploy --fail-level WARNING` (with the CI environment values from `.github/workflows/ci.yml`), and record that all pass before editing

---

## Phase 2: Foundational (Blocking Prerequisites)

**Purpose**: None. The stories touch separate concerns. US1 changes only error text, and US2 adds the settings entries. No shared infrastructure blocks them.

**Checkpoint**: Once the baseline passes, user stories can start.

---

## Phase 3: User Story 1 - See language-switch errors fully in my language (Priority: P1) 🎯 MVP

**Goal**: Show all text on the language-switch error pages (400, 403, 405) only in the resolved page language, with no language named in the explanation (FR-001 to FR-003).

**Independent Test**: Trigger each error in Malayalam and English. Check the title, site name, explanation, and Home link are all in that language, `lang` matches, and the Home link keeps the language ([quickstart §4](./quickstart.md#4-error-pages-in-each-language)).

### Tests for User Story 1

- [X] T002 [US1] Add tests in `backend/public_site/tests/test_language.py`. For each status (400 from an invalid POST, 403 from a tokenless POST, 405 from a GET) and each language (`ml`, `en`):
  - The response contains `lang="<language>"`.
  - It contains the translated site name (`മലയാളം സംസാര ശേഖരം` or `Malayalam Speech Corpus`) in both the `<title>` and the eyebrow.
  - It contains a Home link to `/?lang=<language>` whose text is `മുഖം` or `Home`.
  - It does not contain `Home / മുഖം`, `Malayalam or English`, or `മലയാളം അല്ലെങ്കിൽ ഇംഗ്ലീഷ്`.
  - The 400 page shows the neutral explanation from [contract: error explanations](./contracts/language-configuration.md#rendered-output).

  Confirm the new assertions fail.

### Implementation for User Story 1

- [X] T003 [P] [US1] In `backend/public_site/switch.py`, change `ERROR_INPUT_EXPLANATION` to the existing neutral msgid `"Return to the page and use the save-language button."` ([research R5](./research.md#r5-error-page-text))
- [X] T004 [P] [US1] In `frontend/templates/public_site/switch_error.html`:
  - add `{% load i18n %}`;
  - render the title as `{{ error_title }} · {% translate "Malayalam Speech Corpus" %}`;
  - use `{% translate "Malayalam Speech Corpus" %}` for the eyebrow;
  - replace `Home / മുഖം` with `{% translate "Home" %}`.

  Keep the `/?lang={{ page_language }}` link and the existing classes.
- [X] T005 [US1] Regenerate the Malayalam catalog with the `makemessages -l ml` command from `CONTRIBUTING.md` (Translation workflow). Confirm that `frontend/locale/ml/LC_MESSAGES/django.po` no longer contains the "Malayalam or English save button" msgid and has no new fuzzy or empty entries. Then run `compilemessages` to update `frontend/locale/ml/LC_MESSAGES/django.mo` (depends on T003 and T004).
- [X] T006 [US1] Run `.venv/bin/python backend/manage.py test public_site` and confirm T002 and all existing tests pass (depends on T005).

**Checkpoint**: The error pages are fully localized. This can ship on its own.

---

## Phase 4: User Story 2 - Maintain the interface-language list in one place (Priority: P2)

**Goal**: One `INTERFACE_LANGUAGES` entry per language, and `LANGUAGE_CODE` as the only default. Both are validated when settings load and by system check `public_site.E001`. The switch offers every configured language except the current one, and visitors see no change (FR-004 to FR-009).

**Independent Test**: The tests from T007 and T008 pass. Overriding `LANGUAGE_CODE` or adding a third entry changes behaviour with no other edit. Each invalid configuration fails at load and in `manage.py check` ([quickstart §1–3](./quickstart.md)).

### Tests for User Story 2

- [X] T007 [P] [US2] Create `backend/public_site/tests/test_language_config.py` with `SimpleTestCase` tests.
  - `config.languages.validate_interface_languages` raises `ImproperlyConfigured` for each row of [data-model.md Validation](./data-model.md#validation-fr-008):
    - an empty list;
    - a blank `InterfaceLanguage.code`, `InterfaceLanguage.name`, or `InterfaceLanguage.switch_label`;
    - a duplicate code;
    - a default that is not listed.
  - Every message names the problem and mentions `CONTRIBUTING.md`.
  - A list of three valid entries is accepted, so there is no size limit.
  - Using `override_settings`, the system check returns an `Error` with id `public_site.E001` and the same message for each invalid case, and for a `LANGUAGES` value that doesn't match the entries.
  - The check returns no errors for the shipped settings.
  - **Settings-load wiring (SC-004)**: run `backend/config/settings/base.py` in isolation with `runpy.run_path`, while `config.languages.validate_interface_languages` is patched with `unittest.mock`:
    - With a pass-through mock, assert that it was called once with the `INTERFACE_LANGUAGES` entries and `"ml"`.
    - With a mock whose `side_effect` raises `ImproperlyConfigured("…")`, assert that `run_path` raises the same error, proving that settings loading fails.

    Together with the validator tests above, this proves that every invalid case stops settings from loading.
- [X] T008 [P] [US2] Add tests to `backend/public_site/tests/test_language.py`:
  - With `override_settings(LANGUAGE_CODE="en")`, a fresh client with no cookie and no `?lang` gets `lang="en"` on `/guide` and on the 405 error page `/language`.
  - With `override_settings` adding a third `InterfaceLanguage("ta", "தமிழ்", "தமிழுக்கு மாறி இந்த உலாவியில் நினைவில் வைக்கவும்")` and a matching `LANGUAGES`, `/guide?lang=ml` renders two switch forms, for `en` then `ta`, in configuration order, each with its own `lang`, `name`, and `aria-label`.
  - `?lang=ta` is accepted only while `ta` is configured.
  - **Removed language (edge case)**: without the `ta` override, a client with the `corpus_language` cookie set to `ta` and no `?lang` gets the configured default (`lang="ml"`), with status 200 and no error.
  - **Missing translation (edge case)**: there is no project catalog for `ta`, yet with `ta` configured, `/guide?lang=en` still shows a non-blank switch label `தமிழ்` and its `aria-label` from the entry.

  Keep the existing switch-markup tests unchanged as the FR-009 regression guard.

### Implementation for User Story 2

- [X] T009 [US2] Create `backend/config/languages.py` with:
  - a frozen dataclass `InterfaceLanguage`, with fields `code`, `name`, and `switch_label` as defined in [data-model.md](./data-model.md#interfacelanguage-settings-entry) (`InterfaceLanguage.code`, `InterfaceLanguage.name`, `InterfaceLanguage.switch_label`);
  - `validate_interface_languages(entries, default) -> tuple[InterfaceLanguage, ...]`, which applies the rules in [data-model.md Validation](./data-model.md#validation-fr-008) (and the "Default interface language" rule) and raises `ImproperlyConfigured`;
  - a helper that returns the same message list for the system check (for example `language_configuration_errors(entries, default, languages=None)`).

  Add a module docstring that covers its purpose and failure behaviour (Principle V), and set no size limit ([research R1–R2](./research.md#r1-single-source-for-language-entries)).
- [X] T010 [US2] In `backend/config/settings/base.py`:
  - define `INTERFACE_LANGUAGES` with the two entries from [data-model.md](./data-model.md#interfacelanguage-settings-entry) (`InterfaceLanguage.code`, `InterfaceLanguage.name`, `InterfaceLanguage.switch_label`, current values, ml first);
  - define, in this order:
    1. `LANGUAGE_CODE = "ml"`;
    2. `INTERFACE_LANGUAGES = validate_interface_languages([...entries...], LANGUAGE_CODE)`, so the validated tuple becomes the setting and validation runs at load;
    3. `LANGUAGES = [(entry.code, entry.name) for entry in INTERFACE_LANGUAGES]`, replacing the hand-written list.

  Import the validator as `from config import languages` and call `languages.validate_interface_languages(...)`, so that the T007 wiring test can patch it. This task depends on T009.
- [X] T011 [US2] Create `backend/public_site/checks.py`, with a registered check that reads `settings.INTERFACE_LANGUAGES`, `settings.LANGUAGE_CODE`, and `settings.LANGUAGES`, and returns `checks.Error(message, id="public_site.E001")` for each message from the T009 helper. Create `backend/public_site/apps.py`, with a `PublicSiteConfig` (`name = "public_site"`) whose `ready()` imports the checks (depends on T009).
- [X] T012 [US2] In `backend/public_site/localization.py`:
  - remove `SUPPORTED_LANGUAGES`;
  - make `is_supported` compare against the codes in `settings.INTERFACE_LANGUAGES` at call time;
  - merge the two identical resolvers into one that falls back to `settings.LANGUAGE_CODE`, keeping `language_from_error_request` as a thin alias so that `switch.py` is unchanged;
  - add an `alternative_languages(current)` function that returns the configured entries except `current`, in order ([research R3–R4](./research.md#r3-reading-settings-at-request-time)).

  This task depends on T010.
- [X] T013 [US2] In `backend/public_site/views.py` `page_context`, replace `alternate_language`/`target_language` with `"switch_languages": alternative_languages(language)`, following the [contract: view context](./contracts/language-configuration.md#view-context) (depends on T012).
- [X] T014 [US2] In `frontend/templates/public_site/header.html`, replace the single `compact-language-form` with a `{% for entry in switch_languages %}` loop. Each form:
  - has a hidden `language` input with value `{{ entry.code }}`;
  - has a button with `lang="{{ entry.code }}"`, `aria-label="{{ entry.switch_label }}"`, and `<span>{{ entry.name }}</span>`.

  Keep the CSRF token, the `page` input, the SVG, and the classes. With `ml`/`en`, the output must match the current markup ([contract: rendered output](./contracts/language-configuration.md#rendered-output)). This task depends on T013.
- [X] T015 [US2] Run `.venv/bin/python backend/manage.py test public_site` and `.venv/bin/python backend/manage.py check --deploy --fail-level WARNING` (CI environment values), and confirm T007, T008, and all existing tests pass (depends on T010 to T014).

**Checkpoint**: All language facts have one source. The switch logic works from the list, and the visitor experience is unchanged.

---

## Phase 5: User Story 3 - Know how to add a language later (Priority: P3)

**Goal**: Written guidance for adding an interface language and the design rules for a future corpus language (FR-010 to FR-012).

**Independent Test**: A reviewer who did not write the change can list every step in spec User Story 3 from the documents alone in under 15 minutes ([quickstart §5](./quickstart.md#5-documentation-review)).

### Implementation for User Story 3

- [X] T016 [P] [US3] Add an "Adding an interface language" section to `CONTRIBUTING.md`, and link to it from the Translation workflow section. It covers:
  1. Add one `InterfaceLanguage` entry to `INTERFACE_LANGUAGES` in `backend/config/settings/base.py` (fields from [data-model.md](./data-model.md#interfacelanguage-settings-entry)). Change `LANGUAGE_CODE` only if the default changes, and never edit `LANGUAGES`.
  2. Run `makemessages -l <code>`, translate, and run `compilemessages`. The Docker build compiles every `.po` automatically.
  3. Supply translated page content and get a native-speaker review.
  4. Check typography: add an `html[lang="<code>"]` rule in `frontend/static/public_site/site.css` when the script needs a different font or line height. A new font needs a Principle VI license check and `NOTICE.md` entry. Check at 360 px and 200% zoom.
  5. Extend the tests that loop over `("ml", "en")`.
  6. Note that the switch logic already supports any number of languages. However, offering two or more alternatives needs a UX decision (for example, a selector) in its own spec.

  The section also explains the `public_site.E001` / `ImproperlyConfigured` messages.
- [X] T017 [P] [US3] Update `docs/architecture.md`:
  - Request flow step 3: the fallback is `LANGUAGE_CODE`.
  - Request flow step 5: the header offers every configured language except the current one.
  - Configuration: document `INTERFACE_LANGUAGES`, the derived `LANGUAGES`, and validation at load plus `public_site.E001`. Link the [language contract](./contracts/language-configuration.md).
  - Boundaries and modules (Principle V): describe the purpose and public functions of the new and changed code:
    - `backend/config/languages.py` (`InterfaceLanguage`, `validate_interface_languages`, and the message helper);
    - `backend/public_site/checks.py` and `apps.py` (registration of `public_site.E001`);
    - `alternative_languages()` in `backend/public_site/localization.py`;
    - the `switch_languages` page data, with a link to the contract's View context section.
  - "Interface changes": replace "Malayalam and English versions" with "each configured language".
  - Add a "Language design" section, marked as guidance, not a binding rule ([research R6](./research.md#r6-corpus-language-design-note)). It:
    - defines interface language and corpus language;
    - says future sentences, recordings, reviews, and dataset exports should carry a corpus-language code;
    - says the site name and dataset location should come from per-corpus-language configuration;
    - says adding a corpus language needs a constitution amendment.

**Checkpoint**: All user stories are complete.

---

## Phase 6: Polish & Cross-Cutting Concerns

- [X] T018 Search `backend/public_site/*.py`, `backend/config/`, and `frontend/templates/` (excluding tests) for the obsolete patterns:
  - hardcoded `"ml"` or `"en"` in language-handling code;
  - `SUPPORTED_LANGUAGES`;
  - `target_language`;
  - `Home / മുഖം`;
  - `Malayalam or English`.

  Confirm that the only remaining language codes are the `INTERFACE_LANGUAGES` entries and `LANGUAGE_CODE` (FR-004, FR-006, FR-007).
- [X] T019 Run the full CI-equivalent checks:
  - `.venv/bin/python backend/manage.py test public_site`;
  - `.venv/bin/python backend/manage.py check --deploy --fail-level WARNING`;
  - `.venv/bin/python backend/tools/check_licenses.py`.

  Confirm `NOTICE.md` is unchanged because no new item was added (SC-003, Principle VI).
- [X] T020 Run [quickstart.md](./quickstart.md) steps 2 to 5 manually:
  - Step 2: Gunicorn exits on `LANGUAGE_CODE = "ta"`; revert the change afterwards.
  - Step 3: the header switch looks and behaves the same in both languages at 360 px and 1280 px.
  - Step 4: each error page is fully in its language.
  - Step 5 (SC-005): a reviewer who did not write the change lists the User Story 3 steps and corpus-language rules from `CONTRIBUTING.md` and `docs/architecture.md` alone. Record the time taken, which must be under 15 minutes, and any gaps found; fix gaps in T016 or T017 before merging.

  Record the results in the pull request, following the Constitution "Development and Release Gates" rule that UI changes are checked in both languages.

---

## Dependencies & Execution Order

### Phase Dependencies

- **Setup (Phase 1)**: No dependencies.
- **Foundational (Phase 2)**: Empty.
- **US1 (Phase 3)**: Depends only on T001.
- **US2 (Phase 4)**: Depends only on T001.
- **US3 (Phase 5)**: The documents use the names defined in [data-model.md](./data-model.md) and the [contract](./contracts/language-configuration.md), so they can be written in parallel with US2. Merge them with or after US2 so the docs match the code.
- **Polish (Phase 6)**: Depends on US1, US2, and US3.

### Within each story

- US1: T002 → (T003 ∥ T004) → T005 → T006
- US2: (T007 ∥ T008) → T009 → T010 → (T011 ∥ T012) → T013 → T014 → T015
- US3: T016 ∥ T017

### Shared-file notes

- T002 and T008 both edit `backend/public_site/tests/test_language.py`. Do them one after the other if US1 and US2 run in parallel.
- T012 keeps `language_from_error_request`, so US2 does not touch `switch.py` (changed in T003).

### Parallel Opportunities

- US1 and US2 can run in parallel after T001.
- Within US1: T003 and T004.
- Within US2: T007 and T008, then T011 and T012.
- US3: T016 and T017, together with any US2 task.

---

## Parallel Example: User Story 2

```bash
# Write the failing tests together:
Task: "T007 validator and system-check tests in backend/public_site/tests/test_language_config.py"
Task: "T008 default-override and three-language switch tests in backend/public_site/tests/test_language.py"

# After T010, run together:
Task: "T011 system check in backend/public_site/checks.py and apps.py"
Task: "T012 settings-driven resolution in backend/public_site/localization.py"
```

---

## Implementation Strategy

### MVP First (User Story 1 Only)

1. T001 baseline.
2. US1 (T002 to T006): fixes the current Principle III violation before the public launch.
3. **Stop and validate**: [quickstart §4](./quickstart.md#4-error-pages-in-each-language).

### Incremental Delivery

1. US1 → the error pages are localized.
2. US2 → there is one source for language settings, and the visitor experience is unchanged.
3. US3 → the documentation matches the new settings.
4. Polish → run the CI checks and the manual quickstart, then open the pull request.

All three stories go in one pull request, because Principle V requires docs and tests to travel with the code.

---

## Notes

- Keep the markup for the current `ml`/`en` configuration identical (FR-009). The existing switch tests are the guard.
- Don't add case normalisation for language codes (spec Edge Cases).
- Commit after each story checkpoint.
