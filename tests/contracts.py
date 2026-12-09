"""Independent request-fixture, solution and reference-asset contracts."""

import hashlib
import json
import math
import re
from pathlib import PurePosixPath

RECAPTCHA = {
    "RecaptchaV2TaskProxyless",
    "RecaptchaV2Task",
    "RecaptchaV2EnterpriseTaskProxyless",
    "RecaptchaV2EnterpriseTask",
    "RecaptchaV3TaskProxyless",
}
TOKENS = {
    "TurnstileTaskProxyless",
    "TurnstileTask",
    "YandexSmartCaptchaTaskProxyless",
    "YandexSmartCaptchaTask",
    "FriendlyCaptchaTaskProxyless",
    "FriendlyCaptchaTask",
}
GEETEST = {"GeeTestTaskProxyless", "GeeTestTask"}
TENCENT = {"TencentTaskProxyless", "TencentTask"}
COORDINATES = {"CoordinatesTask", "SmartCaptchaTask"}
TASK_TYPES = (
    RECAPTCHA
    | TOKENS
    | GEETEST
    | TENCENT
    | COORDINATES
    | {
        "ImageToTextTask",
        "PazlCaptchaTask",
    }
)


def require(condition, message):
    if not condition:
        raise ValueError(message)


def case_method_name(case):
    """Use the same collision-checked method name as the dynamic test loader."""
    return "test_contract_" + re.sub(r"[^a-zA-Z0-9_]", "_", case["name"])


def relative_file(root, name):
    """Resolve a portable fixture path strictly within the named root."""
    require(
        isinstance(name, str) and name and "\\" not in name and ":" not in name,
        "Fixture file must be a portable relative path.",
    )
    path = PurePosixPath(name)
    require(
        not path.is_absolute() and ".." not in path.parts and path.as_posix() == name,
        "Fixture path is not a canonical relative path.",
    )
    resolved = (root / name).resolve()
    require(
        root.resolve() in resolved.parents and resolved.is_file(),
        "Fixture file is missing or outside its root.",
    )
    return resolved


def validate_cases(cases, root):
    """Reject invalid or incomplete fixtures before importing any example."""
    require(isinstance(cases, list) and cases, "Request fixtures must be a non-empty array.")
    names = set()
    methods = set()
    files = set()
    for case in cases:
        require(isinstance(case, dict), "Request fixture must be an object.")
        name = case.get("name")
        require(isinstance(name, str) and name.strip(), "Fixture name is required.")
        require(name not in names, "Duplicate fixture name.")
        method = case_method_name(case)
        require(method not in methods, "Fixture names collide after test-name normalization.")
        names.add(name)
        methods.add(method)
        file = case.get("file")
        relative_file(root / "examples", file)
        require(file.endswith(".py"), "Fixture must reference a Python example.")
        files.add(file)
        env = case.get("env")
        require(
            isinstance(env, dict)
            and all(
                isinstance(k, str) and re.fullmatch(r"[A-Z_][A-Z_0-9]*", k) and isinstance(v, str)
                for k, v in env.items()
            ),
            "Fixture environment must contain string settings.",
        )
        require(
            env.get("CAPTCHA_API_KEY") == "PRIVATE_API_KEY",
            "Request fixtures must use the synthetic API key.",
        )
        args = case.get("args")
        require(
            isinstance(args, list) and all(isinstance(arg, str) for arg in args),
            "Fixture arguments must be a string array.",
        )
        endpoint = case.get("endpoint", "createTask")
        require(
            isinstance(endpoint, str) and endpoint in {"createTask", "getBalance"},
            "Unknown fixture endpoint.",
        )
        if endpoint == "createTask":
            task = case.get("task")
            require(
                isinstance(task, dict)
                and isinstance(task.get("type"), str)
                and task["type"] in TASK_TYPES,
                "Unknown or missing task type.",
            )
        else:
            require("task" not in case, "Balance fixtures must not create tasks.")
        pool = case.get("languagePool")
        require(
            pool is None or isinstance(pool, str) and pool in {"en", "ru"}, "Invalid language pool."
        )
        assets = case.get("assets", {})
        require(isinstance(assets, dict), "Asset fixtures must be an object.")
        for field, asset in assets.items():
            require(field in {"body", "image", "imgInstructions"}, "Unknown image field.")
            relative_file(root / "assets", asset)
    actual = {
        file.relative_to(root / "examples").as_posix() for file in (root / "examples").rglob("*.py")
    }
    require(files == actual, "Request fixtures must cover every example exactly.")
    return cases


def load_cases(root):
    """Load and validate the on-disk fixture set before generating tests."""
    data = json.loads((root / "tests" / "fixtures" / "tasks.json").read_text(encoding="utf-8"))
    return validate_cases(data, root)


def validate_solution(solution, task):
    """Validate documented SDK solutions without depending on sample values."""
    kind = task["type"]
    require(kind in TASK_TYPES, "Unknown task solution type.")
    if kind == "PazlCaptchaTask":
        require(
            isinstance(solution, str) and re.fullmatch(r"[0-9]+", solution),
            "Kaleidoscope solution must be a string click count.",
        )
        return
    require(isinstance(solution, dict), "SDK solution must be an object.")
    if kind in RECAPTCHA:
        fields = ["gRecaptchaResponse"]
    elif kind in TOKENS:
        fields = ["token"]
    elif kind == "ImageToTextTask":
        fields = ["text"]
    elif kind in TENCENT:
        fields = ["appid", "ticket", "randstr"]
        require(
            type(solution.get("ret")) is int and solution["ret"] == 0,
            "Tencent ret must be numeric zero.",
        )
    elif kind in GEETEST:
        fields = (
            ["captcha_id", "lot_number", "pass_token", "gen_time", "captcha_output"]
            if task.get("version", 3) == 4
            else ["challenge", "validate", "seccode"]
        )
    else:
        points = solution.get("coordinates")
        require(isinstance(points, list) and points, "Coordinates must be a non-empty array.")
        for point in points:
            require(
                isinstance(point, dict)
                and all(type(point.get(axis)) is int and point[axis] >= 0 for axis in ("x", "y")),
                "Coordinate points need non-negative integer x/y values.",
            )
        low, high = task.get("minClicks", 1), task.get("maxClicks", 1000000)
        require(
            type(low) is int and type(high) is int and low <= len(points) <= high,
            "Coordinate count is outside the task's limits.",
        )
        return
    for field in fields:
        require(
            isinstance(solution.get(field), str) and solution[field],
            f"Solution field {field} must be a non-empty string.",
        )
    if kind in RECAPTCHA and "token" in solution:
        require(
            solution["token"] == solution["gRecaptchaResponse"], "reCAPTCHA token aliases differ."
        )
    if kind in TOKENS and "userAgent" in solution:
        require(
            isinstance(solution["userAgent"], str) and solution["userAgent"],
            "Reported User-Agent must be a non-empty string.",
        )


def validate_balance(balance):
    require(
        type(balance) in {int, float} and math.isfinite(balance) and balance >= 0,
        "Balance must be a finite non-negative number.",
    )


def validate_manifest(text, root):
    """Require one correct source hash for every reference image."""
    entries = {}
    for line in text.splitlines():
        require(len(line.split()) == 2, "Invalid asset manifest line.")
        digest, filename = line.split()
        require(re.fullmatch(r"[0-9a-f]{64}", digest), "Invalid SHA-256 digest.")
        require(filename not in entries, "Duplicate asset manifest entry.")
        path = relative_file(root / "assets", filename)
        require(hashlib.sha256(path.read_bytes()).hexdigest() == digest, "Asset bytes changed.")
        entries[filename] = digest
    actual = {
        path.relative_to(root / "assets").as_posix()
        for path in (root / "assets" / "captchas").rglob("*")
        if path.is_file()
    }
    require(
        entries and set(entries) == actual, "Manifest must cover every reference image exactly."
    )
    return entries
