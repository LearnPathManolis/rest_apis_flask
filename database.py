from flask_sqlalchemy import SQLAlchemy

# created without an app; rest_api.py binds it with db.init_app(app)
db = SQLAlchemy()

#the table users
users = db.Table(
    "users",
    db.metadata,
    db.Column("id", db.Integer, primary_key=True),
    db.Column("name", db.String, nullable=False),
    db.Column("email", db.String, unique=True, nullable=False),
)


# make a table
class User(db.Model):
    __table__ = users

    def to_dict(self):
        return {"id": self.id, "name": self.name, "email": self.email}