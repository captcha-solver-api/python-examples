"""Solve Cloudflare Challenge through your proxy.

What it does:
    Submits one TurnstileTask task and prints the SDK solution.

How it works:
    STEP-01 - Read the selected configuration and API key.
    STEP-02 - Create one TurnstileTask task.
    STEP-03 - Call solve() to create the task and wait for its solution.
    STEP-04 - Print the SDK solution; applying it is target-specific.

Capture fresh action, data, pagedata and User-Agent from the same browser session.
Use that browser User-Agent when applying the token.
"""

import argparse
import os
import sys
from pathlib import Path

from captcha_solver_api import CaptchaClient, CaptchaError
from captcha_solver_api.tasks import TurnstileTask
from dotenv import load_dotenv

ROOT = Path(__file__).resolve().parents[2]


def required_env(name: str) -> str:
    """Read a required setting without accepting template credentials."""
    value = os.getenv(name, "").strip()
    if not value or value.startswith("YOUR_") or value == "your_api_key_here":
        raise ValueError(f"Set {name} in the environment or the repository's .env file.")
    return value


def main(argv=None) -> None:
    """Run this standalone Cloudflare Challenge example once."""
    # STEP-01: Read the selected configuration and API key.
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.parse_args(argv)
    load_dotenv(ROOT / ".env")
    api_key = required_env("CAPTCHA_API_KEY")

    # STEP-02: Create one TurnstileTask task.
    task = TurnstileTask(
        websiteURL=required_env("TURNSTILE_CHALLENGE_TARGET_URL"),
        websiteKey=required_env("TURNSTILE_CHALLENGE_SITE_KEY"),
        action=required_env("TURNSTILE_CHALLENGE_ACTION"),
        data=required_env("TURNSTILE_CHALLENGE_DATA"),
        pagedata=required_env("TURNSTILE_CHALLENGE_PAGEDATA"),
        userAgent=required_env("TURNSTILE_CHALLENGE_USER_AGENT"),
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
    #   "token": "0...."
    # }
    print(solution)


if __name__ == "__main__":
    try:
        main()
    except (CaptchaError, OSError, ValueError) as error:
        task_id = getattr(error, "task_id", None)
        sys.exit(f"Task {task_id}: {error}" if task_id is not None else str(error))
