from django.conf import settings
from django.http import HttpResponseRedirect
from django.shortcuts import render
from django.urls import reverse
from django.utils import translation
from django.utils.translation import gettext as _, gettext_noop
from django.views.decorators.cache import never_cache

from .localization import is_supported, language_from_error_request, with_language
from .views import PAGE_ROUTES


ERROR_METHOD_TITLE = gettext_noop("This action needs a form submission")
ERROR_METHOD_EXPLANATION = gettext_noop(
    "Return to the page and use the save-language button."
)
ERROR_INPUT_TITLE = gettext_noop("The language change was not accepted")
ERROR_INPUT_EXPLANATION = gettext_noop(
    "Return to the page and use the Malayalam or English save button."
)
ERROR_CSRF_TITLE = gettext_noop("The language choice could not be saved")
ERROR_CSRF_EXPLANATION = gettext_noop(
    "Return to the page and submit the save-language button again."
)


def _error(request, status: int, title: str, explanation: str):
    language = language_from_error_request(request)
    response = render(
        request,
        "public_site/switch_error.html",
        {
            "page_language": language,
            "page_key": "language",
            "error_title": _(title),
            "error_explanation": _(explanation),
        },
        status=status,
    )
    response["Cache-Control"] = "private, no-store, max-age=0"
    if status == 405:
        response["Allow"] = "POST"
    return response


@never_cache
def save_language(request):
    if request.method != "POST":
        with translation.override(language_from_error_request(request)):
            return _error(
                request,
                405,
                ERROR_METHOD_TITLE,
                ERROR_METHOD_EXPLANATION,
            )

    page_key = request.POST.get("page", "")
    target_language = request.POST.get("language", "")
    if page_key not in PAGE_ROUTES or not is_supported(target_language):
        with translation.override(language_from_error_request(request)):
            return _error(
                request,
                400,
                ERROR_INPUT_TITLE,
                ERROR_INPUT_EXPLANATION,
            )

    response = HttpResponseRedirect(
        with_language(reverse(PAGE_ROUTES[page_key]), target_language)
    )
    response.status_code = 303
    response["Cache-Control"] = "private, no-store, max-age=0"
    response.set_cookie(
        settings.LANGUAGE_COOKIE_NAME,
        target_language,
        max_age=settings.LANGUAGE_COOKIE_AGE,
        path="/",
        secure=settings.LANGUAGE_COOKIE_SECURE,
        httponly=True,
        samesite="Lax",
    )
    return response


@never_cache
def csrf_failure(request, reason: str = ""):
    with translation.override(language_from_error_request(request)):
        return _error(
            request,
            403,
            ERROR_CSRF_TITLE,
            ERROR_CSRF_EXPLANATION,
        )
