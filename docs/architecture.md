# Architecture

## Boundaries

The repository is one monorepo with two application areas:

- `backend/` owns Django settings, route resolution, language precedence, CSRF handling, public content validation, test code, and the future authenticated and publishing flows.
- `frontend/` owns shared templates, page copy, translations, CSS, browser assets, and the bundled Manjari font.

Django resolves templates and static source files directly from `frontend/`; there is no independent frontend runtime. `backend/public_site/` provides the exact view context recorded in the [public-site contract](../specs/20261227-193850-public-information-site/contracts/public-site.md). Templates must not interpret raw request parameters or invent navigation destinations.

## Request flow

1. Caddy accepts the only host-published port and serves `/static/*` from the read-only frontend asset mount.
2. Other requests reach Gunicorn and Django on the private Compose network.
3. `public_site.views` resolves the page language from an explicit supported `lang` query, then the one-year language cookie, then `LANGUAGE_CODE` (Malayalam). "Supported" means listed in `INTERFACE_LANGUAGES`. Language-switch error pages use the same order.
4. Opening an explicit language URL never rewrites the saved preference.
5. The compact header control offers every configured language except the current one. Each button is a CSRF-protected POST that switches to that language and remembers it by default.
6. `public_site.switch` allowlists route keys and locales, uses a named URL for the redirect, and never accepts a caller-provided return URL.

An invalid form returns localized HTML `400`, a CSRF rejection returns localized HTML `403`, and an unsupported method that reaches the view returns localized HTML `405` with `Allow: POST`. CSRF checks occur before the view; a tokenless unsafe request therefore returns `403`.

The pages do not read the database. PostgreSQL is included so later backend features use the same development and CI baseline.

## Configuration

`DELETION_EMAIL` and optional `DATASET_URL` are parsed and validated at settings load. The deletion address must be an email; a dataset URL must be HTTPS and use a Hugging Face host. Production content must not launch with a missing or placeholder contact. The app performs no outbound lookup for either value while rendering.

The app refuses to load invalid required production contact or URL values. Local and CI values are examples, not evidence that an address is owned or a release exists.

Interface languages are set in `backend/config/settings/base.py` and nowhere else:

- `INTERFACE_LANGUAGES` is the only list of languages. Each `InterfaceLanguage` entry has a `code`, a `name` in its own language, and a `switch_label`.
- `LANGUAGE_CODE` is the only default language and must be a listed code.
- `LANGUAGES` is derived from `INTERFACE_LANGUAGES` and is never edited directly.

Both settings are validated at settings load, so Gunicorn and `manage.py` refuse to start with an invalid list or default. The `public_site.E001` system check reports the same message in `manage.py check` and CI, and also rejects a hand-edited `LANGUAGES`. The contract is in [language configuration](../specs/20270101-134926-language-config-cleanup/contracts/language-configuration.md), and the steps to add a language are in [CONTRIBUTING.md](../CONTRIBUTING.md#adding-an-interface-language).

## Modules

- `backend/config/languages.py` defines `InterfaceLanguage` and `validate_interface_languages()`, which the settings call and which raises `ImproperlyConfigured` on the first problem. It also defines `language_configuration_errors()`, which returns every problem message and is shared by settings validation and the system check.
- `backend/public_site/checks.py` defines the `public_site.E001` system check. `backend/public_site/apps.py` registers it when the app is ready.
- `backend/public_site/localization.py` resolves the request language (`language_for_request()`; `language_from_error_request` is the same function) and provides `alternative_languages()`, the configured languages other than the current one.
- `backend/public_site/views.py` passes those languages to templates as `switch_languages`. See the contract's [View context](../specs/20270101-134926-language-config-cleanup/contracts/language-configuration.md#view-context).

## Security boundaries

Production runs the backend behind Caddy. The Django and PostgreSQL services have no host-published port. Caddy applies a same-origin CSP, no-embedding policy, and a permissions policy denying microphone, camera, and geolocation for this public slice. Production settings enable HTTPS redirect, HSTS, secure cookies, proxy trust, strict hosts, and frame denial.

The language POST is the only state-changing public request. It writes only a one-value first-party preference and has no account relationship. It does not collect a deletion request. Language-specific URLs remain directly shareable and never need the preference cookie.

## Interface changes

Use the stable page keys `home`, `guide`, `faq`, and `licenses` and their paths `/`, `/guide`, `/faq`, and `/licenses`. Keep the version for each configured language on the same path and use `?lang=` for a shared, deterministic page state. FAQ fragment IDs `privacy`, `license`, and `deletion` are part of the shared navigation contract.

See the implementation [data model](../specs/20261227-193850-public-information-site/data-model.md) before adding configuration or persistent state.

## Language design

This section is guidance for future features, not a binding rule.

- An **interface language** is a language the pages are shown in. Adding one is a configuration change; see [CONTRIBUTING.md](../CONTRIBUTING.md#adding-an-interface-language).
- A **corpus language** is a language in which sentences are recorded. Today the only corpus language is Malayalam.
- Future sentence, recording, review, and dataset-export records should carry a corpus-language code from the start, even while Malayalam is the only value. Adding the field later would mean migrating published data.
- The site name and the dataset location should come from per-corpus-language configuration, not from fixed text.
- The constitution defines the project as a Malayalam speech corpus, so adding a corpus language needs a constitution amendment first.

## Licenses

`backend/public_site/licenses.py` is the manifest of third-party items shipped with the site. It drives the `/licenses` page and the allowlist for `/licenses/text/<filename>`, which serves only declared files from `third-party/` as plain text. A test compares the manifest with `backend/requirements.txt`, and `backend/tools/check_licenses.py` (CI `license-check`) fails on disallowed licenses. `LICENSE`, `NOTICE.md`, and `third-party/` are copied into the application image so notices ship with it. Keep the manifest, `NOTICE.md`, and the plan's third-party table in sync when a dependency changes.
