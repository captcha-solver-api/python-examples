"""Solve reCAPTCHA v3 without a customer proxy.

How it works:
    STEP-01 - Read the API key and task settings.
    STEP-02 - Create the SDK task.
    STEP-03 - Call SDK solve() and print its solution.
"""

import json
import os
from pathlib import Path

from captcha_solver_api import CaptchaClient
from captcha_solver_api.tasks import RecaptchaV3TaskProxyless
from dotenv import load_dotenv

ROOT = Path(__file__).resolve().parents[2]


def main():
    # STEP-01: Read the API key and task settings.
    load_dotenv(ROOT / ".env")
    api_key = os.environ["CAPTCHA_API_KEY"]
    min_score = float(os.getenv("RECAPTCHA_V3_MIN_SCORE") or "0.3")

    # STEP-02: Create the SDK task.
    task = RecaptchaV3TaskProxyless(
        websiteURL=os.environ["RECAPTCHA_V3_TARGET_URL"],
        websiteKey=os.environ["RECAPTCHA_V3_SITE_KEY"],
        minScore=min_score,
        pageAction=os.getenv("RECAPTCHA_V3_PAGE_ACTION") or None,
        isEnterprise=json.loads(os.getenv("RECAPTCHA_V3_IS_ENTERPRISE") or "false"),
        apiDomain=os.getenv("RECAPTCHA_V3_API_DOMAIN") or None,
    )

    # STEP-03: Call SDK solve() and print its solution.
    with CaptchaClient(api_key, timeout=180) as solver:
        solution = solver.solve(task)
    # Example SDK solution; illustrative values and abbreviated tokens.
    # {
    #   "gRecaptchaResponse": "03AGdBq..."
    # }
    print(solution)


if __name__ == "__main__":
    main()
