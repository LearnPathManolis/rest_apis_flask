# makes a locked backup of user.db in backups/. it can run while the app is on
#
# doppler run -- python backend/scripts/backup_db.py
import os
import sqlite3
import sys
from datetime import datetime
from pathlib import Path

from cryptography.fernet import Fernet

ROOT = Path(__file__).resolve().parents[2]
DB = ROOT / "backend" / "instance" / "user.db"
BACKUPS = ROOT / "backups"


# restore_db.py uses this too. the backups have their own key
def backup_cipher():
    key = os.environ.get("BACKUP_ENC_KEY", "").strip()
    if not key:
        sys.exit("BACKUP_ENC_KEY is not set, check the readme")
    try:
        return Fernet(key)
    except ValueError:
        # do not show the key in the error
        sys.exit("BACKUP_ENC_KEY is not a valid Fernet key")


def main():
    cipher = backup_cipher()
    if not DB.exists():
        sys.exit(f"{DB} doesn't exist, no backup was made")

    # read only, so this script can never change the real database
    source = sqlite3.connect(f"{DB.as_uri()}?mode=ro", uri=True)
    # the copy stays in memory, so an unlocked copy is never on the disk
    copy = sqlite3.connect(":memory:")
    source.backup(copy)
    locked = cipher.encrypt(copy.serialize())
    source.close()
    copy.close()

    BACKUPS.mkdir(exist_ok=True)
    path = BACKUPS / f"user-{datetime.now():%Y%m%d-%H%M}.db.enc"
    try:
        # x = never write over an old backup
        with open(path, "xb") as file:
            file.write(locked)
    except FileExistsError:
        sys.exit(f"{path.name} already exists, wait a minute and try again")
    print(f"Saved {path} ({len(locked)} bytes)")


if __name__ == "__main__":
    main()
