from urllib.parse import parse_qsl, urlencode, urlsplit, urlunsplit

from django.conf import settings


SUPPORTED_LANGUAGES = ("ml", "en")


def is_supported(language: str | None) -> bool:
    return language in SUPPORTED_LANGUAGES


def language_for_request(request) -> str:
    requested = request.GET.get("lang")
    if is_supported(requested):
        return requested

    saved = request.COOKIES.get(settings.LANGUAGE_COOKIE_NAME)
    if is_supported(saved):
        return saved
    return "ml"


def language_from_error_request(request) -> str:
    requested = request.GET.get("lang")
    if is_supported(requested):
        return requested
    saved = request.COOKIES.get(settings.LANGUAGE_COOKIE_NAME)
    if is_supported(saved):
        return saved
    return "ml"


def with_language(url: str, language: str) -> str:
    parsed = urlsplit(url)
    query = dict(parse_qsl(parsed.query, keep_blank_values=True))
    query["lang"] = language
    return urlunsplit(
        (parsed.scheme, parsed.netloc, parsed.path, urlencode(query), parsed.fragment)
    )
