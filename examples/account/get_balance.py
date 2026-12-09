"""Read the account balance without creating a CAPTCHA task.

What it does:
    Calls the SDK balance method once and prints the numeric balance.

How it works:
    STEP-01 - Read the API key.
    STEP-02 - Call get_balance().
    STEP-03 - Print the balance.
"""

import argparse
import os
import sys
from pathlib import Path

from captcha_solver_api import CaptchaClient, CaptchaError
from dotenv import load_dotenv

ROOT = Path(__file__).resolve().parents[2]


def required_env(name: str) -> str:
    """Read a required setting without accepting template credentials."""
    value = os.getenv(name, "").strip()
    if not value or value.startswith("YOUR_") or value == "your_api_key_here":
        raise ValueError(f"Set {name} in the environment or the repository's .env file.")
    return value


def main(argv=None) -> None:
    """Read the balance once."""
    # STEP-01: Read the API key.
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.parse_args(argv)
    load_dotenv(ROOT / ".env")
    api_key = required_env("CAPTCHA_API_KEY")

    # STEP-02: Call get_balance().
    with CaptchaClient(api_key) as solver:
        balance = solver.get_balance()

    # STEP-03: Print the balance.
    # Example balance: 12.34 (a number).
    print(balance)


if __name__ == "__main__":
    try:
        main()
    except (CaptchaError, OSError, ValueError) as error:
        task_id = getattr(error, "task_id", None)
        sys.exit(f"Task {task_id}: {error}" if task_id is not None else str(error))
