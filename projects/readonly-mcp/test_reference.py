import json
from pathlib import Path
import subprocess
import sys
import unittest
from server import Server, get_record
from client import request


class ReferenceTests(unittest.TestCase):
    def ready(self):
        s = Server()
        s.dispatch(request(1, 'initialize', {'protocolVersion': '2025-11-25', 'capabilities': {},
                                           'clientInfo': {'name': 'test', 'version': '1'}}))
        self.assertIsNone(s.dispatch({'jsonrpc': '2.0', 'method': 'notifications/initialized'}))
        return s

    def test_initialization_required(self):
        s = Server()
        self.assertIn('error', s.dispatch(request(1, 'tools/list')))

    def test_initialized_notification_is_required(self):
        s = Server()
        s.dispatch(request(1, 'initialize', {'protocolVersion': '2025-11-25', 'capabilities': {},
                                           'clientInfo': {'name': 'test', 'version': '1'}}))
        self.assertIn('error', s.dispatch(request(2, 'tools/list')))

    def test_discovery(self):
        tools = self.ready().dispatch(request(2, 'tools/list'))['result']['tools']
        self.assertEqual([t['name'] for t in tools], ['get_record'])
        self.assertNotIn('owner', tools[0]['inputSchema']['properties'])

    def test_owner_boundary_does_not_disclose_existence(self):
        self.assertEqual(get_record({'record_id': 'sample-b'}), get_record({'record_id': 'absent'}))
        self.assertTrue(get_record({'record_id': 'sample-b'})['isError'])

    def test_arguments_cannot_override_principal(self):
        for args in ({'record_id': 'sample-b', 'owner': 'demo-b'}, {'record_id': 2}, {}, {'record_id': ''}):
            self.assertTrue(get_record(args)['isError'])

    def test_unknown_tool_is_protocol_error(self):
        response = self.ready().dispatch(request(3, 'tools/call', {'name': 'delete_record'}))
        self.assertEqual(response['error']['code'], -32602)

    def test_read_exposes_only_public_fields(self):
        content = json.loads(get_record({'record_id': 'sample-a'})['content'][0]['text'])
        self.assertEqual(set(content), {'title', 'summary'})

    def test_transport_recovers_from_bad_json(self):
        p = subprocess.run([sys.executable, str(Path(__file__).with_name('server.py'))],
                           input='bad json\n'+json.dumps(request(8, 'ping'))+'\n',
                           text=True, capture_output=True, timeout=5, check=True)
        replies = [json.loads(x) for x in p.stdout.splitlines()]
        self.assertEqual(replies[0]['error']['code'], -32700)
        self.assertEqual(replies[1], {'jsonrpc': '2.0', 'id': 8, 'result': {}})

    def test_end_to_end_client(self):
        p = subprocess.run([sys.executable, str(Path(__file__).with_name('client.py'))],
                           text=True, capture_output=True, timeout=5, check=True)
        result = json.loads(p.stdout)
        self.assertEqual(result['protocol_version'], '2025-11-25')
        self.assertFalse(result['authorized_result']['isError'])
        self.assertTrue(result['other_owner_result']['isError'])


if __name__ == '__main__':
    unittest.main()
