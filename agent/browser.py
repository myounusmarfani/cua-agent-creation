import base64
from urllib.parse import urljoin
from playwright.sync_api import sync_playwright
from .config import HEADLESS, PAGE_TIMEOUT, USE_VISION
from .policy import START_HOSTS, canonical, checked_url, search_url, SENSITIVE_LABEL, BLOCKED

class Browser:
    def __init__(self):
        self.approved = set(START_HOSTS)
        self.play = None
        self.browser = None
        self.context = None
        self.page = None

    def __enter__(self):
        try:
            self.play = sync_playwright().start()
            self.browser = self.play.chromium.launch(headless=HEADLESS)
            self.context = self.browser.new_context(accept_downloads=False, viewport={'width':1280,'height':800})
            self.context.set_default_timeout(PAGE_TIMEOUT * 1000)
            self.context.route('**/*', self._route)
            self.context.on('page', self._popup)
            self.page = self.context.new_page()
            return self
        except Exception:
            self.__exit__(None,None,None)
            raise

    def __exit__(self, *_):
        try:
            if self.browser: self.browser.close()
        finally:
            if self.play: self.play.stop()

    def _popup(self, page):
        # Popups cannot navigate without the same route checks.
        pass

    def _route(self, route):
        req = route.request
        if req.is_navigation_request():
            try:
                host = checked_url(req.url)
                if host not in self.approved or BLOCKED.search(req.url):
                    return route.abort()
            except ValueError:
                return route.abort()
        return route.continue_()

    def approve_url(self, url):
        host = checked_url(url)
        if BLOCKED.search(url): raise ValueError('Blocked URL')
        if host not in self.approved:
            print(f'\nNew website: {host}')
            if input('Allow this public website for this session? [y/N]: ').strip().lower() not in ('y','yes'):
                raise ValueError('User declined website')
            self.approved.add(host)

    def goto(self, url):
        self.approve_url(url)
        response = self.page.goto(url, wait_until='domcontentloaded', timeout=PAGE_TIMEOUT*1000)
        self.page.wait_for_timeout(800)
        return f'Navigated to {self.page.url}' + (f' (HTTP {response.status})' if response else '')

    def observe(self):
        if not self.page.url.startswith(('http://','https://')):
            return {'url':self.page.url,'title':'','text':'','accessibility':'','links':[]}, None
        try:
            text = self.page.locator('body').inner_text(timeout=5000)[:8500]
        except Exception: text = ''
        try:
            aria = self.page.locator('body').aria_snapshot(timeout=5000)[:12000]
        except Exception: aria = ''
        links = self.page.locator('a[href]').evaluate_all('els => els.map(e => ({label:(e.innerText || e.getAttribute("aria-label") || "").trim().slice(0,180), url:e.href})).filter(x=>x.label).slice(0,35)')
        links = [x for x in links if x['url'].startswith(('https://','http://'))]
        shot = None
        if USE_VISION:
            shot = base64.b64encode(self.page.screenshot(type='jpeg', quality=60)).decode('ascii')
        return {'url':self.page.url,'title':self.page.title(),'text':text,'accessibility':aria,'links':links}, shot

    def execute(self, action):
        a = action['action']
        if a == 'search': return self.goto(search_url(action['engine'], action['query']))
        if a == 'goto': return self.goto(action['url'])
        if a == 'scroll':
            delta = 650 if action['direction'] == 'down' else -650
            self.page.mouse.wheel(0, delta)
            self.page.wait_for_timeout(500)
            return 'Scrolled '+action['direction']
        if a == 'back':
            self.page.go_back(wait_until='domcontentloaded')
            return 'Current URL: '+self.page.url
        if a in ('click','fill'):
            loc = self.page.get_by_role(action['role'], name=action['label'], exact=True)
            if loc.count() != 1: raise ValueError(f'Expected exactly one matching control; found {loc.count()}')
            if a == 'fill':
                field_type = loc.get_attribute('type') or ''
                if field_type.lower() in ('password','email','tel','file','hidden','submit'):
                    raise ValueError('Sensitive input type blocked')
                loc.fill(action['text'])
                return 'Filled field; no form submitted'
            # Inspect the actual target as well as its accessible label.
            target = loc.evaluate('e => ({href:e.closest("a")?.href || null, type:e.getAttribute("type"), text:(e.innerText||"").slice(0,250)})')
            if SENSITIVE_LABEL.search((target.get('text') or '')+' '+(target.get('type') or '')):
                raise ValueError('Potentially consequential control blocked')
            if target['href']:
                self.approve_url(urljoin(self.page.url, target['href']))
            else:
                print(f'\nProposed button: {action["label"]}')
                if input('Allow this non-link interaction? [y/N]: ').strip().lower() not in ('y','yes'):
                    raise ValueError('User declined button')
            loc.click()
            self.page.wait_for_timeout(800)
            return 'Clicked '+action['label']+'; current URL: '+self.page.url
        raise ValueError('Unknown browser action')
