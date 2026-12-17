"""Deterministic read-only retry simulation; costs are synthetic integer units."""
from dataclasses import dataclass
import json


@dataclass(frozen=True)
class Limits:
    steps: int = 4
    milliseconds: int = 100
    cost_units: int = 8
    retries: int = 1
    repeated_results: int = 2

    def __post_init__(self):
        for name, value in self.__dict__.items():
            if isinstance(value, bool) or not isinstance(value, int) or value < 0:
                raise ValueError('Limits must be nonnegative integers')
        if not self.steps or not self.milliseconds or not self.repeated_results:
            raise ValueError('Step, time and repetition limits must be positive')


def simulate(outcomes, limits=Limits(), per_call_ms=20, per_call_cost=2, side_effect=False):
    """Single identical operation, scripted responses, known fixed resource costs.

    No real tool, wall-clock wait, model, money or network is used. Only transient
    read errors are retryable. An uncertain write ends immediately as unknown.
    """
    for value in (per_call_ms, per_call_cost):
        if isinstance(value, bool) or not isinstance(value, int) or value < 0:
            raise ValueError('Simulated costs must be nonnegative integers')
    if not per_call_ms:
        raise ValueError('Simulated elapsed time must be positive')
    known = {'success', 'transient', 'denied', 'unchanged', 'unknown'}
    steps = elapsed = cost = retries = repeated = 0
    history = []
    def result(reason):
        return {'stop_reason': reason, 'steps': steps, 'elapsed_ms': elapsed,
                'cost_units': cost, 'history': history}
    for outcome in outcomes:
        if outcome not in known:
            raise ValueError('Unknown scripted outcome')
        if steps >= limits.steps:
            return result('step_budget')
        if elapsed + per_call_ms > limits.milliseconds:
            return result('time_budget')
        if cost + per_call_cost > limits.cost_units:
            return result('cost_budget')
        steps += 1
        elapsed += per_call_ms
        cost += per_call_cost
        history.append({'attempt': steps, 'outcome': outcome, 'elapsed_ms': elapsed, 'cost_units': cost})
        if outcome == 'success':
            return result('success')
        if outcome == 'denied':
            return result('denied')
        if outcome == 'unknown' or side_effect:
            return result('unknown')
        if outcome == 'transient':
            if retries >= limits.retries:
                return result('retry_budget')
            retries += 1
        if outcome == 'unchanged':
            repeated += 1
            if repeated >= limits.repeated_results:
                return result('no_progress')
        # Identical transient responses do not reset the accumulated no-progress count.
    return result('script_exhausted')


if __name__ == '__main__':
    print(json.dumps({
        'recovered_read': simulate(['transient', 'success']),
        'permission_denied': simulate(['denied', 'success']),
        'repeated_result': simulate(['unchanged'] * 6),
        'cost_limit': simulate(['transient', 'success'], Limits(cost_units=2)),
        'uncertain_write': simulate(['transient', 'success'], side_effect=True),
    }, indent=2))
