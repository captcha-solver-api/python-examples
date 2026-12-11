"""Solve reCAPTCHA v2 Enterprise through your proxy.

How it works:
    STEP-01 - Read the API key and task settings.
    STEP-02 - Create the SDK task.
    STEP-03 - Call SDK solve() and print its solution.
"""

import json
import os
from pathlib import Path

from captcha_solver_api import CaptchaClient
from captcha_solver_api.tasks import RecaptchaV2EnterpriseTask
from dotenv import load_dotenv

ROOT = Path(__file__).resolve().parents[2]


def main():
    # STEP-01: Read the API key and task settings.
    load_dotenv(ROOT / ".env")
    api_key = os.environ["CAPTCHA_API_KEY"]
    enterprise_payload = json.loads(os.getenv("RECAPTCHA_V2_ENTERPRISE_PAYLOAD") or "{}")

    # STEP-02: Create the SDK task.
    task = RecaptchaV2EnterpriseTask(
        websiteURL=os.environ["RECAPTCHA_V2_ENTERPRISE_TARGET_URL"],
        websiteKey=os.environ["RECAPTCHA_V2_ENTERPRISE_SITE_KEY"],
        enterprisePayload=enterprise_payload,
        isInvisible=json.loads(os.getenv("RECAPTCHA_V2_ENTERPRISE_IS_INVISIBLE") or "false"),
        apiDomain=os.getenv("RECAPTCHA_V2_ENTERPRISE_API_DOMAIN") or None,
        userAgent=os.getenv("RECAPTCHA_V2_ENTERPRISE_USER_AGENT") or None,
        cookies=os.getenv("RECAPTCHA_V2_ENTERPRISE_COOKIES") or None,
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
    #   "gRecaptchaResponse": "03AGdBq..."
    # }
    print(solution)


if __name__ == "__main__":
    main()
