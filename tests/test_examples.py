"""Exercise the actual examples and SDK with synthetic transport only."""

import ast
import base64
import importlib.util
import io
import json
import logging
import os
import re
import runpy
import shutil
import tempfile
import unittest
from contextlib import ExitStack, redirect_stdout
from copy import deepcopy
from pathlib import Path
from unittest import mock

import captcha_solver_api.tasks as sdk_tasks
from captcha_solver_api import CaptchaError
from dotenv import load_dotenv as real_load_dotenv
from requests import ConnectionError, HTTPError, Timeout

from tests.contracts import (
    case_method_name,
    load_cases,
    validate_balance,
    validate_manifest,
    validate_solution,
)

ROOT = Path(__file__).resolve().parents[1]
CASES = load_cases(ROOT)


def load_example(filename):
    """Import an example without running its command-line entry point."""
    spec = importlib.util.spec_from_file_location(
        "example_under_test", ROOT / "examples" / filename
    )
    module = importlib.util.module_from_spec(spec)
    with mock.patch(
        "dotenv.load_dotenv", side_effect=AssertionError("Configuration loaded at import")
    ):
        spec.loader.exec_module(module)
    return module


def solution_for(task):
    """Return a synthetic API solution for the actual serialized task type."""
    kind = task["type"]
    if kind.startswith("Recaptcha"):
        return {"gRecaptchaResponse": "TEST_TOKEN"}
    if kind == "SmartCaptchaTask":
        return {
            "coordinates": [
                {"x": 118, "y": 142},
                {"x": 216, "y": 127},
                {"x": 62, "y": 59},
                {"x": 252, "y": 30},
                {"x": 173, "y": 42},
            ]
        }
    if kind == "CoordinatesTask":
        return (
            {"coordinates": [{"x": 110, "y": 150}, {"x": 430, "y": 125}]}
            if task.get("maxClicks") == 3
            else {"coordinates": [{"x": 140, "y": 110}]}
        )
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
        return {"text": "11" if task.get("math") else "58204"}
    return {"token": "TEST_TOKEN"}


class ExamplesTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.temporary = tempfile.TemporaryDirectory(prefix="python examples sandbox ")
        cls.addClassCleanup(cls.temporary.cleanup)
        cls.sandbox = Path(cls.temporary.name).resolve() / "repo with spaces"
        shutil.copytree(ROOT / "examples", cls.sandbox / "examples")
        shutil.copytree(ROOT / "assets", cls.sandbox / "assets")
        (cls.sandbox / ".env").write_text("CAPTCHA_API_KEY=POISONED_DOTENV_KEY\n", encoding="utf-8")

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

    def run_case(
        self, case, response_error=None, config_root=None, *, as_script=False, failure=None
    ):
        """Run an imported main or the real __main__ entry point with the real SDK."""
        self.requests = []
        self.output = ""
        if as_script and config_root is not None:
            raise ValueError("Script tests use their isolated repository.")
        expected_task = dict(case.get("task", {}))
        for field, asset in case.get("assets", {}).items():
            expected_task[field] = base64.b64encode((ROOT / "assets" / asset).read_bytes()).decode(
                "ascii"
            )
        polls = 0

        def transport(session, method, url, **kwargs):
            nonlocal polls
            self.assertEqual(method.upper(), "POST")
            endpoint = url.rsplit("/", 1)[-1]
            self.assertEqual(url, "https://api.captcha-solver.com/" + endpoint)
            payload = kwargs["json"]
            self.requests.append((endpoint, payload))
            if endpoint == "createTask":
                expected_payload = {"clientKey": "PRIVATE_API_KEY", "task": expected_task}
                if case.get("languagePool") is not None:
                    expected_payload["languagePool"] = case["languagePool"]
                self.assertEqual(payload, expected_payload)
                self.assertEqual(
                    json.dumps(payload, sort_keys=True),
                    json.dumps(expected_payload, sort_keys=True),
                )
            elif endpoint == "getBalance":
                self.assertEqual(payload, {"clientKey": "PRIVATE_API_KEY"})
            else:
                self.assertEqual(endpoint, "getTaskResult")
                self.assertEqual(payload, {"clientKey": "PRIVATE_API_KEY", "taskId": 123})
                polls += 1
            active_failure = failure
            if failure and failure.startswith("poll-"):
                active_failure = failure[5:] if endpoint == "getTaskResult" else None
            if active_failure == "network":
                raise ConnectionError("Synthetic connection failure")
            if active_failure == "timeout":
                raise Timeout("Synthetic HTTP timeout")
            if response_error is not None:
                data = response_error
            elif active_failure == "api":
                data = {"errorId": 1, "errorCode": "ERROR_CAPTCHA_UNSOLVABLE"}
            elif endpoint == "getBalance":
                data = {"errorId": 0, "balance": 12.34}
            elif endpoint == "createTask":
                data = {"errorId": 0, "taskId": 123}
            else:
                data = (
                    {"errorId": 0, "status": "processing"}
                    if polls == 1
                    else {"errorId": 0, "status": "ready", "solution": solution_for(expected_task)}
                )
            response = mock.Mock(
                status_code=503 if active_failure == "http" else 200,
                reason="Synthetic",
                text=json.dumps(data),
            )
            response.json.return_value = data
            response.raise_for_status.return_value = None
            if active_failure == "http":
                response.raise_for_status.side_effect = HTTPError(
                    "Synthetic HTTP 503", response=response
                )
            if active_failure == "json":
                response.json.side_effect = ValueError("Synthetic non-JSON response")
            return response

        output = io.StringIO()
        logs = io.StringIO()
        with ExitStack() as stack:
            stack.enter_context(
                mock.patch.object(logging.getLogger(), "handlers", [logging.StreamHandler(logs)])
            )
            stack.enter_context(mock.patch.dict(os.environ, case["env"], clear=True))
            if as_script:
                script = self.sandbox / "examples" / case["file"]
                dotenv = stack.enter_context(mock.patch("dotenv.load_dotenv", return_value=False))
                stack.enter_context(mock.patch("sys.argv", [str(script), *case["args"]]))
            else:
                module = load_example(case["file"])
                if config_root is None:
                    dotenv = stack.enter_context(
                        mock.patch.object(module, "load_dotenv", return_value=False)
                    )
                else:
                    module.ROOT = config_root
                    module.load_dotenv = real_load_dotenv
            stack.enter_context(
                mock.patch("requests.Session.request", autospec=True, side_effect=transport)
            )
            stack.enter_context(
                mock.patch("captcha_solver_api.client.time.sleep", return_value=None)
            )
            stack.enter_context(redirect_stdout(output))
            try:
                if as_script:
                    runpy.run_path(str(script), run_name="__main__")
                else:
                    module.main()
            finally:
                self.output = output.getvalue()
                self.logs = logs.getvalue()
            if config_root is None:
                dotenv.assert_called_once_with((self.sandbox if as_script else ROOT) / ".env")

        expected_endpoints = (
            ["getBalance"]
            if case.get("endpoint") == "getBalance"
            else ["createTask", "getTaskResult", "getTaskResult"]
        )
        self.assertEqual([endpoint for endpoint, _ in self.requests], expected_endpoints)
        self.assertNotIn("PRIVATE_API_KEY", self.output)
        self.assertNotIn("PRIVATE_API_KEY", self.logs)
        if case.get("debug"):
            self.assertIn("SOLVE SUMMARY", self.logs)
        self.assertTrue(self.output.strip())
        if case.get("endpoint") == "getBalance":
            value = ast.literal_eval(self.output.strip())
            validate_balance(value)
            self.assertEqual(value, 12.34)
        else:
            expected_solution = solution_for(expected_task)
            value = (
                ast.literal_eval(self.output.strip())
                if isinstance(expected_solution, dict)
                else self.output.strip()
            )
            validate_solution(value, expected_task)
            self.assertEqual(value, expected_solution)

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

    def test_imports_are_offline(self):
        for path in sorted((ROOT / "examples").rglob("*.py")):
            with (
                self.subTest(file=path.name),
                mock.patch("captcha_solver_api.CaptchaClient") as client,
            ):
                load_example(path.relative_to(ROOT / "examples").as_posix())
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
                maps = re.findall(r"^    STEP-(\d+) - (.+)$", source, re.MULTILINE)
                actions = re.findall(r"^    # STEP-(\d+): (.+)$", source, re.MULTILINE)
                self.assertEqual(maps, actions)
                self.assertGreaterEqual(len(maps), 3)
                for name in re.findall(
                    r'os.getenv\("([A-Z_0-9]+)"|os.environ\["([A-Z_0-9]+)"\]', source
                ):
                    self.assertIn((name[0] or name[1]) + "=", env_template)
                tree = ast.parse(source)
                functions = [node for node in tree.body if isinstance(node, ast.FunctionDef)]
                self.assertEqual([node.name for node in functions], ["main"])
                self.assertFalse(
                    any(isinstance(node, (ast.Try, ast.For, ast.While)) for node in ast.walk(tree))
                )
                calls = [
                    node
                    for node in ast.walk(tree)
                    if isinstance(node, ast.Call)
                    and isinstance(node.func, ast.Attribute)
                    and node.func.attr in {"solve", "get_balance"}
                ]
                self.assertEqual(len(calls), 1)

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

    def test_image_example_works_from_another_directory(self):
        case = next(case for case in CASES if case["name"] == "image_to_text_math")
        previous_directory = Path.cwd()
        with tempfile.TemporaryDirectory(prefix="examples foreign cwd ") as temp:
            try:
                os.chdir(temp)
                self.run_case(case, as_script=True)
            finally:
                os.chdir(previous_directory)

    def test_examples_are_listed_in_running_guide(self):
        guide = (ROOT / "RUNNING.md").read_text(encoding="utf-8")
        for case in CASES:
            self.assertIn("python examples/" + case["file"], guide)

    def test_result_comments_match_sdk_solution_shapes(self):
        for case in CASES:
            with self.subTest(file=case["file"]):
                source = (ROOT / "examples" / case["file"]).read_text(encoding="utf-8")
                if "task" not in case:
                    value = re.search(r"# Example balance: ([^ ]+)", source).group(1)
                    validate_balance(json.loads(value))
                    continue
                marker = source.index("    # Example SDK solution;")
                lines = []
                for line in source[marker:].splitlines()[1:]:
                    if not line.startswith("    # "):
                        break
                    lines.append(line[len("    # ") :])
                validate_solution(json.loads("\n".join(lines)), case["task"])

    def test_reference_assets_keep_their_source_hashes(self):
        manifest = ROOT / "tests" / "fixtures" / "assets.sha256"
        validate_manifest(manifest.read_text(encoding="utf-8"), ROOT)

    def unique_cases(self):
        """One synthetic configuration per standalone script."""
        return list({case["file"]: case for case in reversed(CASES)}.values())

    def test_sdk_errors_propagate_without_replacement_tasks(self):
        for case in self.unique_cases():
            for failure in ("api", "http", "network", "timeout", "json"):
                with self.subTest(file=case["file"], failure=failure):
                    with self.assertRaises(CaptchaError):
                        self.run_case(case, as_script=True, failure=failure)
                    self.assertEqual(self.output, "")
                    expected = case.get("endpoint", "createTask")
                    self.assertEqual([endpoint for endpoint, _ in self.requests], [expected])

    def test_polling_errors_keep_the_sdk_task_id(self):
        for case in self.unique_cases():
            if "task" not in case:
                continue
            for failure in ("api", "http", "network", "timeout", "json"):
                with self.subTest(file=case["file"], failure=failure):
                    with self.assertRaises(CaptchaError) as result:
                        self.run_case(case, as_script=True, failure="poll-" + failure)
                    self.assertEqual(result.exception.task_id, 123)
                    self.assertEqual(self.output, "")
                    polls = 1 if failure == "api" else 4
                    self.assertEqual(
                        [endpoint for endpoint, _ in self.requests],
                        ["createTask"] + ["getTaskResult"] * polls,
                    )

    def test_missing_environment_settings_stop_before_transport(self):
        for original in self.unique_cases():
            source = (ROOT / "examples" / original["file"]).read_text(encoding="utf-8")
            required = set(re.findall(r'os.environ\["([A-Z_0-9]+)"\]', source))
            self.assertIn("CAPTCHA_API_KEY", required)
            for name in sorted(required):
                case = deepcopy(original)
                case["env"].pop(name, None)
                with self.subTest(file=case["file"], setting=name):
                    with self.assertRaises(KeyError):
                        self.run_case(case, as_script=True)
                    self.assertEqual(self.requests, [])

    def test_missing_image_files_stop_before_transport(self):
        for original in self.unique_cases():
            if not original.get("assets"):
                continue
            source = (ROOT / "examples" / original["file"]).read_text(encoding="utf-8")
            settings = re.findall(r'os.getenv\("([A-Z_0-9]*(?:IMAGE|INSTRUCTIONS))"\)', source)
            self.assertTrue(settings)
            for name in settings:
                case = deepcopy(original)
                case["env"][name] = "assets/no such image.png"
                with self.subTest(file=case["file"], setting=name):
                    with self.assertRaises(FileNotFoundError):
                        self.run_case(case, as_script=True)
                    self.assertEqual(self.requests, [])

    def test_friendly_script_urls_are_independent_in_all_four_variants(self):
        for original in self.unique_cases():
            if not original["file"].startswith("friendly/"):
                continue
            version = original["task"]["version"].upper()
            for fields in (
                (),
                ("moduleScript",),
                ("nomoduleScript",),
                ("moduleScript", "nomoduleScript"),
            ):
                case = deepcopy(original)
                for field, suffix in (
                    ("moduleScript", "MODULE_SCRIPT"),
                    ("nomoduleScript", "NOMODULE_SCRIPT"),
                ):
                    name = f"FRIENDLY_CAPTCHA_{version}_{suffix}"
                    case["env"].pop(name, None)
                    case["task"].pop(field, None)
                    if field in fields:
                        url = f'https://example.org/{field}.js?quoted="value"&x=1'
                        case["env"][name] = url
                        case["task"][field] = url
                with self.subTest(file=case["file"], fields=fields):
                    self.run_case(case, as_script=True)

    def test_optional_proxy_credentials_are_independent(self):
        for original in self.unique_cases():
            if "proxyAddress" not in original.get("task", {}):
                continue
            for fields in (
                (),
                ("proxyLogin",),
                ("proxyPassword",),
                ("proxyLogin", "proxyPassword"),
            ):
                case = deepcopy(original)
                for field, name in (
                    ("proxyLogin", "PROXY_LOGIN"),
                    ("proxyPassword", "PROXY_PASSWORD"),
                ):
                    if field not in fields:
                        case["env"][name] = ""
                        case["task"].pop(field, None)
                with self.subTest(file=case["file"], fields=fields):
                    self.run_case(case, as_script=True)


def make_contract_test(case):
    def test(self):
        self.run_case(case, as_script=True)

    return test


for case in CASES:
    name = case_method_name(case)
    setattr(ExamplesTest, name, make_contract_test(case))


if __name__ == "__main__":
    unittest.main()
