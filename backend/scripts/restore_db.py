# opens a backup and checks it. it writes only restore_test.db, never user.db
#
# doppler run -- python backend/scripts/restore_db.py            the newest backup
# doppler run -- python backend/scripts/restore_db.py <file>     another one
import sqlite3
import sys
import time
from pathlib import Path

from cryptography.fernet import InvalidToken

from backup_db import BACKUPS, ROOT, backup_cipher

RESTORED = ROOT / "backend" / "instance" / "restore_test.db"


def find_backup():
    if len(sys.argv) > 1:
        path = Path(sys.argv[1])
        if not path.is_file():
            sys.exit(f"{path} doesn't exist")
        return path

    # the date is in the name, so the last one is the newest
    backups = sorted(BACKUPS.glob("user-*.db.enc"))
    if not backups:
        sys.exit("There are no backups, run backup_db.py first")
    return backups[-1]


def main():
    cipher = backup_cipher()
    backup = find_backup()
    start = time.perf_counter()

    try:
        data = cipher.decrypt(backup.read_bytes())
    except InvalidToken:
        sys.exit("Can't open the backup: wrong key, or the file was changed. Nothing was restored.")
    RESTORED.write_bytes(data)

    db = sqlite3.connect(RESTORED)
    try:
        check = db.execute("PRAGMA integrity_check").fetchone()[0]
        users = db.execute("SELECT count(*) FROM users").fetchone()[0]
    except sqlite3.DatabaseError as error:
        sys.exit(f"The backup opened, but the database inside is broken: {error}")
    finally:
        db.close()
    if check != "ok":
        sys.exit(f"The backup opened, but the database inside is broken: {check}")

    print(f"Restored {backup.name} to {RESTORED}")
    print(f"Users: {users}")
    print(f"Time: {time.perf_counter() - start:.2f} seconds")


if __name__ == "__main__":
    main()
