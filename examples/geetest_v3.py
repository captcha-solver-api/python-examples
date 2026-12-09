"""Solve GeeTest v3 with the official Python SDK.

What it does:
    Submits one task, using a customer proxy only with --proxy, and prints its solution.

How it works:
    STEP-01 - Read the selected configuration and API key.
    STEP-02 - Create one task from the target parameters.
    STEP-03 - Call solve() to create the task and wait for its solution.
    STEP-04 - Print the result; applying it is target-specific.

Capture a fresh gt/challenge pair from the target before each run.
"""

import argparse
import os
import sys
from pathlib import Path

from captcha_solver_api import CaptchaClient, CaptchaError
from captcha_solver_api.tasks import GeeTestTask, GeeTestTaskProxyless
from dotenv import load_dotenv

ROOT = Path(__file__).resolve().parents[1]


def required_env(name: str) -> str:
    """Read a required setting without accepting template credentials."""
    value = os.getenv(name, "").strip()
    if not value or value.startswith("YOUR_") or value == "your_api_key_here":
        raise ValueError(f"Set {name} in the environment or the repository's .env file.")
    return value


def main(argv=None) -> None:
    """Run one GeeTest v3 request."""
    # STEP-01: Read the selected configuration and API key.
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--proxy", action="store_true", help="Use the configured solver proxy.")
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
    task = (GeeTestTask if args.proxy else GeeTestTaskProxyless)(
        websiteURL=required_env("GEETEST_V3_TARGET_URL"),
        version=3,
        gt=required_env("GEETEST_V3_GT"),
        challenge=required_env("GEETEST_V3_CHALLENGE"),
        geetestApiServerSubdomain=os.getenv("GEETEST_V3_API_SUBDOMAIN") or None,
        userAgent=os.getenv("GEETEST_V3_USER_AGENT") or None,
        risk_type=os.getenv("GEETEST_V3_RISK_TYPE") or None,
        **proxy,
    )

    # STEP-03: Call solve() to create the task and wait for its solution.
    with CaptchaClient(api_key, timeout=300) as solver:
        solution = solver.solve(task)

    # STEP-04: Print the result; applying it is target-specific.
    # Solution fields: challenge, validate and seccode; keep them together.
    print(solution)


if __name__ == "__main__":
    try:
        main()
    except (CaptchaError, OSError, ValueError) as error:
        sys.exit(str(error))
