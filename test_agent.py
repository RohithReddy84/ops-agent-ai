import unittest
from pathlib import Path
from agent import inspect_csv,run_agent
P=Path(__file__).with_name('sample.csv')
class Tests(unittest.TestCase):
    def test_validation(self):
        r=inspect_csv(P); self.assertEqual(r['row_count'],4); self.assertEqual(len(r['issues']),2)
    def test_tool_loop(self):
        def mock(m):
            if m[-1]['role']=='tool':
                self.assertIn('duplicate key',m[-1]['content']); return {'role':'assistant','content':'Two issues found.'}
            return {'role':'assistant','content':None,'tool_calls':[{'id':'1','type':'function','function':{'name':'inspect_dataset','arguments':'{}'}}]}
        self.assertEqual(run_agent(P,'check',mock),'Two issues found.')
    def test_no_tool(self):
        with self.assertRaises(RuntimeError): run_agent(P,'check',lambda m:{'role':'assistant','content':'All good'})
if __name__=='__main__': unittest.main()
