# envelope encryption by hand, the way a KMS works.
# every message has its own small key (DEK), and one master key (KEK) locks
# the small keys. the KEK here is only for practice
import base64
import os
import sys

from cryptography.exceptions import InvalidTag
from cryptography.hazmat.primitives.ciphers.aead import AESGCM

if not os.environ.get("KEK"):
    sys.exit("KEK is not set, check the readme")
KEK = base64.b64decode(os.environ["KEK"])  # in real life: stays inside the KMS


# lock a message with a new DEK, then lock the DEK with the KEK
def seal(plaintext: bytes, aad: bytes, kek: bytes = KEK) -> dict:
    dek = AESGCM.generate_key(bit_length=256)
    n1, n2 = os.urandom(12), os.urandom(12)
    return {
        "wrapped_dek": n1 + AESGCM(kek).encrypt(n1, dek, b"dek"),
        "ciphertext": n2 + AESGCM(dek).encrypt(n2, plaintext, aad),
    }


# open the DEK with the KEK, then open the message with the DEK
def open_(box: dict, aad: bytes, kek: bytes = KEK) -> bytes:
    w = box["wrapped_dek"]
    dek = AESGCM(kek).decrypt(w[:12], w[12:], b"dek")
    c = box["ciphertext"]
    return AESGCM(dek).decrypt(c[:12], c[12:], aad)


# change the master key: only the small key is locked again, not the message
def rewrap(box: dict, old_kek: bytes, new_kek: bytes) -> dict:
    w = box["wrapped_dek"]
    dek = AESGCM(old_kek).decrypt(w[:12], w[12:], b"dek")
    nonce = os.urandom(12)
    return {
        "wrapped_dek": nonce + AESGCM(new_kek).encrypt(nonce, dek, b"dek"),
        "ciphertext": box["ciphertext"],
    }


messages = [b"message one", b"message two", b"message three"]
labels = [b"row:1", b"row:2", b"row:3"]
boxes = [seal(message, label) for message, label in zip(messages, labels)]
print("open with the old KEK: ", [open_(box, label).decode() for box, label in zip(boxes, labels)])

new_kek = AESGCM.generate_key(bit_length=256)
new_boxes = [rewrap(box, KEK, new_kek) for box in boxes]

print("ciphertext is the same:", all(a["ciphertext"] == b["ciphertext"] for a, b in zip(boxes, new_boxes)))
print("wrapped DEK changed:   ", all(a["wrapped_dek"] != b["wrapped_dek"] for a, b in zip(boxes, new_boxes)))
print("open with the new KEK: ", [open_(box, label, new_kek).decode() for box, label in zip(new_boxes, labels)])

try:
    open_(new_boxes[0], labels[0], KEK)
    print("old KEK on a new box:   it opened")
except InvalidTag:
    print("old KEK on a new box:   InvalidTag, it didn't open")
