"""Solve Yandex Kaleidoscope from local image data.

How it works:
    STEP-01 - Read the API key and local image settings.
    STEP-02 - Read and encode the images.
    STEP-03 - Create the task and call SDK solve().
    STEP-04 - Print the SDK solution.

Keep the captured steps paired with their challenge image.
"""

import os
from base64 import b64encode
from pathlib import Path

from captcha_solver_api import CaptchaClient
from captcha_solver_api.tasks import YandexSmartCaptchaKaleidoscopeTask
from dotenv import load_dotenv

ROOT = Path(__file__).resolve().parents[2]


def main():
    # STEP-01: Read the API key and local image settings.
    load_dotenv(ROOT / ".env")
    api_key = os.environ["CAPTCHA_API_KEY"]

    # STEP-02: Read and encode the images.
    image_path = ROOT / (
        os.getenv("YANDEX_SMARTCAPTCHA_KALEIDOSCOPE_IMAGE")
        or "assets/captchas/yandex-smartcaptcha-kaleidoscope.jpg"
    )
    steps = (
        os.getenv("YANDEX_SMARTCAPTCHA_KALEIDOSCOPE_STEPS")
        or "[7,15,14,0,11,6,6,0,11,15,6,10,1,14,3,12,9,0,15,1,5,1,8,11,12,11,0,12,1,10,1,4,14,6,10,6,10,8,3,0,5,9,7,8,0,3,8,0,9,12,12,11,3,0,8,10]"
    )
    image = b64encode(image_path.read_bytes()).decode("ascii")

    # STEP-03: Create the task and call SDK solve().
    task = YandexSmartCaptchaKaleidoscopeTask(image=image, task=steps)
    with CaptchaClient(api_key) as solver:
        solution = solver.solve(task)

    # STEP-04: Print the SDK solution.
    # Example SDK solution; illustrative values.
    # "8"
    print(solution)


if __name__ == "__main__":
    main()
