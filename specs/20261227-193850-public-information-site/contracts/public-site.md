# Contract: Public Pages and Shared Layout

## Public routes and language

| Interface | Result |
| --- | --- |
| `GET /`, `GET /guide`, `GET /faq`, `GET /licenses` | `200` and HTML, without authentication or a prerequisite visit. |
| `GET /licenses/text/<filename>` | `200` `text/plain` for a license text declared in `backend/public_site/licenses.py`; `404` for any other name. No request can name an arbitrary file. |
| `GET` on any page with `?lang=ml` or `?lang=en` | That language wins over any saved preference. Does not change the preference. |
| `GET` on any page without a supported `lang` | Use a valid saved preference, otherwise Malayalam. Browser language headers do not change the default. |
| `POST /language` | Accept `page` (`home`, `guide`, `faq`, `licenses`), `language` (`ml`, `en`), and a valid Django CSRF token. Set the preference and return `303` to the allowlisted page with explicit `?lang=` for the target language. |
| Request rejected by Django CSRF middleware | Return `403` before method or form validation. This takes precedence for unsafe methods: a tokenless `PUT` returns `403`, not `405`. |
| Non-POST request that reaches the view | Return `405` with `Allow: POST`; this includes `GET` and a `PUT` that passes CSRF validation. |
| POST that passes CSRF but has missing or unknown form values | Return `400`. Use a named route lookup; do not accept return URLs. |

The header offers one compact, keyboard-accessible form button with a globe icon and the destination language as its visible label. On submission, it switches to that language and saves the choice on this browser. Its accessible name states that the choice will be remembered. Direct links with explicit `lang` values remain available without cookies and do not depend on the save operation. Build internal public links with explicit `lang` values in the active language.

Only a successful save writes the first-party `corpus_language` cookie. Scope it to `/` with a one-year lifetime, `HttpOnly`, `SameSite=Lax`, and `Secure` in production. Public HTML and all switch responses, including middleware errors, must not enter shared caches.

Render `400`, `403`, and `405` switch errors as localized HTML with the correct document language and a plain-language explanation and next step. Resolve the error language from the form action's `?lang=` (the source page language), then the saved preference, then Malayalam. Do not use the requested target language or echo form values or internal CSRF failure details. Register a Django CSRF failure view so middleware rejections also follow this contract. No error changes the saved preference.

## Backend-to-frontend contract

- `backend/public_site/` selects the page and active language and provides `page_key`, `page_language`, `page_urls`, `switch_url`, `deletion_email`, and optional `dataset_url` to the templates. `page_urls` maps each stable page key to its URL in the active language, and `switch_url` is the form action with `?lang=` set to the active language. The form carries the current page key, the target language, and a CSRF token. Shared labels, error messages, and page copy use the frontend translation catalog.
- `frontend/templates/public_site/` extends one base template. The base supplies header, main landmark, footer, skip link, page language, and shared assets. Use inline language markup when a passage is in the other language. Keep all styles and font files first-party under `frontend/static/public_site/`.
- Use shared typography, spacing, colour, and interaction tokens. Preserve the full project name on narrow layouts; body text is at least 16 px with line height of at least 1.7 for Malayalam and 1.5 for English. Check WCAG 2.2 AA contrast, visible focus, keyboard and screen-reader access, and no horizontal overflow at 360 px. Public controls follow the MVP 48 × 48 px touch target and 8 px spacing guidance.

## Content and links

- **Home** identifies the project, explains read → peer review → open publication, and links to the Guide. Link to the public dataset only when configured. No counter or dead “Start recording” link.
- **Guide** explains how to record and review, with examples of a good recording, in both languages and without requiring account actions.
- **Open-source licenses** lists this project's licenses (MIT code, CC BY-SA 4.0 dataset, Gonaj name and logo not licensed) and every third-party component with its purpose, license, and a link to the license text, in both languages. License texts are shown in English as published. The footer on every page links to it. `NOTICE.md`, the manifest in `backend/public_site/licenses.py`, `backend/requirements.txt`, and the image must stay consistent.
- **FAQ** distinguishes participation data (email, consent, recordings and optional speaker details or name for credit) from what is publicly released. It explains review and consent requirements, excluded hidden/deleted clips, versioned Hugging Face releases, published metadata, CC BY-SA 4.0, the verified deletion email and limits, and separate ownership from SMC's corpus (with credit as inspiration). Use the stable fragment IDs `#privacy`, `#license`, and `#deletion` for footer links in both languages.
- Do not imply a published release exists when `dataset_url` is absent. No request submission form, tracking script, or outbound dataset lookup during rendering. The actual deletion workflow and dataset publication remain outside scope.
