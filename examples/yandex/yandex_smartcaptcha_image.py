"""Solve Yandex ordered-image clicks from local image data.

How it works:
    STEP-01 - Read the API key and local image settings.
    STEP-02 - Read and encode the images.
    STEP-03 - Create the task and call SDK solve().
    STEP-04 - Print the SDK solution.

Keep the challenge and instruction images from the same puzzle together.
"""

import os
from base64 import b64encode
from pathlib import Path

from captcha_solver_api import CaptchaClient
from captcha_solver_api.tasks import YandexSmartCaptchaImageTask
from dotenv import load_dotenv

ROOT = Path(__file__).resolve().parents[2]


def main():
    # STEP-01: Read the API key and local image settings.
    load_dotenv(ROOT / ".env")
    api_key = os.environ["CAPTCHA_API_KEY"]

    # STEP-02: Read and encode the images.
    image_path = ROOT / (
        os.getenv("YANDEX_SMARTCAPTCHA_IMAGE_IMAGE")
        or "assets/captchas/yandex-smartcaptcha-image.jpg"
    )
    image = b64encode(image_path.read_bytes()).decode("ascii")
    instructions_path = ROOT / (
        os.getenv("YANDEX_SMARTCAPTCHA_IMAGE_INSTRUCTIONS")
        or "assets/captchas/yandex-smartcaptcha-instructions.png"
    )
    instructions = b64encode(instructions_path.read_bytes()).decode("ascii")

    # STEP-03: Create the task and call SDK solve().
    task = YandexSmartCaptchaImageTask(
        image=image,
        imgInstructions=instructions,
        comment=os.getenv("YANDEX_SMARTCAPTCHA_IMAGE_COMMENT") or None,
    )
    with CaptchaClient(api_key) as solver:
        solution = solver.solve(task)

    # STEP-04: Print the SDK solution.
    # Example SDK solution; illustrative values.
    # {
    #   "coordinates": [
    #     {
    #       "x": 118,
    #       "y": 142
    #     },
    #     {
    #       "x": 216,
    #       "y": 127
    #     },
    #     {
    #       "x": 62,
    #       "y": 59
    #     },
    #     {
    #       "x": 252,
    #       "y": 30
    #     },
    #     {
    #       "x": 173,
    #       "y": 42
    #     }
    #   ]
    # }
    print(solution)


if __name__ == "__main__":
    main()
