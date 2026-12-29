# plays the payment company: signs an event with the private key and sends it.
# it doesn't need doppler, only the key from crypto-lab/make_keys.py
import argparse
import base64
import json
import sys
import time
import uuid
from pathlib import Path

import requests
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey
from cryptography.hazmat.primitives.serialization import load_pem_private_key

PRIVATE_KEY = Path(__file__).resolve().parents[1] / "keys" / "sender_private.pem"
URL = "http://127.0.0.1:5000/api/v1/webhooks/payments-v2"


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--age-seconds", type=int, default=0, help="send an older timestamp")
    parser.add_argument("--event-id", help="reuse an event id to see the duplicate check")
    parser.add_argument("--tamper", action="store_true", help="change one byte after signing")
    parser.add_argument("--wrong-key", action="store_true", help="sign with another private key")
    args = parser.parse_args()

    if args.wrong_key:
        private_key = Ed25519PrivateKey.generate()
    elif PRIVATE_KEY.exists():
        private_key = load_pem_private_key(PRIVATE_KEY.read_bytes(), password=None)
    else:
        sys.exit("no private key, run crypto-lab/make_keys.py first")

    body = json.dumps({
        "id": args.event_id or f"evt_{uuid.uuid4().hex}",
        "event": "payment.succeeded",
        "amount": 25,
        "user_id": 1,
    }).encode()
    timestamp = str(int(time.time()) - args.age_seconds)
    signature = private_key.sign(f"{timestamp}.".encode() + body)

    if args.tamper:
        body = body.replace(b'"amount": 25', b'"amount": 95')

    response = requests.post(
        URL,
        data=body,
        headers={
            "Content-Type": "application/json",
            "X-Timestamp": timestamp,
            "X-Signature": base64.b64encode(signature).decode(),
        },
        timeout=10,
    )
    print(response.status_code, response.text.strip())


if __name__ == "__main__":
    main()
