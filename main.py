import json
from pathlib import Path
from playwright.sync_api import sync_playwright
from agent.brain import Brain
from agent.browser import allowed, screenshot, execute
from agent.config import MAX_STEPS, ROOT

def main():
    print('Supervised Screen Agent | Python documentation only')
    goal=input('Goal: ').strip()
    if not goal:
        print('No goal provided.'); return
    try:
        brain=Brain()
    except ValueError as e:
        print(e); return
    logs=ROOT/'logs'; logs.mkdir(exist_ok=True)
    history=[]
    with sync_playwright() as p:
        browser=p.chromium.launch(headless=False)
        context=browser.new_context(viewport={'width':1280,'height':800}, accept_downloads=False)
        context.route('**/*',lambda route: route.continue_() if allowed(route.request.url) else route.abort())
        page=context.new_page()
        page.goto('https://docs.python.org/3/',wait_until='domcontentloaded')
        try:
            for step in range(1,MAX_STEPS+1):
                print(f'\nStep {step}/{MAX_STEPS}')
                try:
                    d=brain.decide(goal,page.url,screenshot(page),history)
                    print(json.dumps(d,indent=2))
                    ok,result=execute(page,d)
                except Exception as e:
                    print(f'Error: {e}'); break
                history.append({'step':step,'action':d['action'],'ok':ok,'result':result,'url':page.url})
                print(result)
                if not ok or d['action'] in {'done','stop'}: break
                page.wait_for_timeout(500)
        finally:
            (logs/'session.json').write_text(json.dumps(history,indent=2),encoding='utf-8')
            input('Press Enter to close the browser...')
            browser.close()

if __name__=='__main__':
    main()
