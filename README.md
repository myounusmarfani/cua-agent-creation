# ScreenAgent v2
A supervised Playwright + OpenRouter public-web research agent.

## Setup (Windows PowerShell)
```powershell
cd screenagent_v2
py -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python -m playwright install chromium
Copy-Item .env.example .env
notepad .env
python run.py
python main.py
```
If PowerShell blocks activation, use `.\.venv\Scripts\python.exe` instead of activating, or use Command Prompt `.venv\Scripts\activate.bat`.

Set your key in `.env`, never share it. Keep USE_VISION=false until a model actually works with image input. Browser sessions are temporary; logs persist under logs/. Logs can contain queries, URLs and labels; do not include private information and delete logs if needed. Google and YouTube may present consent, CAPTCHA, sign-in or other restrictions. Do not bypass them. Public page text is not video audio; this version does not transcribe videos. Free model availability and quotas can change. Exact accessible labels are required. The agent does not post, purchase, log in, submit forms, upload or download files. Domain approvals are session-scoped; redirects to unapproved domains are blocked. This is a supervised research tool, not a hardened security sandbox; use a separate OS account/container for untrusted sites. The code does not verify DNS resolution against private networks, so don't use it on untrusted network configurations. Local unit tests: `python -m unittest discover -s tests`.
