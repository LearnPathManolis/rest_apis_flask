import base64
import os
from pathlib import Path
from cryptography.exceptions import UnsupportedAlgorithm
from cryptography.fernet import Fernet
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey
from cryptography.hazmat.primitives.serialization import load_pem_public_key

SENDER_PUBLIC_KEY = Path(__file__).resolve().parents[1] / "keys" / "sender_public.pem"


# EMAIL_ENC_KEY can hold more than one key: NEW_KEY,OLD_KEY
# the first key locks new emails, the others only open old ones
def load_email_keys():
    keys = [k.strip() for k in os.environ.get("EMAIL_ENC_KEY", "").split(",") if k.strip()]
    if not keys:
        raise RuntimeError("EMAIL_ENC_KEY is not set")

    for key in keys:
        try:
            Fernet(key)
        except ValueError:
            # do not show the key in the error
            raise RuntimeError("EMAIL_ENC_KEY has a key that is not a valid Fernet key") from None
    return keys


# TOKEN_ENC_KEY is 32 random bytes, saved as base64 text
def load_token_key():
    value = os.environ.get("TOKEN_ENC_KEY", "").strip()
    if not value:
        raise RuntimeError("TOKEN_ENC_KEY is not set")

    try:
        key = base64.b64decode(value, validate=True)
    except ValueError:
        # do not show the key in the error
        raise RuntimeError("TOKEN_ENC_KEY is not valid base64") from None
    if len(key) != 32:
        raise RuntimeError("TOKEN_ENC_KEY must be 32 bytes")
    return key


# the public key of the webhook sender. it isn't secret, it can only check
# signatures and not make them
def load_webhook_public_key():
    path = os.environ.get("WEBHOOK_PUBLIC_KEY_PATH", "").strip() or SENDER_PUBLIC_KEY
    try:
        key = load_pem_public_key(Path(path).read_bytes())
    except OSError:
        raise RuntimeError("no webhook public key, run crypto-lab/make_keys.py first") from None
    except (ValueError, UnsupportedAlgorithm):
        raise RuntimeError("the webhook public key is not a valid public key") from None
    if not isinstance(key, Ed25519PublicKey):
        raise RuntimeError("the webhook public key must be an Ed25519 key")
    return key


class Config:
    SQLALCHEMY_DATABASE_URI = os.environ["DATABASE_URL_USER"]
    FLASK_DEBUG = os.environ["FLASK_DEBUG"]
    SECRET_KEY = [k.strip() for k in os.environ.get("SECRET_KEY", "").split(",") if k.strip()]
    GITHUB_TOKEN = os.environ["GITHUB_TOKEN"]
    WEBHOOK_SECRET = os.environ["WEBHOOK_SECRET"]
    # can hold more than one address, separated by a comma
    FRONTEND_ORIGIN = [o.strip() for o in os.environ["FRONTEND_ORIGIN"].split(",") if o.strip()]
    EMAIL_ENC_KEY = load_email_keys()
    EMAIL_PEPPER = os.environ.get("EMAIL_PEPPER", "").strip()
    TOKEN_ENC_KEY = load_token_key()
    WEBHOOK_PUBLIC_KEY = load_webhook_public_key()

    if not SECRET_KEY:
        raise RuntimeError("SECRET_KEY is not set")
    if not FRONTEND_ORIGIN:
        raise RuntimeError("FRONTEND_ORIGIN is not set")
    if not WEBHOOK_SECRET:
        raise RuntimeError("WEBHOOK_SECRET is not set")
    if not EMAIL_PEPPER:
        raise RuntimeError("EMAIL_PEPPER is not set")
