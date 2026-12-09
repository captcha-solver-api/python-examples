"""Solve GeeTest v3 through your proxy.

What it does:
    Submits one GeeTestTask task and prints the SDK solution.

How it works:
    STEP-01 - Read the selected configuration and API key.
    STEP-02 - Create one GeeTestTask task.
    STEP-03 - Call solve() to create the task and wait for its solution.
    STEP-04 - Print the SDK solution; applying it is target-specific.

Capture a fresh gt/challenge pair from the target before each run.
"""

import argparse
import os
import sys
from pathlib import Path

from captcha_solver_api import CaptchaClient, CaptchaError
from captcha_solver_api.tasks import GeeTestTask
from dotenv import load_dotenv

ROOT = Path(__file__).resolve().parents[2]


def required_env(name: str) -> str:
    """Read a required setting without accepting template credentials."""
    value = os.getenv(name, "").strip()
    if not value or value.startswith("YOUR_") or value == "your_api_key_here":
        raise ValueError(f"Set {name} in the environment or the repository's .env file.")
    return value


def main(argv=None) -> None:
    """Run this standalone GeeTest v3 example once."""
    # STEP-01: Read the selected configuration and API key.
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.parse_args(argv)
    load_dotenv(ROOT / ".env")
    api_key = required_env("CAPTCHA_API_KEY")

    # STEP-02: Create one GeeTestTask task.
    task = GeeTestTask(
        websiteURL=required_env("GEETEST_V3_TARGET_URL"),
        version=3,
        gt=required_env("GEETEST_V3_GT"),
        challenge=required_env("GEETEST_V3_CHALLENGE"),
        geetestApiServerSubdomain=os.getenv("GEETEST_V3_API_SUBDOMAIN") or None,
        userAgent=os.getenv("GEETEST_V3_USER_AGENT") or None,
        risk_type=os.getenv("GEETEST_V3_RISK_TYPE") or None,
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
    #   "challenge": "...",
    #   "validate": "...",
    #   "seccode": "..."
    # }
    print(solution)


if __name__ == "__main__":
    try:
        main()
    except (CaptchaError, OSError, ValueError) as error:
        task_id = getattr(error, "task_id", None)
        sys.exit(f"Task {task_id}: {error}" if task_id is not None else str(error))
