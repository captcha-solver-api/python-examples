"""Solve reCAPTCHA v2 without a customer proxy.

How it works:
    STEP-01 - Read the API key and task settings.
    STEP-02 - Create the SDK task.
    STEP-03 - Call SDK solve() and print its solution.
"""

import json
import os
from pathlib import Path

from captcha_solver_api import CaptchaClient
from captcha_solver_api.tasks import RecaptchaV2TaskProxyless
from dotenv import load_dotenv

ROOT = Path(__file__).resolve().parents[2]


def main():
    # STEP-01: Read the API key and task settings.
    load_dotenv(ROOT / ".env")
    api_key = os.environ["CAPTCHA_API_KEY"]

    # STEP-02: Create the SDK task.
    task = RecaptchaV2TaskProxyless(
        websiteURL=os.environ["RECAPTCHA_V2_TARGET_URL"],
        websiteKey=os.environ["RECAPTCHA_V2_SITE_KEY"],
        isInvisible=json.loads(os.getenv("RECAPTCHA_V2_IS_INVISIBLE") or "false"),
        recaptchaDataSValue=os.getenv("RECAPTCHA_V2_DATA_S") or None,
        apiDomain=os.getenv("RECAPTCHA_V2_API_DOMAIN") or None,
        userAgent=os.getenv("RECAPTCHA_V2_USER_AGENT") or None,
        cookies=os.getenv("RECAPTCHA_V2_COOKIES") or None,
    )

    # STEP-03: Call SDK solve() and print its solution.
    with CaptchaClient(api_key) as solver:
        solution = solver.solve(task)
    # Example SDK solution; illustrative values and abbreviated tokens.
    # {
    #   "gRecaptchaResponse": "03AGdBq..."
    # }
    print(solution)


if __name__ == "__main__":
    main()
