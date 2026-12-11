"""Solve a math CAPTCHA from local image data.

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
from captcha_solver_api.tasks import ImageToTextTask
from dotenv import load_dotenv

ROOT = Path(__file__).resolve().parents[2]


def main():
    # STEP-01: Read the API key and local image settings.
    load_dotenv(ROOT / ".env")
    api_key = os.environ["CAPTCHA_API_KEY"]

    # STEP-02: Read and encode the images.
    body_path = ROOT / (os.getenv("IMAGE_TO_TEXT_MATH_IMAGE") or "assets/captchas/captcha-math.png")
    body = b64encode(body_path.read_bytes()).decode("ascii")
    instructions_path = ROOT / (
        os.getenv("IMAGE_TO_TEXT_MATH_INSTRUCTIONS")
        or "assets/captchas/captcha-math-instructions.png"
    )
    instructions = b64encode(instructions_path.read_bytes()).decode("ascii")

    # STEP-03: Create the task and call SDK solve().
    task = ImageToTextTask(
        body=body,
        numeric=0,
        math=True,
        minLength=1,
        maxLength=10,
        comment="Enter the result of the equation",
        imgInstructions=instructions,
        phrase=False,
        case=True,
    )
    with CaptchaClient(api_key) as solver:
        solution = solver.solve(task)

    # STEP-04: Print the SDK solution.
    # Example SDK solution; illustrative values.
    # {
    #   "text": "11"
    # }
    print(solution)


if __name__ == "__main__":
    main()
