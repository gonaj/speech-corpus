# Quickstart: Validate the Public Information Site

These commands are the validation targets for the planned implementation. Run them from a fresh checkout after implementation; the planning phase does not create the application or CI workflow.

## Start and smoke-test

Prerequisites: Docker Engine or Docker Desktop with Compose v2 (`docker compose`), `curl`, `openssl` for the deployment check, and a browser. No production credentials are needed. To run Python checks outside Docker, also install Python 3.13 and the PostgreSQL client library (`libpq`; on macOS `brew install libpq`, on Debian or Ubuntu `apt install libpq5`) because the pure-Python Psycopg package loads it.

```sh
cp .env.example .env
docker compose config --quiet
docker compose up --build --wait
for path in / /guide /faq; do
  status=$(curl --silent --show-error --output /dev/null --write-out '%{http_code}' \
    "http://127.0.0.1:8000${path}?lang=en") || exit 1
  if [ "$status" != 200 ]; then
    printf 'Expected HTTP 200 for %s, got %s\n' "$path" "$status" >&2
    exit 1
  fi
done
docker compose exec -T app python manage.py test public_site
```

Expected: all pages return HTTP 200 directly, tests pass, Manjari and CSS load through Caddy, and only the Caddy entry point listens on the host. Record the elapsed time from copying the sample configuration to opening all three pages; limit is 15 minutes with prerequisites already installed (SC-004).

The request-level tests cover all signed-out routes, locale precedence and cookie persistence, and the dataset link's configured and unconfigured states. For rejected language saves, use a CSRF-enforcing Django test client and verify the status matrix in the [switch contract](./contracts/public-site.md#public-routes-and-language). In both languages, check the localized message, document language, and unchanged preference, including middleware rejections and a source language that differs from the saved choice.

## Verify the language and page contract

1. Open `/`, `/guide`, and `/faq` in a fresh browser: all three display Malayalam without sign-in. With cookies blocked, open the explicit `?lang=en` URL for each page. Confirm it opens in English, the share link works in another fresh browser, and the next public navigation link stays in English.
2. In a cookie-enabled browser, use the keyboard to activate the compact globe and English header control. Its accessible name must explain that English will be remembered. The resulting URL is `/guide?lang=en` and navigating to FAQ keeps English. Reopen the unqualified `/guide` and confirm it retains English.
3. Check header and footer navigation, link targets, language metadata, keyboard focus, reading order and contrast on all six page/language combinations at 360 px and 1280 px. Check 200% text zoom, mobile Safari and Chrome, and screen-reader navigation. Compare against [the shared layout contract](./contracts/public-site.md).
4. Review all five FAQ topics in both languages, including native-speaker review of the Malayalam copy. Check that published and private fields are not confused, license and SMC attribution are correct, and the deletion instructions distinguish the next release from older releases and copies. With no dataset URL set, verify there is no live dataset link; with a verified public release URL configured, verify its link resolves.
5. Ask at least five first-time visitors to find the Guide from Home and identify a recording-quality tip, then find the FAQ deletion channel and recall limits. Record each task separately; at least four must complete each task within two minutes without help (SC-002 and SC-003).

## Verify licenses and notices

1. Run `python backend/tools/check_licenses.py` after installing `backend/requirements.txt`. Expected: it passes for every locked package, and the only recorded exception is the justified LGPL Psycopg entry in `third-party/license-exceptions.json`.
2. Open `/licenses` in Malayalam and English at 360 px and 1280 px. Expected: the page lists this project's licenses and every declared third-party item with its license, each license text link returns `200` as plain text, the Manjari `OFL.txt` link works, and the footer on `/`, `/guide`, `/faq`, and `/licenses` links to the page in the active language.
3. Request an undeclared name such as `/licenses/text/license-exceptions.json`. Expected: `404`.
4. After `docker compose up --build --wait`, run `docker compose exec -T app ls /app /app/third-party`. Expected: `LICENSE`, `NOTICE.md`, and the declared license texts are present, `msgfmt` is not installed in the image, and `NOTICE.md`, `backend/public_site/licenses.py`, and `backend/requirements.txt` list the same packages.

## Verify production settings and CI

```sh
ci_secret=$(openssl rand -hex 64)
docker compose exec -T \
  -e DJANGO_SETTINGS_MODULE=config.settings.production \
  -e DJANGO_SECRET_KEY="$ci_secret" \
  -e DJANGO_ALLOWED_HOSTS=voice.example.test \
  app python manage.py check --deploy --fail-level WARNING
unset ci_secret
docker compose down
```

Expected: the deployment check passes with production settings and only the [two documented HSTS warnings](./research.md#merge-checks-and-public-launch-dependencies) silenced by ID, using disposable values. Production configuration must not fall back to development secrets or `DEBUG=True`. The deployment check is not a substitute for testing HTTPS and trusted proxy behavior on the deployed system.

Push to GitHub and inspect the `tests`, `dependency-audit`, `license-check`, and `deployment-check` jobs. The hosted repository maintainer must require all four checks for `main` and verify a PR with a failed required job cannot merge (SC-004). No repository admin permission or production access is needed for the local checks.

## Public launch gates

Apply all applicable [constitutional production gates](../../.specify/memory/constitution.md#development-and-release-gates), including the evidence below.

- Replace sample configuration. Verify the real deletion inbox receives a test request, and review bilingual privacy and deletion content. Do not publish a placeholder contact or an unverified release link.
- The production maintainer must restore an encrypted off-site backup in an isolated environment and record the restore date, backup ID, and integrity check result in the release checklist. Confirm nightly encrypted off-site backups, 30-day retention, and at least quarterly restore verification.
- The production maintainer must trigger an operational test alert and record its date, receipt, and result in the release checklist. Keep secrets and personal data out of the evidence.

Leave public launch blocked if required evidence is missing. Apply the constitution's separate broader MVP and first dataset release gates when those releases are ready.
