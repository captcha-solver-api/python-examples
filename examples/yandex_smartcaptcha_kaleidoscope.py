"""Solve Yandex SmartCaptcha Kaleidoscope with local image data.

What it does:
    Sends one image task through the SDK; no proxy or target URL is required.

How it works:
    STEP-01 - Read the selected configuration and API key.
    STEP-02 - Read and encode the selected local images.
    STEP-03 - Create one task and wait for its solution.
    STEP-04 - Print the result; applying it is target-specific.

The captured steps belong to the bundled image; replace them together.
Unlike most tasks, the result is a string containing the slider-arrow click count.
"""

import argparse
import json
import os
import sys
from base64 import b64encode
from pathlib import Path

from captcha_solver_api import CaptchaClient, CaptchaError
from captcha_solver_api.tasks import YandexSmartCaptchaKaleidoscopeTask
from dotenv import load_dotenv

ROOT = Path(__file__).resolve().parents[1]


def required_env(name: str) -> str:
    """Read a required setting without accepting template credentials."""
    value = os.getenv(name, "").strip()
    if not value or value.startswith("YOUR_") or value == "your_api_key_here":
        raise ValueError(f"Set {name} in the environment or the repository's .env file.")
    return value


ASSETS = ROOT / "assets"
DEFAULT_STEPS = "[7,15,14,0,11,6,6,0,11,15,6,10,1,14,3,12,9,0,15,1,5,1,8,11,12,11,0,12,1,10,1,4,14,6,10,6,10,8,3,0,5,9,7,8,0,3,8,0,9,12,12,11,3,0,8,10]"


def main(argv=None) -> None:
    """Run one Yandex SmartCaptcha Kaleidoscope request."""
    # STEP-01: Read the selected configuration and API key.
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument(
        "--image", type=Path, default=ASSETS / "yandex-smartcaptcha-kaleidoscope.jpg"
    )
    parser.add_argument("--steps", help="JSON array captured with the selected puzzle image.")
    args = parser.parse_args(argv)
    load_dotenv(ROOT / ".env")
    api_key = required_env("CAPTCHA_API_KEY")

    # STEP-02: Read and encode the selected local images.
    if args.image != ASSETS / "yandex-smartcaptcha-kaleidoscope.jpg" and args.steps is None:
        raise ValueError("Provide --steps from the same challenge when using a custom --image.")
    steps = json.loads(args.steps if args.steps is not None else DEFAULT_STEPS)
    if (
        not isinstance(steps, list)
        or not steps
        or any(type(step) is not int or step < 0 for step in steps)
    ):
        raise ValueError("--steps must be a non-empty JSON array of non-negative integers.")
    image = b64encode(args.image.read_bytes()).decode("ascii")

    # STEP-03: Create one task and wait for its solution.
    task = YandexSmartCaptchaKaleidoscopeTask(image=image, task=steps)
    with CaptchaClient(api_key, timeout=300) as solver:
        solution = solver.solve(task)

    # STEP-04: Print the result; applying it is target-specific.
    print(solution)


if __name__ == "__main__":
    try:
        main()
    except (CaptchaError, OSError, ValueError) as error:
        sys.exit(str(error))
