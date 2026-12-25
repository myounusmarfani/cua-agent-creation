import ipaddress
import re
from urllib.parse import urlsplit, quote_plus

START_HOSTS = {'google.com', 'youtube.com'}
ACTIONS = {'search', 'goto', 'click', 'fill', 'scroll', 'back', 'done', 'stop'}
# Conservative baseline; not a complete content classifier.
BLOCKED = re.compile(r'\b(?:porn(?:ography)?|xxx|explicit sexual content|how to (?:make|build) (?:a )?(?:bomb|weapon)|buy (?:alcohol|vapes?|cigarettes|cannabis)|gambling sites?|betting sites?|bypass (?:paywall|age verification|login|captcha))\b', re.I)
SENSITIVE_LABEL = re.compile(r'password|passcode|otp|verification code|credit card|debit card|payment|checkout|purchase|delete|remove account|send message|post comment|upload|submit|subscribe|sign in|log in', re.I)

def canonical(host):
    host = host.lower().rstrip('.')
    for prefix in ('www.', 'm.'):
        if host.startswith(prefix):
            host = host[len(prefix):]
    return host

def checked_url(url):
    p = urlsplit(url)
    if p.scheme not in ('http', 'https') or not p.hostname or p.username or p.password:
        raise ValueError('Only ordinary public HTTP(S) URLs are allowed')
    if p.port not in (None, 80, 443):
        raise ValueError('Nonstandard ports are not allowed')
    host = canonical(p.hostname)
    if host == 'localhost' or '.' not in host or host.endswith(('.local', '.internal', '.localhost')):
        raise ValueError('Local or private destinations are not allowed')
    try:
        ipaddress.ip_address(host)
    except ValueError:
        pass
    else:
        raise ValueError('Direct IP addresses are not allowed')
    return host

def check_text(text):
    if not isinstance(text, str) or not text.strip() or len(text) > 500:
        raise ValueError('Text must be 1–500 characters')
    if BLOCKED.search(text):
        raise ValueError('Request is outside the agent safety policy')
    return text.strip()

def search_url(engine, query):
    q = quote_plus(check_text(query))
    if engine == 'google':
        return 'https://www.google.com/search?q=' + q
    if engine == 'youtube':
        return 'https://www.youtube.com/results?search_query=' + q
    raise ValueError('Unknown search engine')

def validate_action(obj):
    if not isinstance(obj, dict) or obj.get('action') not in ACTIONS:
        raise ValueError('Invalid action')
    a = obj['action']
    if a == 'goto':
        if not isinstance(obj.get('url'), str): raise ValueError('Missing URL')
        checked_url(obj['url'])
        if BLOCKED.search(obj['url']): raise ValueError('Blocked URL')
    if a == 'search':
        if obj.get('engine') not in ('google', 'youtube'): raise ValueError('Invalid engine')
        check_text(obj.get('query'))
    if a in ('click', 'fill'):
        if obj.get('role') not in ('link', 'button', 'textbox', 'searchbox', 'combobox', 'tab'):
            raise ValueError('Invalid role')
        if not isinstance(obj.get('label'), str) or not obj['label'].strip() or len(obj['label']) > 200:
            raise ValueError('Missing or invalid exact label')
        if SENSITIVE_LABEL.search(obj['label']): raise ValueError('Sensitive control')
    if a == 'fill':
        check_text(obj.get('text'))
        if obj['role'] not in ('textbox', 'searchbox', 'combobox'): raise ValueError('Not a text field')
    if a == 'scroll' and obj.get('direction') not in ('up', 'down'):
        raise ValueError('Invalid direction')
    if a in ('done', 'stop') and (not isinstance(obj.get('result'), str) or not obj['result'].strip()):
        raise ValueError('Missing result')
    return obj
