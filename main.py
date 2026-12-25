import json
import logging
from pathlib import Path
from datetime import datetime
from agent.brain import Brain, BrainError
from agent.browser import Browser
from agent.config import MAX_STEPS, USE_VISION
from agent.policy import check_text

LOG_DIR = Path('logs')

def setup_logging():
    LOG_DIR.mkdir(exist_ok=True)
    path = LOG_DIR / ('run_' + datetime.now().strftime('%Y%m%d_%H%M%S') + '.jsonl')
    return path

def log(path, event):
    with path.open('a', encoding='utf-8') as f:
        f.write(json.dumps(event, ensure_ascii=False) + '\n')

def run_goal(browser, brain, goal, log_path):
    check_text(goal)
    history = []
    last_action = None
    repeated = 0
    for step in range(1, MAX_STEPS + 1):
        observation, screenshot = browser.observe()
        print(f'\nStep {step}/{MAX_STEPS} | {observation["url"]}')
        action, model, seconds = brain.decide(goal, observation, history, screenshot)
        print(f'Model: {model} | {seconds:.2f}s | Action: {action["action"]}')
        if action['action'] in ('search','goto'):
            print('Destination:', action.get('url') or action.get('query'))
        if action['action'] in ('done','stop'):
            print('\n' + action['result'])
            log(log_path, {'step':step,'model':model,'seconds':seconds,'action':action['action']})
            return action['result']
        signature = json.dumps(action, sort_keys=True)
        repeated = repeated + 1 if signature == last_action else 0
        last_action = signature
        if repeated >= 2:
            print('Stopped: the model repeated the same action three times.')
            return None
        try:
            result = browser.execute(action)
        except Exception as exc:
            result = f'Action failed: {type(exc).__name__}: {exc}'
        print(result)
        # Bounded evidence memory. Keep a small page excerpt, not credentials or cookies.
        excerpt = observation['text'][:1000]
        history.append({'action':action,'result':result,'page':observation['url'],'excerpt':excerpt})
        log(log_path, {'step':step,'model':model,'seconds':seconds,'action':action,'result':result})
    print('Stopped: maximum step count reached. No completion was verified.')
    return None

def main():
    print('ScreenAgent v2 | supervised public-web research')
    print('Google and YouTube are preapproved. Other websites require approval.')
    print('Type exit to quit. Browser data is temporary; logs are local.')
    if USE_VISION: print('Vision enabled: screenshots are sent to the configured AI provider.')
    log_path = setup_logging()
    brain = Brain()
    with Browser() as browser:
        while True:
            try:
                goal = input('\nGoal > ').strip()
            except (EOFError, KeyboardInterrupt):
                print('\nGoodbye.'); break
            if goal.lower() in ('exit','quit'): break
            if not goal: continue
            try:
                run_goal(browser, brain, goal, log_path)
            except BrainError as exc:
                print(f'Model unavailable: {exc}')
            except ValueError as exc:
                print(f'Request rejected: {exc}')
            except KeyboardInterrupt:
                print('\nTask interrupted.')

if __name__ == '__main__':
    main()
