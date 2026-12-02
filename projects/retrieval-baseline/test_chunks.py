import unittest
from chunks import split, TEXT, valid_quote, eligible, run
class ChunkTests(unittest.TestCase):
    def test_exact_offsets(self):
        for strategy in ['line','paragraph']:
            for c in split(TEXT,strategy):self.assertTrue(valid_quote(c))
    def test_condition_loss_is_visible(self):
        a,b=run()['rows']
        self.assertTrue(a['contains_action']);self.assertFalse(a['contains_condition'])
        self.assertTrue(b['contains_condition']);self.assertGreater(b['character_count'],a['character_count'])
    def test_tamper_and_out_of_range(self):
        c=split(TEXT,'line')[0]
        self.assertFalse(valid_quote({**c,'text':'fabricated'}))
        self.assertFalse(valid_quote({**c,'start':-1}))
    def test_scope_version_publication(self):
        c=split(TEXT,'line')[0]
        self.assertFalse(eligible({**c,'scope':'private'}))
        self.assertFalse(eligible({**c,'version':'1'}))
        self.assertFalse(eligible({**c,'status':'draft'}))
if __name__=='__main__':unittest.main()
