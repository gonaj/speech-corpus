"""Manifest of third-party items shipped with the public site.

``NOTICE.md`` and the open-source licenses page describe the same items. The
tests compare this list with ``backend/requirements.txt`` so a new dependency
cannot ship without a declaration. License texts are served only if they are
listed here, so no request can name an arbitrary file.
"""

from dataclasses import dataclass

from django.utils.translation import gettext_noop

THIRD_PARTY_PREFIX = "third-party:"
STATIC_PREFIX = "static:"


@dataclass(frozen=True)
class Item:
    name: str
    purpose: str
    license: str
    texts: tuple[tuple[str, str], ...] = ()
    url: str = ""
    package: str = ""


ITEMS = (
    Item(
        "Django",
        gettext_noop("Web framework that renders these pages"),
        "BSD-3-Clause",
        (
            ("Django license", THIRD_PARTY_PREFIX + "django-LICENSE"),
            ("Python license notices included with Django", THIRD_PARTY_PREFIX + "django-LICENSE.python"),
        ),
        package="django",
    ),
    Item(
        "Gunicorn",
        gettext_noop("Application server"),
        "MIT",
        (("Gunicorn license", THIRD_PARTY_PREFIX + "gunicorn-LICENSE"),),
        package="gunicorn",
    ),
    Item(
        "Psycopg",
        gettext_noop(
            "PostgreSQL database driver. It is used by this site and covered by the LGPL. "
            "It is installed unmodified, so you can replace it."
        ),
        "LGPL-3.0-only",
        (
            ("Psycopg license (LGPL-3.0)", THIRD_PARTY_PREFIX + "psycopg-LICENSE"),
            ("GNU GPL 3.0 text referenced by the LGPL", THIRD_PARTY_PREFIX + "gpl-3.0-LICENSE"),
        ),
        package="psycopg",
    ),
    Item(
        "asgiref",
        gettext_noop("Django support library"),
        "BSD-3-Clause",
        (("asgiref license", THIRD_PARTY_PREFIX + "asgiref-LICENSE"),),
        package="asgiref",
    ),
    Item(
        "sqlparse",
        gettext_noop("Django support library"),
        "BSD-3-Clause",
        (("sqlparse license", THIRD_PARTY_PREFIX + "sqlparse-LICENSE"),),
        package="sqlparse",
    ),
    Item(
        "packaging",
        gettext_noop("Gunicorn support library"),
        "Apache-2.0 OR BSD-2-Clause",
        (
            ("Apache-2.0 text", THIRD_PARTY_PREFIX + "packaging-LICENSE.APACHE"),
            ("BSD-2-Clause text", THIRD_PARTY_PREFIX + "packaging-LICENSE.BSD"),
        ),
        package="packaging",
    ),
    Item(
        "Manjari",
        gettext_noop("Malayalam typeface served with these pages"),
        "SIL Open Font License 1.1",
        (("Manjari license", STATIC_PREFIX + "public_site/fonts/OFL.txt"),),
        url="https://gitlab.com/smc/fonts/manjari",
    ),
    Item(
        "Python and Debian packages in the application image",
        gettext_noop("Runtime and libpq; each package keeps its own license in the image"),
        "PSF-2.0 and per-package Debian licenses",
        url="https://docs.python.org/3/license.html",
    ),
    Item(
        "Caddy",
        gettext_noop("Web server in front of the application, used unmodified"),
        "Apache-2.0",
        url="https://github.com/caddyserver/caddy/blob/master/LICENSE",
    ),
    Item(
        "PostgreSQL",
        gettext_noop("Database server, used unmodified"),
        "PostgreSQL License",
        url="https://www.postgresql.org/about/licence/",
    ),
)

SHIPPED_PACKAGES = {item.package for item in ITEMS if item.package}


def third_party_files() -> set[str]:
    return {
        ref[len(THIRD_PARTY_PREFIX):]
        for item in ITEMS
        for _, ref in item.texts
        if ref.startswith(THIRD_PARTY_PREFIX)
    }
