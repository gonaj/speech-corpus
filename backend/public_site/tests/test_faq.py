from django.test import SimpleTestCase, override_settings

from config.public_content import PublicContent


@override_settings(
    PUBLIC_CONTENT=PublicContent(
        deletion_email="privacy@example.test",
        dataset_url="",
    )
)
class FaqTests(SimpleTestCase):
    def test_faq_has_required_topics_and_stable_links_in_both_languages(self):
        for language in ("ml", "en"):
            response = self.client.get("/faq", {"lang": language})
            self.assertEqual(response.status_code, 200)
            self.assertContains(response, 'id="privacy"')
            self.assertContains(response, 'id="license"')
            self.assertContains(response, 'id="deletion"')
            self.assertContains(response, "https://creativecommons.org/licenses/by-sa/4.0/")
            self.assertContains(response, "mailto:privacy@example.test")

    def test_faq_explains_publication_deletion_and_smc_distinction(self):
        response = self.client.get("/faq", {"lang": "en"})
        for phrase in (
            "What is collected and what is published",
            "approved, consented",
            "CC BY-SA 4.0",
            "older releases and copies",
            "separate from and not affiliated",
        ):
            self.assertContains(response, phrase)

    def test_malayalam_transliterates_gonaj_with_long_o_sound(self):
        response = self.client.get("/faq", {"lang": "ml"})
        self.assertContains(response, "ഗോനാജ്")
        self.assertContains(response, "ഗോനാജിന്റെ")
        self.assertNotContains(response, "ഗോനജ്")
        self.assertNotContains(response, "ഗോനജിന്റെ")
        self.assertNotContains(response, "ഗണജ്")
        self.assertNotContains(response, "ഗണജിന്റെ")

    def test_malayalam_faq_subtitle_uses_correct_wording(self):
        response = self.client.get("/faq", {"lang": "ml"})
        self.assertContains(response, "അനുമതി നീക്കം ചെയ്യലും")
        self.assertNotContains(response, "അനുമതിയും നീക്കം ചെയ്യലും")

