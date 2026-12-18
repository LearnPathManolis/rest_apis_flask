from dotenv import load_dotenv
import os

load_dotenv()

class Config:
    SQLALCHEMY_DATABASE_URI = os.environ["DATABASE_URL_USER"]
    FLASK_DEBUG = os.environ["FLASK_DEBUG"]

    # it is used to 
    SECRET_KEY = os.environ["SECRET_KEY"]

    if not SECRET_KEY:
        raise RuntimeError("SECRET_KEY is not set")
