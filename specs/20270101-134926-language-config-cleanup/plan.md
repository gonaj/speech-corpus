# Implementation Plan: Language Configuration Clean-up

**Git branch**: `main` | **Spec Kit feature ID**: `20270101-134926-language-config-cleanup` | **Date**: 2027-01-01 | **Spec**: [spec.md](./spec.md)

## Summary

Make one settings entry per interface language the single source for language codes, display names, and switch labels. Keep `LANGUAGE_CODE` as the only source of the default. Validate both when settings load, following the existing `config/public_content.py` pattern, and report the same problem through a Django system check so CI's `manage.py check` fails too. The language switch offers every configured language except the current one, so the two-language site renders exactly as today. Remove the English-only and mixed-language text from the language-switch error page. Document how to add a language in `CONTRIBUTING.md`, and add a language design note to `docs/architecture.md`.

## Technical Context

**Language/Version**: Python 3.13 (container and CI); Django templates and CSS; no JavaScript.

**Primary Dependencies**: Django 5.2 LTS (existing). No new dependency or asset.

**Storage**: None. Language entries live in settings; the visitor's choice stays in the existing language cookie.

**Testing**: Django `SimpleTestCase` request tests and unit tests in `backend/public_site/tests/`, run with `manage.py test public_site`; `manage.py check --deploy --fail-level WARNING` in CI.

**Target Platform**: Linux container behind Caddy, the same as the public information site.

**Project Type**: Server-rendered web app (`backend/` + `frontend/` monorepo).

**Performance Goals**: No change. Language lookup stays an in-memory check against a list of two entries; no database reads.

**Constraints**:
- Visitor-visible behaviour with the Malayalam and English configuration must stay byte-for-byte the same, apart from the error-page text (FR-009).
- Invalid configuration must fail under Gunicorn, which does not run system checks (Clarification 2027-01-01).
- No limit on how many languages are listed (FR-008).

**Scale/Scope**: About 6 source files, 2 templates, 1 translation catalog, 2 documents, and tests.

## Constitution Check

| Gate | Phase 0 entry check | Phase 1 design evidence |
| --- | --- | --- |
| I. Consent and privacy | No contributor data is touched. | The language cookie keeps its name, value format, lifetime, and flags ([contract](./contracts/language-configuration.md)). |
| II. Review before publication | No recording, review, or publishing code is touched. | The corpus-language design note is documentation only ([research R6](./research.md#r6-corpus-language-design-note)). |
| III. Bilingual design | This fixes a current violation: the error page shows English-only and mixed text. | Every new or changed string has Malayalam and English translations; the error page uses the page language and correct `lang` markup. The switch keeps its shared design and per-button `lang` attribute ([contract](./contracts/language-configuration.md#rendered-output)). |
| IV. Secure by default | The language POST stays CSRF-protected and allowlisted. | The allowlist now reads the validated settings list; the redirect still uses named routes only. No new input is accepted. |
| V. Documented and verifiable | Docs and tests change in the same pull request. | `CONTRIBUTING.md`, `docs/architecture.md`, and tests are listed below; the [quickstart](./quickstart.md) lists the checks. |
| VI. Licensing | No new dependency, font, or asset. | `NOTICE.md` and `/licenses` do not change. |
| VII. MVP admission | Maintenance plus a fix for a launch requirement (Principle III). | No new feature is added. The two-way switch design stays; no selector or corpus language is built. |
| Architecture (no unjustified complexity) | The current requirement is the single-source settings rule and the bilingual error text. | One small settings module and one system check. The rejected alternatives are recorded in [research](./research.md). |

**Gate status**: Pass. No violations, so Complexity Tracking is empty.

## Project Structure

### Documentation (this feature)

```text
specs/20270101-134926-language-config-cleanup/
├── spec.md
├── plan.md                              # This file
├── research.md                          # Phase 0
├── data-model.md                        # Phase 1
├── quickstart.md                        # Phase 1
├── contracts/
│   └── language-configuration.md        # Phase 1
├── checklists/requirements.md
└── tasks.md                             # /speckit-tasks (not created here)
```

### Source Code (repository root)

```text
backend/
├── config/
│   ├── languages.py                 # NEW: InterfaceLanguage entry + validate_interface_languages()
│   └── settings/base.py             # INTERFACE_LANGUAGES entries; LANGUAGES derived; validated at load
└── public_site/
    ├── apps.py                      # NEW: AppConfig that registers the system check
    ├── checks.py                    # NEW: system check reusing the same validator and message
    ├── localization.py              # reads settings; default from LANGUAGE_CODE; no SUPPORTED_LANGUAGES
    ├── views.py                     # switch_languages = configured list minus current
    ├── switch.py                    # language-neutral error explanation
    └── tests/
        ├── test_language.py         # switch, fallback, error-page language tests
        └── test_language_config.py  # NEW: validator and system-check tests

frontend/
├── templates/public_site/
│   ├── header.html                  # loops over switch_languages; labels from entries
│   └── switch_error.html            # translated site name and Home link
└── locale/ml/LC_MESSAGES/django.po  # (+ recompiled django.mo)

CONTRIBUTING.md                      # "Adding an interface language"
docs/architecture.md                 # request flow, configuration, language design note
```

**Structure Decision**: Keep the existing layout. Settings validation lives beside `config/public_content.py` because both are settings-load validators. The system check lives in `public_site` because that app uses the settings and CI runs checks for installed apps.

## Affected documentation

- `docs/architecture.md`:
  - update request-flow steps 3 and 5 (the default comes from `LANGUAGE_CODE`, and the switch offers the other configured languages);
  - document `INTERFACE_LANGUAGES` and its validation under Configuration;
  - add a "Language design" note.
- `CONTRIBUTING.md`: add an "Adding an interface language" section. Keep the translation workflow for `ml` and point to the new section for other locales.
- The public-site contract and research from the earlier feature are historical records and stay unchanged. The architecture document links to this feature's contract as the current language contract.

## Complexity Tracking

No constitution violations.
