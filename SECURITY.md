# Security Notes

## Classification

Experimental prototype. Do not expose to untrusted networks or use for sensitive workloads.

## Implemented controls

- TLS version constrained to 1.3.
- Server requires a client certificate signed by the configured CA.
- Client validates the server certificate chain and hostname.
- Session identifier binds application messages to the current connection.
- Sequence checking rejects duplicates and out-of-order messages within that session.
- Message line size is bounded in the reference implementation.

## Important limitations

- The server trusts any client certificate accepted by the configured CA; explicit client identity pinning/authorization is not implemented.
- Replay state is in memory and resets with a new session or process.
- No rate limiting, connection concurrency model, durable audit log or operational monitoring.
- No independent penetration test or remote interoperability evidence.
- Certificate issuance, revocation and private-key lifecycle are outside this prototype.

## Hardening roadmap

1. Define an explicit client identity allowlist based on verified certificate attributes or public-key fingerprints.
2. Add bounded connection/read timeouts and a deliberate concurrency model.
3. Design durable replay/idempotency state with atomic updates and expiry.
4. Add structured, privacy-conscious audit events.
5. Add negative tests for untrusted certificates, wrong hostname, malformed messages, oversized input and replay.
6. Review certificate rotation, revocation and secret handling.
7. Conduct independent security review before any production claim.

## Key handling

Private keys belong only in a local ignored `certs/` directory or a dedicated secret manager. Never commit `*.key`, private-key PEM files, access tokens or production credentials.
