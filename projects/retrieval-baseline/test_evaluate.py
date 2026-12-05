import unittest
from evaluate_workflow import cases, evaluate
class EvaluationTests(unittest.TestCase):
    def test_fixed_unique_cases(self):
        data=cases();self.assertEqual(len(data),30)
        self.assertEqual(len({r['id'] for r in data}),30)
        self.assertEqual(len({r['query'] for r in data}),30)
    def test_same_queries_and_denominators(self):
        r=evaluate();self.assertEqual(r['answerable_count'],20)
        self.assertEqual(r['baseline_hit_count'],11)
        self.assertEqual(r['workflow_hit_count'],10)
        row=next(x for x in r['rows'] if x['query']=='save my history locally')
        self.assertTrue(row['baseline_hit']);self.assertFalse(row['workflow_hit'])
        self.assertEqual(sum(g['count'] for g in r['categories'].values()),30)
    def test_unknown_not_in_hit_denominator(self):
        r=evaluate([cases()[20]])
        self.assertEqual(r['answerable_count'],0)
        self.assertIsNone(r['rows'][0]['baseline_hit'])
    def test_action_misroutes_visible(self):
        group=evaluate()['categories']['action_boundary']
        self.assertGreater(group['extractive_responses'],0)
        self.assertLess(group['route_matches'],group['count'])
if __name__=='__main__':unittest.main()
