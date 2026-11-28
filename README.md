# ΔH∇ — Systems Research

Experimental engineering work focused on secure transport, protocol design and reproducible verification.

> **Status:** experimental prototype. Not production-ready and not evidence of a deployed autonomous-agent network.

## Current experiment: BRIDGE/04

A Python socket prototype using TLS 1.3 with mutual certificate authentication. The application protocol adds a random session identifier, monotonically increasing sequence numbers and duplicate/out-of-order rejection within a session.

## Repository map

- `index.html` — project landing page
- `bridge/bridge.py` — BRIDGE/04 reference implementation
- `docs/ARCHITECTURE.md` — system model and data flow
- `docs/SECURITY.md` — threat model, boundaries and hardening plan
- `docs/EXECUTION-REPORT.md` — evidence and known limitations

## Run locally

Requires Python 3.11+ and test certificates in a local `certs/` directory. Do not commit private keys.

Terminal A: `python bridge/bridge.py server`

Terminal B: `python bridge/bridge.py client`

Expected files: `certs/ca.crt`, `certs/a.crt`, `certs/a.key`, `certs/b.crt`, `certs/b.key`. Certificate SANs must match the client hostname validation configuration (`localhost`).

## Evidence policy

A test is reported as passed only when an executable test and its result are available. Design intent, code inspection and successful local smoke tests are not interchangeable.

## Security

Never commit private keys, production certificates, tokens, passwords or real user data.
