"""Small, pinned MCP 2025-11-25 stdio subset over synthetic records."""
import json
import sys

VERSION = '2025-11-25'
# Ownership is simulated by a server-side principal, never a tool argument.
PRINCIPAL = 'demo-a'
RECORDS = {
    'sample-a': {'owner': 'demo-a', 'title': 'Reference entry', 'summary': 'Synthetic public example.'},
    'sample-b': {'owner': 'demo-b', 'title': 'Other workspace', 'summary': 'Not visible to demo-a.'},
}
TOOL = {
    'name': 'get_record',
    'description': 'Read one synthetic reference record visible to the server principal. Never modifies data.',
    'inputSchema': {'type': 'object', 'properties': {'record_id': {'type': 'string', 'minLength': 1, 'maxLength': 64}},
                    'required': ['record_id'], 'additionalProperties': False},
    'annotations': {'readOnlyHint': True, 'destructiveHint': False, 'openWorldHint': False},
}


def get_record(arguments):
    if (not isinstance(arguments, dict) or set(arguments) != {'record_id'}
            or not isinstance(arguments.get('record_id'), str)
            or not 1 <= len(arguments['record_id']) <= 64):
        return {'content': [{'type': 'text', 'text': 'Invalid arguments: supply only a nonempty record_id (max 64 characters).'}], 'isError': True}
    record = RECORDS.get(arguments['record_id'])
    if not record or record['owner'] != PRINCIPAL:
        return {'content': [{'type': 'text', 'text': 'Record is unavailable.'}], 'isError': True}
    visible = {k: record[k] for k in ('title', 'summary')}
    return {'content': [{'type': 'text', 'text': json.dumps(visible, sort_keys=True)}], 'isError': False}


class Server:
    def __init__(self):
        self.phase = 'new'

    def dispatch(self, message):
        def error(code, detail, request_id=None):
            return {'jsonrpc': '2.0', 'id': request_id, 'error': {'code': code, 'message': detail}}
        if (not isinstance(message, dict) or message.get('jsonrpc') != '2.0'
                or not isinstance(message.get('method'), str)):
            return error(-32600, 'Invalid request')
        request_id = message.get('id')
        if 'id' in message and (isinstance(request_id, bool) or not isinstance(request_id, (str, int))):
            return error(-32600, 'Invalid request id')
        method = message['method']
        if 'id' not in message:
            if method == 'notifications/initialized' and self.phase == 'negotiated':
                self.phase = 'ready'
            return None
        params = message.get('params', {})
        if not isinstance(params, dict):
            return error(-32602, 'Invalid params', request_id)
        result = None
        if method == 'ping':
            result = {}
        elif method == 'initialize':
            if self.phase != 'new':
                return error(-32600, 'Already initialized', request_id)
            if (not isinstance(params.get('protocolVersion'), str)
                    or not isinstance(params.get('capabilities'), dict)
                    or not isinstance(params.get('clientInfo'), dict)
                    or not isinstance(params['clientInfo'].get('name'), str)
                    or not isinstance(params['clientInfo'].get('version'), str)):
                return error(-32602, 'Invalid initialization', request_id)
            result = {'protocolVersion': VERSION, 'capabilities': {'tools': {}},
                      'serverInfo': {'name': 'synthetic-reference', 'version': '0.1.0'}}
            self.phase = 'negotiated'
        elif self.phase != 'ready':
            return error(-32000, 'Initialization is required', request_id)
        elif method == 'tools/list':
            result = {'tools': [TOOL]}
        elif method == 'tools/call':
            if params.get('name') != TOOL['name']:
                return error(-32602, 'Unknown tool', request_id)
            result = get_record(params.get('arguments', {}))
        else:
            return error(-32601, 'Method not found', request_id)
        return {'jsonrpc': '2.0', 'id': request_id, 'result': result}


def main():
    server = Server()
    for line in sys.stdin:
        if not line.strip():
            continue
        try:
            message = json.loads(line)
        except (ValueError, UnicodeError):
            response = {'jsonrpc': '2.0', 'id': None, 'error': {'code': -32700, 'message': 'Parse error'}}
        else:
            response = server.dispatch(message)
        if response is not None:
            print(json.dumps(response, ensure_ascii=True), flush=True)


if __name__ == '__main__':
    main()
