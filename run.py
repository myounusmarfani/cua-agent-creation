"""Quick text-only OpenRouter connectivity check."""
from agent.brain import Brain

if __name__ == '__main__':
    brain = Brain()
    action, model, seconds = brain.decide('Search Google for Python asyncio tutorials', {'url':'about:blank','title':'','text':'','accessibility':'','links':[]}, [])
    print('Actual model:', model)
    print('Elapsed:', seconds)
    print('Decision:', action)
