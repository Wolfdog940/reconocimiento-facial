"""Certificado de prueba para una sola dirección privada. La clave de la CA no sale de memoria."""

import os
import subprocess
import sys
from datetime import UTC, datetime, timedelta
from ipaddress import ip_interface, ip_network
from pathlib import Path

from cryptography import x509
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives import serialization as ser
from cryptography.hazmat.primitives.asymmetric import ec
from cryptography.x509.oid import ExtendedKeyUsageOID, NameOID

ROOT = Path(__file__).resolve().parent


def certificates(directory, ip):
    directory.mkdir(mode=0o700, parents=True, exist_ok=True)
    public = directory / "Iris.cer"
    cert = directory / "server.pem"
    key = directory / "server.key"
    now = datetime.now(UTC)
    if all(p.is_file() for p in (public, cert, key)):
        current = x509.load_pem_x509_certificate(cert.read_bytes())
        if current.not_valid_after_utc > now + timedelta(hours=1):
            return x509.load_der_x509_certificate(public.read_bytes())

    def build(title, private, issuer, ca=False):
        name = x509.Name([x509.NameAttribute(NameOID.COMMON_NAME, title)])
        return (
            x509.CertificateBuilder()
            .subject_name(name)
            .issuer_name(issuer or name)
            .serial_number(x509.random_serial_number())
            .not_valid_before(now - timedelta(minutes=10))
            .not_valid_after(now + timedelta(days=7))
            .public_key(private.public_key())
            .add_extension(
                x509.BasicConstraints(ca=ca, path_length=0 if ca else None),
                critical=True,
            )
            .add_extension(
                x509.SubjectKeyIdentifier.from_public_key(private.public_key()),
                critical=False,
            )
            .add_extension(
                x509.KeyUsage(True, False, False, False, False, ca, ca, False, False),
                critical=True,
            )
        )

    ca = ec.generate_private_key(ec.SECP256R1())
    root = build(f"Iris local {ip}", ca, None, True).sign(ca, hashes.SHA256())
    leaf = ec.generate_private_key(ec.SECP256R1())
    server = (
        build(str(ip), leaf, root.subject)
        .add_extension(
            x509.SubjectAlternativeName([x509.IPAddress(ip)]), critical=False
        )
        .add_extension(
            x509.AuthorityKeyIdentifier.from_issuer_public_key(ca.public_key()),
            critical=False,
        )
        .add_extension(
            x509.ExtendedKeyUsage([ExtendedKeyUsageOID.SERVER_AUTH]), critical=False
        )
        .sign(ca, hashes.SHA256())
    )
    key.write_bytes(
        leaf.private_bytes(
            ser.Encoding.PEM, ser.PrivateFormat.PKCS8, ser.NoEncryption()
        )
    )
    if os.name != "nt":
        key.chmod(0o600)
    cert.write_bytes(server.public_bytes(ser.Encoding.PEM))
    public.write_bytes(root.public_bytes(ser.Encoding.DER))
    return root


if __name__ == "__main__":
    address = ip_interface(sys.argv[1])
    if not any(
        address.network.subnet_of(ip_network(r))
        for r in ("192.168.0.0/16", "10.0.0.0/8", "172.16.0.0/12")
    ):
        raise SystemExit("Indica la dirección IPv4 y el prefijo de la red privada.")
    directory = ROOT / ".local" / str(address.ip)
    root = certificates(directory, address.ip)
    print(
        "Certificado:",
        directory / "Iris.cer",
        "SHA256",
        root.fingerprint(hashes.SHA256()).hex(),
    )
    cmd = [
        "node",
        str(ROOT / "mobile.mjs"),
        str(address.ip),
        str(address.network.network_address),
        str(address.network.prefixlen),
        str(directory),
    ]
    if "--background" in sys.argv:
        with (directory / "mobile.log").open("ab") as log:
            proc = subprocess.Popen(
                cmd,
                cwd=ROOT,
                stdin=subprocess.DEVNULL,
                stdout=log,
                stderr=log,
                creationflags=subprocess.CREATE_NO_WINDOW if os.name == "nt" else 0,
                start_new_session=os.name != "nt",
            )
        print(f"Proceso HTTPS {proc.pid}")
    else:
        subprocess.run(cmd, check=True)
