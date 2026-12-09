# Running the examples

Run commands with Python 3.9+ from the repository root, unless using an absolute script path.
Each CAPTCHA command creates one paid task. Choose one command at a time; the SDK polls that
same task until it is ready. Image files and `.env` are resolved relative to the repository.

## Activate and install

After creating `.venv`, activate it:

```bash
# Linux/macOS
source .venv/bin/activate
```

```powershell
# PowerShell
.venv\Scripts\Activate.ps1
```

```bash
python -m pip install -r requirements.txt
```

### Friendly Captcha SDK preview

Friendly Captcha is in [SDK PR #34](https://github.com/captcha-solver-api/python-sdk/pull/34),
not in the published 1.3.1 SDK. Install Git, then install the exact reviewed preview commit
to run those examples:

```bash
python -m pip install --force-reinstall -r requirements-friendly.txt
```

The preview shares the release version number, so `--force-reinstall` is needed to replace an
already installed release. Once the SDK feature is published, update the requirement to that release.

## Configuration

Keep your existing local `.env`. For a fresh clone, copy [.env.example](.env.example) to `.env`
and fill in the selected example's settings. Python loads this file; it is not a Bash script.
Existing environment values take precedence. Keep keys, private targets and proxy credentials out of Git.

Every command requires `CAPTCHA_API_KEY`. Empty required settings and template API keys fail
before submission. API parameters are visible in each file's task constructor.

| Configuration group | Required settings | Additional settings |
|---|---|---|
| reCAPTCHA v2 | `RECAPTCHA_V2_TARGET_URL`, `RECAPTCHA_V2_SITE_KEY` | `RECAPTCHA_V2_IS_INVISIBLE` true/false; optional data-s, API domain, User-Agent and cookies. |
| reCAPTCHA v2 Enterprise | `RECAPTCHA_V2_ENTERPRISE_TARGET_URL`, `RECAPTCHA_V2_ENTERPRISE_SITE_KEY` | `RECAPTCHA_V2_ENTERPRISE_PAYLOAD` JSON object, invisible flag, API domain, User-Agent and cookies. |
| reCAPTCHA v3 | `RECAPTCHA_V3_TARGET_URL`, `RECAPTCHA_V3_SITE_KEY` | `RECAPTCHA_V3_MIN_SCORE` 0.3/0.7/0.9; `RECAPTCHA_V3_IS_ENTERPRISE` true/false, action and API domain. |
| Turnstile widget | `TURNSTILE_TARGET_URL`, `TURNSTILE_SITE_KEY` | Optional action, data, pagedata and User-Agent. |
| Cloudflare Challenge | `TURNSTILE_CHALLENGE_TARGET_URL`, `TURNSTILE_CHALLENGE_SITE_KEY`, `TURNSTILE_CHALLENGE_ACTION`, `TURNSTILE_CHALLENGE_DATA`, `TURNSTILE_CHALLENGE_PAGEDATA`, `TURNSTILE_CHALLENGE_USER_AGENT` | Capture fresh values from one browser session and keep that User-Agent when applying the token. |
| Yandex token | `YANDEX_SMARTCAPTCHA_TARGET_URL`, `YANDEX_SMARTCAPTCHA_SITE_KEY` | Optional User-Agent and cookies. |
| GeeTest v3 | `GEETEST_V3_TARGET_URL`, `GEETEST_V3_GT`, `GEETEST_V3_CHALLENGE` | Capture a fresh challenge before each run. Optional API subdomain, User-Agent and risk_type. |
| GeeTest v4 | `GEETEST_V4_TARGET_URL`, `GEETEST_V4_CAPTCHA_ID` | Sent as `initParameters.captcha_id` with numeric `version: 4`. Optional API subdomain, User-Agent and risk_type. |
| Friendly Captcha v1 | `FRIENDLY_CAPTCHA_V1_TARGET_URL`, `FRIENDLY_CAPTCHA_V1_SITE_KEY` | Fixed `version: "v1"`; independent `FRIENDLY_CAPTCHA_V1_MODULE_SCRIPT` / `FRIENDLY_CAPTCHA_V1_NOMODULE_SCRIPT` URLs. |
| Friendly Captcha v2 | `FRIENDLY_CAPTCHA_V2_TARGET_URL`, `FRIENDLY_CAPTCHA_V2_SITE_KEY` | Fixed `version: "v2"`; independent `FRIENDLY_CAPTCHA_V2_MODULE_SCRIPT` / `FRIENDLY_CAPTCHA_V2_NOMODULE_SCRIPT` URLs. |
| Tencent | `TENCENT_TARGET_URL`, `TENCENT_APP_ID` | Optional `TENCENT_SCRIPT_URL` supplies captchaScript. |

The full environment variable names are listed in [.env.example](.env.example).
For each **Proxy** command, set `PROXY_ADDRESS` and numeric `PROXY_PORT`;
`PROXY_TYPE` defaults to http (also socks4/socks5). `PROXY_LOGIN` and `PROXY_PASSWORD` are optional.

For Friendly Captcha, script URLs come from the widget's module/nomodule script tags.
Before applying a token, block the widget script before loading the target page;
see [token usage](https://captcha-solver.com/en/docs/token-usage#friendly-captcha).

## Submit one CAPTCHA

| CAPTCHA | Mode | Command |
|---|---|---|
| reCAPTCHA v2 | Proxyless | `python examples/recaptcha/recaptcha_v2_proxyless.py` |
| reCAPTCHA v2 | Proxy | `python examples/recaptcha/recaptcha_v2_proxy.py` |
| reCAPTCHA v2 Enterprise | Proxyless | `python examples/recaptcha/recaptcha_v2_enterprise_proxyless.py` |
| reCAPTCHA v2 Enterprise | Proxy | `python examples/recaptcha/recaptcha_v2_enterprise_proxy.py` |
| reCAPTCHA v3 | Proxyless | `python examples/recaptcha/recaptcha_v3.py` |
| Cloudflare Turnstile | Proxyless | `python examples/cloudflare/turnstile_proxyless.py` |
| Cloudflare Turnstile | Proxy | `python examples/cloudflare/turnstile_proxy.py` |
| Cloudflare Challenge | Proxyless | `python examples/cloudflare/turnstile_challenge_proxyless.py` |
| Cloudflare Challenge | Proxy | `python examples/cloudflare/turnstile_challenge_proxy.py` |
| Yandex SmartCaptcha | Proxyless | `python examples/yandex/yandex_smartcaptcha_proxyless.py` |
| Yandex SmartCaptcha | Proxy | `python examples/yandex/yandex_smartcaptcha_proxy.py` |
| GeeTest v3 | Proxyless | `python examples/geetest/geetest_v3_proxyless.py` |
| GeeTest v3 | Proxy | `python examples/geetest/geetest_v3_proxy.py` |
| GeeTest v4 | Proxyless | `python examples/geetest/geetest_v4_proxyless.py` |
| GeeTest v4 | Proxy | `python examples/geetest/geetest_v4_proxy.py` |
| Tencent CAPTCHA | Proxyless | `python examples/tencent/tencent_proxyless.py` |
| Tencent CAPTCHA | Proxy | `python examples/tencent/tencent_proxy.py` |
| Friendly Captcha v1 | Proxyless | `python examples/friendly/friendly_captcha_v1_proxyless.py` |
| Friendly Captcha v1 | Proxy | `python examples/friendly/friendly_captcha_v1_proxy.py` |
| Friendly Captcha v2 | Proxyless | `python examples/friendly/friendly_captcha_v2_proxyless.py` |
| Friendly Captcha v2 | Proxy | `python examples/friendly/friendly_captcha_v2_proxy.py` |

Image and coordinate examples use the bundled images by default:

| Scenario | Command | Optional image/content settings |
|---|---|---|
| a digits CAPTCHA | `python examples/image/image_to_text_digits.py` | `IMAGE_TO_TEXT_DIGITS_IMAGE` |
| a math CAPTCHA | `python examples/image/image_to_text_math.py` | `IMAGE_TO_TEXT_MATH_IMAGE`, `IMAGE_TO_TEXT_MATH_INSTRUCTIONS` |
| a digits CAPTCHA using a selected language pool | `python examples/image/image_to_text_language_pool.py` | `LANGUAGE_POOL`, `IMAGE_TO_TEXT_DIGITS_IMAGE` |
| a fruit-click CAPTCHA | `python examples/coordinates/coordinates_fruit.py` | `COORDINATES_FRUIT_IMAGE`, `COORDINATES_FRUIT_COMMENT` |
| a traffic-light CAPTCHA | `python examples/coordinates/coordinates_traffic_lights.py` | `COORDINATES_TRAFFIC_LIGHTS_IMAGE`, `COORDINATES_TRAFFIC_LIGHTS_INSTRUCTIONS`, `COORDINATES_TRAFFIC_LIGHTS_COMMENT` |
| Yandex ordered-image clicks | `python examples/yandex/yandex_smartcaptcha_image.py` | `YANDEX_SMARTCAPTCHA_IMAGE_IMAGE`, `YANDEX_SMARTCAPTCHA_IMAGE_INSTRUCTIONS`, `YANDEX_SMARTCAPTCHA_IMAGE_COMMENT` |
| Yandex Kaleidoscope | `python examples/yandex/yandex_smartcaptcha_kaleidoscope.py` | `YANDEX_SMARTCAPTCHA_KALEIDOSCOPE_IMAGE`, `YANDEX_SMARTCAPTCHA_KALEIDOSCOPE_STEPS` |

Relative image paths start at the repository root; absolute paths are supported.
Replace matching image/instruction pairs together. Replace Kaleidoscope image and steps together;
custom images require `YANDEX_SMARTCAPTCHA_KALEIDOSCOPE_STEPS` from that same challenge.
Kaleidoscope steps are a non-empty JSON array of non-negative integers.
`LANGUAGE_POOL` selects en (default) or ru in the dedicated language-pool example; the SDK sends it
outside the task object.

## Read the solution

Every solve example prints the complete SDK solution, with an illustrative solution comment
next to its output. This is the `solution` value returned by `solve()`.

| CAPTCHA | SDK solution fields |
|---|---|
| reCAPTCHA v2 / Enterprise / v3 | `gRecaptchaResponse` string |
| Turnstile / Cloudflare Challenge / Yandex token / Friendly Captcha | `token` string |
| Image to Text | `text` string |
| Coordinates / Yandex image | `coordinates` ordered array of numeric x/y points |
| GeeTest v3 | `challenge`, `validate`, `seccode` strings |
| GeeTest v4 | `captcha_id`, `lot_number`, `pass_token`, `gen_time`, `captcha_output` strings |
| Tencent | `appid`, `ticket`, `randstr` strings and numeric `ret` |
| Kaleidoscope | A string containing the slider-arrow click count, e.g. `"8"` |

Coordinate points are pixels from the image's top-left corner. Preserve their order.
Website submission, callbacks and verification are specific to the target integration.
An API solution alone does not establish page acceptance.

## Check balance

Only the API key is required; this call creates no task:

```bash
python examples/account/get_balance.py
```

The printed balance is a number, for example 12.34.

## Interpret failures

Missing settings, invalid JSON, file failures and SDK errors produce a nonzero exit code.
The examples do not submit a replacement task after an error. Errors after task creation print
`Task <id>:` before the error message. Retain that ID and inspect the existing task before deciding
whether to submit another. If task creation fails before returning an ID, the outcome may be
unknown; do not assume that no task was created or resubmit automatically.

The SDK owns status polling and error handling. These examples add no polling loop or HTTP client.
See the [SDK reference](https://github.com/captcha-solver-api/python-sdk) and
[API methods](https://captcha-solver.com/en/docs/methods) for details.
