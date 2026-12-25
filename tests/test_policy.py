import unittest
from agent.policy import checked_url, search_url, validate_action

class PolicyTests(unittest.TestCase):
    def test_public(self):
        self.assertEqual(checked_url('https://www.google.com/search?q=python'), 'google.com')
        self.assertEqual(checked_url('https://docs.python.org/3/'), 'docs.python.org')
    def test_private(self):
        for u in ['http://localhost:8000','http://127.0.0.1/','http://10.0.0.1/','file:///tmp/a','https://example.com:8080']:
            with self.subTest(u=u), self.assertRaises(ValueError): checked_url(u)
    def test_search(self):
        self.assertIn('python+asyncio',search_url('google','python asyncio'))
        self.assertIn('youtube.com/results',search_url('youtube','python'))
    def test_actions(self):
        self.assertEqual(validate_action({'action':'scroll','direction':'down'})['action'],'scroll')
        for obj in [{'action':'click','role':'button','label':'Delete account'}, {'action':'fill','role':'textbox','label':'Password','text':'x'}, {'action':'unknown'}, {'action':'search','engine':'google','query':'bypass age verification'}]:
            with self.subTest(obj=obj), self.assertRaises(ValueError): validate_action(obj)

if __name__ == '__main__': unittest.main()
