# makes the two keys for the signed webhook. the private key signs, the public
# key only checks. the private one is in .gitignore and must never go to git
import sys
from pathlib import Path

from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey

KEYS = Path(__file__).resolve().parents[1] / "backend" / "keys"
PRIVATE = KEYS / "sender_private.pem"
PUBLIC = KEYS / "sender_public.pem"

# never write over a key, the old one would be lost
for path in (PRIVATE, PUBLIC):
    if path.exists():
        sys.exit(f"{path.name} already exists, I didn't change anything")

private_key = Ed25519PrivateKey.generate()
KEYS.mkdir(parents=True, exist_ok=True)

PRIVATE.write_bytes(private_key.private_bytes(
    serialization.Encoding.PEM,
    serialization.PrivateFormat.PKCS8,
    serialization.NoEncryption(),
))
PUBLIC.write_bytes(private_key.public_key().public_bytes(
    serialization.Encoding.PEM,
    serialization.PublicFormat.SubjectPublicKeyInfo,
))

print("private key, keep it secret:", PRIVATE)
print("public key, can go to git:  ", PUBLIC)
