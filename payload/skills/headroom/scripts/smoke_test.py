import json
import socket
import tempfile
from pathlib import Path

def no_network(*args, **kwargs):
    raise AssertionError('network access attempted')
socket.socket.connect = no_network
socket.create_connection = no_network
from headroom import compress

root = Path(tempfile.mkdtemp(prefix="headroom-smoke-"))
rows = [{'id': i, 'status': 'ok', 'service': 'worker', 'message': 'Routine request completed successfully', 'latency_ms': 23} for i in range(500)]
error = {'id': 267, 'status': 'error', 'service': 'worker', 'message': 'FATAL unique incident: database connection refused', 'latency_ms': 9831}
rows[267] = error
payload = json.dumps({'results': rows})
(root / 'fixture.json').write_text(payload, encoding='utf-8')
messages = [
    {'role': 'user', 'content': 'Find the error in the worker results.'},
    {'role': 'assistant', 'content': None, 'tool_calls': [{'id': 'call_test', 'type': 'function', 'function': {'name': 'read_worker_results', 'arguments': '{}'}}]},
    {'role': 'tool', 'tool_call_id': 'call_test', 'content': payload},
]
result = compress(messages, model='gpt-4o')
(root / 'compressed.json').write_text(json.dumps(result.messages, indent=2))
output = '\n'.join(str(m.get('content', '')) for m in result.messages)
assert result.tokens_saved > 0, 'expected positive compression'
assert error['message'] in output, 'error message lost'
assert '9831' in output, 'anomalous error latency lost'
assert '267' in output, 'error id lost'
print(json.dumps({'input_bytes': len(payload.encode()), 'output_content_bytes': len(output.encode()), 'tokens_before': result.tokens_before, 'tokens_after': result.tokens_after, 'tokens_saved': result.tokens_saved, 'compression_ratio': result.compression_ratio, 'error_message_retained': True, 'error_id_retained': True, 'error_latency_retained': True, 'network_guard': 'all socket connect attempts fail'}, indent=2))
