import os
from dotenv import load_dotenv
load_dotenv()

def integer(name, default, minimum, maximum):
    value = int(os.getenv(name, str(default)))
    if not minimum <= value <= maximum:
        raise ValueError(f'{name} must be between {minimum} and {maximum}')
    return value

API_KEY = os.getenv('OPENROUTER_API_KEY', '').strip()
MODEL = os.getenv('MODEL', 'particle-ai/particle-1:free').strip()
FALLBACK_MODELS = [x.strip() for x in os.getenv('FALLBACK_MODELS', 'openrouter/free').split(',') if x.strip()]
USE_VISION = os.getenv('USE_VISION', 'false').lower() == 'true'
HEADLESS = os.getenv('HEADLESS', 'false').lower() == 'true'
MAX_STEPS = integer('MAX_STEPS', 20, 1, 50)
MAX_RETRIES = integer('MAX_RETRIES', 2, 1, 4)
MODEL_TIMEOUT = integer('MODEL_TIMEOUT', 45, 5, 120)
PAGE_TIMEOUT = integer('PAGE_TIMEOUT', 20, 5, 60)
