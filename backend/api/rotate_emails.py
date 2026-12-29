# Locks every saved email again with the new key.
# Put the new key first in doppler (NEW_KEY,OLD_KEY) and restart the api
# before running this. It is safe to run it more than once.
#
# doppler run -- python backend/api/rotate_emails.py
import sys
import time

from cryptography.fernet import InvalidToken

from crypto import rotate_email, uses_new_key
from database import db, users
from rest_api import app


def rotate_user(user_id):
    old_token = db.session.scalar(
        db.select(users.c.email_encrypted).where(users.c.id == user_id)
    )
    # the user was deleted while the script was running
    if old_token is None:
        return False

    try:
        new_token = rotate_email(old_token)
    except InvalidToken:
        # none of the keys open it, the check at the end reports it
        return False

    # save only if the email is still the one i read. if the user changed it
    # in the meantime this updates 0 rows, and their new email stays
    result = db.session.execute(
        db.update(users)
        .where(users.c.id == user_id, users.c.email_encrypted == old_token)
        .values(email_encrypted=new_token)
    )
    db.session.commit()
    return result.rowcount == 1


def main():
    start = time.perf_counter()

    with app.app_context():
        if len(app.config["EMAIL_ENC_KEY"]) < 2:
            sys.exit("EMAIL_ENC_KEY has only one key. Use NEW_KEY,OLD_KEY. Nothing was changed.")

        user_ids = db.session.scalars(db.select(users.c.id)).all()
        rotated = sum(rotate_user(user_id) for user_id in user_ids)

        # read everything again and check it with only the new key
        rows = db.session.execute(db.select(users.c.id, users.c.email_encrypted)).all()
        not_ready = [user_id for user_id, token in rows if not uses_new_key(token)]

    seconds = time.perf_counter() - start
    print(f"Rotated {rotated} of {len(user_ids)} emails in {seconds:.2f} seconds.")

    if not_ready:
        sys.exit(f"NOT safe to remove the old key. The new key can't open the emails of these user ids: {not_ready}")
    print("Every email opens with the new key. It is safe to remove the old key.")


if __name__ == "__main__":
    main()
