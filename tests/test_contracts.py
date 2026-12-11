"""Regressions for malformed fixtures and misleading illustrative responses."""

import json
import unittest
from copy import deepcopy
from pathlib import Path

from tests.contracts import (
    validate_balance,
    validate_cases,
    validate_manifest,
    validate_solution,
)

ROOT = Path(__file__).resolve().parents[1]
CASES = json.loads((ROOT / "tests/fixtures/tasks.json").read_text(encoding="utf-8"))


class FixtureValidationTest(unittest.TestCase):
    def assert_invalid(self, cases):
        with self.assertRaises(ValueError):
            validate_cases(cases, ROOT)

    def test_valid_fixtures_are_accepted(self):
        self.assertIs(validate_cases(CASES, ROOT), CASES)

    def test_empty_and_malformed_fixture_collections_are_rejected(self):
        for value in ([], {}, None, [None]):
            with self.subTest(value=value):
                self.assert_invalid(value)

    def test_duplicate_and_colliding_names_are_rejected(self):
        self.assert_invalid([*CASES, CASES[0]])
        cases = deepcopy(CASES)
        cases[0]["name"], cases[1]["name"] = "case-one", "case_one"
        self.assert_invalid(cases)

    def test_invalid_fixture_fields_are_rejected(self):
        fields = {
            "name": ("", None, 1),
            "file": (
                "../README.md",
                "/tmp/example.py",
                "C:/example.py",
                "recaptcha\\recaptcha_v3.py",
                "missing.py",
                None,
            ),
            "env": (
                None,
                {},
                {"CAPTCHA_API_KEY": "REAL_KEY"},
                {"CAPTCHA_API_KEY": "PRIVATE_API_KEY", "bad-setting": "x"},
                {"CAPTCHA_API_KEY": "PRIVATE_API_KEY", "PORT": 8080},
            ),
            "args": (None, {}, [1]),
            "endpoint": ("unknown", [], None),
            "task": (None, {}, {"type": "UnknownTask"}, {"type": []}),
            "languagePool": ("fr", [], 1),
            "assets": (
                [],
                {"unknown": "captchas/captcha-math.png"},
                {"body": "../README.md"},
                {"body": "missing.png"},
            ),
        }
        for field, values in fields.items():
            for value in values:
                with self.subTest(field=field, value=value):
                    cases = deepcopy(CASES)
                    cases[0][field] = value
                    self.assert_invalid(cases)

    def test_missing_example_coverage_is_rejected(self):
        missing = CASES[0]["file"]
        self.assert_invalid([case for case in CASES if case["file"] != missing])

    def test_balance_fixtures_cannot_create_tasks(self):
        cases = deepcopy(CASES)
        balance = next(case for case in cases if case.get("endpoint") == "getBalance")
        balance["task"] = {"type": "ImageToTextTask"}
        self.assert_invalid(cases)

    def test_manifest_must_be_complete_unique_and_byte_exact(self):
        text = (ROOT / "tests/fixtures/assets.sha256").read_text(encoding="utf-8")
        validate_manifest(text, ROOT)
        lines = text.splitlines()
        for value in (
            "",
            "\n".join(lines[1:]),
            "\n".join([*lines, lines[0]]),
            text.replace(lines[0].split()[0], "0" * 64, 1),
            "invalid digest",
            "0" * 64 + " ../README.md",
        ):
            with self.subTest(manifest=value[:80]):
                with self.assertRaises(ValueError):
                    validate_manifest(value, ROOT)


class SolutionValidationTest(unittest.TestCase):
    def test_token_solutions_require_nonempty_strings(self):
        for kind, field in (
            ("RecaptchaV2TaskProxyless", "gRecaptchaResponse"),
            ("FriendlyCaptchaTaskProxyless", "token"),
            ("TurnstileTask", "token"),
            ("YandexSmartCaptchaTask", "token"),
            ("ImageToTextTask", "text"),
        ):
            validate_solution({field: "example"}, {"type": kind})
            for value in (None, "", 123, [], {}):
                with self.subTest(kind=kind, value=value):
                    with self.assertRaises(ValueError):
                        validate_solution({field: value}, {"type": kind})

    def test_mismatched_recaptcha_aliases_and_empty_user_agent_are_rejected(self):
        with self.assertRaises(ValueError):
            validate_solution(
                {"gRecaptchaResponse": "one", "token": "two"}, {"type": "RecaptchaV2TaskProxyless"}
            )
        with self.assertRaises(ValueError):
            validate_solution(
                {"token": "example", "userAgent": ""}, {"type": "FriendlyCaptchaTaskProxyless"}
            )

    def test_coordinate_children_and_click_limits_are_validated(self):
        task = {"type": "CoordinatesTask", "minClicks": 1, "maxClicks": 2}
        validate_solution({"coordinates": [{"x": 0, "y": 12}]}, task)
        for points in (
            None,
            [],
            [None],
            [{}],
            [{"x": 1}],
            [{"x": -1, "y": 0}],
            [{"x": True, "y": 2}],
            [{"x": 1.5, "y": 2}],
            [{"x": 1, "y": 2}] * 3,
        ):
            with self.subTest(points=points), self.assertRaises(ValueError):
                validate_solution({"coordinates": points}, task)

    def test_kaleidoscope_is_a_numeric_string(self):
        validate_solution("8", {"type": "PazlCaptchaTask"})
        for value in (8, "", "eight", "-1", "1.5", "８", {}, None):
            with self.subTest(value=value), self.assertRaises(ValueError):
                validate_solution(value, {"type": "PazlCaptchaTask"})

    def test_geetest_fields_are_required_for_the_selected_version(self):
        schemas = {
            3: ("challenge", "validate", "seccode"),
            4: ("captcha_id", "lot_number", "pass_token", "gen_time", "captcha_output"),
        }
        for version, fields in schemas.items():
            task = {"type": "GeeTestTaskProxyless", "version": version}
            solution = dict.fromkeys(fields, "example")
            validate_solution(solution, task)
            for field in fields:
                for value in (None, "", 1):
                    with self.subTest(version=version, field=field, value=value):
                        with self.assertRaises(ValueError):
                            validate_solution({**solution, field: value}, task)

    def test_tencent_has_successful_ret_and_complete_fields(self):
        task = {"type": "TencentTaskProxyless"}
        solution = {"appid": "app", "ticket": "ticket", "randstr": "random", "ret": 0}
        validate_solution(solution, task)
        for field, values in {
            "ret": (1, "0", False, None),
            "appid": ("", None),
            "ticket": ("", None),
            "randstr": ("", None),
        }.items():
            for value in values:
                with self.subTest(field=field, value=value), self.assertRaises(ValueError):
                    validate_solution({**solution, field: value}, task)

    def test_balance_is_finite_numeric_and_nonnegative(self):
        for value in (0, 12.34):
            validate_balance(value)
        for value in ("12.34", True, None, {}, -1, float("nan"), float("inf")):
            with self.subTest(value=value), self.assertRaises(ValueError):
                validate_balance(value)

    def test_unknown_task_types_are_rejected(self):
        with self.assertRaises(ValueError):
            validate_solution({"token": "example"}, {"type": "UnknownTask"})


if __name__ == "__main__":
    unittest.main()
