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

But anyone who can reach your server can try calling its routes directly, not just through your buttons. In backend/api/rest_api.py, only `/users/<user_id>` and the github token routes under it check the api key, and the webhooks check a signature. The other routes are still open, so anyone who can reach my server can call them. Hiding those buttons in the frontend wouldn’t prevent that.

For a learning project running locally, that’s okay. Before putting it online, add authentication and check permissions on the backend, and don’t run Flask with debug=True in production. The .gitignore entry for *.db helps keep the database out of Git; it doesn’t control who can use your API.

vulnerabilities I fixed:

| the problem                    | what a hacker could do                  | what stops it now                             |
|--------------------------------|-----------------------------------------|-----------------------------------------------|
| secrets in git                 | use my keys                             | doppler, .gitignore and gitleaks              |
| emails in plain text           | read them from a stolen database        | fernet, the key is in doppler                 |
| github tokens in plain text    | use the github account of my users      | AES-GCM, the key is in doppler                |
| a token moved to another user  | use the token of someone else           | the label user:<id>:github                    |
| fake or changed webhook        | send a payment that never happened      | the signature                                 |
| the same webhook sent again    | make one payment count twice            | the time and the event id                     |
| webhook secret stolen from me  | make fake payments                      | v2, my app has only the public key            |
| reading my traffic             | see my api key on the same wifi         | https                                         |
| a fake server                  | pretend to be my website                | the certificate                               |
| pushing me back to http        | read my traffic again                   | HSTS, after the first visit                   |
| faking the ip                  | hide who they are                       | ProxyFix, and flask listens only on 127.0.0.1 |
| other websites reading my api  | read the answers in a visitor's browser | CORS, only my own addresses                   |
| a stolen backup                | read my whole database                  | fernet, with its own key                      |

vulnerabilities I still have (fix before I go online):

| the problem                      | what a hacker could do                      | how I fix it                      |
|----------------------------------|---------------------------------------------|-----------------------------------|
| `GET /users` is open             | see the names of all users                  | ask for the api key               |
| `POST /users` is open            | fill my database with fake users            | ask for the api key               |
| the github issues route is open  | make issues in my repos with my token       | ask for the api key               |
| one api key for everything       | with the key, see and change every user     | a login, each user sees only theirs |
| debug=True                       | run code on my server from the error page   | turn it off and use a real server |
| no limit on requests             | guess keys or make my app slow              | rate limit in nginx               |
| `/whoami` is open                | learn how my server is set up               | remove it                         |
| the old webhook still works      | fake payments if they steal WEBHOOK_SECRET  | turn it off, keep only v2         |
| backups only on my laptop        | delete them with ransomware, all copies gone | keep a locked copy somewhere else |

More details are in the part of each topic, under "what it secures" and "what it
doesn't secure".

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

how everything fits together is in [architecture.md](./resources/architecture.md). It also has a
framework I can use for a new website.

project structure:
I made these folders because the webpage, flask app, lessons and images were
all mixed together and getting harder to find. I kept the existing file
names and did not split up the code. This is still one flask backend, not
microservices.

`frontend/` has the webpage. `backend/api/` has the flask app and
its supporting python files. `backend/instance/` has the database, and
`backend/` also has requirements.txt and .env.example, because only the api
uses them. `resources/` holds lessons and images. `postman/` has
my api tests, explained in POSTMAN TESTS at the end. The readme and virtual environments
stay at the project root. Api routes use `/api/v1/`.

Flask is now only the api, it doesn't show the webpage anymore. Nginx shows the
webpage and sends the api requests to flask, so I need both running:

# terminal 1, from the python_rest_api folder: the api
doppler run -- python backend/api/rest_api.py

# terminal 2: nginx. I have to be in its folder
cd "$env:LOCALAPPDATA\Microsoft\WinGet\Packages\nginxinc.nginx*\nginx-*"
start nginx

Then I open https://myapi.test:8443. How nginx works is explained in NGINX.

connecting the webpage to the api:
I split the webpage into three files in `frontend/`:
- `index.html` has only the html
- `config.js` has the address of the api. Everyone can read this file in the
  browser, so I only put public values here, never secrets
- `app.js` has the javascript that calls the api

CORS error:
Before nginx, the webpage was on port 5500 and the api on port 5000, so for the
browser they were two different origins. When I clicked a button, the request
got to flask and flask answered, but flask didn't say that port 5500 was
allowed. So the browser didn't let my javascript read the answer. It worked in
postman because postman is not a browser.

I fixed it with flask-cors in `backend/api/rest_api.py`. It allows only the
addresses in FRONTEND_ORIGIN, which I keep in doppler because they will be
different when the site is online. Locally I have two, separated by a comma:
http://localhost:5500,https://myapi.test:8443

Now the webpage and the api have the same origin, so the browser has nothing
to block. I keep flask-cors only in case I run the webpage on its own port
again. For that I also have to put http://localhost:5000/api/v1 back in
`config.js`.

NGINX:
what I did:
I put nginx in front of my app. Nginx is a server that gets every request first
and decides where it goes. This is called a reverse proxy.

1. I installed nginx on my computer
2. I added myapi.test to my hosts file, so I have my own local address
3. In nginx.conf I told nginx to show the files in `frontend/` and send
   everything that starts with /api/ to flask. First it was http on port 8080, now
   it is https on port 8443 (explained in HTTPS ON MY COMPUTER)
4. I changed `API_URL` in `config.js` to `/api/v1`, so the page calls the api
   through nginx
5. I added ProxyFix in `backend/api/rest_api.py`, so flask sees the real ip of
   the visitor

why I did all this, in simple words:
I think of my app as a restaurant. Flask is the kitchen and nginx is the waiter.
I had three problems, and each fix led to the next one.

1. The browser blocked my page. The page and the api had different addresses, so
   I got the CORS error. I put nginx in front of both, and now they have the
   same address.
   The customers talk only to the waiter, they don't need to know there is a
   kitchen.

2. Flask couldn't see who was calling. Every request came from nginx, so all
   visitors looked the same. If one person sends too many requests, I want to
   block only that person. Now nginx writes the real ip on a note, and ProxyFix
   tells flask to read it.
   The waiter writes the table number on each order.

3. Someone could fake the note. If they reach flask directly, they can write any
   ip they want. Flask only accepts requests from my own computer, so other
   devices have to go through nginx.
   The customers can't walk into the kitchen with their own orders.

I don't really need this for a small app on my computer. I did it to practise,
because real websites are usually built this way. The details are below.

how I set it up:
# 1. download nginx (windows)
winget install --id nginxinc.nginx --exact

# 2. go to the nginx folder. I run every nginx command from here
cd "$env:LOCALAPPDATA\Microsoft\WinGet\Packages\nginxinc.nginx*\nginx-*"

# 3. open notepad as administrator, open this file and add the line below
C:\Windows\System32\drivers\etc\hosts

127.0.0.1  myapi.test

# 4. make the certificate first, nginx doesn't start without it. I run this from
# the python_rest_api folder
python crypto-lab/make_cert.py

# 5. open conf\nginx.conf and replace the server { ... } block with mine
# http: only sends everyone to https
server {
    listen 8080;
    server_name myapi.test;
    return 301 https://$host:8443$request_uri;
}

server {
    listen 8443 ssl;
    server_name myapi.test;

    ssl_certificate     C:/Users/manol/Desktop/LearnPath/python_rest_api/certs/cert.pem;
    ssl_certificate_key C:/Users/manol/Desktop/LearnPath/python_rest_api/certs/key.pem;

    # use only https for the next 5 minutes
    add_header Strict-Transport-Security "max-age=300" always;

    # the webpage
    location / {
        root   C:/Users/manol/Desktop/LearnPath/python_rest_api/frontend;
        index  index.html;
    }

    # the api, goes to flask
    location /api/ {
        proxy_pass http://127.0.0.1:5000;
        proxy_set_header Host              $host;
        proxy_set_header X-Real-IP         $remote_addr;
        proxy_set_header X-Forwarded-For   $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
    }
}

# 6. check that the file has no mistakes, then start nginx
nginx -t
start nginx

# to stop it
nginx -s quit

what the lines mean:
- `listen` is the port nginx uses, and `ssl` means https
- `return 301` sends the browser to another address, here from http to https
- `ssl_certificate` and `ssl_certificate_key` are my certificate and its private
  key
- `Strict-Transport-Security` tells the browser to use only https for 300 seconds
- `server_name` is the address I open in the browser
- `root` is the folder with my webpage
- `proxy_pass` is where flask is running
- `proxy_set_header` adds the notes for flask, for example the visitor's real ip

how it works:
Nginx is the only door to my app. The browser talks to nginx, and nginx decides
where each request goes:

browser -> nginx (port 8443) -> /        the files in frontend/
                             -> /api/... flask on 127.0.0.1:5000

why I use it:
- the webpage and the api have the same address, so I get no CORS errors
- other devices can't reach flask directly, they have to go through nginx
- it does the https part, so flask doesn't have to
- later it can also limit how many requests someone sends

`API_URL` in `config.js` is only `/api/v1`, without a domain. The browser adds
the address of the page by itself, so it also works when I have a real domain.
It is not in doppler because it isn't a secret, everyone can see it in the
browser.

`myapi.test` is not a real domain. I added it to the hosts file of my computer,
so it works only here. The nginx settings are in conf/nginx.conf in the nginx
folder, not in this repo. After I change them, I run these in that folder:

nginx -t
nginx -s reload

seeing the real ip of a visitor (ProxyFix):
Every request reaches flask from nginx, so flask thought that every visitor was
127.0.0.1. Then my logs are useless, and if I limit requests by ip, one person
who sends too many blocks everyone.

Nginx writes the real ip in a header called X-Forwarded-For. ProxyFix in
`backend/api/rest_api.py` puts that ip in `request.remote_addr`:

ProxyFix(app.wsgi_app, x_for=1, x_proto=1)

`x_for=1` means there is 1 proxy in front of flask, so flask trusts only the
last ip, the one nginx added. If a visitor sends a fake ip through nginx, flask
ignores it. `x_proto=1` tells flask if the visitor used http or https. I don't
use `x_host=1`, because my nginx doesn't set that header, so a visitor could
fake it.

the danger: if someone reaches flask without nginx, they can send any ip and
flask believes it. That's why flask only listens on 127.0.0.1. I never run it
with host="0.0.0.0".

To check it, I open `/api/v1/whoami`. With myapi.test on my own computer it
shows 127.0.0.1, which is correct because the visitor is my computer. With my
wifi address, https://MY_WIFI_IP:8443/api/v1/whoami, it shows the real ip. I
should remove this route before I go online.

HOW HTTPS WORKS:
the short version:
1. the server proves who it is, with a certificate and a signature
2. the browser and the server make the same secret, without ever sending it
3. they use that secret to lock everything they send

There are three kinds of keys, and this is what confused me:

| key                    | who makes it          | what it is for              | how long it lives |
|------------------------|-----------------------|-----------------------------|-------------------|
| the server's key pair  | the server, once      | to prove who the server is  | months            |
| temporary key pairs    | both, every time      | to make the same secret     | one handshake     |
| session keys           | both, from the secret | to lock the real data (AES) | one connection    |

how the server gets its private key:
Nobody sends it. The server makes both keys itself. With certbot it goes like
this:
1. certbot makes a private and a public key on my server
2. the private key stays there (privkey.pem) and only nginx reads it
3. certbot sends my domain and the public key to Let's Encrypt
4. Let's Encrypt checks that the domain is mine and signs a certificate
   (fullchain.pem). It says "this public key belongs to this domain"

My browser already has a list of companies it trusts for this, so it can check
who signed the certificate.

the handshake:

BROWSER                                              SERVER (nginx)
makes a temporary key pair
        ---- its temporary public key ------------->
                                                     makes a temporary key pair
        <--- its temporary public key --------------
        <--- certificate ---------------------------  "this is my public key"
        <--- signature -----------------------------  made with privkey.pem
checks the certificate and the signature

its private + server's public                        its private + browser's public
        = THE SAME SECRET                                    = THE SAME SECRET

        <=== everything is locked with AES now ====>

- sent: the two temporary public keys, the certificate and the signature
- never sent: the private keys, the secret and the session keys

how both get the same secret (ECDHE):
It is like mixing paint. We both start with the same yellow, and everyone can
see it.
1. I mix in my secret red and send the result
2. the server mixes in its secret blue and sends the result
3. I add my red to what I got, and the server adds its blue to what it got
4. we both have yellow + red + blue, the same color

Someone who listens sees only the two mixes. They can't un-mix them, so they
can't make the last color.

why the signature is needed:
Someone in the middle could send me their own temporary key and pretend to be the
server. But they don't have privkey.pem, so they can't make the right signature,
and my browser stops. It is the same idea as my signed webhook.

why the temporary keys are thrown away:
If someone records my traffic today and steals privkey.pem next year, they still
can't open it, because the temporary keys are gone. This is called forward
secrecy.

old diagrams:
Many diagrams show the browser locking a secret with the server's public key and
sending it. That is the old way (RSA). In TLS 1.3 the secret is never sent, and
the private key of the server only signs.

what happens when I watch a video on youtube:
1. DNS: my browser asks for the ip of youtube.com and gets a google server
2. connection: it connects to port 443. TCP is SYN, SYN-ACK, ACK. Google often
   uses QUIC, which does this and TLS together
3. TLS: the handshake from above, and now everything is locked
4. reverse proxy: google's front server opens the request and sends it to the
   right service inside
5. backend: it finds the videos and sends back the titles and pictures
6. play: the player gets a list of small pieces of the video and takes them from
   a server near me (a CDN). If my internet is slow, it takes lower quality

how it looks with my app, when I put it online:

browser --https--> nginx (443, has privkey.pem) --http--> flask (127.0.0.1:5000)

- DNS will point my domain to my server
- nginx does the TLS part and sends the request to flask
- flask never needs the private key
On my computer I already have this on port 8443, with my own certificate.

to remember:
- certificate = who the server is
- signature = proof that it really has the private key
- temporary keys = how we get the same secret
- AES = what locks the data

HTTPS ON MY COMPUTER:
what I did:
1. I made a certificate for myapi.test with `crypto-lab/make_cert.py`
2. Nginx now uses https on port 8443
3. Port 8080 only sends everyone to https
4. Nginx tells the browser to use only https with me (HSTS)

why:
With http everything I send can be read on the way: my api key, emails and
github tokens. https locks it, and the certificate shows who the server is.

a certificate is like a passport:
- the name: myapi.test
- the photo: the public key
- valid until: a date
- the stamp: the signature of a CA, a company that browsers trust

three ways to get one:
- self-signed: I stamp my own passport. It still encrypts, but the browser warns
  me because nobody else says it's me. Good for learning, never for users
- mkcert: it makes a small CA that only my computer trusts, so I get no warning.
  Good for development
- Let's Encrypt: a real CA that every browser trusts. For a real website

how to run it:
# 1. make the certificate. it goes in certs/ and git ignores that folder.
# it works for 30 days, then I run this again
python crypto-lab/make_cert.py

# 2. put the server blocks from NGINX in nginx.conf, then in the nginx folder:
nginx -t
nginx -s reload

# 3. open it. with my own certificate the browser shows a warning
https://myapi.test:8443

# 4. test it. the first one fails because nobody trusts my certificate. -k skips
# that check, and I use it only on my own computer
curl.exe -v https://myapi.test:8443/api/v1/users
curl.exe -vk https://myapi.test:8443/api/v1/users

# 5. see who made the certificate. the subject and the issuer are the same
python net-lab/cert_info.py myapi.test 8443 certs/cert.pem

how to get rid of the warning (mkcert):
winget install FiloSottile.mkcert
# open a new terminal and go to python_rest_api. windows asks me to confirm
mkcert -install
mkcert -cert-file certs/cert.pem -key-file certs/key.pem myapi.test localhost
# then nginx -s reload in the nginx folder

If curl.exe says it can't check if the certificate was cancelled, I add
--ssl-no-revoke. To remove the CA from my computer: mkcert -uninstall

what it secures:
- someone listens on the wifi: they see only locked data
- someone changes the data on the way: the connection stops
- someone pretends to be my server: they don't have a trusted certificate, so the
  browser warns. This helps only if I don't click through the warning
- someone tries to keep me on http: after the first visit the browser uses only
  https by itself, because of HSTS
- my private key in git: certs/ and *.pem are in .gitignore

what it doesn't secure:
- the very first visit, because the browser doesn't know HSTS yet
- if I use -k or click through warnings, I don't check who the server is
- whoever has the key of the mkcert CA can fake any website for my computer
- key.pem has no password, so anyone who can read my files can copy it. That is
  normal for nginx, on a real server only root can read it
- nginx to flask is still http. That's okay, it stays inside my computer
- holes in my app. https protects the road, not the house

What I still have to fix in my app is in the table in Security evaluation.

two things that can confuse me:
- HSTS works for the name myapi.test on every port. If I open
  http://myapi.test:8080 less than 5 minutes after https, the browser tries https
  on 8080 and shows an error. I just open https://myapi.test:8443. Real sites use
  ports 80 and 443, so they don't have this
- with my wifi address I get a warning even with mkcert, because the certificate
  is only for myapi.test and localhost

what I learned:
- encrypted doesn't mean trusted. Self-signed is encrypted, but nobody says who it is
- the browser trusts a certificate because it trusts the CA that signed it
- why HSTS starts with a short time: a mistake with a long one locks people out

WEBSOCKETS (only theory for now):
With normal http the browser asks, the server answers, and it's done. The server
can't send something later by itself. A websocket stays open, like a phone call,
so both sides can send messages at any time.

It starts as a normal http request that asks to "upgrade". The server answers
with 101 Switching Protocols, and then the connection stays open.

when I would use one:
- a chat
- a live game, or many people editing the same document
- anything where both sides send messages all the time

when I don't need one:
- normal things like get users or create user: http is enough
- something that changes slowly: the page can ask again every few seconds. This
  is called polling
- only the server sends updates, like notifications or a progress bar:
  server-sent events (SSE) are simpler

ws and wss:
http has https, and ws has wss. wss is encrypted. If my page uses https, I have
to use wss, because the browser blocks ws there.

if I need one later:
- flask-sock adds websockets to flask
- nginx needs extra lines (Upgrade and Connection), or it won't work
- flask-cors doesn't protect websockets, so I have to check which website is
  connecting
- I need to check who the user is, like with every other route

I didn't build one because my app doesn't need it yet.

who sends the api key:
Only the get user button sends the api key, and I type it in the form myself.
I never write the key in `app.js` or `config.js`, because everyone who opens
the page can read them. This is okay for practice, but a real website should
use a login, because I can't give my key to every visitor.

Right now only `/users/<user_id>` and the github token routes under it check
the api key. Before I put this online
I also need to protect `POST /users` and the github issues route, because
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

ENCRYPTING EMAILS:
Before this, anyone who got my user.db file could read every email. Now the
database only has encrypted emails, and the key is in doppler, not in the
database.

Every user has two email columns:
- `email_encrypted` is the locked email. The app can open it with
  EMAIL_ENC_KEY
- `email_lookup` is a hash of the email. It can't be turned back into the email

I need both because encrypting the same email twice gives a different result
each time, so the database can't see duplicates. The hash is always the same
for the same email, so I made that column unique. If I create the same email
twice I get a 409, even if I write it as Alice@Gmail.com.

EMAIL_PEPPER is a secret that goes into the hash. Without it, someone with my
database could hash a list of emails and check which ones match.

All of this is in `backend/api/crypto.py`, so the encryption is in one place.

rotating EMAIL_ENC_KEY:
the idea:
Rotating means I replace the key with a new one, for example because the old
one leaked. With my api key I can just add the new one and delete the old one,
because nothing saved depends on it. Here every saved email is locked with the
old key. If I delete that key too early, I can't read those emails anymore. So
there is one more step in the middle: lock every email again with the new key.

how two keys work together:
EMAIL_ENC_KEY can hold two keys: NEW_KEY,OLD_KEY. The first key locks, and all
of them can open. So while I rotate, the app can read every email, and it
doesn't matter which key it was locked with. Users can keep using the app.

what `backend/api/rotate_emails.py` does:
1. It stops if there is only one key, because there is nothing to rotate
2. It takes the users one by one and reads the locked email
3. It opens the email with the key that works and locks it with the new key
4. It saves it, but only if the email is still the one it read
5. At the end it checks that the new key alone opens every email, and tells me
   if it is safe to remove the old key

`email_lookup` doesn't change, because it uses EMAIL_PEPPER and not this key.

what if a user changes their email at the same moment:
Without step 4, the script could read Alice's old email, Alice could save a new
one, and then the script would put the old one back. Her change would be lost
and nobody would see an error. This is called a race condition.

The check and the save are one single database command, so nothing can happen
between them:

UPDATE users SET email_encrypted = new_token
WHERE id = 1 AND email_encrypted = old_token

If Alice was first, this changes 0 rows and her new email stays. The app
already locked it with the new key, because I restarted it with both keys
before running the script.

the steps:
1. I stop the api and make a backup of user.db
2. I make a new key and put it first in doppler: NEW_KEY,OLD_KEY
3. I start the api again, so new emails already use the new key
4. I run `doppler run -- python backend/api/rotate_emails.py`
5. If it says it is safe, I leave only NEW_KEY in doppler
6. I restart the api and check that I can still see a user's email

The backup still needs the old key, so I keep that key somewhere safe until I
delete the backup. If I lose the key, I can't read the emails anymore.

with millions of users:
The idea is the same, but the script would work in small batches, remember
where it stopped, and run in the background for hours. Big companies also use a
KMS, a service that keeps a master key and never gives it out. For my app
doppler is enough.

I can't rotate EMAIL_PEPPER like this. If I change it, I have to make every
hash again.


HOW FERNET WORKS:
Fernet locks a text with a key, and the same key opens it again. It comes from
the python package `cryptography`. I use it for the emails, because I need to
read them later.

what happens when I encrypt:
1. My key has two halves. One half locks the text, the other half signs it
2. Fernet makes a random value called the IV. Because of it, the same text looks
   different every time
3. It locks the text with AES, using one half of the key and the IV
4. It puts together the time, the IV and the locked text
5. It signs all of that with HMAC, using the other half of the key
6. It turns everything into text with base64. This is the token I save, and it
   always starts with gAAAAA

what happens when I decrypt:
1. Fernet checks the signature first. If the key is wrong or someone changed the
   token, it stops with an InvalidToken error
2. If it is okay, it takes the IV out of the token and opens the text with AES

The IV and the time are not secret, anyone can read them from the token. Only
the key is secret. If I lose it, I can't open anything.

the crypto-lab folder:
`crypto-lab/` has small practice scripts about encryption. My app doesn't use
them. The keys inside are fake, my real keys are in doppler. Only `make_keys.py`
is different, it makes the keys for my signed webhook.

`compare.py` takes one fake secret and shows it in four ways:
- base64: anyone can turn it back, no key needed. It hides nothing
- sha256: a hash, I can't turn it back. But someone can guess words and compare
- hmac: a hash with a key. I can't turn it back, and nobody can guess without
  the key
- fernet: I can turn it back, but only with the key

If I run it twice, only fernet changes, because of the random IV and the time.
That's why I can't use fernet to find duplicate emails, and I use hmac for
`email_lookup`.

# to run it
python crypto-lab/compare.py

`open_token.py` takes one locked email from my database and shows the parts
inside. It only reads the database, and it doesn't need the key:
- version (1 byte): which fernet format it is
- time (8 bytes): when the email was locked
- iv (16 bytes): the random value that makes every token different
- ciphertext: the locked email
- hmac (32 bytes): the signature that shows if someone changed the token

So base64 is only the wrapping. Without my key someone can see when the email
was locked and roughly how long it is, but they can't read it.

The full name of what fernet does is AES-128-CBC + HMAC-SHA256. AES locks the
text and HMAC signs it. AES-CBC alone doesn't notice if someone changed the
token, so I need both, and fernet does both for me.

# to run it
python crypto-lab/open_token.py


ENCRYPTING GITHUB TOKENS (AES-GCM):
what I made:
Every user can save their own github token, like the "Connect your GitHub"
button in other apps, and my app uses it to list their repos.
- `encrypt_token` and `decrypt_token` in `backend/api/crypto.py` lock and open
  the token
- the table `user_integrations` keeps the locked token and its last 4 characters.
  A user can have only one github token
- `PUT /users/<id>/integrations/github` saves a token or replaces the old one
- `GET /users/<id>/integrations/github` shows only ghp_…abcd
- `GET /users/<id>/github/repos` opens the token and asks github for the repos

All three need the api key. The full token never comes back in an answer and I
never write it in the logs. I save the last 4 characters, so I can show which
token it is without opening it.

what it fixes:
A github token is like a password. If I saved it as plain text and someone got
my user.db, they could use the github account of every user.

I encrypt it and don't hash it, because my app has to read the token again to
call github. A password I only need to check, so that one gets a hash.

how it works:
- AES-GCM locks the token and also notices if someone changed it
- the nonce is 12 random bytes, new every time. It isn't secret, so I save it in
  front of the locked token. I must never use the same one twice with one key
- the aad is a label like `user:7:github`. It isn't hidden, but the token opens
  only with the same label

what it secures:
- someone steals user.db: they can't read the tokens, the key is in doppler
- someone changes a locked token: it doesn't open (InvalidTag)
- someone copies the token of user 1 to user 2: it doesn't open, because the
  label is wrong
- the key is missing or wrong: the app doesn't start

If a saved token doesn't open, the route returns a 500 with "could not read
stored token", and the log says only the id of the user.

a problem I didn't expect:
Sqlite can give the id of a deleted user to a new user. Then the new user would
get the github token of the old one, and the label would match too. So when I
delete a user, I also delete their token.

what it doesn't secure:
If someone has my database and my key, or controls my running app, they can read
the tokens. Nobody can prevent this completely, because the app has to read
them. Startups make the damage smaller:
- the key and the database are in different places (I have this)
- the tokens expire quickly and can do only what is needed
- few people have access, all with two-step login, and debug is off
- they get an alert if something opens many tokens at once
- they have a plan: cancel all tokens, change the key, tell the users
- later they use a KMS, so the master key can't be copied

why not fernet:
Fernet is good and I keep it for the emails. AES-GCM also has the label, so a
locked token works only for its own user.

what I learned:
- encrypt what I need to read again, hash what I only need to check
- what a nonce is and why it has to be new every time
- how to connect locked data to one user
- the app should stop at the start if a key is wrong, not fail later
- show only the last 4 characters of a token, never all of it
- when I delete a user, I have to delete everything that belongs to them

I test all this with `crypto-lab/break_tokens.py`. It copies a token to another
user, changes one byte and removes the key, to see that the app notices. It uses
fake tokens and a database in memory:

python crypto-lab/break_tokens.py

Anyone with my api key can use the token of every user. With a login, each user
could use only their own.

# to make the key. I save it as TOKEN_ENC_KEY in doppler
python -c "import os,base64;print(base64.b64encode(os.urandom(32)).decode())"

ENVELOPE ENCRYPTION AND KMS (practice):
My app doesn't use this. I built it by hand in `crypto-lab/` to understand how
big companies do it.

the problem:
With one key for everything, changing the key means locking every row again. And
if that key leaks, everything is open.

the idea:
Think of a hotel. Every room has its own key, and all the room keys are in one
safe. To change the lock of the safe, I don't have to change every room.
- DEK (data key): the room key. Every message has its own
- KEK (master key): the safe. It locks only the DEKs

`envelope.py` locks 3 messages and then changes the master key. The locked
messages stay exactly the same, only the small keys are locked again, and
everything opens with the new master key.

`key_ring.py` has keys with a version and a purpose:
- rotation: I add a v2 key. Old v1 records still open and new ones use v2
- purpose: an email doesn't open with the key for api tokens
- change one character: it doesn't open (InvalidToken) and I get no text

# to run them. the KEK is only for this terminal, not for doppler
$env:KEK = python -c "import os,base64;print(base64.b64encode(os.urandom(32)).decode())"
python crypto-lab/envelope.py
python crypto-lab/key_ring.py

what a KMS is:
A key management service keeps the master key and never gives it out, not even
to my app. It is like a notary with a stamp: they stamp my paper, but I can't
take the stamp home. My app can only ask "lock this small key" or "open this
small key".

saving something:
1. my app makes a new DEK and locks the data with it
2. it asks the KMS to lock the DEK
3. it saves the locked data and the locked DEK, and forgets the open DEK

reading it:
1. my app asks the KMS to open the DEK
2. it opens the data with the DEK and forgets the DEK again

My app locks the data itself, because asking the KMS is slower, costs money for
every use, and it takes only small data.

doppler or KMS:
Doppler gives the key to my app, so someone who gets into my app can copy it and
use it forever. With a KMS they can't copy the master key. I can take away the
access, and every use is written in a log.

in production:
- I use the KMS of the cloud where my app runs: AWS KMS on amazon, Cloud KMS on
  google, Key Vault on azure. On my own server I can use AWS KMS over the
  internet, or HashiCorp Vault
- I make one master key, and my app gets a role that can use only that key
- on AWS, `generate_data_key` gives me a DEK, open and locked, and `decrypt`
  opens a locked one. The label goes in `EncryptionContext`
- automatic rotation keeps the old versions, so old data still opens
- every use is logged (CloudTrail on AWS), and I get an alert if there are too
  many
- doppler stays for my normal settings, the KMS is only for the master key

what it doesn't fix:
- someone who controls my running app can still ask the KMS to open things
- if someone has the old master key and a copy of the old database, changing the
  key doesn't help. I have to cancel the tokens and lock the data with new DEKs

what I learned:
My app already has a small key ring: NEW_KEY,OLD_KEY for the emails, and another
key for the github tokens. I don't need a KMS now. I would use one with real
users and their saved tokens.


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

SIGNED WEBHOOK (payments-v2):
what I made:
- `crypto-lab/make_keys.py` makes a private key and a public key
- `backend/api/send_webhook_signed.py` plays the payment company. It signs an
  event with the private key and sends it
- `POST /api/v1/webhooks/payments-v2` checks the signature with the public key

why:
In the first webhook the sender and my app have the same secret. So anyone who
steals it from my app can also make fake payments. Now my app has only the
public key, and it can check messages but not make them.

the idea:
It is like a signature on paper. Only I can write mine, but anyone who knows it
can check it.
- private key: only the sender has it, and it makes the signature
- public key: anyone can have it, and it only checks the signature

The signature is 64 bytes, made from the private key and the exact message. If
one byte changes, it is wrong. Ed25519 is the name of the method.

Signing doesn't hide the message, everyone can still read it. It only shows who
sent it and that nobody changed it. HTTPS hides it on the way.

how it works:
1. the sender signs "time.message" with the private key
2. it sends the message, X-Timestamp and X-Signature (in base64)
3. my app checks that the time is less than 5 minutes away
4. it checks the signature with the public key. If it is wrong, 401
5. it checks the event id. If I already have it, I answer "duplicate"

I still need the time and the id, because someone can copy a real message and
send it again. The signature would still be right.

where the keys are:
- `backend/keys/sender_private.pem` is secret. It is in .gitignore, so I never
  use `git add -f` on it. In real life it is on the sender's server
- `backend/keys/sender_public.pem` isn't secret, so it goes to git
- I don't need anything new in doppler. If I want another public key, I set
  WEBHOOK_PUBLIC_KEY_PATH

# make the keys, only once. the app doesn't start without the public key
python crypto-lab/make_keys.py

# start the app, then test it in a second terminal (no doppler needed there)
python backend/api/send_webhook_signed.py                       # 200
python backend/api/send_webhook_signed.py --tamper              # 401
python backend/api/send_webhook_signed.py --wrong-key           # 401
python backend/api/send_webhook_signed.py --age-seconds 3600    # 401
python backend/api/send_webhook_signed.py --event-id evt_drill  # 200
python backend/api/send_webhook_signed.py --event-id evt_drill  # duplicate

what it secures:
- someone changes the message or the time: 401
- someone signs with another key: 401
- someone sends an old message again: 401, or "duplicate" if it is still fresh
- someone steals the key from my app: it is only the public one, so they can't
  sign anything with it

what it doesn't secure:
- if someone steals the private key of the sender, they can sign anything. Then
  the sender needs new keys
- if someone controls my app, they can change my database or the public key
- the old webhook still works, so WEBHOOK_SECRET still matters. A real app would
  turn it off when everyone uses v2

what I learned:
- HMAC is one shared secret, a signature has two different keys
- HMAC is good between two sides, signatures are better when many have to check
- a public key isn't a secret, a private key never leaves its owner
- signing and encrypting are not the same thing
My answer about a hacked receiver is in `crypto-lab/notes.md`.


BACKUPS:
what I made:
- `backend/scripts/backup_db.py` copies user.db, locks the copy and saves it in
  `backups/`. The name has the date and time in it
- `backend/scripts/restore_db.py` opens a backup, checks it and shows how many
  users are inside

why:
If user.db breaks or I delete it, all my users are gone. But a backup has
everything inside, so if I don't lock it, stealing the backup is the same as
stealing the database. It is like a photocopy of all my papers: I put it in a
safe, and I keep the key somewhere else.

how it works:
1. sqlite makes the copy with its own backup function. If I just copy the file
   while the app is saving something, the copy can be broken
2. the copy stays in memory, so an unlocked copy is never on the disk
3. fernet locks it with BACKUP_ENC_KEY. This is a new key, only for backups
4. the restore writes only `backend/instance/restore_test.db`, never user.db

Both scripts need only BACKUP_ENC_KEY. So they also work when the app is broken,
and that is when I need them.

# make the key. I save it in doppler as BACKUP_ENC_KEY and in my password manager
python -c "from cryptography.fernet import Fernet; print(Fernet.generate_key().decode())"

# make a backup, then test it
doppler run -- python backend/scripts/backup_db.py
doppler run -- python backend/scripts/restore_db.py

# try a wrong key. it has to fail
$env:BACKUP_ENC_KEY = python -c "from cryptography.fernet import Fernet; print(Fernet.generate_key().decode())"
python backend/scripts/restore_db.py
Remove-Item Env:BACKUP_ENC_KEY

# delete the test copy when I am done
Remove-Item backend/instance/restore_test.db

if I really lose user.db:
1. stop the app
2. run restore_db.py and check the number of users
3. copy restore_test.db to user.db
4. start the app and check that it works

the 3-2-1 rule:
3 copies, on 2 kinds of storage, and 1 in another place. The script makes only
one copy, on the same disk. I copy the .db.enc file to a usb stick or the cloud
myself. It is locked, so that is okay, but I never put the key next to it.

what it secures:
- someone steals a backup: they can't read it, the key isn't inside
- someone changes a backup: it doesn't open
- I restore by mistake: my real database stays the same

what it doesn't secure:
- if I lose BACKUP_ENC_KEY, nobody can open the backups, not even me
- the emails and github tokens inside are locked with the keys from that day. If
  I rotate a key, I keep the old one as long as I keep the old backups
- if my laptop breaks and I have no copy somewhere else, the backups are gone too
- I have to run it myself, so I can forget it
- old copies that aren't locked. I have to delete them, or all this is useless

how startups do it:
They use a managed database that makes the backups itself and can go back to
almost any minute. The backups are in another account, so someone who hacks the
app can't delete them. And they practise the restore.

what I learned:
- a backup I never tested isn't a backup
- the key and the backup are never in the same place
- RPO is how much data I can lose, RTO is how long until it works again. My
  answers are in `crypto-lab/notes.md`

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
