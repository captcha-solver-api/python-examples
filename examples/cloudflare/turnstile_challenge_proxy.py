"""Solve Cloudflare Challenge through your proxy.

How it works:
    STEP-01 - Read the API key and task settings.
    STEP-02 - Create the SDK task.
    STEP-03 - Call SDK solve() and print its solution.
"""

import os
from pathlib import Path

from captcha_solver_api import CaptchaClient
from captcha_solver_api.tasks import TurnstileTask
from dotenv import load_dotenv

ROOT = Path(__file__).resolve().parents[2]


def main():
    # STEP-01: Read the API key and task settings.
    load_dotenv(ROOT / ".env")
    api_key = os.environ["CAPTCHA_API_KEY"]

    # STEP-02: Create the SDK task.
    task = TurnstileTask(
        websiteURL=os.environ["TURNSTILE_CHALLENGE_TARGET_URL"],
        websiteKey=os.environ["TURNSTILE_CHALLENGE_SITE_KEY"],
        action=os.environ["TURNSTILE_CHALLENGE_ACTION"],
        data=os.environ["TURNSTILE_CHALLENGE_DATA"],
        pagedata=os.environ["TURNSTILE_CHALLENGE_PAGEDATA"],
        userAgent=os.environ["TURNSTILE_CHALLENGE_USER_AGENT"],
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
    #   "token": "0...."
    # }
    print(solution)


if __name__ == "__main__":
    main()
