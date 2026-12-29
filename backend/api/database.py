from flask_sqlalchemy import SQLAlchemy
from crypto import decrypt_email

# created without an app; rest_api.py binds it with db.init_app(app)
db = SQLAlchemy()

#the table users
users = db.Table(
    "users",
    db.metadata,
    db.Column("id", db.Integer, primary_key=True),
    db.Column("name", db.String, nullable=False),
    db.Column("email_encrypted", db.LargeBinary, nullable=False),   # Fernet token
    db.Column("email_lookup", db.String(64), unique=True, nullable=False),  # blind index
    # password_hash comes later, in the login bundle
)


#the table visitors
visitors = db.Table(
    "visitors",
    db.metadata,
    db.Column("id", db.Integer, primary_key=True),
    db.Column("num_of_visitors", db.Integer, nullable=False, default=0),
)


# make a table
class User(db.Model):
    __table__ = users

    # never put password_hash in here
    def to_dict(self):
        return {"id": self.id, "name": self.name, "email": decrypt_email(self.email_encrypted)}


# make a table to count the num of visitors
class Visits(db.Model):
    __table__ = visitors

    def to_dict(self):
            return {"num_of_visitors": self.num_of_visitors}


# this table remembers webhook ids so the app can spot repeats
class WebhookEvent(db.Model):
    __tablename__ = "webhook_events"

    # the event id is the unique key, so the same id cannot be saved twice
    event_id = db.Column(db.String(255), primary_key=True)
    