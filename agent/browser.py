import base64
import io
from urllib.parse import urlsplit
from PIL import Image
from .config import ALLOWED_HOSTS

def allowed(url):
    try:
        p = urlsplit(url)
        return p.scheme == 'https' and p.hostname in ALLOWED_HOSTS and p.username is None and p.password is None and p.port in (None,443)
    except ValueError:
        return False

def screenshot(page):
    image = Image.open(io.BytesIO(page.screenshot(type='jpeg', quality=75)))
    image.thumbnail((1280,800))
    out = io.BytesIO()
    image.save(out, format='JPEG', quality=75)
    return base64.b64encode(out.getvalue()).decode()

def confirm(description):
    return input(f'Approve {description}? [y/N] ').strip().lower() == 'y'

def execute(page, d):
    action = d['action']
    if action == 'goto':
        url = d.get('url','')
        if not isinstance(url,str) or not allowed(url):
            return False, 'URL blocked.'
        if not confirm(f'navigation to {url}'):
            return False, 'Not approved.'
        page.goto(url, wait_until='domcontentloaded', timeout=15000)
        return True, 'Navigated.'
    if action in {'click','fill'}:
        label = d.get('label','')
        if not isinstance(label,str) or not label or len(label)>120:
            return False, 'Invalid label.'
        roles = ('link','button') if action=='click' else ('searchbox','textbox')
        targets = [page.get_by_role(r,name=label,exact=True) for r in roles]
        targets = [x for x in targets if x.count()==1]
        if len(targets)!=1:
            return False, 'No unique accessible target.'
        if not confirm(f'{action} on {label!r}'):
            return False, 'Not approved.'
        if action=='click':
            targets[0].click(timeout=5000)
        else:
            text=d.get('text','')
            if not isinstance(text,str) or len(text)>150:
                return False,'Invalid text.'
            targets[0].fill(text,timeout=5000)
        return True,'Action executed.'
    if action=='scroll':
        direction=d.get('direction','down')
        if direction not in ('up','down'):
            return False,'Invalid direction.'
        page.mouse.wheel(0,500 if direction=='down' else -500)
        return True,'Scrolled.'
    if action in {'done','stop'}:
        return action=='done',str(d.get('result') or d.get('reason') or '')
    return False,'Unknown action.'
