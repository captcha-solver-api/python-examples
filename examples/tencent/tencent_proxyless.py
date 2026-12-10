"""Solve Tencent CAPTCHA without a customer proxy.

How it works:
    STEP-01 - Read the API key and task settings.
    STEP-02 - Create the SDK task.
    STEP-03 - Call SDK solve() and print its solution.
"""

import os
from pathlib import Path

from captcha_solver_api import CaptchaClient
from captcha_solver_api.tasks import TencentTaskProxyless
from dotenv import load_dotenv

ROOT = Path(__file__).resolve().parents[2]


def main():
    # STEP-01: Read the API key and task settings.
    load_dotenv(ROOT / ".env")
    api_key = os.environ["CAPTCHA_API_KEY"]

    # STEP-02: Create the SDK task.
    task = TencentTaskProxyless(
        websiteURL=os.environ["TENCENT_TARGET_URL"],
        appId=os.environ["TENCENT_APP_ID"],
        captchaScript=os.getenv("TENCENT_SCRIPT_URL") or None,
    )

    # STEP-03: Call SDK solve() and print its solution.
    with CaptchaClient(api_key) as solver:
        solution = solver.solve(task)
    # Example SDK solution; illustrative values and abbreviated tokens.
    # {
    #   "appid": "123456789",
    #   "ret": 0,
    #   "ticket": "t03...",
    #   "randstr": "@Ab1"
    # }
    print(solution)


if __name__ == "__main__":
    main()
