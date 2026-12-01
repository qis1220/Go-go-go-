import unittest
from search import search, evaluate, DOCS
class RetrievalTests(unittest.TestCase):
    def test_exact_and_scope(self):
        self.assertEqual([x['id'] for x in search('export records')],['export'])
    def test_version(self):
        self.assertEqual([x['id'] for x in search('export',version='1')],['export-old'])
    def test_miss_is_preserved(self):
        r=evaluate(); self.assertEqual(r['hit_at_2'],0.75)
        miss=next(x for x in r['rows'] if x['request_id']=='request-paraphrase')
        self.assertFalse(miss['hit']);self.assertEqual(miss['candidates'],[])
    def test_denominators(self):
        r=evaluate();self.assertEqual(r['answerable_count'],4)
        self.assertEqual(r['unanswerable_count'],1)
        self.assertEqual(r['empty_rate_unanswerable'],1)
    def test_empty_and_invalid_k(self):
        self.assertEqual(search(''),[])
        for k in [0,-1,True]:
            with self.assertRaises(ValueError):search('export',k=k)
    def test_tie_is_stable_and_limited(self):
        docs=[{**DOCS[0],'id':'b'},{**DOCS[0],'id':'a'}]
        self.assertEqual([x['id'] for x in search('export',docs,k=1)],['a'])
if __name__=='__main__': unittest.main()
