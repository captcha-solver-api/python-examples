"""Read the account balance without creating a CAPTCHA task.

How it works:
    STEP-01 - Read the API key.
    STEP-02 - Call SDK get_balance().
    STEP-03 - Print the balance.
"""

import os
from pathlib import Path

from captcha_solver_api import CaptchaClient
from dotenv import load_dotenv

ROOT = Path(__file__).resolve().parents[2]


def main():
    # STEP-01: Read the API key.
    load_dotenv(ROOT / ".env")
    api_key = os.environ["CAPTCHA_API_KEY"]

    # STEP-02: Call SDK get_balance().
    with CaptchaClient(api_key) as solver:
        balance = solver.get_balance()

    # STEP-03: Print the balance.
    # Example balance: 12.34 (a number).
    print(balance)


if __name__ == "__main__":
    main()
