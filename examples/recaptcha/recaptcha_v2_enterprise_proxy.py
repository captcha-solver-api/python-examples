"""Solve reCAPTCHA v2 Enterprise through your proxy.

What it does:
    Submits one RecaptchaV2EnterpriseTask task and prints the SDK solution.

How it works:
    STEP-01 - Read the selected configuration and API key.
    STEP-02 - Create one RecaptchaV2EnterpriseTask task.
    STEP-03 - Call solve() to create the task and wait for its solution.
    STEP-04 - Print the SDK solution; applying it is target-specific.
"""

import argparse
import json
import os
import sys
from pathlib import Path

from captcha_solver_api import CaptchaClient, CaptchaError
from captcha_solver_api.tasks import RecaptchaV2EnterpriseTask
from dotenv import load_dotenv

ROOT = Path(__file__).resolve().parents[2]


def required_env(name: str) -> str:
    """Read a required setting without accepting template credentials."""
    value = os.getenv(name, "").strip()
    if not value or value.startswith("YOUR_") or value == "your_api_key_here":
        raise ValueError(f"Set {name} in the environment or the repository's .env file.")
    return value


def optional_bool(name: str) -> bool:
    """Read a true/false option from the selected configuration."""
    value = (os.getenv(name) or "false").strip().lower()
    if value not in {"true", "false"}:
        raise ValueError(f"{name} must be true or false.")
    return value == "true"


def main(argv=None) -> None:
    """Run this standalone reCAPTCHA v2 Enterprise example once."""
    # STEP-01: Read the selected configuration and API key.
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.parse_args(argv)
    load_dotenv(ROOT / ".env")
    api_key = required_env("CAPTCHA_API_KEY")

    # STEP-02: Create one RecaptchaV2EnterpriseTask task.
    enterprise_payload = json.loads(os.getenv("RECAPTCHA_V2_ENTERPRISE_PAYLOAD") or "{}")
    if not isinstance(enterprise_payload, dict):
        raise ValueError("RECAPTCHA_V2_ENTERPRISE_PAYLOAD must be a JSON object.")
    task = RecaptchaV2EnterpriseTask(
        websiteURL=required_env("RECAPTCHA_V2_ENTERPRISE_TARGET_URL"),
        websiteKey=required_env("RECAPTCHA_V2_ENTERPRISE_SITE_KEY"),
        enterprisePayload=enterprise_payload,
        isInvisible=optional_bool("RECAPTCHA_V2_ENTERPRISE_IS_INVISIBLE"),
        apiDomain=os.getenv("RECAPTCHA_V2_ENTERPRISE_API_DOMAIN") or None,
        userAgent=os.getenv("RECAPTCHA_V2_ENTERPRISE_USER_AGENT") or None,
        cookies=os.getenv("RECAPTCHA_V2_ENTERPRISE_COOKIES") or None,
        proxyType=os.getenv("PROXY_TYPE") or "http",
        proxyAddress=required_env("PROXY_ADDRESS"),
        proxyPort=int(required_env("PROXY_PORT")),
        proxyLogin=os.getenv("PROXY_LOGIN") or None,
        proxyPassword=os.getenv("PROXY_PASSWORD") or None,
    )

    # STEP-03: Call solve() to create the task and wait for its solution.
    with CaptchaClient(api_key, timeout=120) as solver:
        solution = solver.solve(task)

    # STEP-04: Print the SDK solution; applying it is target-specific.
    # Example SDK solution; illustrative values and abbreviated tokens.
    # {
    #   "gRecaptchaResponse": "03AGdBq..."
    # }
    print(solution)


if __name__ == "__main__":
    try:
        main()
    except (CaptchaError, OSError, ValueError) as error:
        task_id = getattr(error, "task_id", None)
        sys.exit(f"Task {task_id}: {error}" if task_id is not None else str(error))
