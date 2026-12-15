"""Deterministic client: initialize, discover and call a local read-only tool."""
import json
from pathlib import Path
import subprocess
import sys


def request(request_id, method, params=None):
    item = {'jsonrpc': '2.0', 'id': request_id, 'method': method}
    if params is not None:
        item['params'] = params
    return item


def run_demo():
    process = subprocess.Popen([sys.executable, str(Path(__file__).with_name('server.py'))],
                               stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                               text=True, encoding='utf-8')
    try:
        def exchange(message):
            process.stdin.write(json.dumps(message) + '\n')
            process.stdin.flush()
            response = json.loads(process.stdout.readline())
            if response.get('id') != message['id']:
                raise RuntimeError('Unexpected response id')
            return response
        hello = exchange(request(1, 'initialize', {'protocolVersion': '2025-11-25', 'capabilities': {},
                                                 'clientInfo': {'name': 'reference-client', 'version': '0.1.0'}}))
        if hello.get('result', {}).get('protocolVersion') != '2025-11-25':
            raise RuntimeError('Unsupported protocol version')
        process.stdin.write(json.dumps({'jsonrpc': '2.0', 'method': 'notifications/initialized'}) + '\n')
        process.stdin.flush()
        listed = exchange(request(2, 'tools/list'))
        if listed.get('result', {}).get('tools', [{}])[0].get('name') != 'get_record':
            raise RuntimeError('Expected read-only tool is unavailable')
        result = exchange(request(3, 'tools/call', {'name': 'get_record', 'arguments': {'record_id': 'sample-a'}}))
        denied = exchange(request(4, 'tools/call', {'name': 'get_record', 'arguments': {'record_id': 'sample-b'}}))
        return {'protocol_version': hello['result']['protocolVersion'],
                'tool_count': len(listed['result']['tools']),
                'authorized_result': result['result'], 'other_owner_result': denied['result']}
    finally:
        if process.stdin:
            process.stdin.close()
        try:
            process.wait(timeout=3)
        except subprocess.TimeoutExpired:
            process.kill()
            process.wait(timeout=3)
        process.stdout.close()
        process.stderr.close()


if __name__ == '__main__':
    print(json.dumps(run_demo(), indent=2))
