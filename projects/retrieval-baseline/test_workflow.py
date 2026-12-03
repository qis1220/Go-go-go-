import unittest
from workflow import run, demo
class WorkflowTests(unittest.TestCase):
    def test_supported(self):
        r=run('export records');self.assertEqual(r['status'],'extractive_response')
        self.assertEqual(r['citations'],['synthetic:manual#export'])
    def test_clarify_does_not_retrieve(self):
        def forbidden(q):raise AssertionError('should not run')
        self.assertEqual(run('',forbidden)['status'],'clarify')
    def test_no_evidence(self):
        self.assertEqual(run('export records',lambda q:[])['status'],'insufficient_evidence')
    def test_retrieval_failure(self):
        def broken(q):raise RuntimeError('synthetic private error')
        r=run('export',broken);self.assertEqual(r['status'],'retrieval_error')
        self.assertNotIn('synthetic private error',str(r))
    def test_invalid_evidence(self):
        self.assertEqual(run('export',lambda q:[{'id':'private'}])['status'],'invalid_evidence')
    def test_known_misroute_is_preserved(self):
        row=demo()['rows'][-1];self.assertFalse(row['route_matches'])
        self.assertEqual(row['result']['status'],'clarify')
if __name__=='__main__':unittest.main()
