# shows the parts inside one of my fernet tokens. it doesn't need the key
import base64
import sqlite3
from datetime import datetime
from pathlib import Path

# mode=ro means read only, so this can't change my database
DB = Path(__file__).resolve().parents[1] / "backend" / "instance" / "user.db"
db = sqlite3.connect(f"{DB.as_uri()}?mode=ro", uri=True)
token = db.execute("SELECT email_encrypted FROM users LIMIT 1").fetchone()[0]
db.close()

data = base64.urlsafe_b64decode(token)

# every part always has the same place in the token
version = data[0]
timestamp = int.from_bytes(data[1:9], "big")
iv = data[9:25]
ciphertext = data[25:-32]
signature = data[-32:]

print("token starts with:", token[:6].decode())
print("version:   ", hex(version))
print("time:      ", datetime.fromtimestamp(timestamp))
print("iv:        ", iv.hex(), f"({len(iv)} bytes)")
print("ciphertext:", ciphertext.hex(), f"({len(ciphertext)} bytes)")
print("hmac:      ", signature.hex(), f"({len(signature)} bytes)")
