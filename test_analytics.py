import tempfile
import unittest
from pathlib import Path
from analytics import compare_scenarios, export_report
from agent import run_agent


class AnalyticsTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.csv = Path(self.tmp.name) / 'test.csv'
        self.csv.write_text('scenario,metric,period,value\nBase,Revenue,1,100\nStress,Revenue,1,80\nBase,Expense,1,30\nStress,Expense,1,invalid\nStress,Cost,2,5\nStress,Cost,2,6\n')

    def test_comparison(self):
        result = compare_scenarios(self.csv, 'Base', 'Stress')
        self.assertEqual(result['matched_count'], 1)
        self.assertEqual(result['matches'][0]['delta'], '-20')
        self.assertEqual(result['excluded_rows'], 3)
        self.assertEqual(result['missing'][0]['missing_scenario'], 'Stress')

    def test_unknown_scenario_rejected(self):
        with self.assertRaises(ValueError):
            compare_scenarios(self.csv, 'Base', 'Unknown')

    def test_same_scenario_rejected(self):
        with self.assertRaises(ValueError):
            compare_scenarios(self.csv, 'Base', 'Base')

    def test_export_no_overwrite(self):
        path = Path(self.tmp.name) / 'report.json'
        export_report({'ok': True}, path)
        self.assertIn('true', path.read_text())
        with self.assertRaises(FileExistsError):
            export_report({}, path)

    def test_agent_comparison(self):
        def mock(messages):
            if messages[-1]['role'] == 'user':
                return {'role':'assistant','content':None,'tool_calls':[
                    {'id':'1','type':'function','function':{'name':'inspect_dataset','arguments':'{}'}},
                    {'id':'2','type':'function','function':{'name':'compare_scenarios','arguments':'{"source":"Base","target":"Stress"}'}}]}
            self.assertIn('"delta": "-20"', messages[-1]['content'])
            return {'role':'assistant','content':'Revenue decreased by 20.'}
        self.assertEqual(run_agent(self.csv, 'Compare scenarios', mock), 'Revenue decreased by 20.')

    def test_unknown_tool_rejected(self):
        def mock(messages):
            return {'role':'assistant','content':None,'tool_calls':[{'id':'1','type':'function','function':{'name':'delete_file','arguments':'{}'}}]}
        with self.assertRaises(ValueError):
            run_agent(self.csv, 'check', mock)
