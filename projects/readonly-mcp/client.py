"""Deterministic client: initialize, discover and call a local read-only tool."""
import json
import math
import os
import selectors
import time
from pathlib import Path
import subprocess
import sys


def request(request_id, method, params=None):
    item = {'jsonrpc': '2.0', 'id': request_id, 'method': method}
    if params is not None:
        item['params'] = params
    return item


def read_line(stream, deadline, max_bytes=65536):
    """Read one bounded wire message without waiting forever for a newline."""
    data = bytearray()
    with selectors.DefaultSelector() as selector:
        selector.register(stream, selectors.EVENT_READ)
        while True:
            remaining = deadline - time.monotonic()
            if remaining <= 0 or not selector.select(remaining):
                raise TimeoutError('Total response deadline exceeded')
            chunk = os.read(stream.fileno(), 1)
            if not chunk:
                raise RuntimeError('Server closed before a complete response')
            if chunk == b'\n':
                return bytes(data).decode('utf-8')
            data.extend(chunk)
            if len(data) > max_bytes:
                raise RuntimeError('Response exceeds local message limit')


def run_demo(total_timeout=3.0, server_path=None):
    if isinstance(total_timeout, bool) or not isinstance(total_timeout, (int, float)) or not math.isfinite(total_timeout) or total_timeout <= 0:
        raise ValueError('total_timeout must be finite and positive')
    deadline = time.monotonic() + total_timeout
    process = subprocess.Popen([sys.executable, str(server_path or Path(__file__).with_name('server.py'))],
                               stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL)
    try:
        def send(message):
            if time.monotonic() >= deadline:
                raise TimeoutError('Total response deadline exceeded')
            process.stdin.write((json.dumps(message) + '\n').encode('utf-8'))
            process.stdin.flush()
        def exchange(message):
            send(message)
            response = json.loads(read_line(process.stdout, deadline))
            if response.get('id') != message['id']:
                raise RuntimeError('Unexpected response id')
            return response
        hello = exchange(request(1, 'initialize', {'protocolVersion': '2025-11-25', 'capabilities': {},
                                                 'clientInfo': {'name': 'reference-client', 'version': '0.1.0'}}))
        if hello.get('result', {}).get('protocolVersion') != '2025-11-25':
            raise RuntimeError('Unsupported protocol version')
        send({'jsonrpc': '2.0', 'method': 'notifications/initialized'})
        listed = exchange(request(2, 'tools/list'))
        if listed.get('result', {}).get('tools', [{}])[0].get('name') != 'get_record':
            raise RuntimeError('Expected read-only tool is unavailable')
        result = exchange(request(3, 'tools/call', {'name': 'get_record', 'arguments': {'record_id': 'sample-a'}}))
        denied = exchange(request(4, 'tools/call', {'name': 'get_record', 'arguments': {'record_id': 'sample-b'}}))
        return {'protocol_version': hello['result']['protocolVersion'],
                'tool_count': len(listed['result']['tools']),
                'authorized_result': result['result'], 'other_owner_result': denied['result']}
    finally:
        if process.poll() is None:
            process.kill()
        process.wait(timeout=3)
        process.stdin.close()
        process.stdout.close()


if __name__ == '__main__':
    print(json.dumps(run_demo(), indent=2))
