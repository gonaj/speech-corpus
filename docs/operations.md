# Operations

## Local operation

```sh
cp .env.example .env
docker compose config --quiet
docker compose up --build --wait
docker compose ps
docker compose logs app caddy
docker compose down
```

Only Caddy is published on `127.0.0.1:8000`. The database is internal and persists in the `postgres_data` volume. Do not add `ports:` to `app` or `db`, and do not use production secrets in local development.

If startup fails:

1. Inspect `docker compose ps` and the failed service's health details.
2. Read app, database, and Caddy logs without sharing secret-bearing output.
3. Check `.env`, `POSTGRES_*`, allowed hosts, and the app URL.
4. Re-run `docker compose config --quiet` before rebuilding.

## Required CI checks

The hosted repository must configure these jobs as required on `main`:

- `tests`
- `dependency-audit`
- `license-check`
- `deployment-check`

After the workflows run, a maintainer with repository administration access should:

1. Add all four as required status checks on the `main` branch ruleset.
2. Require them after a branch is up to date.
3. Open a test pull request with a deliberately failing check, verify the merge is blocked, then close it.
4. Record the repository and date in the release evidence.

Do not report the gate as passed without evidence from the hosted repository.

## Dependency and image updates

Dependabot opens weekly update pull requests for the Python dependencies in `backend/`, the `Dockerfile` base image, the images in `compose.yaml`, and the GitHub Actions in `.github/workflows/`. Python updates are re-checked by CI (`dependency-audit` and `license-check`). CI does not inspect images or Actions, so a reviewer must also check each image or asset bump by hand:

1. Confirm the new version's license is still allowed by [Constitution Principle VI](../.specify/memory/constitution.md).
2. Update `NOTICE.md` and the manifest in `backend/public_site/licenses.py` (which feeds the `/licenses` page) if the item, its version, or its license changed.
3. Rebuild with `docker compose up --build --wait` and run the tests before merging.

Rebuild and redeploy images at least monthly to pick up base-image fixes.

### Planned stack upgrades

The MVP runs on **Django 5.2 LTS, Python 3.13, and PostgreSQL 17** on purpose. Dependabot is configured to skip major updates of these three (Django 6.x, Python 3.14 and later, PostgreSQL 18 and later) and still proposes their minor and patch releases, which carry the security fixes. Because nothing now announces a major release, review the support windows yourself and schedule upgrades before they lapse:

| Component | Supported until | Plan an upgrade before |
| --- | --- | --- |
| Django 5.2 LTS | April 2028 (extended security support) | Late 2027 |
| Python 3.13 | About October 2029 | Early 2029 |
| PostgreSQL 17 | November 2029 (final release) | Mid 2029 |

Treat each major upgrade as its own pull request: read the release notes, check that every dependency and the other two components support it (for example, Django must support the new Python version, and the PostgreSQL driver must support the new server), re-check licenses, run the full CI and the Compose smoke test, and update `plan.md`. A PostgreSQL major upgrade is easiest while the database holds no contributor data; once it does, it needs a dump-and-restore or `pg_upgrade` plan and a tested restore.

## Production configuration and proxy

Use `config.settings.production`. Supply a long random `DJANGO_SECRET_KEY`, exact `DJANGO_ALLOWED_HOSTS`, exact HTTPS `DJANGO_CSRF_TRUSTED_ORIGINS`, and `DJANGO_REQUIRE_PUBLIC_CONTACT=1`.

Set `DELETION_EMAIL` to a verified Gonaj inbox and test its delivery. Set `DATASET_URL` only after verifying an HTTPS Hugging Face release. Caddy must be the trusted public edge and must not allow direct bypass to Gunicorn or PostgreSQL. Keep `SECURE_PROXY_SSL_HEADER` only while Caddy sanitizes `X-Forwarded-Proto` and Django is unreachable around it.

Production cookies use Secure, HTTPS redirects, and a short initial HSTS period. Raise HSTS only after confirming HTTPS. Do not enable preload in this release. The public Caddy policy permits same-origin styles, fonts, scripts, and forms; it denies embedding, object loading, microphone, camera, and geolocation.

**Before the first public launch, test backup and restore even if PostgreSQL starts with a fresh volume.** Initialize the database, take an encrypted off-site backup using the production backup process, and restore it into an isolated environment. Verify the restored data and record the result in the [public launch evidence](#public-launch-evidence) before opening the site to visitors.

## Public launch evidence

The production maintainer records the following before public launch:

| Gate | Required evidence |
| --- | --- |
| Deletion contact | Date, address ownership, and a delivered test request |
| Bilingual copy | Native Malayalam review plus checked English content for privacy, deletion, license, and SMC distinction |
| Backup restore | Date, encrypted backup ID, isolated restore command/result, and integrity check |
| Alerts | Date, triggered test event, recipient, and successful receipt |
| Security configuration | `check --deploy --fail-level WARNING`, current response headers, and external exposure check |
| Retention | Confirmation of nightly encrypted off-site backups, 30-day retention, and quarterly restore verification |
| Required CI | Hosted branch-protection evidence for the four checks |
| Open-source licenses | The footer links to `/licenses` in both languages; `NOTICE.md`, `backend/public_site/licenses.py`, `backend/requirements.txt`, and the image agree; `docker run --rm --entrypoint ls <image> /app /app/third-party` shows `LICENSE`, `NOTICE.md`, and the license texts; the Manjari `OFL.txt` is served; `license-check` passes with no unrecorded exception |

Keep secrets and personal data out of evidence. A pending item blocks public launch and should be marked pending rather than silently passed.

The broader MVP launch has additional account, audio, consent, backup, and device gates. The first dataset release has separate consent, license, attribution, metadata allowlist, and removal checks. This public-site release does not satisfy or waive them.

## Incident runbook

1. **Contain:** Stop the affected application service if necessary while Caddy serves a maintenance response.
2. **Rotate:** Replace Django, database, email, OAuth, Hugging Face, backup, and SSH credentials as applicable. Rotating the Django secret ends existing sessions.
3. **Investigate:** Preserve logs with personal data redacted. Review access, changed files, requests, and time ranges.
4. **Recover:** If compromise is possible, rebuild from trusted source and images; restore only from a verified pre-incident backup.
5. **Notify:** Follow applicable legal and privacy advice for affected contributors.
6. **Record:** Write the incident, evidence, decisions, and follow-up tasks.

Use the private reporting path in [SECURITY.md](../SECURITY.md). Keep security reports, credentials, and contributor data out of public issues.
