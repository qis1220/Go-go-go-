# Read-only Reference Connector

A small local connector for retrieving synthetic reference entries. A deterministic client discovers a tool and reads an entry; a server-side ownership check prevents retrieval of another simulated workspace's content.

## Run

Python 3.9+; standard library only. From this directory:

```sh
python3 client.py
python3 -m unittest -v
```

The demo performs a successful read and an unavailable read. `isError` describes a tool's execution result; protocol errors are returned separately through the JSON-RPC error field. Empty, malformed and extra arguments are rejected by the server.

## Structure and boundaries

`client.py` launches `server.py` over stdio, negotiates the pinned protocol version, sends the initialized notification, discovers the tool, and calls it. The server filters records using its fixed simulated principal; clients cannot select or override that principal through tool arguments. An unavailable record and an unauthorized record return the same response.

This is a narrow **MCP 2025-11-25 legacy stdio subset**, not a full MCP implementation or a claim of current-version compatibility. It implements initialization, ping, one-page tool discovery and one synchronous read-only tool. It does not implement HTTP, authentication, real multi-tenant isolation, pagination, resource subscriptions, cancellation, modern per-request metadata, or writes. A local process owner can change this code; the demo principal is not a security boundary against that owner.

There is no language model, health data, network access, arbitrary file access, command execution tool, or persistent state. The client is synchronous and intended for a trusted local subprocess; its read has no independent deadline. Use a maintained SDK, bounded transports and real identity checks before integrating an external service. Tool annotations are descriptive hints, not authorization.

## References

- [Pinned lifecycle](https://modelcontextprotocol.io/specification/2025-11-25/basic/lifecycle)
- [Pinned stdio transport](https://modelcontextprotocol.io/specification/2025-11-25/basic/transports)
- [Pinned tools](https://modelcontextprotocol.io/specification/2025-11-25/server/tools)
- [Modern versioning and legacy compatibility](https://modelcontextprotocol.io/specification/2026-07-28/basic/versioning)
