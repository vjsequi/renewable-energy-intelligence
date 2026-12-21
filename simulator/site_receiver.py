"""Ephemeral HTTPS test boundary for the existing intake. No cloud identity or external listener."""

import ipaddress
import json
import ssl
from contextlib import contextmanager
from datetime import UTC, datetime, timedelta
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path
from tempfile import TemporaryDirectory
from threading import Thread

import jwt
import yaml
from cryptography import x509
from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric import rsa

from services.config.sites import ROOT
from services.intake.accept import Intake
from services.intake.delivery import Publisher
from services.intake.identity import Bindings, token_verifier
from simulator.delivery import TOPIC, FixtureBroker

HOST = "127.0.0.1"
ROUTE = "/v1/submissions"
ISSUER = "urn:rei:isolated-simulation"
SENDERS = yaml.safe_load((ROOT / "ops/identity.yaml").read_text())["generation"]


def local_tls():
    """Generate a per-run loopback certificate. Only its public part reaches senders."""
    key = rsa.generate_private_key(public_exponent=65537, key_size=2048)
    now = datetime.now(UTC)
    subject = x509.Name([x509.NameAttribute(x509.NameOID.COMMON_NAME, HOST)])
    cert = (
        x509.CertificateBuilder()
        .subject_name(subject)
        .issuer_name(subject)
        .serial_number(x509.random_serial_number())
        .public_key(key.public_key())
        .not_valid_before(now - timedelta(minutes=1))
        .not_valid_after(now + timedelta(days=8))
        .add_extension(
            x509.SubjectAlternativeName([x509.IPAddress(ipaddress.ip_address(HOST))]),
            critical=False,
        )
        .sign(key, hashes.SHA256())
        .public_bytes(serialization.Encoding.PEM)
    )
    context = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
    with TemporaryDirectory() as directory:
        chain = Path(directory) / "chain.pem"
        chain.write_bytes(
            cert
            + key.private_bytes(
                serialization.Encoding.PEM,
                serialization.PrivateFormat.PKCS8,
                serialization.NoEncryption(),
            )
        )
        context.load_cert_chain(chain)
    return context, cert.decode("ascii")


class Handler(BaseHTTPRequestHandler):
    def log_message(self, *args):
        pass

    def do_POST(self):
        def reply(status, payload=None):
            data = json.dumps(payload or {}).encode()
            self.send_response(status)
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(data)))
            self.send_header("Cache-Control", "no-store")
            self.end_headers()
            self.wfile.write(data)

        if self.path != ROUTE or self.headers.get_all("Host") != [
            f"{HOST}:{self.server.server_port}"
        ]:
            return reply(404)
        if self.headers.get_all("Content-Type") != ["application/json"]:
            return reply(415)
        sizes = self.headers.get_all("Content-Length", [])
        if (
            "Transfer-Encoding" in self.headers
            or len(sizes) != 1
            or not sizes[0].isascii()
            or not sizes[0].isdigit()
            or len(sizes[0]) > 6
        ):
            return reply(400)
        size = int(sizes[0])
        if size > 256 * 1024:
            return reply(413)
        credentials = self.headers.get_all("Authorization", [])
        if len(credentials) != 1 or not credentials[0].startswith("Bearer "):
            return reply(401)
        body = self.rfile.read(size)
        if len(body) != size:
            return reply(400)
        lab = self.server.lab
        status, response = lab.intake.accept(credentials[0][7:], body)
        if status == 202 and lab.lose_first_ack:
            lab.lose_first_ack = False
            return reply(503)
        reply(status, response)


class LocalServer(HTTPServer):
    request_queue_size = 12

    def get_request(self):
        sock, address = super().get_request()
        sock.settimeout(5)
        return self.context.wrap_socket(sock, server_side=True), address


class Lab:
    def __init__(self, clock, port, cert, lose_first_ack):
        self.port, self.certificate = port, cert
        self.audience = f"https://{HOST}:{port}{ROUTE}"
        self.signer = rsa.generate_private_key(public_exponent=65537, key_size=2048)
        self.bindings = Bindings(
            "test", {name: (site, "generation") for site, name in SENDERS.items()}
        )
        self.audit = []
        self.broker = FixtureBroker(clock)
        self.intake = Intake(
            clock,
            token_verifier(self.signer.public_key(), ISSUER, self.audience, "test"),
            self.bindings,
            Publisher(self.broker, TOPIC),
            self.audit.append,
        )
        self.lose_first_ack = lose_first_ack

    def token(self, site):
        now = datetime.now(UTC)
        return jwt.encode(
            {
                "iss": ISSUER,
                "aud": self.audience,
                "iat": now,
                "sub": SENDERS[site],
                "exp": now + timedelta(seconds=60),
            },
            self.signer,
            algorithm="RS256",
        )


@contextmanager
def receiver(clock, *, lose_first_ack=False):
    with LocalServer((HOST, 0), Handler) as server:
        server.context, cert = local_tls()
        server.lab = Lab(clock, server.server_port, cert, lose_first_ack)
        thread = Thread(target=server.serve_forever, args=(0.05,), daemon=True)
        thread.start()
        try:
            yield server.lab
        finally:
            server.shutdown()
            thread.join()
