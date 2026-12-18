import json
import unittest
from stream_cancel import Job, View, demo, sse


class StreamCancelTests(unittest.TestCase):
    def test_cancel_before_stream(self):
        j = Job('a'); j.cancel(); events = list(j.run())
        self.assertEqual([x['kind'] for x in events], ['cancelled'])
        self.assertEqual(j.submissions, 0)

    def test_cancel_during_output_prevents_submission(self):
        d = demo(cancel_on='delta')
        self.assertEqual(d['submissions'], 0)
        self.assertEqual(d['events'][-1]['kind'], 'cancelled')
        self.assertEqual(d['action_status'], 'not_submitted')

    def test_cancel_on_preview_prevents_submission(self):
        self.assertEqual(demo(cancel_on='card')['submissions'], 0)

    def test_cancel_after_submission_preserves_unknown(self):
        d = demo(cancel_on='action_submitted')
        self.assertEqual(d['submissions'], 1)
        self.assertEqual(d['action_status'], 'unknown')
        self.assertEqual(d['events'][-1]['action_status'], 'unknown')
        self.assertNotIn('result', [x['kind'] for x in d['events']])

    def test_cancel_after_ack_does_not_undo_success(self):
        d = demo(cancel_on='result')
        self.assertEqual(d['action_status'], 'success')
        self.assertEqual(d['events'][-1]['action_status'], 'success')

    def test_only_stopping_view_does_not_stop_backend(self):
        d = demo(cancel_on='delta', view_only=True)
        self.assertEqual(d['submissions'], 1)
        self.assertEqual(d['action_status'], 'success')
        self.assertEqual(d['displayed_text'], 'Looking up ')

    def test_duplicate_and_old_generation_ignored(self):
        v = View('new')
        self.assertFalse(v.apply({'request_id': 'old', 'seq': 10, 'kind': 'delta', 'text': 'old'}))
        event = {'request_id': 'new', 'seq': 1, 'kind': 'delta', 'text': 'ok'}
        self.assertTrue(v.apply(event)); self.assertFalse(v.apply(event))
        self.assertEqual(v.text, 'ok')

    def test_unknown_component_and_action_payload_not_executed(self):
        v = View('a')
        self.assertFalse(v.apply({'request_id': 'a', 'seq': 1, 'kind': 'card', 'component': 'script', 'text': 'x'}))
        self.assertEqual(v.cards, [])
        self.assertTrue(v.apply({'request_id': 'a', 'seq': 2, 'kind': 'card', 'component': 'status', 'text': 'Ready', 'action_status': 'not_submitted', 'action': 'delete_all'}))
        self.assertNotIn('action', v.cards[0])

    def test_sse_has_blank_line_and_json_payload(self):
        frame = sse({'request_id': 'a', 'seq': 1, 'kind': 'delta', 'text': 'hello\nworld'})
        self.assertTrue(frame.endswith('\n\n'))
        self.assertEqual(len(frame.strip().splitlines()), 3)
        self.assertEqual(json.loads(frame.split('data: ', 1)[1])['text'], 'hello\nworld')

    def test_normal_path_submits_once(self):
        d = demo()
        self.assertEqual(d['submissions'], 1)
        self.assertEqual(d['events'][-1]['kind'], 'done')


if __name__ == '__main__':
    unittest.main()
