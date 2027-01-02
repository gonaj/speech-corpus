import runpy
from pathlib import Path
from unittest import mock

from django.conf import settings
from django.core import checks
from django.core.exceptions import ImproperlyConfigured
from django.test import SimpleTestCase, override_settings

from config import languages
from config.languages import InterfaceLanguage, validate_interface_languages
from public_site.checks import check_interface_languages


ML = InterfaceLanguage("ml", "മലയാളം", "മലയാളത്തിലേക്ക് മാറി ഈ ബ്രൗസറിൽ ഓർമ്മിക്കുക")
EN = InterfaceLanguage("en", "English", "Switch to English and remember it on this browser")
TA = InterfaceLanguage("ta", "தமிழ்", "தமிழுக்கு மாறி இந்த உலாவியில் நினைவில் வைக்கவும்")
BASE_SETTINGS = Path(settings.BACKEND_DIR) / "config" / "settings" / "base.py"

INVALID_CASES = {
    "empty list": ([], "ml", "must list at least one language"),
    "blank code": ([ML, InterfaceLanguage(" ", "English", "label")], "ml", "entry 2 has a blank code"),
    "blank name": ([ML, InterfaceLanguage("en", "", "label")], "ml", "entry 2 has a blank name"),
    "blank switch label": ([ML, InterfaceLanguage("en", "English", "")], "ml", "entry 2 has a blank switch_label"),
    "duplicate code": ([ML, EN, ML], "ml", "lists 'ml' more than once"),
    "default not listed": ([ML, EN], "ta", "LANGUAGE_CODE 'ta' is not in INTERFACE_LANGUAGES"),
}


class ValidatorTests(SimpleTestCase):
    def test_each_invalid_configuration_is_rejected_with_a_guide_pointer(self):
        for case, (entries, default, expected) in INVALID_CASES.items():
            with self.subTest(case=case):
                with self.assertRaises(ImproperlyConfigured) as raised:
                    validate_interface_languages(entries, default)
                self.assertIn(expected, str(raised.exception))
                self.assertIn("CONTRIBUTING.md", str(raised.exception))

    def test_any_number_of_valid_languages_is_accepted(self):
        self.assertEqual(
            validate_interface_languages([ML, EN, TA], "en"), (ML, EN, TA)
        )


class SystemCheckTests(SimpleTestCase):
    def test_shipped_settings_pass(self):
        self.assertEqual(check_interface_languages(None), [])

    def test_each_invalid_configuration_is_reported_with_the_same_message(self):
        for case, (entries, default, expected) in INVALID_CASES.items():
            with self.subTest(case=case):
                with self.assertRaises(ImproperlyConfigured) as raised:
                    validate_interface_languages(entries, default)
                with override_settings(
                    INTERFACE_LANGUAGES=tuple(entries),
                    LANGUAGE_CODE=default,
                    LANGUAGES=[(entry.code, entry.name) for entry in entries],
                ):
                    errors = check_interface_languages(None)
                    registered = checks.run_checks()
                self.assertIn(str(raised.exception), [error.msg for error in errors])
                self.assertTrue(all(error.id == "public_site.E001" for error in errors))
                self.assertTrue(any(error.id == "public_site.E001" for error in registered))

    @override_settings(LANGUAGES=[("ml", "Malayalam"), ("en", "English")])
    def test_hand_edited_languages_setting_is_reported(self):
        errors = check_interface_languages(None)
        self.assertEqual([error.id for error in errors], ["public_site.E001"])
        self.assertIn("LANGUAGES must be derived from INTERFACE_LANGUAGES", errors[0].msg)


class SettingsLoadTests(SimpleTestCase):
    def test_settings_call_the_validator_with_the_entries_and_default(self):
        with mock.patch.object(
            languages,
            "validate_interface_languages",
            wraps=languages.validate_interface_languages,
        ) as validator:
            loaded = runpy.run_path(str(BASE_SETTINGS))
        validator.assert_called_once()
        entries, default = validator.call_args.args
        self.assertEqual([entry.code for entry in entries], ["ml", "en"])
        self.assertEqual(default, "ml")
        self.assertEqual(loaded["LANGUAGES"], [(ML.code, ML.name), (EN.code, EN.name)])

    def test_settings_loading_fails_when_validation_fails(self):
        with mock.patch.object(
            languages,
            "validate_interface_languages",
            side_effect=ImproperlyConfigured("invalid language settings"),
        ):
            with self.assertRaisesMessage(ImproperlyConfigured, "invalid language settings"):
                runpy.run_path(str(BASE_SETTINGS))
