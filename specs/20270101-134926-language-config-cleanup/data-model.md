# Data Model: Language Configuration Clean-up

No database tables change. The entities below are settings values that are validated when settings load and again by a system check.

## InterfaceLanguage (settings entry)

Defined in `backend/config/languages.py`; the entries are listed once in `INTERFACE_LANGUAGES` in `backend/config/settings/base.py`.

| Field | Type | Rules | Current values |
| --- | --- | --- | --- |
| `code` | str | Not blank; unique in the list; used in `?lang=`, the cookie value, the form value, and the `lang` attribute | `ml`, `en` |
| `name` | str | Not blank; written in the language's own script; shown on the switch and used as the `LANGUAGES` name | `മലയാളം`, `English` |
| `switch_label` | str | Not blank; written in this language; the accessible name of the button that switches to it | `മലയാളത്തിലേക്ക് മാറി ഈ ബ്രൗസറിൽ ഓർമ്മിക്കുക`, `Switch to English and remember it on this browser` |

The entry is immutable (a frozen dataclass). The order of the list is the order in which switch options appear.

## Default interface language

- **Source**: `LANGUAGE_CODE` only. The current value is `ml`.
- **Rule**: It must equal the `code` of one entry.
- **Used when**: a request has no supported `?lang=` value and no supported cookie value. This applies to pages and to error pages.

## Derived value

- `LANGUAGES = [(entry.code, entry.name) for entry in INTERFACE_LANGUAGES]`. This is never edited by hand. The system check reports an error if it does not match the entries.

## Validation (FR-008)

This table is the full list of checks; FR-008 requires at least the first four rows.

Each failing rule produces one `ImproperlyConfigured` message at settings load, and the same text as system check `public_site.E001`. Every message ends with a pointer to the "Adding an interface language" section of `CONTRIBUTING.md`.

| Condition | Message starts with |
| --- | --- |
| The list is empty | `INTERFACE_LANGUAGES must list at least one language` |
| An entry's `code`, `name`, or `switch_label` is blank | `INTERFACE_LANGUAGES entry <n> has a blank <field>` |
| A code appears twice | `INTERFACE_LANGUAGES lists '<code>' more than once` |
| The default is not listed | `LANGUAGE_CODE '<code>' is not in INTERFACE_LANGUAGES` |
| `LANGUAGES` differs from the entries (system check only) | `LANGUAGES must be derived from INTERFACE_LANGUAGES` |

The number of entries is not limited.

## Corpus language (documented only)

This feature adds no fields or tables for it. The future design rules are in the language design note in `docs/architecture.md`.
