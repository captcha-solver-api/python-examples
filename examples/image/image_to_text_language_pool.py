"""Solve a digits CAPTCHA using a selected language pool from local image data.

How it works:
    STEP-01 - Read the API key and local image settings.
    STEP-02 - Read and encode the images.
    STEP-03 - Create the task and call SDK solve().
    STEP-04 - Print the SDK solution.
"""

import os
from base64 import b64encode
from pathlib import Path

from captcha_solver_api import CaptchaClient
from captcha_solver_api.tasks import ImageToTextTask
from dotenv import load_dotenv

ROOT = Path(__file__).resolve().parents[2]


def main():
    # STEP-01: Read the API key and local image settings.
    load_dotenv(ROOT / ".env")
    api_key = os.environ["CAPTCHA_API_KEY"]
    language_pool = os.getenv("LANGUAGE_POOL") or "en"

    # STEP-02: Read and encode the images.
    body_path = ROOT / (
        os.getenv("IMAGE_TO_TEXT_DIGITS_IMAGE") or "assets/captchas/captcha-digits.png"
    )
    body = b64encode(body_path.read_bytes()).decode("ascii")

    # STEP-03: Create the task and call SDK solve().
    task = ImageToTextTask(body=body, numeric=1, minLength=4, maxLength=6)
    with CaptchaClient(api_key) as solver:
        solution = solver.solve(task, language_pool=language_pool)

    # STEP-04: Print the SDK solution.
    # Example SDK solution; illustrative values.
    # {
    #   "text": "58204"
    # }
    print(solution)


if __name__ == "__main__":
    main()
