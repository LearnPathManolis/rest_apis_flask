Learn Basic things in rest apis from this video:

[tutorial](https://www.youtube.com/watch?v=LzOtbUw6f_o)

basic rest api exercise in python and flask:
[python_tutorial](https://www.youtube.com/watch?v=GMppyAPbLYk)


exercises:
Proper GET: return jsonify(user_data) instead of an f-string. If the user doesn't exist, return {"error": "not found"} with a 404. Right now you get a 200 that says None.
List all: add GET /users, which returns every user.
Validate input: in POST, if name or email is missing, return a 400 with an error message. 
Query filter: GET /users?name=Elena returns only the matches. Use request.args.get("name").
Update: PATCH /users/<user_id> changes only the fields you send, for example just the email. Return 200, or 404 if the user doesn't exist.
Delete: DELETE /users/<user_id> returns "" with a 204, or a 404.
Make it RESTful: rename the routes to /users and /users/<user_id>. One path should handle several methods, for example @app.route("/users", methods=["GET", "POST"]) with an if request.method == "POST": inside.]



exercises to add database:
1. Model + create the DB (15 min)

Connect Flask to a SQLite file called app.db.
Create a User model with 3 columns: id (primary key), name (required), and email (required and unique).
Give the model a to_dict() method, the same idea as your classes exercise.
Create the tables when the app starts, then check that the .db file appears.
Add *.db to .gitignore.

2. POST saves to the DB (15 min)

Rewrite POST /users so it builds a User from the JSON, adds it to the session, commits, and returns the new user with a 201.
Test: POST a user in Postman, stop the server, start it again, and GET. If the user is still there, it's saved for real.

3. GET from the DB (10 min)

GET /users returns every user from the DB.
GET /users/<id> returns one user, or a 404 if the id doesn't exist. Hint: look up get_or_404.

4. PATCH and DELETE (15 min)

PATCH changes only the fields that were sent, then commits. Return 200, or 404.
DELETE removes the user and commits. Return 204, or 404.

5. Safe search + errors (15 min)

GET /users?name=... filters with SQLAlchemy, not by building a SQL string yourself.
Search for ' OR 1=1 --. You should get an empty list, not every user. That's parameterized queries protecting you.
POST the same email twice. Catch the database error, roll back the session, and return a 409.

Done when all your Postman requests still work and the data survives a server restart.


Security evaluation:
You’ve got the basic idea right: the frontend sends requests, and Flask does the work on the server. People generally can’t read your Python source just by calling your API—they see the responses you send back.

But anyone who can reach your server can try calling its routes directly, not just through your buttons. In rest_api.py, there’s currently no login or permission check, so the GET routes can reveal data, and the PATCH/DELETE routes can change or delete it. Hiding those buttons in the frontend wouldn’t prevent that.

For a learning project running locally, that’s okay. Before putting it online, add authentication and check permissions on the backend, and don’t run Flask with debug=True in production. The .gitignore entry for *.db helps keep the database out of Git; it doesn’t control who can use your API.


LEARN ENV:
import os
from dotenv import load_dotenv


load_dotenv()

# put them as viarables

for example:

user = os.envision["TEST_USER"], where we will ahve TEST_USER AS A SECRET IN ENV

# rememebbr to put the addres .env in the gitignore file so as to nto push it in the cooud and use istead a file 
called:
.env.example where you will have all the constansts with fake secrets


#MANAGE multiple envs for testing and prod and developement
you name them as this: .env_testing, .env_prod, .env_dev

![Multiple environment setup](./mul_envs.png)#

Impartant!!! dont ever print the variables of the env secrets

# learn config where you call the constants from env:
-----------------------------
example:
config.py

import os
from dotenv import load_dotenv

load_dotenv()  # reads .env into os.environ

class Config:
    SQLALCHEMY_DATABASE_URI = os.environ.get("DATABASE_URL", "sqlite:///user.db")
    DEBUG = os.environ.get("FLASK_DEBUG") == "1"
    SECRET_KEY = os.environ.get("SECRET_KEY")
    GITHUB_TOKEN = os.environ.get("GITHUB_TOKEN")

    if not SECRET_KEY:
        raise RuntimeError("SECRET_KEY is not set")

-------------------

from flask import Flask
from config import Config
from database import db

app = Flask(__name__)
app.config.from_object(Config)   # <- this line connects them
db.init_app(app)
-------------------------------

# differecne between config and env
config is what your app needs to know, and env (environment variables) is where that information lives




# exericses for config and env:
generate a safe sectret with thsoe commahds:

python -c "import secrets;
print(secrets.token_urlsafe(32))"

dotn make your own: because it is easier to predict and it is short

# database sessions

`db.session` is how i read and save data in the database. `commit()` 
saves changes, so the visit count stays there after i stop the app. 
Flask `session` is different. It remembers info for one browser, like 
who logged in, and `SECRET_KEY` signs that session data. My visit 
count is stored in the database, not Flask `session`.


Remeber that to make the debug=false in the flask app


I  jus tmade auth.py so that some endpoints requre the api key in order to be
able for the user to acces the endpoint


i have made an exercise where i revoke an api key and i need to replace it 
the flow goes like this:
we have made code that for every key we have in env as a lsit of keys it will check all 
of them for a vlaid one to see if ti works or not

So we will first add a new key
then we will test it works with both keys and then we will revoke the old one
check that it woroks witht he enw key and no rpoblems arise we push to production