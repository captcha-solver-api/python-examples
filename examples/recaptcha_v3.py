"""Solve reCAPTCHA v3 with the official Python SDK.

What it does:
    Submits one task and prints its solution.

How it works:
    STEP-01 - Read the selected configuration and API key.
    STEP-02 - Create one task from the target parameters.
    STEP-03 - Call solve() to create the task and wait for its solution.
    STEP-04 - Print the result; applying it is target-specific.
"""

import argparse
import os
import sys
from pathlib import Path

from captcha_solver_api import CaptchaClient, CaptchaError
from captcha_solver_api.tasks import RecaptchaV3TaskProxyless
from dotenv import load_dotenv

ROOT = Path(__file__).resolve().parents[1]


def required_env(name: str) -> str:
    """Read a required setting without accepting template credentials."""
    value = os.getenv(name, "").strip()
    if not value or value.startswith("YOUR_") or value == "your_api_key_here":
        raise ValueError(f"Set {name} in the environment or the repository's .env file.")
    return value


def main(argv=None) -> None:
    """Run one reCAPTCHA v3 request."""
    # STEP-01: Read the selected configuration and API key.
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--enterprise", action="store_true", help="Use reCAPTCHA Enterprise.")
    parser.add_argument("--min-score", type=float, choices=(0.3, 0.7, 0.9), default=0.3)
    args = parser.parse_args(argv)
    load_dotenv(ROOT / ".env")
    api_key = required_env("CAPTCHA_API_KEY")

    # STEP-02: Create one task from the target parameters.
    task = RecaptchaV3TaskProxyless(
        websiteURL=required_env("RECAPTCHA_V3_TARGET_URL"),
        websiteKey=required_env("RECAPTCHA_V3_SITE_KEY"),
        minScore=args.min_score,
        pageAction=os.getenv("RECAPTCHA_V3_PAGE_ACTION") or None,
        isEnterprise=args.enterprise,
        apiDomain=os.getenv("RECAPTCHA_V3_API_DOMAIN") or None,
    )

    # STEP-03: Call solve() to create the task and wait for its solution.
    with CaptchaClient(api_key, timeout=180) as solver:
        solution = solver.solve(task)

    # STEP-04: Print the result; applying it is target-specific.
    print(solution["gRecaptchaResponse"])


if __name__ == "__main__":
    try:
        main()
    except (CaptchaError, OSError, ValueError) as error:
        sys.exit(str(error))
