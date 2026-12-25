import os
from pathlib import Path
from dotenv import load_dotenv

ROOT = Path(__file__).resolve().parent.parent
load_dotenv(ROOT / '.env')
API_KEY = os.getenv('OPENROUTER_API_KEY', '').strip()
MODEL = os.getenv('OPENROUTER_MODEL', '').strip()
MAX_STEPS = 12
ALLOWED_HOSTS = {'docs.python.org'}
