from urllib.parse import parse_qsl, urlencode, urlsplit, urlunsplit

from django.conf import settings


def is_supported(language: str | None) -> bool:
    return any(entry.code == language for entry in settings.INTERFACE_LANGUAGES)


def alternative_languages(current: str) -> list:
    return [entry for entry in settings.INTERFACE_LANGUAGES if entry.code != current]


def language_for_request(request) -> str:
    requested = request.GET.get("lang")
    if is_supported(requested):
        return requested

    saved = request.COOKIES.get(settings.LANGUAGE_COOKIE_NAME)
    if is_supported(saved):
        return saved
    return settings.LANGUAGE_CODE


# Error pages resolve the language exactly as normal pages do.
language_from_error_request = language_for_request


def with_language(url: str, language: str) -> str:
    parsed = urlsplit(url)
    query = dict(parse_qsl(parsed.query, keep_blank_values=True))
    query["lang"] = language
    return urlunsplit(
        (parsed.scheme, parsed.netloc, parsed.path, urlencode(query), parsed.fragment)
    )
