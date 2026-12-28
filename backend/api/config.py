import os


class Config:
    SQLALCHEMY_DATABASE_URI = os.environ["DATABASE_URL_USER"]
    FLASK_DEBUG = os.environ["FLASK_DEBUG"]
    SECRET_KEY = [k.strip() for k in os.environ.get("SECRET_KEY", "").split(",") if k.strip()]
    GITHUB_TOKEN = os.environ["GITHUB_TOKEN"]
    WEBHOOK_SECRET = os.environ["WEBHOOK_SECRET"]
    FRONTEND_ORIGIN = os.environ["FRONTEND_ORIGIN"]

    if not SECRET_KEY:
        raise RuntimeError("SECRET_KEY is not set")
    if not WEBHOOK_SECRET:
        raise RuntimeError("WEBHOOK_SECRET is not set")
