"""Solve Yandex SmartCaptcha image mode with local image data.

What it does:
    Sends one image task through the SDK; no proxy or target URL is required.

How it works:
    STEP-01 - Read the selected configuration and API key.
    STEP-02 - Read and encode the selected local images.
    STEP-03 - Create one task and wait for its solution.
    STEP-04 - Print the result; applying it is target-specific.

Keep the challenge and instruction images from the same puzzle together.
Uses API type SmartCaptchaTask and returns ordered pixel coordinates.
"""

import argparse
import os
import sys
from base64 import b64encode
from pathlib import Path

from captcha_solver_api import CaptchaClient, CaptchaError
from captcha_solver_api.tasks import YandexSmartCaptchaImageTask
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
    """Run one Yandex SmartCaptcha image mode request."""
    # STEP-01: Read the selected configuration and API key.
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--image", type=Path, default=ASSETS / "yandex-smartcaptcha-image.jpg")
    parser.add_argument(
        "--instructions", type=Path, default=ASSETS / "yandex-smartcaptcha-instructions.png"
    )
    args = parser.parse_args(argv)
    load_dotenv(ROOT / ".env")
    api_key = required_env("CAPTCHA_API_KEY")

    # STEP-02: Read and encode the selected local images.
    image = b64encode(args.image.read_bytes()).decode("ascii")
    instructions = b64encode(args.instructions.read_bytes()).decode("ascii")

    # STEP-03: Create one task and wait for its solution.
    task = YandexSmartCaptchaImageTask(
        image=image,
        imgInstructions=instructions,
        comment=os.getenv("YANDEX_SMARTCAPTCHA_IMAGE_COMMENT") or None,
    )
    with CaptchaClient(api_key, timeout=300) as solver:
        solution = solver.solve(task)

    # STEP-04: Print the result; applying it is target-specific.
    # Points are pixels from the image's top-left corner, in the returned order.
    print(solution["coordinates"])


if __name__ == "__main__":
    try:
        main()
    except (CaptchaError, OSError, ValueError) as error:
        sys.exit(str(error))
