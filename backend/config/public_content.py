from dataclasses import dataclass
from urllib.parse import urlsplit

from django.core.exceptions import ImproperlyConfigured, ValidationError
from django.core.validators import URLValidator, validate_email


@dataclass(frozen=True)
class PublicContent:
    deletion_email: str
    dataset_url: str


def get_public_content(
    *,
    deletion_email: str,
    dataset_url: str,
    require_verified_deletion: bool,
) -> PublicContent:
    email = deletion_email.strip()
    url = dataset_url.strip()

    if email:
        try:
            validate_email(email)
        except ValidationError as exc:
            raise ImproperlyConfigured("DELETION_EMAIL must be a valid email address") from exc
        domain = email.rsplit("@", 1)[-1].lower()
        if require_verified_deletion and (
            domain in {"example.com", "example.net", "example.org"}
            or domain.endswith((".test", ".invalid", ".example"))
        ):
            raise ImproperlyConfigured(
                "DELETION_EMAIL cannot use a reserved example domain for public deployment"
            )
    elif require_verified_deletion:
        raise ImproperlyConfigured(
            "DELETION_EMAIL is required when DJANGO_REQUIRE_PUBLIC_CONTACT=1"
        )

    if url:
        try:
            URLValidator(schemes=["https"])(url)
        except ValidationError as exc:
            raise ImproperlyConfigured(
                "DATASET_URL must be an absolute HTTPS URL"
            ) from exc
        hostname = (urlsplit(url).hostname or "").lower()
        if hostname not in {"huggingface.co", "hf.co"}:
            raise ImproperlyConfigured(
                "DATASET_URL must use the huggingface.co or hf.co host"
            )

    return PublicContent(deletion_email=email, dataset_url=url)
