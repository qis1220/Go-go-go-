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

There is no language model, health data, network access, arbitrary file access, command execution tool, or persistent state. The synchronous client shares a response-wait deadline across requests, rejects oversized response lines, and terminates the local server on exit. This bounds waiting for a silent or partial-line server; it is not a general deadline guarantee for process launch, blocked writes, OS cleanup, or external services. Use a maintained SDK, bounded transports and real identity checks before integrating an external service. Tool annotations are descriptive hints, not authorization.

## References

- [Pinned lifecycle](https://modelcontextprotocol.io/specification/2025-11-25/basic/lifecycle)
- [Pinned stdio transport](https://modelcontextprotocol.io/specification/2025-11-25/basic/transports)
- [Pinned tools](https://modelcontextprotocol.io/specification/2025-11-25/server/tools)
- [Modern versioning and legacy compatibility](https://modelcontextprotocol.io/specification/2026-07-28/basic/versioning)


## Bounded failure handling

```sh
python3 budget_demo.py
```

The deterministic simulation demonstrates step, simulated elapsed-time, synthetic integer cost-unit, retry and repeated-result limits. It retries only a transient read failure; permission denial or uncertain writes stop. There are no real bills, model decisions, backoff sleeps or external side effects. Time and cost are fixed known inputs in this simulation, not measurements of live services. The budget simulation is separate from the MCP client; it is not a production billing or distributed execution controller.

A regression fixture writes a partial response without a newline and waits. The former blocking read exceeded an external deadline; the client now raises `TimeoutError` on its shared response deadline and terminates its server subprocess. The tests also retain authorized and denied read cases.
