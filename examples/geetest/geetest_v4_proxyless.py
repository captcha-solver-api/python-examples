"""Solve GeeTest v4 without a customer proxy.

How it works:
    STEP-01 - Read the API key and task settings.
    STEP-02 - Create the SDK task.
    STEP-03 - Call SDK solve() and print its solution.
"""

import os
from pathlib import Path

from captcha_solver_api import CaptchaClient
from captcha_solver_api.tasks import GeeTestTaskProxyless
from dotenv import load_dotenv

ROOT = Path(__file__).resolve().parents[2]


def main():
    # STEP-01: Read the API key and task settings.
    load_dotenv(ROOT / ".env")
    api_key = os.environ["CAPTCHA_API_KEY"]

    # STEP-02: Create the SDK task.
    task = GeeTestTaskProxyless(
        websiteURL=os.environ["GEETEST_V4_TARGET_URL"],
        version=4,
        initParameters={"captcha_id": os.environ["GEETEST_V4_CAPTCHA_ID"]},
        geetestApiServerSubdomain=os.getenv("GEETEST_V4_API_SUBDOMAIN") or None,
        userAgent=os.getenv("GEETEST_V4_USER_AGENT") or None,
        risk_type=os.getenv("GEETEST_V4_RISK_TYPE") or None,
    )

    # STEP-03: Call SDK solve() and print its solution.
    with CaptchaClient(api_key, timeout=300, polling_interval=10) as solver:
        solution = solver.solve(task)
    # Example SDK solution; illustrative values and abbreviated tokens.
    # {
    #   "captcha_id": "...",
    #   "lot_number": "...",
    #   "pass_token": "...",
    #   "gen_time": "1700000000",
    #   "captcha_output": "..."
    # }
    print(solution)


if __name__ == "__main__":
    main()
