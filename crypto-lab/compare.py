import base64
import hashlib
import hmac

from cryptography.fernet import Fernet

secret = b"ghp_mysecret"

# fake keys, only for practice. they stay the same, so i can compare two runs
hmac_key = b"practice-hmac-key"
fernet_key = base64.urlsafe_b64encode(b"practice-key-not-a-real-secret!!")
fernet = Fernet(fernet_key)

encoded = base64.b64encode(secret)
hashed = hashlib.sha256(secret).hexdigest()
signed = hmac.new(hmac_key, secret, hashlib.sha256).hexdigest()
encrypted = fernet.encrypt(secret)

print("base64: ", encoded.decode())
print("sha256: ", hashed)
print("hmac:   ", signed)
print("fernet: ", encrypted.decode())

print()
print("getting the original back:")
print("base64: ", base64.b64decode(encoded).decode(), "(no key needed)")
print("sha256:  not possible, a hash only goes one way")
print("hmac:    not possible, even with the key")
print("fernet: ", fernet.decrypt(encrypted).decode(), "(only with the key)")
