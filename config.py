from dotenv import load_dotenv
import os

load_dotenv()

class Config:
    SQLALCHEMY_DATABASE_URI = os.environ["DATABASE_URL_USER"]
    FLASK_DEBUG = os.environ["FLASK_DEBUG"]
    SECRET_KEY = [k.strip() for k in os.environ.get("SECRET_KEY", "").split(",") if k.strip()]
    GITHUB_TOKEN = os.environ["GITHUB_TOKEN"]

    if not SECRET_KEY:
        raise RuntimeError("SECRET_KEY is not set")
