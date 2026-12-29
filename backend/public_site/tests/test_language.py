from http.cookies import SimpleCookie

from django.conf import settings
from django.test import Client, SimpleTestCase


class LanguageTests(SimpleTestCase):
    def setUp(self):
        self.csrf_client = Client(enforce_csrf_checks=True)

    def _csrf_token(self, language="en"):
        response = self.client.get("/guide", {"lang": language})
        token = response.cookies["csrftoken"].value
        self.client.cookies["csrftoken"] = token
        return token

    def test_url_language_precedes_saved_language_then_malayalam_default(self):
        self.client.cookies[settings.LANGUAGE_COOKIE_NAME] = "en"
        self.assertContains(self.client.get("/guide", {"lang": "ml"}), 'lang="ml"')
        self.assertContains(self.client.get("/guide"), 'lang="en"')
        fresh = Client()
        self.assertContains(fresh.get("/guide"), 'lang="ml"')

    def test_unsupported_url_language_falls_back_to_saved_choice(self):
        self.client.cookies[settings.LANGUAGE_COOKIE_NAME] = "en"
        response = self.client.get("/guide", {"lang": "ta"})
        self.assertContains(response, 'lang="en"')

    def test_compact_switch_saves_destination_language(self):
        self.client.cookies[settings.LANGUAGE_COOKIE_NAME] = "en"
        response = self.client.get("/guide", {"lang": "ml"})
        self.assertContains(response, 'action="/language?lang=ml"')
        self.assertContains(response, 'name="page" value="guide"')
        self.assertContains(response, 'name="language" value="en"')
        self.assertContains(response, 'lang="en"')
        self.assertContains(response, "English")
        self.assertContains(
            response, "Switch to English and remember it on this browser"
        )
        self.assertNotContains(response, "ഇംഗ്ലീഷിൽ കാണുക")
        self.assertNotContains(response, "ഇംഗ്ലീഷിലേക്ക് മാറി ഓർമ്മിക്കുക")
        self.assertEqual(
            self.client.cookies[settings.LANGUAGE_COOKIE_NAME].value, "en"
        )

    def test_language_controls_use_malayalam_when_current_page_is_english(self):
        response = self.client.get("/guide", {"lang": "en"})
        self.assertContains(response, 'lang="ml"')
        self.assertContains(response, "മലയാളം")
        self.assertNotContains(response, "Switch to English and remember")

    def test_valid_save_redirects_and_persists_language_for_each_page(self):
        for page, path in (("home", "/"), ("guide", "/guide"), ("faq", "/faq")):
            with self.subTest(page=page):
                token = self._csrf_token()
                response = self.client.post(
                    "/language?lang=ml",
                    {"page": page, "language": "en", "csrfmiddlewaretoken": token},
                )
                self.assertRedirects(
                    response,
                    f"{path}?lang=en",
                    fetch_redirect_response=False,
                    status_code=303,
                )
                self.assertEqual(
                    response.cookies[settings.LANGUAGE_COOKIE_NAME].value, "en"
                )

    def test_invalid_post_returns_bilingual_safe_400_without_cookie_change(self):
        self.client.cookies[settings.LANGUAGE_COOKIE_NAME] = "en"
        token = self._csrf_token(language="ml")
        response = self.client.post(
            "/language?lang=ml",
            {"page": "../../admin", "language": "not-a-locale", "csrfmiddlewaretoken": token},
        )
        self.assertEqual(response.status_code, 400)
        self.assertContains(response, 'lang="ml"', status_code=400)
        self.assertEqual(
            self.client.cookies[settings.LANGUAGE_COOKIE_NAME].value, "en"
        )

    def test_get_and_token_valid_put_return_405_with_allow_header(self):
        token_response = self.csrf_client.get("/guide?lang=en")
        token = token_response.cookies["csrftoken"].value
        for method in ("get", "put"):
            request = getattr(self.csrf_client, method)
            kwargs = (
                {"HTTP_X_CSRFTOKEN": token}
                if method == "put"
                else {}
            )
            response = request("/language?lang=en", **kwargs)
            self.assertEqual(response.status_code, 405)
            self.assertEqual(response.headers["Allow"], "POST")
            self.assertContains(response, 'lang="en"', status_code=405)

    def test_csrf_failures_take_precedence_for_tokenless_post_and_put(self):
        for method in ("post", "put"):
            with self.subTest(method=method):
                response = getattr(self.csrf_client, method)(
                    "/language?lang=ml", data={"page": "guide", "language": "en"}
                )
                self.assertEqual(response.status_code, 403)
                self.assertContains(response, 'lang="ml"', status_code=403)
                self.assertNotIn(settings.LANGUAGE_COOKIE_NAME, response.cookies)

    def test_error_pages_are_private_and_not_shared_cached(self):
        response = self.client.get("/language?lang=en")
        self.assertIn("private", response.headers["Cache-Control"])
        self.assertIn("no-store", response.headers["Cache-Control"])
