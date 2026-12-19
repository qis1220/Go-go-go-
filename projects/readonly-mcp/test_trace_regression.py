import unittest
import stream_cancel
from trace_regression import evaluate


class TraceRegression(unittest.TestCase):
    def test_all_development_fixtures(self):
        records = evaluate(stream_cancel)
        self.assertEqual(20, len(records))
        for record in records:
            with self.subTest(trace_id=record['trace_id']):
                self.assertTrue(record['passed'], record['evidence'])

    def test_interleaved_generators_cannot_submit_twice(self):
        job = stream_cancel.Job('interleaved')
        first, second = job.run(), job.run()
        next(first)
        with self.assertRaises(RuntimeError):
            next(second)
        list(first)
        self.assertEqual(1, job.submissions)

    def test_invalid_terminal_does_not_close_view(self):
        view = stream_cancel.View('active')
        self.assertFalse(view.apply(dict(request_id='old', seq=1, kind='done')))
        self.assertTrue(view.apply(dict(request_id='active', seq=1, kind='delta', text='ok')))
