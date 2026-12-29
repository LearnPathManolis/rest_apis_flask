# makes a self-signed certificate for myapi.test, so nginx can use https on my
# computer. the files go in certs/, and git ignores that folder
import datetime
from pathlib import Path

from cryptography import x509
from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric import ec
from cryptography.x509.oid import NameOID

CERTS = Path(__file__).resolve().parents[1] / "certs"

key = ec.generate_private_key(ec.SECP256R1())
name = x509.Name([x509.NameAttribute(NameOID.COMMON_NAME, "myapi.test")])
now = datetime.datetime.now(datetime.timezone.utc)

cert = (
    x509.CertificateBuilder()
    .subject_name(name)
    .issuer_name(name)      # the same name = self-signed
    .public_key(key.public_key())
    .serial_number(x509.random_serial_number())
    .not_valid_before(now)
    .not_valid_after(now + datetime.timedelta(days=30))
    .add_extension(
        x509.SubjectAlternativeName([x509.DNSName("myapi.test"), x509.DNSName("localhost")]),
        critical=False,
    )
    .sign(key, hashes.SHA256())
)

CERTS.mkdir(exist_ok=True)
(CERTS / "cert.pem").write_bytes(cert.public_bytes(serialization.Encoding.PEM))
(CERTS / "key.pem").write_bytes(key.private_bytes(
    serialization.Encoding.PEM,
    serialization.PrivateFormat.TraditionalOpenSSL,
    serialization.NoEncryption(),
))

print("certificate:                ", CERTS / "cert.pem")
print("private key, keep it secret:", CERTS / "key.pem")
