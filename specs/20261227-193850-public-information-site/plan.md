# Implementation Plan: Public Information Site

**Git branch**: `main` | **Spec Kit feature ID**: `20261227-193850-public-information-site` | **Date**: 2026-12-27 | **Spec**: [spec.md](./spec.md)

## Summary

Deliver signed-out Home, Guide, and FAQ with one mobile-first bilingual shell. Django renders templates from `frontend/`; `backend/` owns routing, language selection, settings, and tests. Establish the Docker Compose development stack and required GitHub CI checks. No account, contribution, deletion-processing, publishing, or community counter code is included.

## Technical Context

**Language/Version**: Python 3.13; semantic HTML and CSS; no frontend build or JavaScript dependency.

**Primary Dependencies**: Django 5.2 LTS, Gunicorn, Psycopg 3 (pure-Python package with the system `libpq5`), PostgreSQL 17, Caddy 2, and Docker Compose v2. Pin supported patches and hash-lock Python dependencies; use GitHub Actions, `pip-audit`, a dependency license check, and Dependabot.

**Storage**: Checked-in templates and translation catalogs. PostgreSQL is the app baseline, but no public-site tables are introduced and page rendering does not query the database. The site writes only a language preference cookie apart from Django's CSRF cookie.

**Testing**: Django request/response and deployment settings tests, Compose smoke test, bilingual accessibility and content walkthroughs, and required CI status checks.

**Target Platform**: Linux containers locally and in CI; eventual Caddy HTTPS front door on the project VPS. Browser validation covers phone and desktop, including mobile Safari and Chrome.

**Project Type**: Server-rendered web app in one repository with separate backend and frontend directories.

**Performance Goals**: No database reads or third-party assets to render a public page; clean-checkout setup in 15 minutes with prerequisites already installed (SC-004).

**Constraints**: WCAG 2.2 AA, 360 px minimum layout, Malayalam-first, first-party Manjari assets with upstream license, no real credentials for local/CI, and Caddy as the only published container service.

**Scale/Scope**: Three content pages plus an open-source licenses page, two languages, one visual system. No JSON API or new dataset storage.

## Constitution Check

| Gate | Phase 0 entry check | Phase 1 design evidence |
| --- | --- | --- |
| I. Consent and privacy | Inform only; no contributor data collection or signup. | [Public site contract](./contracts/public-site.md) covers participation data, publication fields, email deletion requests, and limits. A verified inbox and privacy review are public-launch prerequisites. |
| II. Review before publication | No pipeline, moderation, or release actions. | Bilingual FAQ and README identify the project separately and credit SMC. The FAQ describes approved, consented, versioned releases and CC BY-SA 4.0; the dataset card and export verification remain first-release gates. |
| III. Bilingual design | One shared shell and visual system, full Malayalam/English content. | [Contract](./contracts/public-site.md) specifies language precedence, the combined switch-and-remember header control, and localized switch errors. [Validation guide](./quickstart.md) covers explicit cookie-free links, the remembered switch, error language, contrast, layout, keyboard and screen readers, and native-speaker review. |
| IV. Secure by default | No protected actions; local-only listener and no production secrets in development. | Caddy owns the public edge; production settings enforce HTTPS and secure cookies. Saving language uses Django CSRF protection, including on requests rejected before method handling. No admin, authentication, audio, or upload surfaces are exposed. |
| V. Documented and verifiable | Plan includes tests, documentation, and CI. | README and interface documentation travel with implementation; CI requires tests, dependency audit, and deployment checks. The repository requires a maintainer to configure required checks. |
| VI. Licensing and third-party compliance | Every dependency and asset has a recorded license; weak copyleft is justified; no GPL, AGPL, or unlicensed item ships. | The [third-party licenses](#third-party-licenses) table below records each item. `NOTICE.md`, `third-party/`, the bilingual `/licenses` page and its footer link, notices copied into the application image, and a failing CI `license-check` job implement the principle. |
| Architecture and release gates | Use the constitutional stack with no independent frontend runtime. | The source layout and rendering contract separate frontend assets and templates from backend routing/settings. The production maintainer records a successful encrypted off-site backup restore, a successful alert delivery test, and the retention and restore schedule before public launch. The broader MVP and first dataset release retain their separate gates. |

**Gate status**: Pass for planning and design after the licensing findings were addressed (see [third-party licenses](#third-party-licenses)). Operational and release gates require evidence during implementation and before launch, not merely this plan.

## Third-party licenses

Checked against Constitution Principle VI for distribution of the code under MIT and the dataset under CC BY-SA 4.0. Versions are the hash-locked releases in `backend/requirements.txt` and the image tags in `Dockerfile` and `compose.yaml`; re-check when any is upgraded.

| Item | License | Treatment |
| --- | --- | --- |
| Django 5.2 | BSD-3-Clause (plus Python-license notices) | Permissive; text in `third-party/django-LICENSE` and `django-LICENSE.python`. |
| Gunicorn 23 | MIT | Permissive; `third-party/gunicorn-LICENSE`. |
| asgiref | BSD-3-Clause | Permissive; `third-party/asgiref-LICENSE`. |
| sqlparse | BSD-3-Clause | Permissive; `third-party/sqlparse-LICENSE`. |
| packaging | Apache-2.0 OR BSD-2-Clause | Permissive; both texts kept. |
| **Psycopg 3** | **LGPL-3.0-only (weak copyleft)** | **Justified exception.** It is the PostgreSQL driver Django supports for the constitutional PostgreSQL baseline. It is installed unmodified, dynamically uses the system `libpq`, and can be replaced, so the application stays MIT-licensed. Its text is in `third-party/psycopg-LICENSE`, it is listed on `/licenses`, and the entry in `third-party/license-exceptions.json` is checked by CI. The pure-Python package is chosen over `psycopg-binary`, whose Linux wheels vendor OpenSSL, Kerberos, OpenLDAP and other libraries without shipping their notices. |
| Manjari fonts | SIL Open Font License 1.1 | Permissive for bundling; `OFL.txt` stays beside the fonts and is linked from `/licenses`. |
| Python 3.13 slim image and Debian packages (including `libpq5`) | PSF-2.0 and per-package Debian licenses | Used unmodified; each package keeps its copyright file in `/usr/share/doc/*/copyright`. |
| `gettext` | GPL-3.0-or-later | Build-time only in a separate stage to compile `.mo` files; not shipped in the final image, so no GPL component is added to the product. |
| Caddy 2 | Apache-2.0 | Unmodified upstream image; listed in `NOTICE.md` and `/licenses`. |
| PostgreSQL 17 | PostgreSQL License | Unmodified upstream image; listed in `NOTICE.md` and `/licenses`. |

CI and developer tooling (GitHub Actions, `pip-audit`, Spec Kit) is not distributed with the product. Spec Kit's MIT license is kept in `third-party/spec-kit-LICENSE`.

## Project Structure

### Documentation (this feature)

```text
specs/20261227-193850-public-information-site/
├── spec.md
├── plan.md
├── research.md
├── data-model.md
├── quickstart.md
└── contracts/
    └── public-site.md
```

### Source Code (repository root)

```text
.github/
├── dependabot.yml
└── workflows/ci.yml
backend/
├── manage.py
├── requirements.in
├── requirements.txt
├── config/                 # Settings, URLs, WSGI
├── tools/check_licenses.py  # CI dependency license check
└── public_site/            # Views, language selection, licenses page, and tests
frontend/
├── templates/public_site/  # Base, shared partials, and three pages
├── static/public_site/     # Design tokens, CSS and licensed font assets
└── locale/ml/             # Malayalam Django translation catalog
deploy/
└── Caddyfile              # Local proxy and public static asset routing
compose.yaml
Dockerfile
LICENSE
NOTICE.md
third-party/              # Upstream license texts and recorded exceptions
.env.example
README.md
```

**Structure Decision**: Django loads frontend templates, static sources and translations directly. Caddy serves only the public static asset subtree and proxies application requests. Keep the locale resolver and page registry in `backend/public_site/`; expose only the minimal view context defined by the [contract](./contracts/public-site.md). No constitutional exception is needed.
