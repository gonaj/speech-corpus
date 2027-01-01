# Contract: Language Configuration and Switching

This contract replaces the language-switch parts of the [public-site contract](../../20261227-193850-public-information-site/contracts/public-site.md) where they differ. Routes, page keys, the cookie, and CSRF behaviour are unchanged.

## Settings interface

| Setting | Owner | Contract |
| --- | --- | --- |
| `INTERFACE_LANGUAGES` | `config/settings/base.py` | The only list of interface languages. See [data model](../data-model.md). |
| `LANGUAGE_CODE` | `config/settings/base.py` | The only default language. It must be a listed code. |
| `LANGUAGES` | derived | Never edited directly. |

If either setting is invalid, settings fail to load with `ImproperlyConfigured`, and `manage.py check` reports `public_site.E001` with the same message.

## Language resolution (unchanged order)

1. A supported `?lang=` value.
2. A supported `corpus_language` cookie value.
3. `settings.LANGUAGE_CODE`.

"Supported" means a code in `INTERFACE_LANGUAGES`, compared exactly as it is today, with no case normalisation. The same order applies to pages and to language-switch error pages.

## View context

`page_context()` replaces `target_language` with:

| Key | Type | Value |
| --- | --- | --- |
| `switch_languages` | list of `InterfaceLanguage` | Every configured entry except the current language, in configuration order |

All other keys are unchanged.

## Rendered output

**Header switch**: one `<form>` per entry in `switch_languages`. With Malayalam and English, the output is identical to the current markup:

- `<input type="hidden" name="language" value="{code}">`
- `<button … lang="{code}" aria-label="{switch_label}">` with `<span>{name}</span>`

**Language-switch error page** (status codes 400, 403, and 405 are unchanged):

- `<html lang="{resolved language}">`
- The `<title>` is `{error title} · {translated site name}`.
- The eyebrow shows the translated site name.
- There is one link to `/?lang={resolved language}`, with the translated text "Home".
- No text appears in a language other than the resolved one.

**Error explanations** (none names a language):

| Status | Explanation msgid |
| --- | --- |
| 405 | `Return to the page and use the save-language button.` |
| 400 | `Return to the page and use the save-language button.` |
| 403 | `Return to the page and submit the save-language button again.` |

## Switch POST (unchanged)

`POST /language?lang={current}` with `page` and `language`. `language` must be a configured code, and `page` must be a known page key. On success, the response is a `303` to the named page with `?lang={language}`, and the cookie is set. Otherwise it returns the localized 400 page.
