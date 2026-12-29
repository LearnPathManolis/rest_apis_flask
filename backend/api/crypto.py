import hashlib
import hmac
import os
from cryptography.fernet import Fernet, InvalidToken, MultiFernet
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
from flask import current_app


# Alice@Gmail.com and alice@gmail.com are the same email
def normalize_email(email: str) -> str:
    return email.strip().lower()


# always gives the same hash for the same email, so the database can find
# duplicates without knowing the email
def email_lookup(email: str) -> str:
    pepper = current_app.config["EMAIL_PEPPER"].encode()
    return hmac.new(pepper, normalize_email(email).encode(), hashlib.sha256).hexdigest()


# EMAIL_ENC_KEY is a list, so i can rotate keys: the first one encrypts,
# all of them can decrypt
def _cipher() -> MultiFernet:
    return MultiFernet([Fernet(key) for key in current_app.config["EMAIL_ENC_KEY"]])


def encrypt_email(email: str) -> bytes:
    return _cipher().encrypt(normalize_email(email).encode())


def decrypt_email(token: bytes) -> str:
    return _cipher().decrypt(token).decode()


# opens the email with any key and locks it again with the new one
def rotate_email(token: bytes) -> bytes:
    return _cipher().rotate(token)


# True if the new key alone can open the email, so the old key isn't needed
def uses_new_key(token: bytes) -> bool:
    new_key = current_app.config["EMAIL_ENC_KEY"][0]
    try:
        Fernet(new_key).decrypt(token)
    except InvalidToken:
        return False
    return True


# the github tokens of the users are locked with AES-GCM
def _aes() -> AESGCM:
    return AESGCM(current_app.config["TOKEN_ENC_KEY"])     # 32 raw bytes


# aad is a label like "user:7:github". it isn't secret, but the token opens
# only with the same label, so it can't be moved to another user.
# the result is nonce (12 bytes) + ciphertext + tag, in one blob
def encrypt_token(token: str, aad: str) -> bytes:
    nonce = os.urandom(12)     # new every time, never use one twice
    return nonce + _aes().encrypt(nonce, token.encode(), aad.encode())


def decrypt_token(blob: bytes, aad: str) -> str:
    return _aes().decrypt(blob[:12], blob[12:], aad.encode()).decode()
