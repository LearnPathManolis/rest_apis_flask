import argparse
import hashlib
import hmac
import json
import os
import time
import uuid

import requests


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--age-seconds",
        type=int,
        default=0,
        help="send the sample event with an older timestamp",
    )
    parser.add_argument(
        "--event-id",
        help="reuse an event id to demonstrate duplicate handling",
    )
    args = parser.parse_args()
    if args.age_seconds < 0:
        parser.error("--age-seconds cannot be negative")

    secret = os.environ["WEBHOOK_SECRET"]
    event_id = args.event_id or f"evt_{uuid.uuid4().hex}"
    event = {
        "id": event_id,
        "event": "payment.succeeded",
        "amount": 25,
        "user_id": 1,
    }
    body = json.dumps(event).encode("utf-8")
    timestamp = str(int(time.time()) - args.age_seconds)
    signed_body = f"{timestamp}.".encode("utf-8") + body
    signature = hmac.new(
        secret.encode("utf-8"),
        signed_body,
        hashlib.sha256,
    ).hexdigest()

    response = requests.post(
        "http://127.0.0.1:5000/api/v1/webhooks/payments",
        data=body,
        headers={
            "Content-Type": "application/json",
            "X-Timestamp": timestamp,
            "X-Signature": signature,
        },
        timeout=10,
    )
    print(response.status_code, response.text)

    if args.age_seconds > 300:
        if response.status_code == 401:
            print("stale timestamp rejected as expected")
            return
        raise RuntimeError("The receiver accepted an expired timestamp")

    response.raise_for_status()


if __name__ == "__main__":
    main()
