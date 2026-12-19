"""Twenty deterministic development fixtures; not a production quality estimate."""
import argparse
import importlib.util
import json
from pathlib import Path
import sys


def load(path):
    spec = importlib.util.spec_from_file_location('trace_subject', path)
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module


def evaluate(module):
    records = []
    def save(group, passed, evidence):
        n = len(records) + 1
        records.append(dict(trace_id=f'fixture-{n:02}', message_id=f'message-{n:02}',
                            request_id=f'request-{n:02}', attempt=1, category=group,
                            passed=passed, evidence=evidence))
    for n in range(5):
        job = module.Job(f'replay-{n}')
        events = list(job.run())
        rejected = False
        try:
            events += list(job.run())
        except RuntimeError:
            rejected = True
        save('repeated_run', rejected and job.submissions == 1,
             dict(submissions=job.submissions, replay_rejected=rejected, events=events))
    for n, terminal in enumerate(['done', 'cancelled', 'done', 'cancelled', 'done']):
        view = module.View(f'terminal-{n}')
        events = [dict(request_id=view.request_id, seq=1, kind=terminal),
                  dict(request_id=view.request_id, seq=2+n, kind='delta', text='late')]
        accepted = [view.apply(event) for event in events]
        save('post_terminal', accepted == [True, False] and view.text == '',
             dict(events=events, accepted=accepted, text=view.text))
    for value in [None, '', '  ', 0, False]:
        rejected = []
        for constructor in [module.Job, module.View]:
            try:
                constructor(value)
                rejected.append(False)
            except ValueError:
                rejected.append(True)
        save('invalid_identity', all(rejected), dict(input=value, rejected=rejected))
    result = module.demo()
    save('control', result['submissions'] == 1 and result['action_status'] == 'success', result)
    result = module.demo(cancel_on='delta')
    save('control', result['submissions'] == 0, result)
    result = module.demo(cancel_on='action_submitted')
    save('control', result['submissions'] == 1 and result['action_status'] == 'unknown', result)
    view = module.View('current')
    event = dict(request_id='old', seq=1, kind='delta', text='old')
    save('control', not view.apply(event), dict(event=event, displayed=view.text))
    view = module.View('duplicate')
    event = dict(request_id='duplicate', seq=1, kind='delta', text='one')
    accepted = [view.apply(event), view.apply(event)]
    save('control', accepted == [True, False] and view.text == 'one', dict(event=event, accepted=accepted))
    return records


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--module-file', default=str(Path(__file__).with_name('stream_cancel.py')))
    parser.add_argument('--version', required=True)
    args = parser.parse_args()
    records = evaluate(load(args.module_file))
    print(json.dumps(dict(version=args.version, scope='synthetic development fixtures',
                         passed=sum(r['passed'] for r in records), total=len(records),
                         records=records), indent=2))
