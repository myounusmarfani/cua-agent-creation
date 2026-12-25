# Screen Agent — supervised browser prototype

Python 3.11 or 3.12 recommended. Tested here only with Python syntax compilation, not live API or browser execution.

## Windows
1. Double-click `setup_windows.bat`.
2. Edit `.env` (created by setup) and replace the API key and model with your actual OpenRouter key and a currently available image-input model ID. The example model ID is unverified and may not work.
3. Double-click `run_windows.bat`.
4. Enter a goal, e.g. `Find and summarize the official Python asyncio documentation.`
5. Approve each navigation, click and text entry in the terminal. Enter closes the browser after completion.

## Manual setup
```
python -m venv .venv
python -m pip install -r requirements.txt
python -m playwright install chromium
```
Copy `.env.example` to `.env`, edit it, then run `python main.py`.

## Scope and limitations
- Dedicated Chromium session, no personal browser profile.
- Only docs.python.org is allowed; requests to other hosts are blocked.
- Scroll and reading are automatic; navigation, clicks and filling require terminal approval.
- No unrestricted desktop control, credentials, form submission, arbitrary code execution, or personal application access.
- The browser routing rule is a basic restriction, not a hardened security sandbox.
- Screenshots are sent to OpenRouter; use only non-sensitive pages.
- Model compatibility, free availability, network, and provider rate limits are not guaranteed.
- Logs are written to `logs/session.json`; no screenshots or keys are stored there.
