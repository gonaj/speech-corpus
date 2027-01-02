from dataclasses import dataclass

from django.core.exceptions import ImproperlyConfigured


GUIDE = 'See "Adding an interface language" in CONTRIBUTING.md.'


@dataclass(frozen=True)
class InterfaceLanguage:
    code: str
    name: str
    switch_label: str


def language_configuration_errors(entries, default, languages=None) -> list[str]:
    """Return every problem with the interface language settings.

    Pass ``languages`` (the ``LANGUAGES`` setting) to also confirm that it is
    still derived from ``entries``.
    """
    entries = tuple(entries)
    problems = []
    if not entries:
        problems.append("INTERFACE_LANGUAGES must list at least one language.")
    seen = set()
    for number, entry in enumerate(entries, start=1):
        for field in ("code", "name", "switch_label"):
            if not str(getattr(entry, field, "") or "").strip():
                problems.append(f"INTERFACE_LANGUAGES entry {number} has a blank {field}.")
        if entry.code in seen:
            problems.append(f"INTERFACE_LANGUAGES lists '{entry.code}' more than once.")
        seen.add(entry.code)
    if entries and default not in seen:
        problems.append(f"LANGUAGE_CODE '{default}' is not in INTERFACE_LANGUAGES.")
    if languages is not None and list(languages) != [
        (entry.code, entry.name) for entry in entries
    ]:
        problems.append(
            "LANGUAGES must be derived from INTERFACE_LANGUAGES; do not edit it directly."
        )
    return [f"{problem} {GUIDE}" for problem in problems]


def validate_interface_languages(entries, default) -> tuple[InterfaceLanguage, ...]:
    entries = tuple(entries)
    problems = language_configuration_errors(entries, default)
    if problems:
        raise ImproperlyConfigured(problems[0])
    return entries
