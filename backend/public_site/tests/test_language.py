from http.cookies import SimpleCookie

from django.conf import settings
from django.test import Client, SimpleTestCase, override_settings

from config.languages import InterfaceLanguage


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

    def _error_responses(self, language):
        token = self._csrf_token(language=language)
        invalid = self.client.post(
            f"/language?lang={language}",
            {"page": "guide", "language": "not-a-locale", "csrfmiddlewaretoken": token},
        )
        tokenless = Client(enforce_csrf_checks=True).post(
            f"/language?lang={language}", {"page": "guide", "language": language}
        )
        wrong_method = Client().get(f"/language?lang={language}")
        return {400: invalid, 403: tokenless, 405: wrong_method}

    def test_error_pages_use_only_the_page_language(self):
        expected = {
            "ml": ("മലയാളം സംസാര ശേഖരം", "മുഖം"),
            "en": ("Malayalam Speech Corpus", "Home"),
        }
        for language, (site_name, home) in expected.items():
            for status, response in self._error_responses(language).items():
                with self.subTest(language=language, status=status):
                    self.assertEqual(response.status_code, status)
                    html = response.content.decode()
                    self.assertIn(f'lang="{language}"', html)
                    self.assertIn(f"· {site_name}</title>", html)
                    self.assertIn(f'<p class="eyebrow">{site_name}</p>', html)
                    self.assertIn(f'href="/?lang={language}">{home}</a>', html)
                    self.assertNotIn("Home / മുഖം", html)
                    self.assertNotIn("Malayalam or English", html)
                    self.assertNotIn("മലയാളം അല്ലെങ്കിൽ ഇംഗ്ലീഷ്", html)

    def test_invalid_choice_explanation_names_no_language(self):
        responses = {
            "en": "Return to the page and use the save-language button.",
            "ml": "പേജിലേക്ക് മടങ്ങി ഭാഷ ഓർമ്മിക്കുന്ന ബട്ടൺ ഉപയോഗിക്കുക.",
        }
        for language, explanation in responses.items():
            with self.subTest(language=language):
                response = self._error_responses(language)[400]
                self.assertContains(response, explanation, status_code=400)


TAMIL = InterfaceLanguage("ta", "தமிழ்", "தமிழுக்கு மாறி இந்த உலாவியில் நினைவில் வைக்கவும்")


class ConfiguredLanguageTests(SimpleTestCase):
    @override_settings(LANGUAGE_CODE="en")
    def test_default_comes_from_language_code(self):
        fresh = Client()
        self.assertContains(fresh.get("/guide"), 'lang="en"')
        self.assertContains(fresh.get("/language"), 'lang="en"', status_code=405)

    def _with_tamil(self):
        entries = (*settings.INTERFACE_LANGUAGES, TAMIL)
        return override_settings(
            INTERFACE_LANGUAGES=entries,
            LANGUAGES=[(entry.code, entry.name) for entry in entries],
        )

    def test_switch_offers_every_other_configured_language_in_order(self):
        with self._with_tamil():
            html = self.client.get("/guide", {"lang": "ml"}).content.decode()
        self.assertEqual(html.count('class="compact-language-form"'), 2)
        english = html.index('name="language" value="en"')
        tamil = html.index('name="language" value="ta"')
        self.assertLess(english, tamil)
        self.assertIn('lang="ta" aria-label="தமிழுக்கு மாறி இந்த உலாவியில் நினைவில் வைக்கவும்"', html)
        self.assertIn("<span>தமிழ்</span>", html)
        self.assertNotIn('name="language" value="ml"', html)

    def test_language_is_supported_only_while_configured(self):
        with self._with_tamil():
            self.assertContains(self.client.get("/guide", {"lang": "ta"}), '<html lang="ta"')
        self.assertContains(self.client.get("/guide", {"lang": "ta"}), '<html lang="ml"')

    def test_saved_language_removed_from_configuration_falls_back_to_default(self):
        self.client.cookies[settings.LANGUAGE_COOKIE_NAME] = "ta"
        response = self.client.get("/guide")
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, '<html lang="ml"')

    def test_language_without_translation_catalog_still_has_a_label(self):
        with self._with_tamil():
            response = self.client.get("/guide", {"lang": "en"})
        self.assertContains(response, "<span>தமிழ்</span>")
        self.assertContains(response, 'aria-label="தமிழுக்கு மாறி இந்த உலாவியில் நினைவில் வைக்கவும்"')
