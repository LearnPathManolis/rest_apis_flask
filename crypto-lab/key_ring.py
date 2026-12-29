# a key ring: every purpose has its own keys, and every record remembers which
# version locked it. all keys here are throwaway keys, made on every run
from cryptography.fernet import Fernet, InvalidToken

# the first key of a purpose is the newest one
ring = {
    "email": [("v1", Fernet.generate_key())],
    "api_tokens": [("v1", Fernet.generate_key())],
}


# lock with the newest key and save its version
def encrypt(purpose, text):
    version, key = ring[purpose][0]
    return {"v": version, "ct": Fernet(key).encrypt(text.encode()).decode()}


# open with the version that is written in the record
def decrypt(purpose, record):
    key = dict(ring[purpose])[record["v"]]
    return Fernet(key).decrypt(record["ct"].encode()).decode()


def try_to_open(purpose, record):
    try:
        return f"it opened: {decrypt(purpose, record)}"
    except InvalidToken:
        return "InvalidToken, it didn't open"


print("1. rotation")
old = encrypt("email", "alice@example.com")
ring["email"].insert(0, ("v2", Fernet.generate_key()))
new = encrypt("email", "bob@example.com")
print("   old record,", old["v"], "->", try_to_open("email", old))
print("   new record,", new["v"], "->", try_to_open("email", new))

print("2. an email opened as an api token")
print("  ", old["v"], "->", try_to_open("api_tokens", old))

print("3. one character changed")
middle = len(new["ct"]) // 2
other = "A" if new["ct"][middle] != "A" else "B"
changed = {**new, "ct": new["ct"][:middle] + other + new["ct"][middle + 1:]}
print("  ", try_to_open("email", changed))
