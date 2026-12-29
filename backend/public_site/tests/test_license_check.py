from django.test import SimpleTestCase

from tools.check_licenses import classify, evaluate


class LicenseClassificationTests(SimpleTestCase):
    def test_permissive_licenses_pass(self):
        for declared in ("MIT", "BSD-3-Clause", "Apache-2.0", "Apache-2.0 OR BSD-2-Clause"):
            with self.subTest(declared=declared):
                self.assertEqual(classify([declared]), "permissive")

    def test_weak_copyleft_is_identified(self):
        self.assertEqual(classify(["LGPL-3.0-only"]), "weak-copyleft")
        self.assertEqual(classify(["MPL-2.0"]), "weak-copyleft")

    def test_strong_copyleft_and_unknown_are_blocked(self):
        for declared in (["GPL-3.0-or-later"], ["AGPL-3.0-only"], ["Proprietary"], []):
            with self.subTest(declared=declared):
                self.assertEqual(classify(declared), "blocked")


class LicenseEvaluationTests(SimpleTestCase):
    def test_weak_copyleft_needs_justification_and_plan_reference(self):
        self.assertTrue(evaluate(["psycopg"], {}))
        self.assertTrue(
            evaluate(["psycopg"], {"psycopg": {"package": "psycopg", "justification": "why"}})
        )
        self.assertEqual(
            evaluate(
                ["psycopg"],
                {
                    "psycopg": {
                        "package": "psycopg",
                        "justification": "why",
                        "plan_reference": "plan.md",
                    }
                },
            ),
            [],
        )

    def test_permissive_packages_need_no_exception(self):
        self.assertEqual(evaluate(["django", "gunicorn"], {}), [])
