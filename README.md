# Malayalam Speech Corpus

A Gonaj project to build an open Malayalam speech dataset from clear volunteer recordings. Approved, consented recordings that are not hidden or deleted are intended for versioned releases.

This is a **separate and unaffiliated** project from Swathanthra Malayalam Computing's Malayalam Speech Corpus. The earlier SMC project inspired this work and is credited as its inspiration.

## Current public scope

The repository currently contains:

- a bilingual Malayalam/English Home page, contribution Guide, FAQ, and open-source licenses page (`/licenses`, linked from every footer);
- a shared mobile-first page layout, language switch, typography, and colour system;
- a Docker Compose development stack using Django, PostgreSQL, and Caddy; and
- automated tests, dependency auditing, a dependency license check, and Django deployment checks.

Sign-in, recording, review, account deletion processing, dataset publishing, and the community goal counter are separate planned features and are not implemented here.

## License

- **Source code:** [MIT License](LICENSE).
- **Dataset:** the planned dataset uses **CC BY-SA 4.0**. This applies to the dataset, not to the source code.
- **Gonaj name and logo:** not covered by the MIT License or any other license here. See [NOTICE.md](NOTICE.md).
- **Spec-driven development:** this project uses [GitHub Spec Kit](https://github.com/github/spec-kit). Its workflow files keep Spec Kit's own MIT license; see [NOTICE.md](NOTICE.md).

## Repository layout

```text
backend/     Django settings, public-site routes, language handling, tests, and tools/ (CI license check)
frontend/    Shared templates, browser assets, the Manjari font, and translations
deploy/      Caddy configuration
third-party/ Upstream license texts and recorded license exceptions (see NOTICE.md)
docs/        Architecture and operations documentation
specs/       Spec Kit feature records
```

## Prerequisites

- Docker Engine or Docker Desktop with `docker compose`;
- `curl` for the smoke test;
- Git; and
- for Python work outside Docker, the PostgreSQL client library (`libpq`; on macOS `brew install libpq`, on Debian or Ubuntu `apt install libpq5`).

No production credential is needed for local development.
If local port 8000 is already occupied, set `HOST_PORT=18080` in `.env` and replace
the port in the URLs and smoke test below.

## Start locally

```sh
cp .env.example .env
docker compose config --quiet
docker compose up --build --wait
```

Open:

- `http://127.0.0.1:8000/`
- `http://127.0.0.1:8000/guide`
- `http://127.0.0.1:8000/faq`

The fresh-checkout default is Malayalam. Add `?lang=en` for English. The compact header control switches to the other language and remembers that choice for links without an explicit language.

The Compose stack exposes only Caddy on loopback port 8000. PostgreSQL data stays in the `postgres_data` volume.

## Smoke test and tests

```sh
for path in / /guide /faq; do
  status=$(curl --silent --show-error --output /dev/null --write-out '%{http_code}' \
    "http://127.0.0.1:8000${path}?lang=en") || exit 1
  test "$status" = 200 || exit 1
done

docker compose exec -T app python manage.py test public_site
```

Stop the stack with `docker compose down`. Add `--volumes` only when intentionally discarding the local database.

## CI

GitHub Actions runs four required workflows:

- `tests`: request, language, and content tests;
- `dependency-audit`: `pip-audit` against the hash-locked runtime requirements;
- `license-check`: fails on a locked dependency whose license Principle VI disallows or that lacks a recorded exception (`python backend/tools/check_licenses.py`); and
- `deployment-check`: Django's deployment checks against production settings and disposable values.

A maintainer must configure these workflow jobs as required checks on `main`.

## Maintainer documentation

- [Contributing](CONTRIBUTING.md)
- [Security reports](SECURITY.md)
- [Architecture and interfaces](docs/architecture.md)
- [Operations and release gates](docs/operations.md)

## Dataset status

The intended Hugging Face dataset name is `gonaj/malayalam-speech-corpus`, with a documented fallback under the `gonaj` organization. No public dataset is linked until a maintainer configures and verifies a release URL. The FAQ and dataset card must continue to distinguish this project from SMC's project.

## Font

The repository includes Manjari regular and bold from the [Manjari Project](https://gitlab.com/smc/fonts/manjari), distributed under the SIL Open Font License. See [the bundled license notice](frontend/static/public_site/fonts/OFL.txt).
