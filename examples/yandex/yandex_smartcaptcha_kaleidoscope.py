"""Solve Yandex Kaleidoscope from local image data.

What it does:
    Submits one YandexSmartCaptchaKaleidoscopeTask task and prints the SDK solution.

How it works:
    STEP-01 - Read the selected configuration and API key.
    STEP-02 - Read and encode the selected local images.
    STEP-03 - Create one YandexSmartCaptchaKaleidoscopeTask task and wait for its solution.
    STEP-04 - Print the SDK solution; applying it is target-specific.

Keep the captured steps paired with their image. The SDK solution is a string click count.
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

ROOT = Path(__file__).resolve().parents[2]


def required_env(name: str) -> str:
    """Read a required setting without accepting template credentials."""
    value = os.getenv(name, "").strip()
    if not value or value.startswith("YOUR_") or value == "your_api_key_here":
        raise ValueError(f"Set {name} in the environment or the repository's .env file.")
    return value


def main(argv=None) -> None:
    """Run this standalone Yandex Kaleidoscope example once."""
    # STEP-01: Read the selected configuration and API key.
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.parse_args(argv)
    load_dotenv(ROOT / ".env")
    api_key = required_env("CAPTCHA_API_KEY")

    # STEP-02: Read and encode the selected local images.
    image_path = Path(
        os.getenv("YANDEX_SMARTCAPTCHA_KALEIDOSCOPE_IMAGE")
        or "assets/captchas/yandex-smartcaptcha-kaleidoscope.jpg"
    )
    if not image_path.is_absolute():
        image_path = ROOT / image_path
    raw_steps = os.getenv("YANDEX_SMARTCAPTCHA_KALEIDOSCOPE_STEPS")
    if (
        image_path.resolve()
        != (ROOT / "assets/captchas/yandex-smartcaptcha-kaleidoscope.jpg").resolve()
        and not raw_steps
    ):
        raise ValueError("Set YANDEX_SMARTCAPTCHA_KALEIDOSCOPE_STEPS from the same custom image.")
    steps = json.loads(
        raw_steps
        or "[7,15,14,0,11,6,6,0,11,15,6,10,1,14,3,12,9,0,15,1,5,1,8,11,12,11,0,12,1,10,1,4,14,6,10,6,10,8,3,0,5,9,7,8,0,3,8,0,9,12,12,11,3,0,8,10]"
    )
    if (
        not isinstance(steps, list)
        or not steps
        or any(type(step) is not int or step < 0 for step in steps)
    ):
        raise ValueError(
            "YANDEX_SMARTCAPTCHA_KALEIDOSCOPE_STEPS must be a non-empty JSON array of non-negative integers."
        )
    image = b64encode(image_path.read_bytes()).decode("ascii")

    # STEP-03: Create one YandexSmartCaptchaKaleidoscopeTask task and wait for its solution.
    task = YandexSmartCaptchaKaleidoscopeTask(
        image=image,
        task=steps,
    )
    with CaptchaClient(api_key, timeout=300) as solver:
        solution = solver.solve(task)

    # STEP-04: Print the SDK solution; applying it is target-specific.
    # Example SDK solution; illustrative values.
    # "8"
    print(solution)


if __name__ == "__main__":
    try:
        main()
    except (CaptchaError, OSError, ValueError) as error:
        task_id = getattr(error, "task_id", None)
        sys.exit(f"Task {task_id}: {error}" if task_id is not None else str(error))
