# Captcha Solver API Python Examples

![python-examples-banner](assets/repo-banner-python.png)

Self-contained examples using the official [Captcha Solver Python SDK](https://github.com/captcha-solver-api/python-sdk).
Examples are grouped by CAPTCHA family. Each CAPTCHA file submits one task and prints the SDK
solution. Matching `How it works` and `STEP-*` comments explain the flow.

## Installation

Use Python 3.9+:

```bash
git clone https://github.com/captcha-solver-api/python-examples.git
cd python-examples
python -m venv .venv
```

Activate the environment and install dependencies:

```bash
python -m pip install -r requirements.txt
```

Copy [.env.example](.env.example) to your local `.env` only if you do not already have one.
Set the API key and the selected example's settings.
See [RUNNING.md](RUNNING.md) for activation, configuration, commands and solution fields.

All examples use the published Python SDK 1.4.0 or newer.

## Usage

Choose one command after configuring its settings:

```bash
python examples/recaptcha/recaptcha_v2_proxyless.py
```

The SDK creates the task, polls its status and returns the solution. The examples add no
CLI framework, task validators, HTTP requests, retries or custom exception handlers. A CAPTCHA run creates one
paid task. The [balance example](examples/account/get_balance.py) only reads the balance.

Each file runs independently from any working directory.
The repository's `.env` is read by python-dotenv; existing environment values take precedence.
An SDK solution does not prove that the target website accepted it.

## Examples

`Proxyless` uses the service's solving IPs. `Proxy` uses the proxy configured in the task,
independently of the SDK's HTTP connection. Collect target and session parameters before running.

| CAPTCHA | SDK task classes | Proxyless | Proxy |
|---|---|---|---|
| reCAPTCHA v2 | `RecaptchaV2TaskProxyless` / `RecaptchaV2Task` | [Example](examples/recaptcha/recaptcha_v2_proxyless.py) | [Example](examples/recaptcha/recaptcha_v2_proxy.py) |
| reCAPTCHA v2 Enterprise | `RecaptchaV2EnterpriseTaskProxyless` / `RecaptchaV2EnterpriseTask` | [Example](examples/recaptcha/recaptcha_v2_enterprise_proxyless.py) | [Example](examples/recaptcha/recaptcha_v2_enterprise_proxy.py) |
| reCAPTCHA v3 | `RecaptchaV3TaskProxyless` | [Example](examples/recaptcha/recaptcha_v3.py) | Not applicable |
| Turnstile widget | `TurnstileTaskProxyless` / `TurnstileTask` | [Example](examples/cloudflare/turnstile_proxyless.py) | [Example](examples/cloudflare/turnstile_proxy.py) |
| Cloudflare Challenge | `TurnstileTaskProxyless` / `TurnstileTask` | [Example](examples/cloudflare/turnstile_challenge_proxyless.py) | [Example](examples/cloudflare/turnstile_challenge_proxy.py) |
| Yandex SmartCaptcha | `YandexSmartCaptchaTaskProxyless` / `YandexSmartCaptchaTask` | [Example](examples/yandex/yandex_smartcaptcha_proxyless.py) | [Example](examples/yandex/yandex_smartcaptcha_proxy.py) |
| GeeTest v3 | `GeeTestTaskProxyless` / `GeeTestTask` | [Example](examples/geetest/geetest_v3_proxyless.py) | [Example](examples/geetest/geetest_v3_proxy.py) |
| GeeTest v4 | `GeeTestTaskProxyless` / `GeeTestTask` | [Example](examples/geetest/geetest_v4_proxyless.py) | [Example](examples/geetest/geetest_v4_proxy.py) |
| Friendly Captcha v1 | `FriendlyCaptchaTaskProxyless` / `FriendlyCaptchaTask` | [Example](examples/friendly/friendly_captcha_v1_proxyless.py) | [Example](examples/friendly/friendly_captcha_v1_proxy.py) |
| Friendly Captcha v2 | `FriendlyCaptchaTaskProxyless` / `FriendlyCaptchaTask` | [Example](examples/friendly/friendly_captcha_v2_proxyless.py) | [Example](examples/friendly/friendly_captcha_v2_proxy.py) |
| Tencent | `TencentTaskProxyless` / `TencentTask` | [Example](examples/tencent/tencent_proxyless.py) | [Example](examples/tencent/tencent_proxy.py) |

Image tasks use local files and need no target URL, sitekey or proxy:

| Scenario | SDK task class | Example |
|---|---|---|
| a digits CAPTCHA | `ImageToTextTask` | [image_to_text_digits.py](examples/image/image_to_text_digits.py) |
| a math CAPTCHA | `ImageToTextTask` | [image_to_text_math.py](examples/image/image_to_text_math.py) |
| a digits CAPTCHA using a selected language pool | `ImageToTextTask` | [image_to_text_language_pool.py](examples/image/image_to_text_language_pool.py) |
| a fruit-click CAPTCHA | `CoordinatesTask` | [coordinates_fruit.py](examples/coordinates/coordinates_fruit.py) |
| a traffic-light CAPTCHA | `CoordinatesTask` | [coordinates_traffic_lights.py](examples/coordinates/coordinates_traffic_lights.py) |
| Yandex ordered-image clicks | `YandexSmartCaptchaImageTask` | [yandex_smartcaptcha_image.py](examples/yandex/yandex_smartcaptcha_image.py) |
| Yandex Kaleidoscope | `YandexSmartCaptchaKaleidoscopeTask` | [yandex_smartcaptcha_kaleidoscope.py](examples/yandex/yandex_smartcaptcha_kaleidoscope.py) |
| SDK debug logging | `ImageToTextTask` | [debug_mode.py](examples/debug/debug_mode.py) |

| Account operation | Example |
|---|---|
| Get balance | [get_balance.py](examples/account/get_balance.py) |

See [RUNNING.md](RUNNING.md) for all commands, optional settings and result formats.
These synchronous examples follow [SDK examples](https://github.com/captcha-solver-api/python-sdk/tree/main/examples/sync);
[async/await variants](https://github.com/captcha-solver-api/python-sdk/tree/main/examples/async) remain in the SDK repository.

## Reference images

Images live in `assets/captchas/`; their bytes are unchanged by this restructuring.
The paired Yandex images and Kaleidoscope image/steps come from the
[Python SDK fixtures](https://github.com/captcha-solver-api/python-sdk/tree/v1.4.0/examples/assets).
The main Yandex image uses `.jpg` because its source `.png` contains JPEG bytes.
Hashes are recorded in [assets.sha256](tests/fixtures/assets.sha256).

Keep image/instruction pairs and Kaleidoscope image/steps together. The captured Yandex instruction
image is 480×80 and Kaleidoscope image is 592×356; API guidance lists 480×180 and 320×180 respectively.
Use a fresh matched capture for a real integration. Offline fixture checks do not prove live acceptance.

## Development

See [DEVELOPMENT.md](DEVELOPMENT.md) for offline tests, formatting and the Python/SDK CI matrix.

```bash
python -m unittest discover -s tests -v
```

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
