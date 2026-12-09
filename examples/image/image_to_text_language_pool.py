"""Solve a digits CAPTCHA using a selected language pool from local image data.

What it does:
    Submits one ImageToTextTask task and prints the SDK solution.

How it works:
    STEP-01 - Read the selected configuration and API key.
    STEP-02 - Read and encode the selected local images.
    STEP-03 - Create one ImageToTextTask task and wait for its solution.
    STEP-04 - Print the SDK solution; applying it is target-specific.

The language pool is a solve() argument; it is sent outside the task object.
"""

import argparse
import os
import sys
from base64 import b64encode
from pathlib import Path

from captcha_solver_api import CaptchaClient, CaptchaError
from captcha_solver_api.tasks import ImageToTextTask
from dotenv import load_dotenv

ROOT = Path(__file__).resolve().parents[2]


def required_env(name: str) -> str:
    """Read a required setting without accepting template credentials."""
    value = os.getenv(name, "").strip()
    if not value or value.startswith("YOUR_") or value == "your_api_key_here":
        raise ValueError(f"Set {name} in the environment or the repository's .env file.")
    return value


def main(argv=None) -> None:
    """Run this standalone digits CAPTCHA using a selected language pool example once."""
    # STEP-01: Read the selected configuration and API key.
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.parse_args(argv)
    load_dotenv(ROOT / ".env")
    api_key = required_env("CAPTCHA_API_KEY")
    language_pool = os.getenv("LANGUAGE_POOL") or "en"
    if language_pool not in ("en", "ru"):
        raise ValueError("LANGUAGE_POOL must be en or ru.")

    # STEP-02: Read and encode the selected local images.
    body_path = Path(
        os.getenv("IMAGE_TO_TEXT_DIGITS_IMAGE") or "assets/captchas/captcha-digits.png"
    )
    if not body_path.is_absolute():
        body_path = ROOT / body_path
    body = b64encode(body_path.read_bytes()).decode("ascii")

    # STEP-03: Create one ImageToTextTask task and wait for its solution.
    task = ImageToTextTask(
        body=body,
        numeric=1,
        math=False,
        minLength=5,
        maxLength=5,
    )
    with CaptchaClient(api_key, timeout=300) as solver:
        solution = solver.solve(task, language_pool=language_pool)

    # STEP-04: Print the SDK solution; applying it is target-specific.
    # Example SDK solution; illustrative values.
    # {
    #   "text": "58204"
    # }
    print(solution)


if __name__ == "__main__":
    try:
        main()
    except (CaptchaError, OSError, ValueError) as error:
        task_id = getattr(error, "task_id", None)
        sys.exit(f"Task {task_id}: {error}" if task_id is not None else str(error))
