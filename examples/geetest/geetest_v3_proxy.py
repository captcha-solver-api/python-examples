"""Solve GeeTest v3 through your proxy.

How it works:
    STEP-01 - Read the API key and task settings.
    STEP-02 - Create the SDK task.
    STEP-03 - Call SDK solve() and print its solution.

Capture a fresh challenge from the target page before each run.
"""

import os
from pathlib import Path

from captcha_solver_api import CaptchaClient
from captcha_solver_api.tasks import GeeTestTask
from dotenv import load_dotenv

ROOT = Path(__file__).resolve().parents[2]


def main():
    # STEP-01: Read the API key and task settings.
    load_dotenv(ROOT / ".env")
    api_key = os.environ["CAPTCHA_API_KEY"]

    # STEP-02: Create the SDK task.
    task = GeeTestTask(
        websiteURL=os.environ["GEETEST_V3_TARGET_URL"],
        version=3,
        gt=os.environ["GEETEST_V3_GT"],
        challenge=os.environ["GEETEST_V3_CHALLENGE"],
        geetestApiServerSubdomain=os.getenv("GEETEST_V3_API_SUBDOMAIN") or None,
        userAgent=os.getenv("GEETEST_V3_USER_AGENT") or None,
        risk_type=os.getenv("GEETEST_V3_RISK_TYPE") or None,
        proxyType=os.getenv("PROXY_TYPE") or "http",
        proxyAddress=os.environ["PROXY_ADDRESS"],
        proxyPort=int(os.environ["PROXY_PORT"]),
        proxyLogin=os.getenv("PROXY_LOGIN") or None,
        proxyPassword=os.getenv("PROXY_PASSWORD") or None,
    )

    # STEP-03: Call SDK solve() and print its solution.
    with CaptchaClient(api_key, timeout=300, polling_interval=10) as solver:
        solution = solver.solve(task)
    # Example SDK solution; illustrative values and abbreviated tokens.
    # {
    #   "challenge": "...",
    #   "validate": "...",
    #   "seccode": "..."
    # }
    print(solution)


if __name__ == "__main__":
    main()
