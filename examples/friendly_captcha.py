"""Solve Friendly Captcha v1/v2 with the official Python SDK.

What it does:
    Submits one task, using a customer proxy only with --proxy, and prints its solution.

How it works:
    STEP-01 - Read the selected configuration and API key.
    STEP-02 - Create one task from the target parameters.
    STEP-03 - Call solve() to create the task and wait for its solution.
    STEP-04 - Print the result; applying it is target-specific.

Block the widget script before loading the target page when applying the token.
See https://captcha-solver.com/en/docs/token-usage#friendly-captcha.
"""

import argparse
import os
import sys
from pathlib import Path

from captcha_solver_api import CaptchaClient, CaptchaError
from dotenv import load_dotenv

ROOT = Path(__file__).resolve().parents[1]


def required_env(name: str) -> str:
    """Read a required setting without accepting template credentials."""
    value = os.getenv(name, "").strip()
    if not value or value.startswith("YOUR_") or value == "your_api_key_here":
        raise ValueError(f"Set {name} in the environment or the repository's .env file.")
    return value


def main(argv=None) -> None:
    """Run one Friendly Captcha v1/v2 request."""
    # STEP-01: Read the selected configuration and API key.
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--proxy", action="store_true", help="Use the configured solver proxy.")
    parser.add_argument("--version", choices=("v1", "v2"), default="v2", help="Widget version.")
    args = parser.parse_args(argv)
    try:
        from captcha_solver_api.tasks import FriendlyCaptchaTask, FriendlyCaptchaTaskProxyless
    except ImportError as error:
        raise ValueError(
            "Install the Friendly Captcha SDK preview: pip install --force-reinstall -r requirements-friendly.txt"
        ) from error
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
    task = (FriendlyCaptchaTask if args.proxy else FriendlyCaptchaTaskProxyless)(
        websiteURL=required_env("FRIENDLY_CAPTCHA_TARGET_URL"),
        websiteKey=required_env("FRIENDLY_CAPTCHA_SITE_KEY"),
        version=args.version,
        moduleScript=os.getenv("FRIENDLY_CAPTCHA_MODULE_SCRIPT") or None,
        nomoduleScript=os.getenv("FRIENDLY_CAPTCHA_NOMODULE_SCRIPT") or None,
        **proxy,
    )

    # STEP-03: Call solve() to create the task and wait for its solution.
    with CaptchaClient(api_key, timeout=300) as solver:
        solution = solver.solve(task)

    # STEP-04: Print the result; applying it is target-specific.
    print(solution["token"])


if __name__ == "__main__":
    try:
        main()
    except (CaptchaError, OSError, ValueError) as error:
        sys.exit(str(error))
