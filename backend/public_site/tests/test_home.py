from django.conf import settings
from django.test import SimpleTestCase, override_settings

from config.public_content import PublicContent


class PublicHomeTests(SimpleTestCase):
    def test_public_routes_are_directly_available_in_both_languages(self):
        for path in ("/", "/guide", "/faq"):
            for language in ("ml", "en"):
                with self.subTest(path=path, language=language):
                    response = self.client.get(path, {"lang": language})
                    self.assertEqual(response.status_code, 200)
                    self.assertContains(response, f'lang="{language}"')
                    self.assertNotContains(response, "Sign in")

    def test_home_explains_the_project_and_links_to_guide(self):
        response = self.client.get("/", {"lang": "en"})
        self.assertContains(response, "Malayalam Speech Corpus")
        self.assertContains(response, "Read, review, publish")
        self.assertContains(response, "How to contribute")
        self.assertContains(response, "/guide?lang=en")

    @override_settings(
        PUBLIC_CONTENT=PublicContent(
            deletion_email="privacy@example.test",
            dataset_url="",
        )
    )
    def test_home_omits_unavailable_dataset_link(self):
        response = self.client.get("/", {"lang": "en"})
        self.assertNotContains(response, "Public dataset")

    @override_settings(
        PUBLIC_CONTENT=PublicContent(
            deletion_email="privacy@example.test",
            dataset_url="https://huggingface.co/datasets/gonaj/malayalam-speech-corpus",
        )
    )
    def test_home_and_footer_show_configured_dataset(self):
        for path in ("/", "/faq"):
            with self.subTest(path=path):
                response = self.client.get(path, {"lang": "en"})
                self.assertContains(
                    response,
                    "https://huggingface.co/datasets/gonaj/malayalam-speech-corpus",
                )

