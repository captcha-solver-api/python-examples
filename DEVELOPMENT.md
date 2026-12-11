# Development

Use the published Python SDK 1.4.0+ and its [sync examples](https://github.com/captcha-solver-api/python-sdk/tree/main/examples/sync)
as the source for task parameters, hints and client settings. Keep the family-based layout,
short `How it works` map and matching `STEP-*` comments used in the cURL examples.

Each file prepares its inputs, creates one SDK task, calls `solve()` once and prints the solution.
Balance calls `get_balance()` once. Keep the SDK call visible; do not add CLI frameworks,
task validators, error wrappers, HTTP/polling clients, retries or runtime task helpers.
Separate image scenarios stay in separate files so running a file creates only one paid task.

## Checks

```bash
python -m pip install -r requirements-dev.txt
python -m ruff check .
python -m ruff format --check .
python -m unittest discover -s tests -v
```

Use `python -m ruff format .` to apply formatting. CI runs Python 3.9 and 3.13 with the published
SDK; Friendly Captcha is part of the complete suite.

Offline tests execute real entry points in an isolated path with spaces. Synthetic transport
checks typed request payloads, solution output, SDK error propagation, optional fields and image
bytes. Structural checks keep one SDK call and forbid custom task handling in the examples.
The tests do not read the owner's `.env`, visit external pages or create paid tasks.

Keep README, RUNNING, `.env.example` and request fixtures aligned. Preserve all reference image
bytes and their instruction/step pairing; hashes are recorded in `tests/fixtures/assets.sha256`.
Offline checks do not establish live API or website acceptance. Keep credentials, live results
and local plans outside Git. Review the diff, stage explicit paths and use English Conventional Commits.
