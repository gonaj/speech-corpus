# Data Model: Public Information Site

The public site has no database tables or migrations of its own. PostgreSQL is supplied for the monorepo baseline, not used to render these pages.

| Entity | Fields | Constraints and relationships |
| --- | --- | --- |
| Public page | Page key, stable path, translated title and body, shared layout | Exactly one key/path per page: `home` (`/`), `guide` (`/guide`), `faq` (`/faq`), and `licenses` (`/licenses`, the open-source licenses page linked only from the footer). Both locales use the same page key, navigation destinations, and FAQ fragment IDs. No database-backed content editor. |
| Language preference | One value, `ml` or `en` | Browser-local, not tied to an account. Only a successful use of the explicit save control sets or replaces it. Losing or clearing the preference restores the Malayalam default on unqualified links. Invalid stored values are ignored; rejected save requests and visits to language-specific links do not replace a saved choice. |
| Dataset release reference | Optional official release URL | No release object is ingested or stored. Unset means the bilingual copy describes planned publication without a link; configured means the footer and Home link to a maintainer-verified public release. Require an absolute HTTPS Hugging Face dataset URL. |
| Deletion contact | Configured Gonaj email address | Shared by both FAQ languages. Validate address syntax; the maintainer verifies actual ownership and delivery before launch. The site does not accept or log deletion requests. |

See the [public site contract](./contracts/public-site.md) for URL and cookie behavior. The FAQ describes the planned recording, consent, account, and release data; none of that contributor data is collected by this feature.
