"""Solve Friendly Captcha v2 through your proxy.

What it does:
    Submits one FriendlyCaptchaTask task and prints the SDK solution.

How it works:
    STEP-01 - Read the selected configuration and API key.
    STEP-02 - Create one FriendlyCaptchaTask task.
    STEP-03 - Call solve() to create the task and wait for its solution.
    STEP-04 - Print the SDK solution; applying it is target-specific.

Block the widget script before loading the target page when applying the token.
See https://captcha-solver.com/en/docs/token-usage#friendly-captcha.
"""

import argparse
import os
import sys
from pathlib import Path

from captcha_solver_api import CaptchaClient, CaptchaError
from dotenv import load_dotenv

ROOT = Path(__file__).resolve().parents[2]


def required_env(name: str) -> str:
    """Read a required setting without accepting template credentials."""
    value = os.getenv(name, "").strip()
    if not value or value.startswith("YOUR_") or value == "your_api_key_here":
        raise ValueError(f"Set {name} in the environment or the repository's .env file.")
    return value


def main(argv=None) -> None:
    """Run this standalone Friendly Captcha v2 example once."""
    # STEP-01: Read the selected configuration and API key.
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.parse_args(argv)
    try:
        from captcha_solver_api.tasks import FriendlyCaptchaTask
    except ImportError as error:
        raise ValueError(
            "Install the Friendly SDK preview: pip install --force-reinstall -r requirements-friendly.txt"
        ) from error
    load_dotenv(ROOT / ".env")
    api_key = required_env("CAPTCHA_API_KEY")

    # STEP-02: Create one FriendlyCaptchaTask task.
    task = FriendlyCaptchaTask(
        websiteURL=required_env("FRIENDLY_CAPTCHA_V2_TARGET_URL"),
        websiteKey=required_env("FRIENDLY_CAPTCHA_V2_SITE_KEY"),
        version="v2",
        moduleScript=os.getenv("FRIENDLY_CAPTCHA_V2_MODULE_SCRIPT") or None,
        nomoduleScript=os.getenv("FRIENDLY_CAPTCHA_V2_NOMODULE_SCRIPT") or None,
        proxyType=os.getenv("PROXY_TYPE") or "http",
        proxyAddress=required_env("PROXY_ADDRESS"),
        proxyPort=int(required_env("PROXY_PORT")),
        proxyLogin=os.getenv("PROXY_LOGIN") or None,
        proxyPassword=os.getenv("PROXY_PASSWORD") or None,
    )

    # STEP-03: Call solve() to create the task and wait for its solution.
    with CaptchaClient(api_key, timeout=300) as solver:
        solution = solver.solve(task)

    # STEP-04: Print the SDK solution; applying it is target-specific.
    # Example SDK solution; illustrative values and abbreviated tokens.
    # {
    #   "token": "AQQA.p9qGr_s...UAmk8qjShA=="
    # }
    print(solution)


if __name__ == "__main__":
    try:
        main()
    except (CaptchaError, OSError, ValueError) as error:
        task_id = getattr(error, "task_id", None)
        sys.exit(f"Task {task_id}: {error}" if task_id is not None else str(error))
