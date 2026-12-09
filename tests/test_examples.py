"""Exercise the actual examples and SDK with synthetic transport only."""

import ast
import base64
import hashlib
import importlib.util
import io
import json
import os
import re
import tempfile
import unittest
from contextlib import ExitStack, redirect_stdout
from pathlib import Path
from unittest import mock

import captcha_solver_api.tasks as sdk_tasks
from captcha_solver_api import ApiError

ROOT = Path(__file__).resolve().parents[1]
CASES = json.loads((ROOT / "tests" / "fixtures" / "tasks.json").read_text(encoding="utf-8"))


def load_example(filename):
    """Import an example without running its command-line entry point."""
    spec = importlib.util.spec_from_file_location(
        "example_under_test", ROOT / "examples" / filename
    )
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def solution_for(task):
    """Return a synthetic API solution for the actual serialized task type."""
    kind = task["type"]
    if kind.startswith("Recaptcha"):
        return {"gRecaptchaResponse": "TEST_TOKEN"}
    if kind in {"CoordinatesTask", "SmartCaptchaTask"}:
        return {"coordinates": [{"x": 73, "y": 92}]}
    if kind == "PazlCaptchaTask":
        return "8"
    if kind.startswith("Tencent"):
        return {"appid": "123456789", "ret": 0, "ticket": "TEST_TICKET", "randstr": "TEST_NONCE"}
    if kind.startswith("GeeTest"):
        if task.get("version") == 4:
            return dict.fromkeys(
                ("captcha_id", "lot_number", "pass_token", "gen_time", "captcha_output"), "test"
            )
        return {"challenge": "test", "validate": "test", "seccode": "test"}
    if kind == "ImageToTextTask":
        return {"text": "42"}
    return {"token": "TEST_TOKEN"}


class ExamplesTest(unittest.TestCase):
    def setUp(self):
        self.requests = []
        self.output = ""
        self.guard = mock.patch(
            "requests.Session.send", side_effect=AssertionError("Real HTTP forbidden")
        )
        self.guard.start()
        self.addCleanup(self.guard.stop)
        self.socket_guard = mock.patch(
            "socket.socket.connect", side_effect=AssertionError("Network forbidden")
        )
        self.socket_guard.start()
        self.addCleanup(self.socket_guard.stop)

    def run_case(self, case, response_error=None, config_root=None):
        """Run main() through the real SDK creation, polling and response parsing."""
        module = load_example(case["file"])
        if case["file"].startswith("friendly/") and not hasattr(sdk_tasks, "FriendlyCaptchaTask"):
            self.skipTest(
                "Friendly Captcha requires requirements-friendly.txt; tested in preview CI."
            )

        expected_task = dict(case.get("task", {}))
        for field, asset in case.get("assets", {}).items():
            expected_task[field] = base64.b64encode((ROOT / "assets" / asset).read_bytes()).decode(
                "ascii"
            )
        polls = 0

        def transport(session, method, url, **kwargs):
            nonlocal polls
            self.assertEqual(method.upper(), "POST")
            self.assertTrue(url.startswith("https://api.captcha-solver.com/"))
            payload = kwargs["json"]
            self.requests.append((url.rsplit("/", 1)[-1], payload))
            self.assertEqual(payload["clientKey"], "PRIVATE_API_KEY")
            if response_error is not None:
                data = response_error
            elif url.endswith("/getBalance"):
                data = {"errorId": 0, "balance": 12.34}
            elif url.endswith("/createTask"):
                self.assertEqual(payload["task"], expected_task)
                self.assertEqual(payload.get("languagePool"), case.get("languagePool"))
                data = {"errorId": 0, "taskId": 123}
            else:
                self.assertTrue(url.endswith("/getTaskResult"))
                self.assertEqual(payload["taskId"], 123)
                polls += 1
                data = (
                    {"errorId": 0, "status": "processing"}
                    if polls == 1
                    else {"errorId": 0, "status": "ready", "solution": solution_for(expected_task)}
                )
            response = mock.Mock(status_code=200, reason="OK", text=json.dumps(data))
            response.json.return_value = data
            response.raise_for_status.return_value = None
            return response

        output = io.StringIO()
        with ExitStack() as stack:
            stack.enter_context(mock.patch.dict(os.environ, case["env"], clear=True))
            if config_root is None:
                dotenv = stack.enter_context(
                    mock.patch.object(module, "load_dotenv", return_value=False)
                )
            else:
                module.ROOT = config_root
            stack.enter_context(
                mock.patch("requests.Session.request", autospec=True, side_effect=transport)
            )
            stack.enter_context(
                mock.patch("captcha_solver_api.client.time.sleep", return_value=None)
            )
            stack.enter_context(redirect_stdout(output))
            try:
                module.main(case["args"])
            finally:
                self.output = output.getvalue()
            if config_root is None:
                dotenv.assert_called_once_with(ROOT / ".env")

        expected_endpoints = (
            ["getBalance"]
            if case.get("endpoint") == "getBalance"
            else ["createTask", "getTaskResult", "getTaskResult"]
        )
        self.assertEqual([endpoint for endpoint, _ in self.requests], expected_endpoints)
        self.assertNotIn("PRIVATE_API_KEY", self.output)
        self.assertTrue(self.output.strip())
        if case.get("endpoint") == "getBalance":
            self.assertEqual(ast.literal_eval(self.output.strip()), 12.34)
        else:
            expected_solution = solution_for(expected_task)
            if isinstance(expected_solution, dict):
                self.assertEqual(ast.literal_eval(self.output.strip()), expected_solution)
            else:
                self.assertEqual(self.output.strip(), expected_solution)
        if case.get("task", {}).get("type") == "PazlCaptchaTask":
            self.assertEqual(self.output.strip(), "8")

    def test_every_sdk_task_type_has_an_example(self):
        public_types = {
            cls.type
            for cls in vars(sdk_tasks).values()
            if isinstance(cls, type)
            and issubclass(cls, sdk_tasks.BaseTask)
            and cls is not sdk_tasks.BaseTask
        }
        covered_types = {case["task"]["type"] for case in CASES if "task" in case}
        self.assertLessEqual(public_types, covered_types)

    def test_imports_and_help_are_offline(self):
        for path in sorted((ROOT / "examples").rglob("*.py")):
            with (
                self.subTest(file=path.name),
                mock.patch("captcha_solver_api.CaptchaClient") as client,
            ):
                module = load_example(path.relative_to(ROOT / "examples").as_posix())
                client.assert_not_called()
                with redirect_stdout(io.StringIO()), self.assertRaises(SystemExit) as result:
                    module.main(["--help"])
                self.assertEqual(result.exception.code, 0)
                client.assert_not_called()

    def test_every_example_has_a_contract_and_readme_link(self):
        files = {
            path.relative_to(ROOT / "examples").as_posix()
            for path in (ROOT / "examples").rglob("*.py")
        }
        self.assertEqual(files, {case["file"] for case in CASES})
        self.assertEqual(len({case["name"] for case in CASES}), len(CASES))
        readme = (ROOT / "README.md").read_text(encoding="utf-8")
        env_template = (ROOT / ".env.example").read_text(encoding="utf-8")
        for file in files:
            with self.subTest(file=file):
                source = (ROOT / "examples" / file).read_text(encoding="utf-8")
                ast.parse(source, feature_version=(3, 9))
                self.assertIn(f"](examples/{file})", readme)
                self.assertIn("What it does:", source)
                maps = re.findall(r"^    STEP-(\d+) - (.+)$", source, re.MULTILINE)
                actions = re.findall(r"^    # STEP-(\d+): (.+)$", source, re.MULTILINE)
                self.assertEqual(maps, actions)
                self.assertGreaterEqual(len(maps), 3)
                for name in re.findall(
                    r'(?:required_env|os.getenv|optional_bool)\("([A-Z_0-9]+)"', source
                ):
                    self.assertIn(name + "=", env_template)

    def test_missing_api_key_and_target_stop_before_transport(self):
        original = next(case for case in CASES if case["name"] == "recaptcha_v2")
        for field in ("CAPTCHA_API_KEY", "RECAPTCHA_V2_TARGET_URL", "RECAPTCHA_V2_SITE_KEY"):
            with self.subTest(field=field):
                case = {**original, "env": {k: v for k, v in original["env"].items() if k != field}}
                with self.assertRaises(ValueError):
                    self.run_case(case)
                self.assertEqual(self.requests, [])

    def test_proxy_requires_address_and_numeric_port(self):
        original = next(case for case in CASES if case["name"] == "recaptcha_v2_proxy")
        for setting in ({"PROXY_ADDRESS": ""}, {"PROXY_PORT": "invalid"}):
            with self.subTest(setting=setting):
                case = {**original, "env": {**original["env"], **setting}}
                with self.assertRaises(ValueError):
                    self.run_case(case)
                self.assertEqual(self.requests, [])

    def test_enterprise_payload_must_be_an_object(self):
        original = next(case for case in CASES if case["name"] == "recaptcha_v2_enterprise")
        for value in ("{", "[]", "null"):
            with self.subTest(value=value), self.assertRaises(ValueError):
                self.run_case(
                    {
                        **original,
                        "env": {**original["env"], "RECAPTCHA_V2_ENTERPRISE_PAYLOAD": value},
                    }
                )
            self.assertEqual(self.requests, [])

    def test_custom_kaleidoscope_image_requires_matching_steps(self):
        case = next(case for case in CASES if case["name"] == "yandex_kaleidoscope")
        with self.assertRaisesRegex(ValueError, "KALEIDOSCOPE_STEPS"):
            self.run_case(
                {
                    **case,
                    "env": {**case["env"], "YANDEX_SMARTCAPTCHA_KALEIDOSCOPE_IMAGE": "custom.jpg"},
                }
            )
        self.assertEqual(self.requests, [])

    def test_invalid_kaleidoscope_sequences_do_not_submit(self):
        case = next(case for case in CASES if case["name"] == "yandex_kaleidoscope")
        for value in ("[]", "[true]", "[-1]", "{}", "[1.5]", "not-json"):
            with self.subTest(value=value), self.assertRaises(ValueError):
                self.run_case(
                    {
                        **case,
                        "env": {**case["env"], "YANDEX_SMARTCAPTCHA_KALEIDOSCOPE_STEPS": value},
                    }
                )
            self.assertEqual(self.requests, [])

    def test_api_error_does_not_create_a_replacement_task(self):
        case = next(case for case in CASES if case["name"] == "recaptcha_v2")
        with self.assertRaises(ApiError):
            self.run_case(case, {"errorId": 1, "errorCode": "ERROR_ZERO_BALANCE"})
        self.assertEqual([endpoint for endpoint, _ in self.requests], ["createTask"])

    def test_local_dotenv_has_no_priority_over_existing_environment(self):
        original = next(case for case in CASES if case["name"] == "tencent")
        env = {k: v for k, v in original["env"].items() if k != "TENCENT_TARGET_URL"}
        with tempfile.TemporaryDirectory(prefix="examples config ") as temp:
            config_root = Path(temp)
            (config_root / ".env").write_text(
                "CAPTCHA_API_KEY=WRONG_KEY\nTENCENT_TARGET_URL=https://example.org/authorized\n",
                encoding="utf-8",
            )
            self.run_case({**original, "env": env}, config_root=config_root)

    def test_boolean_settings_are_typed_before_submission(self):
        original = next(case for case in CASES if case["name"] == "recaptcha_v2")
        for value in ("invalid", "1", "null"):
            with self.subTest(value=value), self.assertRaises(ValueError):
                self.run_case(
                    {
                        **original,
                        "env": {**original["env"], "RECAPTCHA_V2_IS_INVISIBLE": value},
                    }
                )
            self.assertEqual(self.requests, [])
        self.run_case(
            {
                **original,
                "env": {**original["env"], "RECAPTCHA_V2_IS_INVISIBLE": ""},
            }
        )

    def test_score_settings_are_validated_before_submission(self):
        original = next(case for case in CASES if case["name"] == "recaptcha_v3")
        for value in ("invalid", "0.5", "nan"):
            with self.subTest(value=value), self.assertRaises(ValueError):
                self.run_case(
                    {
                        **original,
                        "env": {**original["env"], "RECAPTCHA_V3_MIN_SCORE": value},
                    }
                )
            self.assertEqual(self.requests, [])

    def test_image_example_works_from_another_directory(self):
        case = next(case for case in CASES if case["name"] == "image_to_text_math")
        previous_directory = Path.cwd()
        with tempfile.TemporaryDirectory(prefix="examples foreign cwd ") as temp:
            try:
                os.chdir(temp)
                self.run_case(case)
            finally:
                os.chdir(previous_directory)

    def test_examples_are_listed_in_running_guide(self):
        guide = (ROOT / "RUNNING.md").read_text(encoding="utf-8")
        for case in CASES:
            self.assertIn("python examples/" + case["file"], guide)

    def test_result_comments_match_sdk_solution_shapes(self):
        for case in CASES:
            if "task" not in case:
                continue
            with self.subTest(file=case["file"]):
                source = (ROOT / "examples" / case["file"]).read_text(encoding="utf-8")
                marker = source.index("    # Example SDK solution;")
                lines = []
                for line in source[marker:].splitlines()[1:]:
                    if not line.startswith("    # "):
                        break
                    lines.append(line[len("    # ") :])
                sample = json.loads("\n".join(lines))
                expected = solution_for(case["task"])
                self.assertIs(type(sample), type(expected))
                if isinstance(expected, dict):
                    for key, value in expected.items():
                        self.assertIn(key, sample)
                        self.assertIs(type(sample[key]), type(value))

    def test_reference_assets_keep_their_source_hashes(self):
        manifest = ROOT / "tests" / "fixtures" / "assets.sha256"
        for line in manifest.read_text(encoding="utf-8").splitlines():
            digest, filename = line.split()
            self.assertEqual(
                hashlib.sha256((ROOT / "assets" / filename).read_bytes()).hexdigest(), digest
            )


def make_contract_test(case):
    def test(self):
        self.run_case(case)

    return test


for case in CASES:
    name = "test_contract_" + re.sub(r"[^a-zA-Z0-9_]", "_", case["name"])
    setattr(ExamplesTest, name, make_contract_test(case))


if __name__ == "__main__":
    unittest.main()
