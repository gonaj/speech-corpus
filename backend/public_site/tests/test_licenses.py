import re

from django.conf import settings
from django.test import SimpleTestCase

from public_site.licenses import ITEMS, SHIPPED_PACKAGES, third_party_files
from tools.check_licenses import locked_packages


class LicensesPageTests(SimpleTestCase):
    def test_page_is_public_and_bilingual(self):
        for language, heading in (("en", "Open-source licenses"), ("ml", "ഓപ്പൺ സോഴ്സ് ലൈസൻസുകൾ")):
            with self.subTest(language=language):
                response = self.client.get("/licenses", {"lang": language})
                self.assertEqual(response.status_code, 200)
                self.assertContains(response, f'lang="{language}"')
                self.assertContains(response, heading)
                for item in ITEMS:
                    self.assertContains(response, item.name)

    def test_every_public_page_links_to_licenses_in_the_footer(self):
        for path in ("/", "/guide", "/faq", "/licenses"):
            for language in ("ml", "en"):
                with self.subTest(path=path, language=language):
                    response = self.client.get(path, {"lang": language})
                    self.assertContains(
                        response, f'href="/licenses?lang={language}"'
                    )

    def test_language_switch_can_stay_on_licenses_page(self):
        token = self.client.get("/licenses").cookies["csrftoken"].value
        response = self.client.post(
            "/language?lang=ml",
            {"page": "licenses", "language": "en", "csrfmiddlewaretoken": token},
        )
        self.assertEqual(response.status_code, 303)
        self.assertEqual(response["Location"], "/licenses?lang=en")

    def test_every_locked_runtime_package_is_declared(self):
        locked = {name.lower() for name in locked_packages()}
        self.assertTrue(locked)
        self.assertEqual(locked - SHIPPED_PACKAGES, set())

    def test_declared_license_texts_exist_and_are_served_as_plain_text(self):
        for filename in sorted(third_party_files()):
            with self.subTest(filename=filename):
                self.assertTrue((settings.THIRD_PARTY_DIR / filename).is_file())
                response = self.client.get(f"/licenses/text/{filename}")
                self.assertEqual(response.status_code, 200)
                self.assertTrue(
                    response["Content-Type"].startswith("text/plain")
                )
                self.assertGreater(len(b"".join(response.streaming_content)), 200)

    def test_bundled_font_license_is_reachable(self):
        response = self.client.get("/licenses", {"lang": "en"})
        self.assertContains(response, "/static/public_site/fonts/OFL.txt")
        self.assertTrue(
            (settings.REPOSITORY_DIR / "frontend/static/public_site/fonts/OFL.txt").is_file()
        )

    def test_only_declared_files_can_be_requested(self):
        for filename in (
            "license-exceptions.json",
            "spec-kit-LICENSE",
            "..%2FREADME.md",
            "nonexistent",
        ):
            with self.subTest(filename=filename):
                self.assertEqual(
                    self.client.get(f"/licenses/text/{filename}").status_code, 404
                )

    def test_license_names_are_not_hidden_from_assistive_technology(self):
        response = self.client.get("/licenses", {"lang": "ml"})
        html = response.content.decode()
        self.assertTrue(re.search(r'<span lang="en">LGPL-3.0-only</span>', html))

    def test_psycopg_lgpl_notice_and_accompanying_gpl_text(self):
        notice = (settings.REPOSITORY_DIR / "NOTICE.md").read_text(encoding="utf-8")
        self.assertIn("third-party/gpl-3.0-LICENSE", notice)
        self.assertIn("covered by the GNU Lesser General Public License", notice)
        gpl = (settings.THIRD_PARTY_DIR / "gpl-3.0-LICENSE").read_text(encoding="utf-8")
        self.assertIn("GNU GENERAL PUBLIC LICENSE", gpl)
        self.assertIn("Version 3, 29 June 2007", gpl)
        for language, phrase in (("en", "covered by the LGPL"), ("ml", "LGPL ലൈസൻസിന് കീഴിലാണ്")):
            with self.subTest(language=language):
                response = self.client.get("/licenses", {"lang": language})
                self.assertContains(response, phrase)
                self.assertContains(response, "/licenses/text/gpl-3.0-LICENSE")
        self.assertEqual(self.client.get("/licenses/text/gpl-3.0-LICENSE").status_code, 200)
