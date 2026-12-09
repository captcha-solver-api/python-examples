# Captcha Solver API Python Examples

![python-examples-banner](assets/repo-banner-python.png)

Standalone examples for the official [`captcha-solver-api` Python SDK](https://pypi.org/project/captcha-solver-api/).
Each file describes what it does and shows matching `STEP-*` comments.
The task, SDK call and result remain visible in the example itself.

## Installation

Use Python 3.9+:

```bash
git clone https://github.com/captcha-solver-api/python-examples.git
cd python-examples
python -m venv .venv
```

Activate the environment (`source .venv/bin/activate` on Linux/macOS,
`.venv\Scripts\Activate.ps1` in PowerShell), then install:

```bash
python -m pip install -r requirements.txt
```

Friendly Captcha needs the SDK changes in [PR #34](https://github.com/captcha-solver-api/python-sdk/pull/34),
which are not included in the published 1.3.1 SDK. To try that example, install the exact reviewed
preview commit:

```bash
python -m pip install --force-reinstall -r requirements-friendly.txt
```

The preview currently shares the release version number, so `--force-reinstall` is required.
The other examples work with the released SDK. Replace the preview requirement with a released
version after Friendly Captcha is published.

Copy [.env.example](.env.example) to your local `.env` and fill in the API key and selected
CAPTCHA's settings. Existing environment values take precedence. Keys, targets and proxy
credentials stay in the ignored `.env` file.

## Run examples

Choose one command at a time. Every run creates **one paid CAPTCHA task**, except
`balance.py`, which only reads the balance. The SDK handles creation and polling;
the examples do not retry task creation.

```bash
python examples/recaptcha_v2.py
python examples/recaptcha_v2.py --proxy
python examples/friendly_captcha.py --version v2
python examples/friendly_captcha.py --version v1 --proxy
python examples/image_to_text.py --mode math
python examples/image_to_text.py --language-pool en
python examples/coordinates.py --mode traffic-lights
python examples/balance.py
```

Use `python examples/<file>.py --help` to see the available options. Help and importing a file
create no tasks. Files run from any working directory; `.env` and bundled images are resolved
relative to the repository.

## Included examples

| File | Task | Options |
|---|---|---|
| [recaptcha_v2.py](examples/recaptcha_v2.py) | reCAPTCHA v2 | `--proxy`, `--invisible` |
| [recaptcha_v2_enterprise.py](examples/recaptcha_v2_enterprise.py) | reCAPTCHA v2 Enterprise | `--proxy`, `--invisible` |
| [recaptcha_v3.py](examples/recaptcha_v3.py) | reCAPTCHA v3 | `--enterprise`, `--min-score 0.3/0.7/0.9` |
| [turnstile.py](examples/turnstile.py) | Standalone Turnstile widget | `--proxy` |
| [turnstile_challenge.py](examples/turnstile_challenge.py) | Cloudflare Challenge page | `--proxy` |
| [yandex_smartcaptcha.py](examples/yandex_smartcaptcha.py) | Yandex SmartCaptcha token | `--proxy` |
| [yandex_smartcaptcha_image.py](examples/yandex_smartcaptcha_image.py) | Yandex ordered-image clicks (`SmartCaptchaTask`) | `--image`, `--instructions` |
| [yandex_smartcaptcha_kaleidoscope.py](examples/yandex_smartcaptcha_kaleidoscope.py) | Yandex Kaleidoscope (`PazlCaptchaTask`) | `--image`, `--steps` |
| [image_to_text.py](examples/image_to_text.py) | Image to Text | `--mode digits/math`, `--language-pool en/ru` |
| [coordinates.py](examples/coordinates.py) | Click coordinates | `--mode fruit/traffic-lights` |
| [geetest_v3.py](examples/geetest_v3.py) | GeeTest v3 | `--proxy` |
| [geetest_v4.py](examples/geetest_v4.py) | GeeTest v4 | `--proxy` |
| [tencent.py](examples/tencent.py) | Tencent | `--proxy` |
| [friendly_captcha.py](examples/friendly_captcha.py) | Friendly Captcha v1/v2 | `--version v1/v2` (default v2), `--proxy`; SDK preview required |
| [balance.py](examples/balance.py) | Account balance | No task creation |

## Target parameters and results

The matching `*_TARGET_URL` and sitekey/application ID settings are listed in
[.env.example](.env.example). Empty required settings and template API keys fail before submission.

- `--proxy` uses `PROXY_TYPE`, `PROXY_ADDRESS`, numeric `PROXY_PORT`, and optional
  `PROXY_LOGIN` / `PROXY_PASSWORD`. These configure the solving service, not the SDK HTTP connection.
- GeeTest v3 needs a fresh `GT` / `CHALLENGE` pair from the target for each run. Supply it yourself;
  the example does not call a made-up initialization endpoint.
- Cloudflare Challenge needs `action`, `data`, `pagedata` and the browser User-Agent captured from
  the same session. Keep using that User-Agent when applying the token.
- Friendly Captcha accepts independently optional `moduleScript` and `nomoduleScript` URLs.
  Match the selected version to the target. Block the widget script before loading the page when
  applying the token; see [token usage](https://captcha-solver.com/en/docs/token-usage#friendly-captcha).
- For Yandex image mode, replace the challenge and instruction images together. For Kaleidoscope,
  replace the image and captured step sequence together; `--steps` is required with a custom image.

Token examples print the token; Tencent and GeeTest print their complete solution objects.
Image-to-text prints text, coordinate tasks print ordered points, and Kaleidoscope prints a
**string** containing the slider-arrow click count. Balance prints a number.

Receiving a solution does not prove that a page accepted it. These examples stop at the SDK
result; browser injection, callbacks and website acceptance are target-specific.
See the [API reference](https://captcha-solver.com/en/docs/captcha-types) for task fields.

## Bundled images

Image examples submit files from `assets/`; no target URL or proxy is needed.
The separate Yandex images and Kaleidoscope image/steps are copied unchanged from the
[Python SDK fixtures](https://github.com/captcha-solver-api/python-sdk/tree/04cff75a926c9a3a5f2ab82b6b063a132f9a588c/examples/assets).
The main Yandex image uses `.jpg` here because its source `.png` contains JPEG bytes.
Source hashes are recorded in `tests/fixtures/assets.sha256`.

These are captured fixtures, not a live-success guarantee. The Yandex instruction image is
480×80 and Kaleidoscope image is 592×356; API guidance lists 480×180 and 320×180 respectively.
Use a fresh matched capture from your target for a real integration.

## Offline checks

```bash
python -m pip install -r requirements-dev.txt
python -m ruff check .
python -m ruff format --check .
python -m unittest discover -s tests -v
```

Tests execute the real examples with the installed SDK and synthetic HTTP responses.
They never load your local `.env`, create paid tasks or visit target pages.
The released-SDK job skips Friendly Captcha cases explicitly; the preview-SDK job executes them.
CI checks both SDK installations on Python 3.9 and 3.13.

## Build Faster with AI

Give [`llms.txt`](https://captcha-solver.com/llms.txt) to your AI assistant so it
uses the current API parameters and solution format while adapting these Python
examples to your page.

```text
Read https://captcha-solver.com/llms.txt and adapt the matching Python example
from this repository to my target page: [describe the page and CAPTCHA].
Show how to collect the required parameters and apply the returned solution.
```

## Useful Links

- [Python SDK](https://github.com/captcha-solver-api/python-sdk)
- [JavaScript SDK](https://github.com/captcha-solver-api/javascript-sdk)
- [Selenium Python examples](https://github.com/captcha-solver-api/captcha-solver-selenium-python-examples)
- [JavaScript examples](https://github.com/captcha-solver-api/javascript-examples)
- [Cloudflare Turnstile Puppeteer Demo](https://github.com/captcha-solver-api/cloudflare-turnstile-puppeteer-demo)
- [Tencent CAPTCHA automation examples](https://github.com/captcha-solver-api/How-to-Automate-Tencent-CAPTCHA)

## License

MIT. See [LICENSE.md](LICENSE.md).
