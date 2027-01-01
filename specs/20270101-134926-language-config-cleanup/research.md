# Research: Language Configuration Clean-up

All Technical Context items were known, so there were no NEEDS CLARIFICATION items. The decisions below settle the design questions that came up.

## R1. Single source for language entries

- **Decision**: Define `INTERFACE_LANGUAGES` in `backend/config/settings/base.py` as a list of `InterfaceLanguage(code, name, switch_label)` entries. Derive Django's `LANGUAGES` from it (`[(entry.code, entry.name) for entry in INTERFACE_LANGUAGES]`). Keep `LANGUAGE_CODE = "ml"` as the only default.
- **Rationale**:
  - It meets the project rule of one place for each setting, with each language's facts kept together (FR-004, FR-005).
  - Django's own translation machinery keeps reading `LANGUAGES`, which is derived, so it can't drift from the entries.
- **Alternatives considered**:
  - Extend `LANGUAGES` tuples with extra fields: rejected, because Django expects two-item tuples.
  - Put names and labels in templates: rejected, because that is the duplication being removed.
  - Translate `switch_label` through gettext: rejected, because the label is read in the target language, not the current page language (see R4).

## R2. Where invalid configuration is caught

- **Decision**:
  - `validate_interface_languages(entries, default)` in `config/languages.py` raises `ImproperlyConfigured` when settings load.
  - A system check in `public_site/checks.py` calls the same function against live settings and turns the same message into an `Error` (`public_site.E001`). It is registered from a new `public_site/apps.py`.
- **Rationale**:
  - Gunicorn does not run system checks, so only validation at settings load stops the production server (Clarification, FR-008).
  - Settings-load validation can't see `override_settings` in tests and is not reported by CI's `manage.py check`, so the system check covers those.
  - Sharing one function keeps the message identical (SC-004).
  - This matches the existing `config/public_content.py` pattern.
- **Overlap with Django**: Django's built-in `translation.E004` already reports a `LANGUAGE_CODE` missing from `LANGUAGES`. The project check still covers it so that the message points to the contributor guide and is produced when settings load.
- **Rules checked**:
  - The list is not empty.
  - Codes are not blank and have no duplicates.
  - The default is in the list.
  - Each entry has a non-blank `name` and `switch_label`.
  - The check does not limit how many languages are listed.
- **Alternatives considered**:
  - System check only: rejected, because Gunicorn would start.
  - Running `manage.py check` in the container command: rejected, because it changes the start-up path and is easy to bypass.

## R3. Reading settings at request time

- **Decision**: `localization.py` reads `settings.INTERFACE_LANGUAGES` and `settings.LANGUAGE_CODE` on each call instead of copying them into module constants. The two identical fallback functions become one resolver; `language_from_error_request` stays as a thin alias.
- **Rationale**:
  - Tests can change the default or add a third language with `override_settings` (SC-002).
  - The cost is negligible.
  - It removes the duplicated `"ml"` fallback (FR-006).
- **Alternatives considered**: Module-level caching: rejected, because tests would need reloads and it adds no benefit at this size.

## R4. Switch options and labels

- **Decision**:
  - `page_context` provides `switch_languages`: every configured entry except the current language, in configuration order.
  - `header.html` renders one form per entry, with `lang="{{ entry.code }}"`, the entry's `name` as the visible text, and `switch_label` as `aria-label`.
  - `switch_label` is plain text written in the target language. It is not passed through gettext.
- **Rationale**:
  - With two languages this renders exactly one button, with the same markup and text as today (FR-009).
  - The logic works for any list size (FR-007).
  - Both the current labels ("Switch to English and remember it on this browser", "മലയാളത്തിലേക്ക് മാറി ഈ ബ്രൗസറിൽ ഓർമ്മിക്കുക") are in the target language. Because they're read with the target `lang`, a translation into the page language would be wrong.
  - The "missing translation" edge case can't produce a blank label, because the label doesn't depend on translation catalogs.
- **Alternatives considered**: Keep a single `target_language` variable: rejected, because it bakes in the two-language assumption.

## R5. Error-page text

- **Decision**:
  - `switch_error.html` uses `{% translate "Malayalam Speech Corpus" %}` in the `<title>` and eyebrow, and `{% translate "Home" %}` for the link. Both msgids already have Malayalam translations (`മലയാളം സംസാര ശേഖരം`, `മുഖം`).
  - `ERROR_INPUT_EXPLANATION` becomes the existing language-neutral msgid "Return to the page and use the save-language button."
  - The obsolete msgid "Return to the page and use the Malayalam or English save button." is removed from the catalog with `makemessages`, and `django.mo` is recompiled.
- **Rationale**: This meets FR-001 to FR-003 without new translations. A native-speaker review still happens at pull-request time, as `CONTRIBUTING.md` requires.
- **Alternatives considered**: A new msgid for the 400 explanation: rejected, because the existing neutral sentence fits and already has a translation.

## R6. Corpus-language design note

- **Decision**: Add a "Language design" section to `docs/architecture.md`, marked as guidance. It covers:
  - the difference between interface language and corpus language;
  - that future sentence, recording, review, and export records should carry a corpus-language code from the start;
  - that the site name and dataset location should come from per-corpus-language configuration;
  - that adding a corpus language needs a constitution amendment (FR-011).
- **Rationale**: This records the rule before the first data model exists, which is when it is cheapest to follow.
- **Alternatives considered**: A constitution amendment now: rejected as out of MVP scope (spec Assumptions).

## R7. Typography for new scripts

- **Decision**: Leave `site.css` unchanged. The contributor guide explains that:
  - the default font stack is Manjari-first;
  - `html[lang="en"]` overrides it;
  - a new script needs its own `html[lang="<code>"]` rule, a licensed font (Principle VI), and a line-height check at 360 px.
- **Rationale**: This follows the spec Assumption and avoids moving styling into settings.
