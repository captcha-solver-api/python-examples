"""Solve reCAPTCHA v2 Enterprise with the official Python SDK.

What it does:
    Submits one task, using a customer proxy only with --proxy, and prints its solution.

How it works:
    STEP-01 - Read the selected configuration and API key.
    STEP-02 - Create one task from the target parameters.
    STEP-03 - Call solve() to create the task and wait for its solution.
    STEP-04 - Print the result; applying it is target-specific.
"""

import argparse
import json
import os
import sys
from pathlib import Path

from captcha_solver_api import CaptchaClient, CaptchaError
from captcha_solver_api.tasks import RecaptchaV2EnterpriseTask, RecaptchaV2EnterpriseTaskProxyless
from dotenv import load_dotenv

ROOT = Path(__file__).resolve().parents[1]


def required_env(name: str) -> str:
    """Read a required setting without accepting template credentials."""
    value = os.getenv(name, "").strip()
    if not value or value.startswith("YOUR_") or value == "your_api_key_here":
        raise ValueError(f"Set {name} in the environment or the repository's .env file.")
    return value


def main(argv=None) -> None:
    """Run one reCAPTCHA v2 Enterprise request."""
    # STEP-01: Read the selected configuration and API key.
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--proxy", action="store_true", help="Use the configured solver proxy.")
    parser.add_argument("--invisible", action="store_true", help="Use an invisible widget.")
    args = parser.parse_args(argv)
    load_dotenv(ROOT / ".env")
    api_key = required_env("CAPTCHA_API_KEY")
    proxy = {}
    if args.proxy:
        proxy = {
            "proxyType": os.getenv("PROXY_TYPE") or "http",
            "proxyAddress": required_env("PROXY_ADDRESS"),
            "proxyPort": int(required_env("PROXY_PORT")),
            "proxyLogin": os.getenv("PROXY_LOGIN") or None,
            "proxyPassword": os.getenv("PROXY_PASSWORD") or None,
        }

    # STEP-02: Create one task from the target parameters.
    enterprise_payload = json.loads(os.getenv("RECAPTCHA_V2_ENTERPRISE_PAYLOAD") or "{}")
    if not isinstance(enterprise_payload, dict):
        raise ValueError("RECAPTCHA_V2_ENTERPRISE_PAYLOAD must be a JSON object.")
    task = (RecaptchaV2EnterpriseTask if args.proxy else RecaptchaV2EnterpriseTaskProxyless)(
        websiteURL=required_env("RECAPTCHA_V2_ENTERPRISE_TARGET_URL"),
        websiteKey=required_env("RECAPTCHA_V2_ENTERPRISE_SITE_KEY"),
        enterprisePayload=enterprise_payload,
        isInvisible=args.invisible,
        apiDomain=os.getenv("RECAPTCHA_V2_ENTERPRISE_API_DOMAIN") or None,
        userAgent=os.getenv("RECAPTCHA_V2_ENTERPRISE_USER_AGENT") or None,
        cookies=os.getenv("RECAPTCHA_V2_ENTERPRISE_COOKIES") or None,
        **proxy,
    )

    # STEP-03: Call solve() to create the task and wait for its solution.
    with CaptchaClient(api_key, timeout=120) as solver:
        solution = solver.solve(task)

    # STEP-04: Print the result; applying it is target-specific.
    print(solution["gRecaptchaResponse"])


if __name__ == "__main__":
    try:
        main()
    except (CaptchaError, OSError, ValueError) as error:
        sys.exit(str(error))
