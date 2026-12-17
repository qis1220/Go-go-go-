from pathlib import Path
import tempfile
import time
import unittest
from budget_demo import Limits, simulate
from client import run_demo


class BudgetTests(unittest.TestCase):
    def test_retryable_read_recovers(self):
        x = simulate(['transient', 'success'])
        self.assertEqual((x['stop_reason'], x['steps']), ('success', 2))

    def test_denied_is_not_retried(self):
        x = simulate(['denied', 'success'])
        self.assertEqual((x['stop_reason'], x['steps']), ('denied', 1))

    def test_uncertain_write_is_not_retried(self):
        x = simulate(['transient', 'success'], side_effect=True)
        self.assertEqual((x['stop_reason'], x['steps']), ('unknown', 1))

    def test_unknown_is_not_retried(self):
        self.assertEqual(simulate(['unknown', 'success'])['stop_reason'], 'unknown')

    def test_no_progress_stops_before_success(self):
        x = simulate(['unchanged', 'unchanged', 'success'])
        self.assertEqual((x['stop_reason'], x['steps']), ('no_progress', 2))

    def test_step_limit(self):
        x = simulate(['transient', 'success'], Limits(steps=1))
        self.assertEqual((x['stop_reason'], x['steps']), ('step_budget', 1))

    def test_time_limit(self):
        x = simulate(['transient', 'success'], Limits(milliseconds=20))
        self.assertEqual((x['stop_reason'], x['elapsed_ms']), ('time_budget', 20))

    def test_cost_limit(self):
        x = simulate(['transient', 'success'], Limits(cost_units=2))
        self.assertEqual((x['stop_reason'], x['cost_units']), ('cost_budget', 2))

    def test_retry_limit(self):
        x = simulate(['transient', 'success'], Limits(retries=0))
        self.assertEqual((x['stop_reason'], x['steps']), ('retry_budget', 1))

    def test_invalid_cost_or_limits(self):
        with self.assertRaises(ValueError):
            Limits(cost_units=-1)
        with self.assertRaises(ValueError):
            simulate(['success'], per_call_cost=-2)

    def test_partial_response_obeys_real_deadline(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / 'partial.py'
            path.write_text('import sys,time\nsys.stdout.write("{\\\"partial\\\":")\nsys.stdout.flush()\ntime.sleep(20)\n')
            started = time.monotonic()
            with self.assertRaises(TimeoutError):
                run_demo(total_timeout=0.1, server_path=path)
            self.assertLess(time.monotonic() - started, 2)

    def test_invalid_client_deadline(self):
        for timeout in (0, -1, float('inf'), float('nan'), True):
            with self.assertRaises(ValueError):
                run_demo(total_timeout=timeout)


if __name__ == '__main__':
    unittest.main()
