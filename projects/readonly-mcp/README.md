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

## Streaming cancellation simulation

```sh
python3 stream_cancel.py
```

This local generator emits JSON payloads in SSE frame syntax. It is not an HTTP SSE endpoint, an EventSource client, or a complete SSE parser. `request_id` separates generations; sequence numbers suppress duplicate/older events within one generation. The view reducer only accepts a status card and copies a fixed set of display fields. It has no action execution endpoint.

Cancellation is cooperative and checked between yielded events, including immediately before a simulated action submission. Stopping only the view leaves the generator running: the test demonstrates this counterexample. Cancelling before submission prevents the synthetic action counter from increasing; cancelling after submission preserves `unknown`, and cancelling after an acknowledged result preserves `success`. No cancellation is described as rolling back an external action.

All actions, acknowledgements and view updates here are deterministic in-memory simulations. There is no real model stream, browser, HTTP disconnect/reconnect, server cancellation route, device, external write, durable idempotency, atomic concurrent commit guard, or repeated-click endpoint. Real integration must propagate cancellation and validate identity and current task state at the execution boundary; hiding streamed text alone is insufficient.

Reference: [WHATWG server-sent events](https://html.spec.whatwg.org/multipage/server-sent-events.html).

### Trace regression fixtures

The streaming simulator rejects a repeated run on the same job, ignores events after
`done`/`cancelled`, and requires a nonempty string request identifier. These are
in-process lifecycle guards, not authentication or durable idempotency.

Run `python3 trace_regression.py --version local` from this directory. The
`evaluations/trace-before.json` and `trace-after.json` snapshots contain the same
20 synthetic development fixtures (three failure groups plus five controls).
The baseline is commit `da42ecf`; it passes 5/20, while the repaired version passes
20/20. Repeated variants diagnose these particular bugs; they do not estimate
production failure rates. This serial simulation does not test thread safety,
process restarts, real HTTP streams, a model, or external tool effects.
