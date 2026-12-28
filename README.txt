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

But anyone who can reach your server can try calling its routes directly, not just through your buttons. In backend/api/rest_api.py, only `/users/<user_id>` checks the api key. The other routes are still open, so anyone who can reach my server can call them. Hiding those buttons in the frontend wouldn’t prevent that.

For a learning project running locally, that’s okay. Before putting it online, add authentication and check permissions on the backend, and don’t run Flask with debug=True in production. The .gitignore entry for *.db helps keep the database out of Git; it doesn’t control who can use your API.

bff (backend for frontend):
A bff is a backend made for one frontend. It can gather data from other
services and return what that app needs. My Flask app could act like a
simple bff for this webpage, but I have one backend, not multiple
microservices or a separate bff for every frontend. I do not need to add
more now.

If I add mobile or voice apps later and they need different data or
behavior, I could give each one its own bff and have them use shared
backend services. The first picture shows one frontend using a bff. The
second shows several frontends with separate bffs.

![One frontend using a BFF](./resources/images/BFF.png)
![Several frontends with separate BFFs](./resources/images/multiple_BFF.png)

project structure:
I made these folders because the webpage, flask app, lessons and images were
all mixed together and getting harder to find. I kept the existing file
names and did not split up the code. This is still one flask backend, not
microservices.

`frontend/` has the webpage. `backend/api/` has the flask app and
its supporting python files. `resources/` holds lessons and images. `postman/` has
my api tests, explained in POSTMAN TESTS at the end. The requirements files, readme, virtual environments and
database folder stay at the project root. Api routes use `/api/v1/`.

Flask is now only the api, it doesn't show the webpage anymore. The webpage
runs on its own port, so I need two terminals, both from the python_rest_api
folder:

# terminal 1: the api, http://localhost:5000
doppler run -- python backend/api/rest_api.py

# terminal 2: the webpage, http://localhost:5500
cd frontend
python -m http.server 5500

connecting the webpage to the api:
I split the webpage into three files in `frontend/`:
- `index.html` has only the html
- `config.js` has the address of the api. Everyone can read this file in the
  browser, so I only put public values here, never secrets
- `app.js` has the javascript that calls the api

CORS error:
The webpage is on port 5500 and the api is on port 5000, so for the browser
they are two different origins. When I click a button, the request gets to
flask and flask answers, but flask doesn't say that port 5500 is allowed. So
the browser doesn't let my javascript read the answer. It works in postman
because postman is not a browser.

I fixed it with flask-cors in `backend/api/rest_api.py`. It allows only the
address in FRONTEND_ORIGIN, which I keep in doppler because it will be
different when the site is online. Locally it is http://localhost:5500.

who sends the api key:
Only the get user button sends the api key, and I type it in the form myself.
I never write the key in `app.js` or `config.js`, because everyone who opens
the page can read them. This is okay for practice, but a real website should
use a login, because I can't give my key to every visitor.

Right now only `/users/<user_id>` checks the api key. Before I put this online
I also need to protect `/create-user` and the github issues route, because
the issues route uses my github token.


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

![Multiple environment setup](./resources/images/mul_envs.png)#

Impartant!!! dont ever print the variables of the env secrets

# learn config where you call the constants from env:
-----------------------------
example:
backend/api/config.py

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


I  jus tmade backend/api/auth.py so that some endpoints requre the api key in order to be
able for the user to acces the endpoint


i have made an exercise where i revoke an api key and i need to replace it 
the flow goes like this:
we have made code that for every key we have in env as a lsit of keys it will check all 
of them for a vlaid one to see if ti works or not

So we will first add a new key
then we will test it works with both keys and then we will revoke the old one
check that it woroks witht he enw key and no rpoblems arise we push to production



Another exercises to make a new folder leak lab where i would test git to 
checlk if i pushed online a secet key/token so as to knwo and go replace it

install:
On Windows, install Gitleaks once with:

winget install --id Gitleaks.Gitleaks --exact

Check that it is installed:

gitleaks version

To check the Git history for secrets that may have been committed or 
pushed, open a terminal in the repo folder and run:

git fetch --all
gitleaks git --redact=100 --verbose .

The output gives details for each finding, including the file,
 line, commit, and rule that matched. The `--redact=100` option hides
secret values in the output. To check just the current files, rather than
the Git history, run:

gitleaks dir --redact=100 .

If Gitleaks finds a real key, revoke or replace it first. Cleaning 
it out of Git does not make an exposed key safe again. 

Do not commit or share reports or terminal output that reveal a real secret.


Create a gitleaks.toml where you say to gitleaks what paths to nto 
chekc for secrets if they have been commited or not in git


PRE-COMMIT:

Pre-commit runs checks automatically before Git creates a commit. I use it
with Gitleaks so it checks the files I staged and warns me if one looks
like it contains a secret. If the check finds a secret, the commit is
stopped until I fix it.

The rules are in .pre-commit-config.yaml. It uses the Gitleaks program
already installed on this computer and scans staged changes before a
commit. This does not replace checking the full Git history with
`gitleaks git --redact=100 --verbose .`.

Install pre-commit in this project's virtual environment:

python -m venv .venv
.\.venv\Scripts\python -m pip install pre-commit
.\.venv\Scripts\pre-commit.exe install

After that, Gitleaks runs when I try to commit. To run the staged-file hook
manually:

.\.venv\Scripts\pre-commit.exe run gitleaks-staged

To test the hook, add a new fake token that Gitleaks recognizes to
leak-lab/fake.py, then stage that file and run:

git add .\leak-lab\fake.py
.\.venv\Scripts\pre-commit.exe run gitleaks-staged

The check should say Failed and redact the fake value. This means the hook
caught it. The hook checks new staged changes, so an old fake key already
in Git history is not enough for this test. If I try to commit the staged
fake key, the hook should stop the commit. Never use a real key for this
test.

In normal use, I make my code changes and stage the files I want to commit.
When I run `git commit`, the hook checks those staged changes first. If it
finds a possible secret, the commit is stopped and no commit is made. I
remove the secret from the change, use an environment variable instead,
stage the fixed file, and try the commit again. If the check passes, Git
creates the commit as usual.


CLEAN A FILE FROM GIT HISTORY (PRACTICE CLONE):

This rewrites Git history. Practise in history-cleanup-practice, not in
the original project. Use only fake test secrets. The rewritten commit IDs
will be different.

Open PowerShell in the practice clone and make a virtual environment for
git-filter-repo:

cd C:\Users\manol\Desktop\LearnPath\history-cleanup-practice
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install git-filter-repo

Remove leak-lab/fake.py from every commit and from the current checkout:

.\.venv\Scripts\git-filter-repo.exe --force --path leak-lab/fake.py --invert-paths

The --path option names the file. --invert-paths means keep everything
except that path. --force skips git-filter-repo's fresh-clone safety check;
only use it here because this is the disposable practice clone.

Check that the file is no longer in the rewritten history or checkout, and
scan the history again:

git log --all --name-only --format= -- leak-lab/fake.py
Test-Path .\leak-lab\fake.py
gitleaks git --redact=100 --verbose .

The history command should not list leak-lab/fake.py, Test-Path should say
False, and Gitleaks should no longer report secrets from that file.

This only changes the local clone. It does not change GitHub. To practise
updating a remote, use a separate test repository and only fake values.
Check the remote before pushing. A force-push rewrites the remote branch,
but GitHub may retain unreachable old commits for a while.

Cleaning history with git-filter-repo

git-filter-repo rewrites commits. These are two different ways to clean
history:

Remove a file from every commit:

.\.venv\Scripts\git-filter-repo.exe --force --path config_with_secret.py --invert-paths

Replace a specific string throughout history while keeping the file.
git-filter-repo applies each replacement to every matching occurrence in
every commit, not only the current version. Create replacements.txt
outside the repository and put this format in it, using only a fake value
for practice:

literal:OLD_FAKE_VALUE==>REMOVED

If the whole line changed between commits and you want to replace the whole
line, add one literal replacement for each old line version, with the safe
line after `==>`. A normal edit in the current file only changes the latest
version; it does not clean earlier commits.

Then run:

.\.venv\Scripts\git-filter-repo.exe --force --replace-text C:\path\outside\repo\replacements.txt

Removing a file and replacing text are separate options for different
cases. Both rewrite history and change commit IDs. If the rewritten
history was already pushed, updating the remote requires a force-push.
Coordinate first if anyone else uses the branch. For this exercise, use
only the disposable practice clone and a separate test remote.


APPLYING A HISTORY CLEANUP TO THE MAIN REPO:

After the practice clone is clean, preserve any uncommitted work and make a
backup before rewriting the main repo history. Choose whether to remove a
file entirely or keep it and replace the exposed values. Rewrite only the
affected branch, verify it with a redacted Gitleaks scan, then coordinate
with collaborators and force-push the cleaned branch. A normal push cannot
replace rewritten commit IDs. GitHub may keep unreachable old commits for
a while, so revoke any real exposed credential first.

The practice clone is only for testing the procedure. Do not merge or copy
its rewritten history into the main repo. After you have checked the result
in the clone, repeat the intended cleanup separately in the main repo.

The practice exercise removed leak-lab/fake.py, but the main repo needed to
keep that file and replace its fake values. So the main repo uses
--replace-text, not --invert-paths. From PowerShell, the main-repo commands
used were:

cd C:\Users\manol\Desktop\LearnPath\python_rest_api
git status --short
& "..\history-cleanup-practice\.venv\Scripts\git-filter-repo.exe" --force --replace-text "$env:TEMP\learnpath-fake-key-replacements.txt"
Test-Path .\leak-lab\fake.py
gitleaks git --redact=100 --verbose --log-opts='--all -- leak-lab/fake.py' .

The replacement file was prepared outside the repo with only fake values
and deleted after verification. git-filter-repo removes the origin remote.
After checking that origin/secrets has not moved ahead, the cleaned secrets
branch was pushed with:

git remote add origin https://github.com/LearnPathManolis/rest_apis_flask.git
git fetch origin secrets
git merge-base --is-ancestor origin/secrets secrets
git push --force-with-lease origin secrets:secrets

The merge-base command must succeed before pushing. Only secrets was pushed;
main was not changed. These commands document the completed cleanup. Do not
rerun them on the already-cleaned branch.



DOPPLER:
After linking the repo to a Doppler project and removing
`load_dotenv()` from `backend/api/config.py`,
run `doppler run -- python backend/api/rest_api.py`
to supply secrets without a local `.env` file.

ROTATING A KEY IN PRODUCTION:
When I rotate a key, I keep the old one working while the new app starts
and clients switch to the new key. Users keep the same website address;
the hosting platform sends traffic to the new app, then drains the old one.
I remove the old key after the old app is stopped. With one app instance,
restarting can briefly interrupt the app.

In the Doppler dashboard, I open the python_rest_api project and choose dev
for practice, or prod for a real production change. I find SECRET_KEY and
edit its value, keeping the old key and adding a comma followed by the new
key. The value field should contain OLD_KEY,NEW_KEY. This is one Doppler
secret with two keys, not two separate rows. I save the change.

After the new app and clients work with the new key, I edit SECRET_KEY
again and leave only NEW_KEY. I save, roll or restart the app so it loads
the new value, and drain the old app before calling the old key revoked.
These key names are examples, not real secrets.

payment webhook:
The app reads WEBHOOK_SECRET from Doppler and checks POST
/api/v1/webhooks/payments using the raw request body and the X-Signature
header. The sender also includes a Unix X-Timestamp, and both are signed with
the exact request body. The receiver rejects timestamps outside five
minutes. This does not stop the same event being replayed inside that
window; a real app should also remember event ids. A valid JSON event is
printed and gets {"ok": true}. I should not log real payment details in
production.

stopping duplicate webhook events:
A captured request can still be sent again while its timestamp is fresh. I
store each event id in the database, where it must be unique. If the same id
arrives again, I skip it and return 200 so the provider stops retrying. This
demo remembers ids, but a real app should also track processing status so a
failed event can be retried safely.

The sender in backend/api/send_webhook.py makes a sample event, signs the exact JSON
bytes and timestamp with the same WEBHOOK_SECRET, and sends them to the
receiver. Start Flask, then run `doppler run -- python backend/api/send_webhook.py` in
another terminal. Use `doppler run -- python backend/api/send_webhook.py --age-seconds 3600`
to send an hour-old timestamp and see it rejected. To send the same event id
twice, run `doppler run -- python backend/api/send_webhook.py --event-id evt_replay_drill`
twice; the second response should say it was a duplicate.


POSTMAN TESTS:
I keep my postman requests in the repo so the tests stay together with the
code. Each request also checks the answer, for example that a wrong user id
gives a 400.

what is in the postman folder:
- `postman/collections/python rest apis/` has all the requests. Every request
  is its own `.request.yaml` file
- `Github/` inside it tests the github repos and issues routes
- `Fake user databse/` inside it tests users, visits and the payment webhook
- `.resources/definition.yaml` has the variables: base_url, api_key and user_id
- `postman/run-tests.ps1` is the script that runs all of them

api_key stays empty in the collection. I never save the real key there,
because this folder goes to git.

# install the postman cli (it's npm, not pip)
npm install -g postman-cli

# log in
postman login

# start the app and leave it running
doppler run -- python backend/api/rest_api.py

# run the tests in a second powershell terminal, from the python_rest_api folder
doppler run -- powershell -File postman/run-tests.ps1

# I didn't write run-tests.ps1 myself, I told claude to make it for me. It tries
# every key in SECRET_KEY and runs the postman tests with the first one that works
