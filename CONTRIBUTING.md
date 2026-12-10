# Contributing

Create a feature branch from the current main and keep each change focused.
Use [README.md](README.md) for the example index, [RUNNING.md](RUNNING.md) for configuration
and commands, and [DEVELOPMENT.md](DEVELOPMENT.md) for checks.

- Put standalone SDK examples in `examples/<family>/`, with separate proxyless/proxy files.
- Take parameters, hints and client settings from the current Python SDK examples.
- Leave validation, errors, creation and polling to the SDK; add no custom task handling.
- Use matching `How it works` and `STEP-*` comments. Keep the task and SDK call visible.
- Update the README index, run instructions, environment template and offline contracts together.
- Preserve reference image bytes and image/instruction/step pairing.
- Run Ruff and the complete offline test suite before committing.
- Tests use synthetic transport. Live checks require explicit authorization.
- Keep credentials, live results, private targets, local plans and temporary tools out of Git.

Push the branch and open a PR with a short English description and checks actually performed.
An SDK solution, delivery to a callback and target-page acceptance are distinct validation stages.
