# Quickstart: Validate Language Configuration Clean-up

## Prerequisites

Use the local setup in `CONTRIBUTING.md`: a `.venv` with `backend/requirements.txt` installed and compiled messages.

## 1. Automated checks

```sh
.venv/bin/python backend/manage.py compilemessages
.venv/bin/python backend/manage.py test public_site
.venv/bin/python backend/manage.py check --deploy --fail-level WARNING
```

All tests must pass (SC-003). The new tests cover:

- each invalid configuration failing in the validator and the system check, plus a wiring test proving `base.py` calls the validator at load and that loading fails when it raises (SC-004);
- `override_settings(LANGUAGE_CODE="en")` making a fresh visitor see English (User Story 2, scenario 2);
- a three-entry `INTERFACE_LANGUAGES` override making the switch offer two languages (FR-007);
- the error pages for 400, 403, and 405 containing only the page language, in both languages (SC-001);
- a saved cookie naming a language that is no longer configured falling back to the default, and a configured language with no translation catalog still showing its label (Edge Cases).

## 2. Invalid configuration stops the server

Temporarily set `LANGUAGE_CODE = "ta"` in `backend/config/settings/base.py`, then run:

```sh
cd backend && ../.venv/bin/gunicorn config.wsgi:application --bind 127.0.0.1:8001
```

**Expected**: the server exits with `ImproperlyConfigured: LANGUAGE_CODE 'ta' is not in INTERFACE_LANGUAGES …`. Running `manage.py check` also fails with the same message. Revert the change afterwards.

## 3. Visitor behaviour is unchanged

```sh
.venv/bin/python backend/manage.py runserver
```

- `/guide?lang=ml` shows an "English" button with the English `aria-label`. `/guide?lang=en` shows "മലയാളം" with the Malayalam label.
- Save the language, then reload: the choice is remembered, as before.

## 4. Error pages in each language

- Open `/language?lang=ml` and `/language?lang=en` (GET, which returns 405).
- **Expected**: the site name, title, explanation, and "Home" link are all in that language. There is no "Home / മുഖം". The Home link keeps the language.
- Submit the switch from a page after deleting the `csrftoken` cookie (403) and check the same.

## 5. Documentation review

A reviewer who didn't write the change reads `CONTRIBUTING.md` ("Adding an interface language") and `docs/architecture.md` ("Language design"). Without opening code, they should be able to list the steps and corpus-language rules in spec User Story 3 within 15 minutes (SC-005).
