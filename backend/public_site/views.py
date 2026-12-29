from django.conf import settings
from django.http import FileResponse, Http404
from django.templatetags.static import static
from django.urls import reverse
from django.views.decorators.cache import never_cache
from django.views.decorators.http import require_GET
from django.shortcuts import render
from django.utils import translation
from django.utils.translation import gettext

from .licenses import ITEMS, STATIC_PREFIX, THIRD_PARTY_PREFIX, third_party_files
from .localization import language_for_request, with_language


PAGE_ROUTES = {
    "home": "public_site:home",
    "guide": "public_site:guide",
    "faq": "public_site:faq",
    "licenses": "public_site:licenses",
}
PAGE_TEMPLATES = {
    "home": "public_site/home.html",
    "guide": "public_site/guide.html",
    "faq": "public_site/faq.html",
    "licenses": "public_site/licenses.html",
}


def page_context(request, page_key: str, language: str) -> dict:
    page_urls = {
        key: with_language(reverse(route), language)
        for key, route in PAGE_ROUTES.items()
    }
    alternate_language = "en" if language == "ml" else "ml"
    return {
        "page_key": page_key,
        "page_language": language,
        "target_language": alternate_language,
        "page_urls": page_urls,
        "switch_url": with_language(
            reverse("public_site:save-language"), language
        ),
        "deletion_email": settings.PUBLIC_CONTENT.deletion_email,
        "dataset_url": settings.PUBLIC_CONTENT.dataset_url,
    }


@never_cache
@require_GET
def public_page(request, page_key: str, extra=None):
    language = language_for_request(request)
    with translation.override(language):
        context = page_context(request, page_key, language)
        if extra:
            context.update(extra())
        return render(request, PAGE_TEMPLATES[page_key], context)


def home(request):
    return public_page(request, "home")


def guide(request):
    return public_page(request, "guide")


def faq(request):
    return public_page(request, "faq")


def _license_rows() -> list[dict]:
    rows = []
    for item in ITEMS:
        texts = []
        for label, ref in item.texts:
            if ref.startswith(THIRD_PARTY_PREFIX):
                url = reverse(
                    "public_site:license-text", args=[ref[len(THIRD_PARTY_PREFIX):]]
                )
            else:
                url = static(ref[len(STATIC_PREFIX):])
            texts.append({"label": label, "url": url})
        rows.append(
            {
                "name": item.name,
                "purpose": gettext(item.purpose),
                "license": item.license,
                "url": item.url,
                "texts": texts,
            }
        )
    return rows


def licenses(request):
    return public_page(request, "licenses", lambda: {"license_items": _license_rows()})


@never_cache
@require_GET
def license_text(request, filename: str):
    if filename not in third_party_files():
        raise Http404("Unknown license text")
    response = FileResponse(
        open(settings.THIRD_PARTY_DIR / filename, "rb"),
        content_type="text/plain; charset=utf-8",
    )
    response["Content-Disposition"] = "inline"
    return response
