"""Solve Image to Text with local image data.

What it does:
    Sends one image task through the SDK; no proxy or target URL is required.

How it works:
    STEP-01 - Read the selected configuration and API key.
    STEP-02 - Read and encode the selected local images.
    STEP-03 - Create one task and wait for its solution.
    STEP-04 - Print the result; applying it is target-specific.
"""

import argparse
import os
import sys
from base64 import b64encode
from pathlib import Path

from captcha_solver_api import CaptchaClient, CaptchaError
from captcha_solver_api.tasks import ImageToTextTask
from dotenv import load_dotenv

ROOT = Path(__file__).resolve().parents[1]


def required_env(name: str) -> str:
    """Read a required setting without accepting template credentials."""
    value = os.getenv(name, "").strip()
    if not value or value.startswith("YOUR_") or value == "your_api_key_here":
        raise ValueError(f"Set {name} in the environment or the repository's .env file.")
    return value


ASSETS = ROOT / "assets"


def main(argv=None) -> None:
    """Run one Image to Text request."""
    # STEP-01: Read the selected configuration and API key.
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--mode", choices=("digits", "math"), default="digits")
    parser.add_argument("--language-pool", choices=("en", "ru"))
    args = parser.parse_args(argv)
    load_dotenv(ROOT / ".env")
    api_key = required_env("CAPTCHA_API_KEY")

    # STEP-02: Read and encode the selected local images.
    filename = "captcha-digits.png" if args.mode == "digits" else "captcha-math.png"
    body = b64encode((ASSETS / filename).read_bytes()).decode("ascii")
    instructions = None
    if args.mode == "math":
        instructions = b64encode((ASSETS / "captcha-math-instructions.png").read_bytes()).decode(
            "ascii"
        )

    # STEP-03: Create one task and wait for its solution.
    task = ImageToTextTask(
        body=body,
        numeric=1 if args.mode == "digits" else 0,
        math=args.mode == "math",
        minLength=5 if args.mode == "digits" else 1,
        maxLength=5 if args.mode == "digits" else 10,
        comment="Enter the result of the equation" if args.mode == "math" else None,
        imgInstructions=instructions,
    )
    with CaptchaClient(api_key, timeout=300) as solver:
        solution = solver.solve(task, language_pool=args.language_pool)

    # STEP-04: Print the result; applying it is target-specific.
    print(solution["text"])


if __name__ == "__main__":
    try:
        main()
    except (CaptchaError, OSError, ValueError) as error:
        sys.exit(str(error))
