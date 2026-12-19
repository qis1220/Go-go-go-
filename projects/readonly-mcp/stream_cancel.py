"""SSE-formatted local event simulation with cooperative cancellation.

No HTTP endpoint, model stream, browser, persistent state or external side effect.
"""
from dataclasses import dataclass
import json


def validate_request_id(value):
    if not isinstance(value, str) or not value.strip():
        raise ValueError('request_id must be a nonempty string')


def sse(event):
    """Format one JSON event; each frame terminates with a blank line."""
    return 'id: {}\nevent: {}\ndata: {}\n\n'.format(
        event['seq'], event['kind'], json.dumps(event, ensure_ascii=True, separators=(',', ':')))


@dataclass
class Job:
    request_id: str
    cancelled: bool = False
    action_status: str = 'not_submitted'
    submissions: int = 0
    seq: int = 0

    def __post_init__(self):
        validate_request_id(self.request_id)
        self._started = False

    def cancel(self):
        self.cancelled = True

    def event(self, kind, **data):
        self.seq += 1
        return {'request_id': self.request_id, 'seq': self.seq, 'kind': kind, **data}

    def stopped(self):
        return self.event('cancelled', action_status=self.action_status)

    def run(self):
        if self._started:
            raise RuntimeError('job already started')
        self._started = True
        # Checks happen after each yield when the consumer resumes this generator.
        for text in ('Looking up ', 'the reference.'):
            if self.cancelled:
                yield self.stopped()
                return
            yield self.event('delta', text=text)
        if self.cancelled:
            yield self.stopped()
            return
        yield self.event('card', component='status', text='Ready to submit', action_status='not_submitted')
        if self.cancelled:
            yield self.stopped()
            return
        # Only a synthetic counter changes here, not a real tool or write.
        self.submissions += 1
        self.action_status = 'unknown'
        yield self.event('action_submitted', action_status=self.action_status)
        if self.cancelled:
            yield self.stopped()
            return
        self.action_status = 'success'
        yield self.event('result', action_status=self.action_status)
        if self.cancelled:
            yield self.stopped()
            return
        yield self.event('done', action_status=self.action_status)


class View:
    """Minimal view reducer: generation filtering, duplicate suppression, allowlist."""
    def __init__(self, request_id):
        validate_request_id(request_id)
        self.terminal = False
        self.request_id = request_id
        self.last_seq = 0
        self.cancelled = False
        self.text = ''
        self.cards = []

    def cancel(self):
        self.cancelled = True

    def apply(self, event):
        if not isinstance(event, dict) or self.cancelled or self.terminal or event.get('request_id') != self.request_id:
            return False
        seq = event.get('seq')
        if isinstance(seq, bool) or not isinstance(seq, int) or seq <= self.last_seq:
            return False
        kind = event.get('kind')
        if kind == 'delta':
            if not isinstance(event.get('text'), str):
                return False
            self.text += event['text']
        elif kind == 'card':
            if (event.get('component') != 'status' or not isinstance(event.get('text'), str)
                    or event.get('action_status') not in {'not_submitted', 'unknown', 'success'}):
                return False
            self.cards.append({'component': 'status', 'text': event['text'], 'action_status': event['action_status']})
        elif kind not in {'action_submitted', 'result', 'done', 'cancelled'}:
            return False
        if kind in {'done', 'cancelled'}:
            self.terminal = True
        self.last_seq = seq
        return True


def demo(cancel_on=None, view_only=False):
    job = Job('demo-request')
    view = View(job.request_id)
    events = []
    for event in job.run():
        events.append(event)
        view.apply(event)
        if event['kind'] == cancel_on:
            view.cancel()
            if not view_only:
                job.cancel()
    return {'events': events, 'submissions': job.submissions, 'action_status': job.action_status,
            'displayed_text': view.text}


if __name__ == '__main__':
    for event in demo(cancel_on='delta')['events']:
        print(sse(event), end='')
