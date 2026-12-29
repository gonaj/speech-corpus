# Contributing

## Scope and trust

Read the project [constitution](.specify/memory/constitution.md) and the relevant feature artifacts before changing behavior. Changes to consent, personal data, publication, deletion, audio, or the data model need explicit design coverage rather than an assumption in a pull request.

The website is Malayalam-first, and every user-facing string must be available in Malayalam and English. English is the gettext source language. Ask a native Malayalam speaker to review new or changed Malayalam content rather than relying on machine translation alone.

## Local setup

```sh
cp .env.example .env
docker compose up --build --wait
docker compose exec -T app python manage.py test public_site
```

For Python-only work, use Python 3.13, install the locked requirements, and compile the translation catalog:

```sh
uv pip compile backend/requirements.in --python-version 3.13 \
  --generate-hashes --output-file backend/requirements.txt
uv venv .venv --python 3.13
uv pip install --python .venv/bin/python --require-hashes \
  -r backend/requirements.txt
.venv/bin/python backend/manage.py compilemessages
.venv/bin/python backend/manage.py test public_site
```

## Translation workflow

Mark new shared strings in Python, templates, or validation responses for translation. Update the catalog from the repository root:

```sh
.venv/bin/python backend/manage.py makemessages -l ml \
  --ignore='.venv/*' --ignore='specs/*' \
  --ignore='.specify/*' --ignore='mvp-discussions/*'
```

Fill the Malayalam `msgstr` entries, then run:

```sh
.venv/bin/python backend/manage.py compilemessages
.venv/bin/python backend/manage.py test public_site
```

Do not remove an existing `msgid` merely to shorten text without checking every caller.

## Accessibility and visual checks

Before sending a UI change for review:

1. Check both languages at 360 px and 1280 px with 200% zoom.
2. Verify keyboard order, visible focus, labels, landmarks, and no horizontal scrolling.
3. Check normal and large text contrast.
4. Use a screen reader for new navigation, form, status, or error behavior.
5. Record reduced-motion behavior when an interaction moves.

Shared tokens and responsive behavior belong in `frontend/static/public_site/site.css`. Do not create competing page-level design systems.

## Tests and pull requests

Add request tests for public routes and their rejection paths. Keep the implementation and tests for an individual user story independently runnable. Do not weaken a deployment or security check to make CI pass.

Every pull request should state:

- which constitution principles it affects;
- the behavioral and security checks performed;
- how Malayalam and English were checked; and
- any launch or operational gate that remains pending.

CI must pass before merge. Protected branch checks are configured by a repository maintainer; a local green run does not create that policy.

## Licenses and third-party items

Before adding or upgrading a dependency, library, font, image, snippet, or other third-party asset, identify its license and check it against [Constitution Principle VI](.specify/memory/constitution.md):

- permissive licenses (MIT, BSD, Apache-2.0, ISC and similar) are allowed;
- weak copyleft (LGPL, MPL) needs a written justification in the plan and an entry in `third-party/license-exceptions.json`, and must be used unmodified with notices retained;
- GPL, AGPL, unlicensed, and use- or redistribution-restricting items must not be added without a recorded maintainer exception.

In the same pull request, record the license in the plan, update `NOTICE.md`, add the upstream license text under `third-party/`, add the item to `backend/public_site/licenses.py` (which feeds the `/licenses` page), and run:

```sh
.venv/bin/python backend/tools/check_licenses.py
```

CI's `license-check` job and a test comparing `backend/requirements.txt` with the manifest fail when an item is missing. Reviewers block changes that omit the license check or the `NOTICE.md` update.

## Secrets and production data

Never commit `.env` or production credentials, email addresses from real contributors, access tokens, or copies of private recordings. Use the checked-in `.env.example` for placeholders. Do not use production data in local development; use anonymized or synthetic fixtures when later features need data.
