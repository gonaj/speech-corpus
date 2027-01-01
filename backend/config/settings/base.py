import os
from pathlib import Path

from config import languages
from config.public_content import get_public_content


BACKEND_DIR = Path(__file__).resolve().parents[2]
REPOSITORY_DIR = BACKEND_DIR.parent
THIRD_PARTY_DIR = REPOSITORY_DIR / "third-party"

SECRET_KEY = os.environ.get("DJANGO_SECRET_KEY", "development-only-secret-change-me")
DEBUG = False
ALLOWED_HOSTS = [
    host.strip()
    for host in os.environ.get("DJANGO_ALLOWED_HOSTS", "").split(",")
    if host.strip()
]

INSTALLED_APPS = [
    "django.contrib.contenttypes",
    "django.contrib.staticfiles",
    "public_site",
]

MIDDLEWARE = [
    "django.middleware.security.SecurityMiddleware",
    "django.middleware.clickjacking.XFrameOptionsMiddleware",
    "django.middleware.common.CommonMiddleware",
    "django.middleware.csrf.CsrfViewMiddleware",
]

ROOT_URLCONF = "config.urls"
WSGI_APPLICATION = "config.wsgi.application"

TEMPLATES = [
    {
        "BACKEND": "django.template.backends.django.DjangoTemplates",
        "DIRS": [REPOSITORY_DIR / "frontend" / "templates"],
        "APP_DIRS": True,
        "OPTIONS": {
            "context_processors": [
                "django.template.context_processors.request",
            ],
        },
    },
]

DATABASES = {
    "default": {
        "ENGINE": "django.db.backends.postgresql",
        "NAME": os.environ.get("POSTGRES_DB", "speech_corpus"),
        "USER": os.environ.get("POSTGRES_USER", "speech_corpus"),
        "PASSWORD": os.environ.get("POSTGRES_PASSWORD", "speech_corpus_dev"),
        "HOST": os.environ.get("POSTGRES_HOST", "db"),
        "PORT": os.environ.get("POSTGRES_PORT", "5432"),
    }
}

# Interface languages: edit only LANGUAGE_CODE and INTERFACE_LANGUAGES.
# See "Adding an interface language" in CONTRIBUTING.md.
LANGUAGE_CODE = "ml"
INTERFACE_LANGUAGES = languages.validate_interface_languages(
    [
        languages.InterfaceLanguage(
            code="ml",
            name="മലയാളം",
            switch_label="മലയാളത്തിലേക്ക് മാറി ഈ ബ്രൗസറിൽ ഓർമ്മിക്കുക",
        ),
        languages.InterfaceLanguage(
            code="en",
            name="English",
            switch_label="Switch to English and remember it on this browser",
        ),
    ],
    LANGUAGE_CODE,
)
LANGUAGES = [(entry.code, entry.name) for entry in INTERFACE_LANGUAGES]
USE_I18N = True
USE_TZ = True
TIME_ZONE = "Asia/Kolkata"
LOCALE_PATHS = [REPOSITORY_DIR / "frontend" / "locale"]

STATIC_URL = "/static/"
STATICFILES_DIRS = [REPOSITORY_DIR / "frontend" / "static"]
STATIC_ROOT = Path(os.environ.get("STATIC_ROOT", REPOSITORY_DIR / "staticfiles"))

DEFAULT_AUTO_FIELD = "django.db.models.BigAutoField"
DATA_UPLOAD_MAX_MEMORY_SIZE = 1_048_576

LANGUAGE_COOKIE_NAME = "corpus_language"
LANGUAGE_COOKIE_AGE = 365 * 24 * 60 * 60
LANGUAGE_COOKIE_SECURE = os.environ.get("DJANGO_LANGUAGE_COOKIE_SECURE", "0") == "1"
CSRF_FAILURE_VIEW = "public_site.switch.csrf_failure"

PUBLIC_CONTENT = get_public_content(
    deletion_email=os.environ.get("DELETION_EMAIL", ""),
    dataset_url=os.environ.get("DATASET_URL", ""),
    require_verified_deletion=os.environ.get("DJANGO_REQUIRE_PUBLIC_CONTACT", "0") == "1",
)

SECURE_CONTENT_TYPE_NOSNIFF = True
SECURE_REFERRER_POLICY = "strict-origin-when-cross-origin"
X_FRAME_OPTIONS = "DENY"
SECURE_CROSS_ORIGIN_OPENER_POLICY = "same-origin"

