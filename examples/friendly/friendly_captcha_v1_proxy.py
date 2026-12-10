"""Solve Friendly Captcha v1 through your proxy.

How it works:
    STEP-01 - Read the API key and task settings.
    STEP-02 - Create the SDK task.
    STEP-03 - Call SDK solve() and print its solution.

Block the widget script before loading the target page when applying the token.
"""

import os
from pathlib import Path

from captcha_solver_api import CaptchaClient
from captcha_solver_api.tasks import FriendlyCaptchaTask
from dotenv import load_dotenv

ROOT = Path(__file__).resolve().parents[2]


def main():
    # STEP-01: Read the API key and task settings.
    load_dotenv(ROOT / ".env")
    api_key = os.environ["CAPTCHA_API_KEY"]

    # STEP-02: Create the SDK task.
    task = FriendlyCaptchaTask(
        websiteURL=os.environ["FRIENDLY_CAPTCHA_V1_TARGET_URL"],
        websiteKey=os.environ["FRIENDLY_CAPTCHA_V1_SITE_KEY"],
        version="v1",
        moduleScript=os.getenv("FRIENDLY_CAPTCHA_V1_MODULE_SCRIPT") or None,
        nomoduleScript=os.getenv("FRIENDLY_CAPTCHA_V1_NOMODULE_SCRIPT") or None,
        proxyType=os.getenv("PROXY_TYPE") or "http",
        proxyAddress=os.environ["PROXY_ADDRESS"],
        proxyPort=int(os.environ["PROXY_PORT"]),
        proxyLogin=os.getenv("PROXY_LOGIN") or None,
        proxyPassword=os.getenv("PROXY_PASSWORD") or None,
    )

    # STEP-03: Call SDK solve() and print its solution.
    with CaptchaClient(api_key) as solver:
        solution = solver.solve(task)
    # Example SDK solution; illustrative values and abbreviated tokens.
    # {
    #   "token": "1d4d2fdafdd6...ABi6SwA.AgBC"
    # }
    print(solution)


if __name__ == "__main__":
    main()
