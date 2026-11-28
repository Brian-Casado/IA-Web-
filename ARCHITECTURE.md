# BRIDGE/04 — Architecture

Two endpoints communicate over TCP protected by TLS 1.3. Both sides present certificates issued by a configured CA. The client validates the server certificate against the CA and hostname; the server requires a client certificate chaining to its configured CA.

## Message flow

1. Server creates a random session identifier and sends a READY greeting.
2. Client sends a JSON DATA message containing that identifier, a sequence number and a string payload.
3. Server validates message shape, session binding, sequence and type.
4. Server accepts the expected sequence and increments its in-memory counter.
5. A duplicate or out-of-order sequence is rejected.

## Trust boundaries

TLS protects data in transit and authenticates certificate chains. It does not, by itself, authorize every CA-issued client identity for every application action. Application-level identity authorization remains future work.

The sequence counter is process/session-local. It does not provide durable anti-replay protection across restarts or independent sessions.

## Current topology

Loopback only: `127.0.0.1:18443`. There is no remote discovery, relay, orchestration layer, AI-agent interface, persistence service or deployment infrastructure in this prototype.
