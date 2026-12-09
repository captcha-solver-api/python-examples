# Development

The repository follows the family-based layout of [cURL examples](https://github.com/captcha-solver-api/curl-examples).
Each Python file is standalone, uses the official SDK task class and makes one `solve()` call.
Balance calls `get_balance()` once. The SDK handles creation, polling and API errors.

Examples live in `examples/<family>/`; proxyless/proxy and distinct scenarios have separate files.
Use short English `What it does` / `How it works` descriptions with matching `STEP-*` comments.
Keep task parameters visible, show the SDK solution shape, and keep README, RUNNING and
`.env.example` synchronized. Runtime task helpers and duplicate HTTP/polling clients are unnecessary.

## Checks

```bash
python -m pip install -r requirements-dev.txt
python -m ruff check .
python -m ruff format --check .
python -m unittest discover -s tests -v
```

Run `python -m ruff format .` to apply formatting.
For Friendly Captcha coverage, also install the pinned SDK preview:

```bash
python -m pip install --force-reinstall -r requirements-friendly.txt
```

## Offline coverage

Tests import and execute the real example files with the installed SDK.
Synthetic HTTP responses exercise serialization, one createTask, polling the same task ID,
solution parsing, balance and API errors. Requests outside the fake transport are forbidden.

The contracts cover every example and SDK task type. Additional checks verify configuration
precedence, missing fields, malformed JSON/proxy inputs, image bytes, captured step order,
offline imports/help, documentation links and illustrative solution shapes.
Asset hashes include all reference images under `assets/captchas/`.

Tests never load the owner's `.env`, create paid tasks or visit external CAPTCHA pages.
Live solving and target-page acceptance remain separate checks.

## CI

GitHub checks Python 3.9 and 3.13 with the released SDK and the pinned preview.
Released environments explicitly skip Friendly Captcha contract cases while that feature is
unreleased. Preview jobs require its task classes before running the complete suite.

The preview currently has the same package version as the release, so its installation uses
`--force-reinstall`. Replace the preview requirement with a published version after release.

## References

The concrete SDK task examples and paired Yandex fixtures come from the
[Python SDK](https://github.com/captcha-solver-api/python-sdk/tree/04cff75a926c9a3a5f2ab82b6b063a132f9a588c/examples).
Keep source images unchanged and paired with their instructions/steps. The fixture hash manifest
does not establish that the API or a target website will accept a captured challenge.

Review the diff, stage explicit paths, and use short English Conventional Commits.
Keep keys, full live tokens, private targets, proxy credentials and local plans outside commits.
