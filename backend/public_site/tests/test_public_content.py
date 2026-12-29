from django.core.exceptions import ImproperlyConfigured
from django.test import SimpleTestCase

from config.public_content import get_public_content


class PublicContentValidationTests(SimpleTestCase):
    def test_rejects_malformed_email(self):
        with self.assertRaisesMessage(
            ImproperlyConfigured, "DELETION_EMAIL must be a valid email address"
        ):
            get_public_content(
                deletion_email="not-an-email",
                dataset_url="",
                require_verified_deletion=False,
            )

    def test_rejects_non_https_or_non_hugging_face_dataset(self):
        for url in (
            "http://huggingface.co/datasets/gonaj/example",
            "https://example.com/dataset",
        ):
            with self.subTest(url=url):
                with self.assertRaises(ImproperlyConfigured):
                    get_public_content(
                        deletion_email="privacy@voice.gonaj.in",
                        dataset_url=url,
                        require_verified_deletion=False,
                    )

    def test_public_mode_requires_non_placeholder_contact(self):
        with self.assertRaisesMessage(
            ImproperlyConfigured, "cannot use a reserved example domain"
        ):
            get_public_content(
                deletion_email="privacy@example.test",
                dataset_url="",
                require_verified_deletion=True,
            )

    def test_accepts_hugging_face_https_dataset(self):
        content = get_public_content(
            deletion_email="privacy@voice.gonaj.in",
            dataset_url="https://huggingface.co/datasets/gonaj/example",
            require_verified_deletion=True,
        )
        self.assertEqual(content.deletion_email, "privacy@voice.gonaj.in")
