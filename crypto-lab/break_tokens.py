# breaks my saved github tokens on purpose, to see if the app notices.
# it uses a database in memory, throwaway keys and fake tokens, so it never
# touches my real data
import base64
import os
import subprocess
import sys
from pathlib import Path

from cryptography.exceptions import InvalidTag
from cryptography.fernet import Fernet

API = Path(__file__).resolve().parents[1] / "backend" / "api"

os.environ.update(
    DATABASE_URL_USER="sqlite:///:memory:",
    FLASK_DEBUG="0",
    SECRET_KEY="practice-api-key",
    GITHUB_TOKEN="fake",
    WEBHOOK_SECRET="fake",
    FRONTEND_ORIGIN="http://localhost:5500",
    EMAIL_ENC_KEY=Fernet.generate_key().decode(),
    EMAIL_PEPPER="fake",
    TOKEN_ENC_KEY=base64.b64encode(os.urandom(32)).decode(),
)
sys.path.insert(0, str(API))

from crypto import decrypt_token
from database import db
from rest_api import app, find_github, github_label

client = app.test_client()
headers = {"X-API-Key": "practice-api-key"}


def try_to_open(what, blob, user_id):
    try:
        decrypt_token(blob, github_label(user_id))
        print(f"{what}: it opened")
    except InvalidTag:
        print(f"{what}: InvalidTag, it didn't open")


for number in (1, 2):
    client.post("/api/v1/users", json={"name": f"user{number}", "email": f"user{number}@example.com"})
    client.put(
        f"/api/v1/users/{number}/integrations/github",
        json={"token": f"ghp_fake_token_of_user_{number}"},
        headers=headers,
    )

with app.app_context():
    blob = find_github(1).token_encrypted
    try_to_open("1. nothing changed", blob, 1)

    # copy the locked token of user 1 into the row of user 2
    find_github(2).token_encrypted = blob
    db.session.commit()
    try_to_open("2. token of user 1 in the row of user 2", find_github(2).token_encrypted, 2)

    # change one bit of one byte
    changed = bytearray(blob)
    changed[20] ^= 1
    try_to_open("3. one byte changed", bytes(changed), 1)

print("4. the route for user 2, the next line is the log:")
answer = client.get("/api/v1/users/2/github/repos", headers=headers)
print("  ", answer.status_code, answer.get_json())

without_key = {name: value for name, value in os.environ.items() if name != "TOKEN_ENC_KEY"}
result = subprocess.run(
    [sys.executable, "-c", "import config"],
    cwd=API, env=without_key, capture_output=True, text=True,
)
print("5. app without TOKEN_ENC_KEY:", result.stderr.strip().splitlines()[-1])
