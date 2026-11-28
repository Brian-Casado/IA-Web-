#!/usr/bin/env python3
"""BRIDGE/04: minimal TLS 1.3 mutual-authentication transport prototype."""
import json
import socket
import ssl
import sys
import uuid

HOST = "127.0.0.1"
PORT = 18443
CERT_DIR = "certs"
MAX_LINE_BYTES = 64 * 1024


def tls_server():
    ctx = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
    ctx.minimum_version = ssl.TLSVersion.TLSv1_3
    ctx.maximum_version = ssl.TLSVersion.TLSv1_3
    ctx.load_cert_chain(f"{CERT_DIR}/b.crt", f"{CERT_DIR}/b.key")
    ctx.load_verify_locations(f"{CERT_DIR}/ca.crt")
    ctx.verify_mode = ssl.CERT_REQUIRED
    with socket.socket() as listener:
        listener.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        listener.bind((HOST, PORT))
        listener.listen(1)
        print("B: listening", flush=True)
        raw, _address = listener.accept()
        with ctx.wrap_socket(raw, server_side=True) as conn:
            print("B: authenticated TLS peer", flush=True)
            print("B: cipher =", conn.cipher(), flush=True)
            stream = conn.makefile("rwb")
            session_id = uuid.uuid4().hex
            stream.write((json.dumps({"type": "READY", "session_id": session_id}) + "\n").encode())
            stream.flush()
            expected_sequence = 0
            while True:
                line = stream.readline(MAX_LINE_BYTES + 1)
                if not line:
                    break
                if len(line) > MAX_LINE_BYTES or not line.endswith(b"\n"):
                    response = {"status": "REJECTED", "reason": "MESSAGE_TOO_LARGE_OR_UNTERMINATED"}
                else:
                    try:
                        msg = json.loads(line)
                        if not isinstance(msg, dict):
                            raise ValueError("INVALID_MESSAGE")
                        if msg["session_id"] != session_id:
                            raise ValueError("SESSION_MISMATCH")
                        if type(msg["sequence"]) is not int or msg["sequence"] != expected_sequence:
                            raise ValueError("REPLAY_OR_SEQUENCE_ERROR")
                        if msg["type"] != "DATA":
                            raise ValueError("INVALID_MESSAGE_TYPE")
                        payload = msg["payload"]
                        if not isinstance(payload, str):
                            raise ValueError("INVALID_PAYLOAD")
                        expected_sequence += 1
                        print("B: DECRYPTED PAYLOAD:", payload, flush=True)
                        response = {"status": "ACCEPTED", "sequence": msg["sequence"]}
                    except (ValueError, KeyError, TypeError, json.JSONDecodeError) as exc:
                        response = {"status": "REJECTED", "reason": str(exc)}
                stream.write((json.dumps(response) + "\n").encode())
                stream.flush()


def tls_client():
    ctx = ssl.create_default_context(ssl.Purpose.SERVER_AUTH, cafile=f"{CERT_DIR}/ca.crt")
    ctx.minimum_version = ssl.TLSVersion.TLSv1_3
    ctx.maximum_version = ssl.TLSVersion.TLSv1_3
    ctx.load_cert_chain(f"{CERT_DIR}/a.crt", f"{CERT_DIR}/a.key")
    with socket.create_connection((HOST, PORT), timeout=5) as raw:
        with ctx.wrap_socket(raw, server_hostname="localhost") as conn:
            print("A: authenticated TLS peer", flush=True)
            print("A: cipher =", conn.cipher(), flush=True)
            stream = conn.makefile("rwb")
            ready = json.loads(stream.readline(MAX_LINE_BYTES + 1))
            if ready.get("type") != "READY" or not isinstance(ready.get("session_id"), str):
                raise RuntimeError("INVALID_SERVER_GREETING")
            session_id = ready["session_id"]
            message = {"type": "DATA", "session_id": session_id, "sequence": 0,
                       "payload": "BRIDGE_TEST_001"}
            encoded = (json.dumps(message) + "\n").encode()
            stream.write(encoded)
            stream.flush()
            print("A: FIRST ACK:", json.loads(stream.readline(MAX_LINE_BYTES + 1)), flush=True)
            stream.write(encoded)
            stream.flush()
            print("A: REPLAY RESULT:", json.loads(stream.readline(MAX_LINE_BYTES + 1)), flush=True)


if __name__ == "__main__":
    if len(sys.argv) != 2:
        raise SystemExit("Usage: python bridge.py server|client")
    endpoint = {"server": tls_server, "client": tls_client}.get(sys.argv[1])
    if endpoint is None:
        raise SystemExit("Unknown endpoint")
    endpoint()
